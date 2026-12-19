"""Run a circuit's recorded operations on an ideal state vector."""

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector
from qitker.compiler.reporter.measurementResult import MeasurementResult


_ROTATIONS = {"RX": gates.RX, "RY": gates.RY, "RZ": gates.RZ}


class execution:
    """Connect the circuit's recorded operations to the statevector backend.

    Attributes:
        _circuit: Circuit whose operations will be applied.
        _state (StateVector): State of all qubits in this run.
    """

    def __init__(self, circuit):
        """Prepare the all-zero state for the circuit's qubits.

        convert() applies the recorded gates, including the X gates that
        initialize individual qubits to 1.
        """
        self._circuit = circuit
        # The frontend already records X gates for qubits initialized to 1.
        self._state = StateVector(circuit.getQubitsNumber())

    @staticmethod
    def _get_gate_matrix(operation):
        """Return the target's 2x2 matrix for a recorded gate.

        Fixed gates share their matrices. Rotations use the recorded angle
        in radians. apply_gate() handles the controls separately.

        Raises:
            NotImplementedError: If the gate name is unknown.
        """
        name = operation.getName()
        if name in gates.GATE_MATRICES:
            return gates.GATE_MATRICES[name]
        if name in _ROTATIONS:
            return _ROTATIONS[name](operation.getAngle())
        raise NotImplementedError(f"Unsupported statevector gate: {name!r}.")

    def convert(self):
        """Apply the recorded gates in order, skipping barriers.

        Each call applies the full sequence to the current state. The circuit
        creates a fresh execution for each run.

        Returns:
            np.ndarray: The live final state vector in computational basis order.
        """
        for operation in self._circuit.getOperationVector():
            if operation.getName() == "barrier":
                continue

            matrix = self._get_gate_matrix(operation)
            controllers = operation.getControllers() if hasattr(operation, "getControllers") else ()
            self._state.apply_gate(matrix, operation.getTarget(), controllers)

        return self.get_state_vector()

    def measure(self, shots):
        """Return full-width counts for the requested number of shots.

        The circuit filters unmeasured qubits after sampling.
        """
        return self._state.run_measurements(shots)

    def get_state_vector(self):
        """Return the live amplitudes in computational basis order."""
        return self._state.get_state_vector()

    def build_report(self, *, counts, shots, total_gates, execution_time):
        """Build a MeasurementResult for the circuit that produced this state.

        Args:
            counts (dict[str, int]): Counts after filtering unmeasured bits.
            shots (int): Total number of samples.
            total_gates (int): Recorded gates, excluding barriers.
            execution_time (float): Execution and sampling time in seconds.

        Returns:
            MeasurementResult: Filtered counts and the state of all qubits.
        """
        return MeasurementResult(
            counts=counts,
            shots=shots,
            total_gates=total_gates,
            execution_time=execution_time,
            state_vector=self.get_state_vector(),
            owner_circuit=self._circuit,
        )
