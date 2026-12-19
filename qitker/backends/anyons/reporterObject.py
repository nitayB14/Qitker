"""Physical details of an anyonic circuit measurement."""

from qitker.compiler.reporter.measurementResult import MeasurementResult


class AnyonicReport(MeasurementResult):
    """Extend a measurement result with braid history and fusion-space data.

    Attributes:
        _anyonsNumber (int): Number of anyons across all circuit qubits.
        _initial_structure: Fusion tree before the recorded gates.
        _final_structure: Fusion tree after execution, if supplied.
        _anyonMove (str): Formatted physical operation history.
        _totalBraids (int): Number of braids, including routing.
        _outputStateFidelity (str): Fidelity formatted as a percentage.
        _leakageProbability (float): Probability outside the computational
            subspace, computed from the physical state.
    """

    def __init__(
        self, structure, anyonMove, totalGates, totalBraids, shotsNumber,
        outputStateFidelity, percentage, finalStateVector, leakageProbability,
        executionTime, ownerCircuit, *, final_structure=None,
    ):
        """Store the physical run details using the original reporterObject arguments.

        structure is the initial tree. Older callers may omit final_structure.
        percentage holds shot counts, including LEAKAGE when sampled.
        """
        super().__init__(
            counts=percentage,
            shots=shotsNumber,
            total_gates=totalGates,
            execution_time=executionTime,
            state_vector=finalStateVector,
            owner_circuit=ownerCircuit,
        )
        self._anyonsNumber = ownerCircuit.getQubitsNumber() * 4
        self._initial_structure = structure
        self._final_structure = final_structure
        self._anyonMove = anyonMove
        self._totalBraids = totalBraids
        self._outputStateFidelity = outputStateFidelity
        self._leakageProbability = leakageProbability

    def getNumberOfAnyons(self):
        """Return the number of anyons, including those for unmeasured qubits."""
        return self._anyonsNumber

    def getInitialStructure(self):
        """Return the fusion tree's anyon IDs before the first gate."""
        return self._initial_structure

    def getStructure(self):
        """Return the initial fusion tree for compatibility."""
        return self.getInitialStructure()

    def getFinalStructure(self):
        """Return the tree after execution, or None for legacy input without it."""
        return self._final_structure

    def getAnyonMove(self):
        """Return the formatted physical operation history."""
        return self._anyonMove

    def getTotalBraids(self):
        """Return the number of braids used, including routing."""
        return self._totalBraids

    def getFidelity(self):
        """Return the output-state fidelity as a percentage string."""
        return self._outputStateFidelity

    def getLeakageProbability(self):
        """Return the probability of leakage computed from the physical state."""
        return self._leakageProbability

    def _compilation_rows(self):
        """Include braid counts, fidelity and leakage in the compilation section."""
        return (
            ("Number of anyons", self._anyonsNumber),
            ("Total gates", self._totalGates),
            ("Total braids", self._totalBraids),
            ("Shots number", self._shotsNumber),
            ("Output state fidelity", self._outputStateFidelity),
            ("Leakage probability", f"{self._leakageProbability * 100:.4f}%"),
            ("Execution time", f"{self._executionTime:.2f} s"),
        )

    def _debug_details(self):
        """Show both fusion trees and the braid history before the physical state."""
        return (
            f"Initial structure: {self._initial_structure}\n"
            f"Final structure: {self._final_structure}\n"
            f"{self._anyonMove}\n"
            f"{super()._debug_details()}"
        )
