"""Verify the correspondence between flat amplitudes and Qitker's qubit order."""

import sys
import unittest
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.backends.statevector.stateVector import StateVector


class BasisOrderTests(unittest.TestCase):
    """Check the mapping between qubit positions and amplitude indices."""

    def test_flat_indices_match_binary_labels(self):
        """Match each tensor entry to its binary index in the shared array."""
        for n in (1, 2, 3, 5):
            with self.subTest(qubits=n):
                state = StateVector(n)
                vector = state.get_state_vector()
                tensor = state._tensor_view()
                self.assertEqual(tensor.shape, (2,) * n)
                self.assertTrue(np.shares_memory(tensor, vector))
                # Distinct complex amplitudes expose any permutation of the axes.
                vector[:] = np.arange(state.dimension) + 1j
                vector /= np.linalg.norm(vector)
                for bits in product((0, 1), repeat=n):
                    index = int("".join(map(str, bits)), 2)
                    self.assertEqual(tensor[bits], vector[index])

    def test_writes_use_qubit_zero_as_most_significant_bit(self):
        """Write through the tensor view and check the corresponding flat indices."""
        state = StateVector(3)
        tensor = state._tensor_view()
        expected = {(1, 0, 0): 4, (0, 1, 0): 2, (0, 0, 1): 1, (1, 1, 0): 6}
        for bits, index in expected.items():
            with self.subTest(bits=bits):
                tensor.fill(0)
                tensor[bits] = 1j
                vector = state.get_state_vector()
                self.assertEqual(vector[index], 1j)
                self.assertEqual(np.count_nonzero(vector), 1)


if __name__ == "__main__":
    unittest.main()
