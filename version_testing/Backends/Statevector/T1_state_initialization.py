"""Check statevector initialization, independent storage, and allocation limits."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.backends.statevector.stateVector import StateVector


class StateInitializationTests(unittest.TestCase):
    """Check the initial state and the size of its amplitude array."""

    def test_zero_state(self):
        """Verify that only the all-zero basis state has a nonzero amplitude."""
        for n in (1, 2, 3, 11):
            with self.subTest(qubits=n):
                state = StateVector(n)
                vector = state.get_state_vector()
                self.assertEqual(state.qubits_num, n)
                self.assertEqual(state.dimension, 2**n)
                self.assertIs(vector, state.state_vector)
                self.assertEqual(vector.shape, (2**n,))
                self.assertEqual(vector.dtype, np.dtype(np.complex128))
                self.assertTrue(vector.flags.c_contiguous)
                self.assertEqual(vector.nbytes, 16 * 2**n)
                self.assertEqual(vector[0], 1)
                self.assertEqual(np.count_nonzero(vector), 1)
                self.assertEqual(np.linalg.norm(vector), 1)

    def test_independent_buffers(self):
        """Check that changing one state leaves a second state intact."""
        first = StateVector(2).get_state_vector()
        second = StateVector(2).get_state_vector()
        self.assertFalse(np.shares_memory(first, second))
        first[:] = [0, 0, 1j, 0]
        np.testing.assert_array_equal(second, [1, 0, 0, 0])

    def test_invalid_arguments(self):
        """Require positive integers for the qubit count and byte limit."""
        cases = (
            (TypeError, (True, False, 2.0, "2", None)),
            (ValueError, (0, -1)),
        )
        for name in ("qubits_num", "max_bytes"):
            for error, values in cases:
                for value in values:
                    with self.subTest(argument=name, value=value):
                        args = {"qubits_num": 2}
                        args[name] = value
                        with self.assertRaisesRegex(error, name):
                            StateVector(**args)

    def test_budget_checked_before_allocation(self):
        """Reject oversized vectors before requesting memory from NumPy."""
        self.assertEqual(StateVector(3, max_bytes=128).get_state_vector().nbytes, 128)
        with patch.object(np, "zeros") as allocate:
            with self.assertRaises(MemoryError):
                StateVector(3, max_bytes=127)
            with self.assertRaises(MemoryError):
                StateVector(27)
            with self.assertRaises(MemoryError):
                StateVector(10**100)
            allocate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
