"""Check execution and measurement state across backend changes on one circuit."""

import sys
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qubit
from qitker.QuantumMath import gates
from qitker.backends.anyons.reporterObject import AnyonicReport
from qitker.backends.loader import create_execution
from qitker.compiler.reporter.measurementResult import MeasurementResult


def create_with_dummy(backend, owner):
    """Use the real loader for every name except the test-only dummy."""
    if backend != "dummy":
        return create_execution(backend, owner)

    vector = np.array([0, 1, 0, 0], dtype=complex)
    run = Mock(spec_set=["convert", "measure", "get_state_vector", "build_report"])
    run.convert.return_value = vector
    run.get_state_vector.return_value = vector
    run.measure.side_effect = lambda shots: {"01": shots}
    run.build_report.side_effect = partial(
        MeasurementResult, state_vector=vector, owner_circuit=owner
    )
    return run


class BackendSwitchingTests(unittest.TestCase):
    """Check reports and selections when one circuit changes backends."""

    def setUp(self):
        """Prepare a measured qubit and a helper with the test backend available."""
        self.circ = circuit()
        self.helper = qubit(self.circ, measured=False)
        self.data = qubit(self.circ)
        self.enterContext(patch("qitker.compiler.circuit.create_execution", create_with_dummy))

    def test_switch_and_return_to_default(self):
        """Keep previous reports readable while only the latest can select a result."""
        first = self.circ.measure(4, backend="anyons")
        first_run = self.circ._ex
        first_state = first.getFinalStateVector().copy()
        self.assertIsInstance(first, AnyonicReport)
        self.assertEqual(first_state.size, 13)
        self.assertEqual(first.selectResult(), "0")

        self.circ.execute(backend="dummy")
        unsampled_run = self.circ._ex
        self.assertEqual(self.data.getValue(), 0)
        second = self.circ.measure(4, backend="dummy")
        second_run = self.circ._ex
        second_state = second.getFinalStateVector().copy()
        self.assertIs(type(second), MeasurementResult)
        self.assertEqual(second_state.size, 4)
        with self.assertRaises(RuntimeError):
            self.data.getValue()
        with self.assertRaises(RuntimeError):
            first.selectResult()
        self.assertEqual(second.selectResult(), "1")
        self.assertEqual(self.data.getValue(), 1)

        last = self.circ.measure(4)
        runs = (first_run, unsampled_run, second_run, self.circ._ex)
        self.assertEqual(len({id(run) for run in runs}), 4)
        self.assertIsInstance(last, AnyonicReport)
        with self.assertRaises(RuntimeError):
            self.data.getValue()
        with self.assertRaises(RuntimeError):
            second.selectResult()
        self.assertEqual(last.selectResult(), "0")
        self.assertEqual(self.data.getValue(), 0)
        self.assertEqual(first.getCounts(), {"0": 4})
        self.assertEqual(second.getCounts(), {"1": 4})
        np.testing.assert_array_equal(first.getFinalStateVector(), first_state)
        np.testing.assert_array_equal(second.getFinalStateVector(), second_state)
        self.assertFalse(np.shares_memory(first.getFinalStateVector(), last.getFinalStateVector()))

    def test_operations_and_shared_matrices_are_preserved(self):
        """Verify that switching engines preserves gate records and shared matrices."""
        self.helper.H()
        self.circ.barrier()
        self.data.cx(self.helper)
        matrices = {name: gate.copy() for name, gate in gates.GATE_MATRICES.items()}

        for backend in ("anyons", "dummy", "anyons"):
            with self.subTest(backend=backend):
                self.circ.measure(4, backend=backend)
                ops = self.circ.getOperationVector()
                self.assertEqual([op.getName() for op in ops], ["H", "barrier", "X"])
                self.assertEqual(ops[0].getTarget(), 0)
                self.assertEqual(ops[2].getTarget(), 1)
                self.assertEqual(ops[2].getControllers(), [0])
                self.assertEqual(gates.GATE_MATRICES.keys(), matrices.keys())
                for name, expected in matrices.items():
                    np.testing.assert_array_equal(gates.GATE_MATRICES[name], expected)
                    np.testing.assert_array_equal(getattr(gates, name), expected)

    def test_recovery_after_rejected_backend(self):
        """Verify that a failed measurement clears the selection before a new run."""
        previous = self.circ.measure(4, backend="dummy")
        previous.selectResult()
        with self.assertRaises(ValueError):
            self.circ.measure(4, backend="unknown")
        with self.assertRaises(RuntimeError):
            self.data.getValue()
        with self.assertRaises(RuntimeError):
            previous.selectResult()
        current = self.circ.measure(4)
        self.assertIsInstance(current, AnyonicReport)
        self.assertEqual(current.selectResult(), "0")


if __name__ == "__main__":
    unittest.main()
