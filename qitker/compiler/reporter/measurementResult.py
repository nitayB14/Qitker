"""Measurement results shared by circuit backends."""


def is_bitstring(outcome: str) -> bool:
    """Only nonempty binary strings represent selectable qubit values."""
    return bool(outcome) and all(bit in "01" for bit in outcome)


class MeasurementResult:
    """Store filtered shot counts and the backend's full state before filtering."""

    def __init__(self, counts, shots, total_gates, execution_time, state_vector, owner_circuit):
        self._counts = counts
        self._shotsNumber = shots
        self._totalGates = total_gates
        self._executionTime = execution_time
        self._finalStateVector = state_vector
        self._ownerCircuit = owner_circuit

    def getCounts(self):
        """Return the observed shot counts, including any backend labels."""
        return self._counts

    def getPercentageOpbject(self):
        """Keep the original spelling for callers that read shot counts."""
        return self.getCounts()

    def getShotsNumber(self):
        """Return the total number of measurement shots."""
        return self._shotsNumber

    def getTotalGates(self):
        """Return the recorded gate count, excluding barriers."""
        return self._totalGates

    def getExecutionTime(self):
        """Return the execution and measurement time in seconds."""
        return self._executionTime

    def getFinalStateVector(self):
        """Return the full state vector in the backend's basis."""
        return self._finalStateVector

    def getPercentage(self):
        """Format counts as percentages of all shots, with backend labels last."""
        def sort_key(outcome):
            if is_bitstring(outcome):
                return (0, int(outcome, 2))
            return (1, outcome)

        lines = []
        for outcome in sorted(self._counts, key=sort_key):
            count = self._counts[outcome]
            percentage = (count / self._shotsNumber) * 100
            lines.append(f"{outcome}: {count} shots  ;  {percentage:.2f}%\n")
        return "".join(lines)

    def getOutcome(self, rank=1):
        """Rank observed bitstrings by count, breaking ties by binary value."""
        if isinstance(rank, bool) or not isinstance(rank, int):
            raise TypeError("rank must be an integer.")
        if rank < 1:
            raise ValueError("rank must be at least 1.")

        outcomes = sorted(
            (key for key in self._counts if is_bitstring(key)),
            key=lambda key: (-self._counts[key], int(key, 2)),
        )
        if rank > len(outcomes):
            raise ValueError("rank is greater than the number of measured outcomes.")
        return outcomes[rank - 1]

    def selectResult(self, rank=1):
        """Select a bitstring if this is still the circuit's latest result."""
        outcome = self.getOutcome(rank)
        self._ownerCircuit._selectMeasurementOutcome(self, outcome)
        return outcome

    def _compilation_rows(self):
        return (
            ("Total gates", self._totalGates),
            ("Shots number", self._shotsNumber),
            ("Execution time", f"{self._executionTime:.2f} s"),
        )

    def _debug_details(self):
        return f"Final state vector: \n{self._finalStateVector}\n"

    def report(self, debug=False):
        """Format execution details and counts, optionally including the state."""
        separator = "-" * 46
        text = ""
        if debug:
            text += f"\n[Debug]\n{separator}\n{self._debug_details()}"
        text += f"\n[Compilation]\n{separator}\n"
        for label, value in self._compilation_rows():
            text += f"{label + ':':<38}: {value}\n"
        text += f"\n[Results]\n{separator}\n{self.getPercentage()}\n"
        return text

    def __str__(self):
        return self.report()
