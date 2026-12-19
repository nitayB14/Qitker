"""Check the statevector execution interface with real frontend circuits."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister, qubit
from qitker.backends.statevector.execution import execution
from qitker.compiler.reporter.measurementResult import MeasurementResult


class ExecutionTests(unittest.TestCase):
    """Check the execution interface used by the circuit."""

    def test_initialization_is_applied_once_per_run(self):
        """Apply the recorded initialization gates once in each independent run."""
        circ = circuit()
        qRegister(circ, initialize="010")
        run = execution(circ)
        np.testing.assert_array_equal(run.get_state_vector(), [1, 0, 0, 0, 0, 0, 0, 0])
        vector = run.convert()
        self.assertIs(vector, run.get_state_vector())
        self.assertEqual(run.measure(12), {"010": 12})
        second = execution(circ).convert()
        self.assertFalse(np.shares_memory(vector, second))
        np.testing.assert_array_equal(second, vector)

    def test_bell_state_across_barrier_and_repeated_sampling(self):
        """Skip the barrier and retain the Bell state across repeated samples."""
        circ = circuit()
        control, target = qubit(circ), qubit(circ)
        control.H()
        circ.barrier()
        target.cx(control)
        run = execution(circ)
        expected = np.array([1, 0, 0, 1]) / np.sqrt(2)
        np.testing.assert_allclose(run.convert(), expected, rtol=0, atol=1e-12)
        for shots in (1, 64):
            counts = run.measure(shots)
            self.assertEqual(sum(counts.values()), shots)
            self.assertLessEqual(set(counts), {"00", "11"})
            np.testing.assert_allclose(run.get_state_vector(), expected, rtol=0, atol=1e-12)
        with self.assertRaises(ValueError):
            run.measure(0)

    def test_raw_measurement_and_filtered_report(self):
        """Filter the hidden bit in the report and keep the full vector."""
        circ = circuit()
        qubit(circ, initialize=1, measured=False)
        data = qRegister(circ, initialize="01")
        circ.barrier()
        run = execution(circ)
        run.convert()
        self.assertEqual(run.measure(8), {"101": 8})

        # Supply the execution directly while testing the real circuit.measure flow.
        fresh = execution(circ)
        with patch("qitker.compiler.circuit.create_execution", return_value=fresh):
            result = circ.measure(8, backend="statevector")
        self.assertIs(type(result), MeasurementResult)
        self.assertEqual(result.getCounts(), {"01": 8})
        self.assertEqual(result.getShotsNumber(), 8)
        self.assertEqual(result.getTotalGates(), 2)
        self.assertGreaterEqual(result.getExecutionTime(), 0)
        self.assertIs(result.getFinalStateVector(), fresh.get_state_vector())
        np.testing.assert_array_equal(result.getFinalStateVector(), [0, 0, 0, 0, 0, 1, 0, 0])
        self.assertEqual(result.selectResult(), "01")
        self.assertEqual(data.getBitstring(), "01")


if __name__ == "__main__":
    unittest.main()
