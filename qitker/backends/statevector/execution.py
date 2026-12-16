"""Run a circuit's recorded operations on an ideal state vector."""

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector
from qitker.compiler.reporter.measurementResult import MeasurementResult


_ROTATIONS = {"RX": gates.RX, "RY": gates.RY, "RZ": gates.RZ}


class execution:
    """Connect one frontend circuit run to a fresh state vector."""

    def __init__(self, circuit):
        self._circuit = circuit
        # The frontend already records X gates for qubits initialized to 1.
        self._state = StateVector(circuit.getQubitsNumber())

    @staticmethod
    def _get_gate_matrix(operation):
        name = operation.getName()
        if name in gates.GATE_MATRICES:
            return gates.GATE_MATRICES[name]
        if name in _ROTATIONS:
            return _ROTATIONS[name](operation.getAngle())
        raise NotImplementedError(f"Unsupported statevector gate: {name!r}.")

    def convert(self):
        """Apply the recorded operations in order and return the final vector."""
        for operation in self._circuit.getOperationVector():
            if operation.getName() == "barrier":
                continue

            matrix = self._get_gate_matrix(operation)
            controllers = operation.getControllers() if hasattr(operation, "getControllers") else ()
            self._state.apply_gate(matrix, operation.getTarget(), controllers)

        return self.get_state_vector()

    def measure(self, shots):
        """Sample all qubits, leaving filtering to the circuit."""
        return self._state.run_measurements(shots)

    def get_state_vector(self):
        """Return the live amplitudes in computational basis order."""
        return self._state.get_state_vector()

    def build_report(self, *, counts, shots, total_gates, execution_time):
        """Combine the circuit's filtered counts with the full state."""
        return MeasurementResult(
            counts=counts,
            shots=shots,
            total_gates=total_gates,
            execution_time=execution_time,
            state_vector=self.get_state_vector(),
            owner_circuit=self._circuit,
        )
