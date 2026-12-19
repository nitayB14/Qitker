"""Check counts, formatting, and ranking independently of the backend."""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import sentinel

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from qitker import circuit, qubit
from qitker.compiler.reporter.measurementResult import MeasurementResult


class MeasurementResultTests(unittest.TestCase):
    """Check the common result format and ranking rules."""

    def setUp(self):
        """Merge outcomes across a hidden qubit and keep a separate backend label."""
        self.circ = circuit()
        qubit(self.circ)
        qubit(self.circ, measured=False)
        qubit(self.circ)
        counts = self.circ.filtered(
            {"OTHER": 10, "100": 3, "011": 2, "001": 1, "000": 4}
        )
        self.result = MeasurementResult(
            counts=counts, shots=20, total_gates=2, execution_time=0.25,
            state_vector=sentinel.vector, owner_circuit=self.circ,
        )

    def test_import_and_reporting_leave_engines_unloaded(self):
        """Format a result in a fresh interpreter without loading either backend."""
        subprocess.run(
            [sys.executable, "-B", "-c", """
import sys
from qitker.compiler.reporter.measurementResult import MeasurementResult
result = MeasurementResult({"0": 1}, 1, 0, 0.0, [1, 0], None)
assert result.getOutcome() == "0"
assert "0: 1 shots" in str(result)
assert "qitker.backends.anyons" not in sys.modules
assert "qitker.backends.statevector" not in sys.modules
"""],
            cwd=ROOT, check=True,
        )

    def test_filtered_counts_and_percentages(self):
        """Use all shots as the denominator, including the backend label."""
        result = self.result
        self.assertEqual(result.getCounts(), {"00": 4, "01": 3, "10": 3, "OTHER": 10})
        self.assertIs(result.getPercentageOpbject(), result.getCounts())
        self.assertEqual(result.getPercentage(), (
            "00: 4 shots  ;  20.00%\n"
            "01: 3 shots  ;  15.00%\n"
            "10: 3 shots  ;  15.00%\n"
            "OTHER: 10 shots  ;  50.00%\n"
        ))

    def test_display_follows_rank_without_reordering_counts(self):
        """Match printed rows to selectable ranks and preserve the original counts."""
        counts = {"00": 1, "10": 2, "LEAKAGE": 6, "01": 2, "11": 5, "OTHER": 4}
        original = list(counts.items())
        result = MeasurementResult(counts, 20, 2, 0.25, sentinel.vector, self.circ)
        expected = (
            "11: 5 shots  ;  25.00%\n"
            "01: 2 shots  ;  10.00%\n"
            "10: 2 shots  ;  10.00%\n"
            "00: 1 shots  ;  5.00%\n"
            "OTHER: 4 shots  ;  20.00%\n"
            "LEAKAGE: 6 shots  ;  30.00%\n"
        )
        self.assertEqual(result.getPercentage(), expected)
        self.assertIn(expected, str(result))
        self.assertIn(expected, result.report(debug=True))
        self.assertEqual([result.getOutcome(i) for i in range(1, 5)], ["11", "01", "10", "00"])
        with self.assertRaises(ValueError):
            result.getOutcome(5)
        self.assertEqual(list(result.getCounts().items()), original)

    def test_rank_skips_labels_and_breaks_ties_in_binary_order(self):
        """Exclude labels and rank equally frequent bitstrings by ascending value."""
        self.assertEqual(self.result.getOutcome(), "00")
        self.assertEqual(self.result.getOutcome(2), "01")
        self.assertEqual(self.result.getOutcome(3), "10")
        for rank in (0, -1, 4):
            with self.assertRaises(ValueError):
                self.result.getOutcome(rank)
        for rank in (False, True, "1", 1.0, None):
            with self.assertRaises(TypeError):
                self.result.getOutcome(rank)

    def test_shared_metadata_and_text(self):
        """Check the shared report fields and optional debug output."""
        result = self.result
        self.assertEqual(result.getShotsNumber(), 20)
        self.assertEqual(result.getTotalGates(), 2)
        self.assertEqual(result.getExecutionTime(), 0.25)
        self.assertIs(result.getFinalStateVector(), sentinel.vector)
        self.assertEqual(str(result), result.report())
        self.assertIn(result.getPercentage(), str(result))
        self.assertNotIn("[Debug]", str(result))
        self.assertIn(str(sentinel.vector), result.report(debug=True))
        for method in ("getStructure", "getTotalBraids", "getFidelity", "getLeakageProbability"):
            self.assertFalse(hasattr(result, method))


if __name__ == "__main__":
    unittest.main()
