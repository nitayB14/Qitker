"""Exercise a complete circuit run while engine imports and braid data are blocked."""

import subprocess
import sys
from pathlib import Path
from unittest.mock import patch


def check_isolated_run():
    """Run the frontend with a fixed result while blocking engine dependencies."""
    # Install the guards before importing Qitker. They live only in this process.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    blocked = (
        "qitker.backends.anyons",
        "qitker.backends.statevector",
        "qitker.QuantumMath.HilbertSpace",
        "qitker.QuantumMath.constant",
        "qitker.compiler.reporter.reporterObject",
    )
    attempts = []

    class ImportGuard:
        """Detect imports of either engine or anyonic support modules."""

        def find_spec(self, fullname, path, target=None):
            """Reject blocked modules and leave other imports to Python."""
            if any(fullname == name or fullname.startswith(name + ".") for name in blocked):
                attempts.append(fullname)
                raise AssertionError(f"Unexpected engine dependency: {fullname}")

    def block_braid_data(event, args):
        """Fail if the isolated run attempts to open the braid database."""
        if event == "open" and str(args[0]).lower().endswith("braid_sequences.json"):
            attempts.append(args[0])
            raise AssertionError(f"Unexpected braid data access: {args[0]}")

    sys.meta_path.insert(0, ImportGuard())
    sys.addaudithook(block_braid_data)

    import numpy as np
    from qitker import circuit, qRegister, qubit
    from qitker.QuantumMath import gates
    from qitker.compiler.reporter.measurementResult import MeasurementResult

    class DummyExecution:
        """Read the example's operation records and supply a fixed |110> state."""

        def __init__(self, owner):
            """Keep the circuit that owns the recorded operations."""
            self.owner = owner

        def convert(self):
            """Check the operation order and prepare the expected three-qubit vector."""
            ops = self.owner.getOperationVector()
            assert [op.getName() for op in ops] == ["X", "X", "barrier", "RX"]
            assert ops[0].getTarget() == 0
            assert ops[1].getControllers() == [0] and ops[1].getTarget() == 1
            assert ops[3].getTarget() == 2 and ops[3].getAngle() == 0
            self.vector = np.zeros(2 ** self.owner.getQubitsNumber(), dtype=complex)
            self.vector[0b110] = 1
            return self.vector

        def get_state_vector(self):
            """Return the vector prepared by convert()."""
            return self.vector

        def measure(self, shots):
            """Assign every shot to the full bitstring 110."""
            return {"110": shots}

        def build_report(self, *, counts, shots, total_gates, execution_time):
            """Combine the filtered counts with the full test vector."""
            return MeasurementResult(
                counts=counts, shots=shots, total_gates=total_gates,
                execution_time=execution_time, state_vector=self.get_state_vector(),
                owner_circuit=self.owner,
            )

    def create_dummy(backend, owner):
        """Create the test execution only for the dummy backend."""
        assert backend == "dummy"
        return DummyExecution(owner)

    assert gates.X.shape == (2, 2)
    circ = circuit()
    helper = qubit(circ, initialize=1, measured=False)
    data = qRegister(circ, size=2)
    data[0].cx(helper)
    circ.barrier()
    data[1].RX(0)
    exported = circ.exportCircuit("qiskit")
    assert exported.num_qubits == 3 and exported.num_clbits == 2

    with patch("qitker.compiler.circuit.create_execution", create_dummy):
        vector = circ.execute(backend="dummy")
        result = circ.measure(5, backend="dummy")

    assert type(result) is MeasurementResult
    assert vector.shape == (8,) and vector[0b110] == 1
    np.testing.assert_array_equal(result.getFinalStateVector(), vector)
    assert result.getTotalGates() == 3
    assert result.getCounts() == {"10": 5}
    assert "10: 5 shots" in result.report(debug=True)
    assert result.selectResult() == "10"
    assert data[0].getValue() == 1 and data[1].getValue() == 0
    assert data.getBitstring() == "10" and data.getValue() == 2
    assert not attempts, attempts


def test_backend_isolation():
    """Run the import and file access checks in a separate interpreter."""
    subprocess.run([sys.executable, "-B", __file__, "--isolated"], check=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--isolated"]:
        check_isolated_run()
    else:
        test_backend_isolation()
        print("T6_backend_isolation: PASS")
