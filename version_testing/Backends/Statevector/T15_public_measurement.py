"""Check public statevector results and switching between the real backends."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister, qubit
from qitker.compiler.reporter.measurementResult import MeasurementResult


class PublicMeasurementTests(unittest.TestCase):
    """Check the public measurement report and the lifetime of selected values."""

    def test_printed_order_matches_selection_after_filtering(self):
        """Rank outcomes after merging counts across the hidden qubit."""
        circ = circuit()
        qubit(circ, measured=False).H()
        data = qRegister(circ, size=2)
        data.H()
        # The counts for 011 and 111 combine into the most frequent outcome.
        counts = {"000": 4, "011": 3, "101": 1, "111": 2}
        with patch(
            "qitker.backends.statevector.stateVector.StateVector.run_measurements",
            return_value=counts,
        ):
            result = circ.measure(10, backend="statevector")

        self.assertIn(
            "11: 5 shots  ;  50.00%\n"
            "00: 4 shots  ;  40.00%\n"
            "01: 1 shots  ;  10.00%\n",
            str(result),
        )
        self.assertEqual(result.getOutcome(), "11")
        self.assertEqual(result.selectResult(), "11")
        self.assertEqual(data.getBitstring(), "11")

    def test_filtered_counts_keep_full_state_and_support_selection(self):
        """Read measured bits from the register and keep all amplitudes in the report."""
        circ = circuit()
        helper = qubit(circ, measured=False)
        data = qRegister(circ, initialize="01")
        helper.H()
        circ.barrier()
        result = circ.measure(64, backend="statevector")

        self.assertIs(type(result), MeasurementResult)
        self.assertEqual(result.getCounts(), {"01": 64})
        self.assertEqual(result.getShotsNumber(), 64)
        self.assertEqual(result.getTotalGates(), 2)
        self.assertEqual(result.getOutcome(), "01")
        expected = np.array([0, 1, 0, 0, 0, 1, 0, 0]) / np.sqrt(2)
        np.testing.assert_allclose(result.getFinalStateVector(), expected, rtol=0, atol=1e-12)
        self.assertEqual(result.selectResult(), "01")
        self.assertEqual(data.getBitstring(), "01")
        with self.assertRaises(ValueError):
            helper.getValue()

    def test_entangled_counts_and_fresh_measurement(self):
        """Sample only GHZ outcomes and expire the selection on the next measurement."""
        circ = circuit()
        reg = qRegister(circ, size=3)
        reg[0].H()
        reg[1].cx(reg[0])
        reg[2].cx(reg[1])
        first = circ.measure(128, backend="statevector")
        counts = first.getCounts()
        self.assertLessEqual(set(counts), {"000", "111"})
        self.assertEqual(sum(counts.values()), 128)
        first.selectResult()
        second = circ.measure(5, backend="statevector")
        self.assertEqual(sum(second.getCounts().values()), 5)
        self.assertFalse(np.shares_memory(first.getFinalStateVector(), second.getFinalStateVector()))
        with self.assertRaises(RuntimeError):
            first.selectResult()
        with self.assertRaises(RuntimeError):
            reg.getBitstring()

    def test_backend_choice_applies_to_one_call(self):
        """Switch to the anyonic default and back while preserving the first vector."""
        circ = circuit()
        data = qubit(circ)
        ideal = circ.measure(4, backend="statevector")
        self.assertEqual(ideal.selectResult(), "0")
        self.assertFalse(hasattr(ideal, "getStructure"))
        physical = circ.measure(4)
        self.assertEqual(physical.getStructure(), ((1, 2), (3, 4)))
        with self.assertRaises(RuntimeError):
            ideal.selectResult()
        self.assertEqual(physical.selectResult(), "0")
        current = circ.measure(4, backend="statevector")
        self.assertIs(type(current), MeasurementResult)
        with self.assertRaises(RuntimeError):
            physical.selectResult()
        with self.assertRaises(RuntimeError):
            data.getValue()
        self.assertEqual(current.selectResult(), "0")
        self.assertEqual(data.getValue(), 0)
        np.testing.assert_array_equal(ideal.getFinalStateVector(), [1, 0])

    def test_invalid_measurement_requests(self):
        """Reject invalid shot counts and circuits with no measured qubits."""
        circ = circuit()
        qubit(circ)
        for shots, error in ((0, ValueError), (-1, ValueError), (True, TypeError), (1.5, TypeError)):
            with self.subTest(shots=shots), self.assertRaises(error):
                circ.measure(shots, backend="statevector")
        hidden = circuit()
        qubit(hidden, measured=False)
        with self.assertRaises(ValueError):
            hidden.measure(1, backend="statevector")


if __name__ == "__main__":
    unittest.main()
