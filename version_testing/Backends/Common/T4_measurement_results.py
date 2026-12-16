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
    def setUp(self):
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
        result = self.result
        self.assertEqual(result.getCounts(), {"00": 4, "01": 3, "10": 3, "OTHER": 10})
        self.assertIs(result.getPercentageOpbject(), result.getCounts())
        self.assertEqual(result.getPercentage(), (
            "00: 4 shots  ;  20.00%\n"
            "01: 3 shots  ;  15.00%\n"
            "10: 3 shots  ;  15.00%\n"
            "OTHER: 10 shots  ;  50.00%\n"
        ))

    def test_rank_skips_labels_and_breaks_ties_in_binary_order(self):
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
