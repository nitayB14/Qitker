"""Check public statevector results and switching between the real backends."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister, qubit
from qitker.compiler.reporter.measurementResult import MeasurementResult


class PublicMeasurementTests(unittest.TestCase):
    def test_filtered_counts_keep_full_state_and_support_selection(self):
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
