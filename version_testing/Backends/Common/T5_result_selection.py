"""Check that only the current measurement can supply selected values."""

import sys
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import Mock, patch, sentinel

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister, qubit
from qitker.compiler.reporter.measurementResult import MeasurementResult


class ResultSelectionTests(unittest.TestCase):
    """Check when measured qubits can read a selected outcome."""

    def setUp(self):
        """Supply two known outcomes for a register with a hidden helper qubit."""
        self.circ = circuit()
        self.helper = qubit(self.circ, measured=False)
        self.data = qRegister(self.circ, size=2)
        execution = Mock(spec_set=["convert", "measure", "build_report"])
        execution.measure.return_value = {"010": 5, "101": 3}
        execution.build_report.side_effect = partial(
            MeasurementResult, state_vector=sentinel.vector, owner_circuit=self.circ
        )
        self.enterContext(patch("qitker.compiler.circuit.create_execution", return_value=execution))
        self.result = self.circ.measure(8, backend="dummy")

    def test_selection_and_register_order(self):
        """Read selected bits in register order and keep them across execute()."""
        self.assertEqual(self.result.getOutcome(), "10")
        with self.assertRaises(RuntimeError):
            self.data.getValue()
        self.assertEqual(self.result.selectResult(), "10")
        self.assertEqual(self.data[0].getValue(), 1)
        self.assertEqual(self.data[1].getValue(), 0)
        self.assertEqual(self.data.getValue(), 2)
        with self.assertRaises(ValueError):
            self.helper.getValue()
        self.assertEqual(self.result.getOutcome(2), "01")
        self.assertEqual(self.data.getBitstring(), "10")
        self.assertEqual(self.result.selectResult(2), "01")
        self.circ.execute(backend="dummy")
        self.assertEqual(self.data.getBitstring(), "01")
        self.assertEqual(self.data.getValue(), 1)

    def assert_previous_result_expired(self):
        """Verify that an old result can still be read but cannot select an outcome."""
        with self.assertRaises(RuntimeError):
            self.data.getBitstring()
        with self.assertRaises(RuntimeError):
            self.result.selectResult()
        self.assertEqual(self.result.getOutcome(), "10")

    def test_new_measurement(self):
        """Replace the previous selection when the circuit is measured again."""
        self.result.selectResult()
        current = self.circ.measure(8, backend="dummy")
        self.assert_previous_result_expired()
        self.assertEqual(current.selectResult(2), "01")
        self.assertEqual(self.data.getBitstring(), "01")

    def test_recording_a_gate(self):
        """Clear the selected values when a gate changes the circuit."""
        self.result.selectResult()
        self.data[0].H()
        self.assert_previous_result_expired()

    def test_adding_a_qubit(self):
        """Invalidate the previous measurement when the circuit gains a qubit."""
        self.result.selectResult()
        qubit(self.circ)
        self.assert_previous_result_expired()


if __name__ == "__main__":
    unittest.main()
