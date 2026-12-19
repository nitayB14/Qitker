"""Measurement results shared by circuit backends."""


def is_bitstring(outcome: str) -> bool:
    """Only nonempty binary strings represent selectable qubit values."""
    return bool(outcome) and all(bit in "01" for bit in outcome)


class MeasurementResult:
    """Store the measurement results of one circuit run.

    Attributes:
        _counts (dict[str, int]): Filtered shot counts and any backend labels.
        _shotsNumber (int): Total number of samples.
        _totalGates (int): Recorded gates, excluding barriers.
        _executionTime (float): Execution and sampling time in seconds.
        _finalStateVector: Full state vector in the backend's basis.
        _ownerCircuit: Circuit that accepts the selected measurement outcome.
    """

    def __init__(self, counts, shots, total_gates, execution_time, state_vector, owner_circuit):
        """Store the run details, keeping the counts and state vector by reference."""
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

    def _ranked_outcomes(self):
        """Order selectable bitstrings by descending count, then ascending value."""
        return sorted(
            (key for key in self._counts if is_bitstring(key)),
            key=lambda key: (-self._counts[key], int(key, 2)),
        )

    def getPercentage(self):
        """Format counts in rank order as percentages of all shots.

        Backend labels follow the bitstrings, with LEAKAGE last.
        """
        outcomes = self._ranked_outcomes()
        if len(outcomes) < len(self._counts):
            labels = (key for key in self._counts if not is_bitstring(key))
            outcomes.extend(sorted(labels, key=lambda label: (label == "LEAKAGE", label)))

        lines = []
        for outcome in outcomes:
            count = self._counts[outcome]
            percentage = (count / self._shotsNumber) * 100
            lines.append(f"{outcome}: {count} shots  ;  {percentage:.2f}%\n")
        return "".join(lines)

    def getOutcome(self, rank=1):
        """Return a ranked bitstring without selecting it on the circuit.

        Rank 1 is the most frequent bitstring. Ties use ascending binary
        value. Backend labels such as LEAKAGE are excluded.

        Raises:
            TypeError: If rank is not an integer.
            ValueError: If rank is outside the observed bitstring ranks.
        """
        if isinstance(rank, bool) or not isinstance(rank, int):
            raise TypeError("rank must be an integer.")
        if rank < 1:
            raise ValueError("rank must be at least 1.")

        outcomes = self._ranked_outcomes()
        if rank > len(outcomes):
            raise ValueError("rank is greater than the number of measured outcomes.")
        return outcomes[rank - 1]

    def selectResult(self, rank=1):
        """Select and return the bitstring at the requested rank.

        The circuit makes its bits available through the measured qubits
        and registers. The ranking rules are the same as for getOutcome().

        Raises:
            RuntimeError: If this result is no longer current or its bitstring
                does not match the measured qubits.
        """
        outcome = self.getOutcome(rank)
        self._ownerCircuit._selectMeasurementOutcome(self, outcome)
        return outcome

    def _compilation_rows(self):
        """Return the label and value pairs for the report's compilation section."""
        return (
            ("Total gates", self._totalGates),
            ("Shots number", self._shotsNumber),
            ("Execution time", f"{self._executionTime:.2f} s"),
        )

    def _debug_details(self):
        """Format the full state vector for the optional debug section."""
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
        """Return the report without the debug section."""
        return self.report()
