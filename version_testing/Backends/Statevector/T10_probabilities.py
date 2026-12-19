"""Check Born probabilities, normalization, and independence from the live state."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


class ProbabilityTests(unittest.TestCase):
    """Check probabilities in computational basis order."""

    def test_basis_order_and_hadamard(self):
        """Verify the two occupied basis indices after X and H on different qubits."""
        state = StateVector(3)
        np.testing.assert_array_equal(state.probabilities(), [1, 0, 0, 0, 0, 0, 0, 0])
        state.apply_gate(gates.X, 2)
        state.apply_gate(gates.H, 0)
        np.testing.assert_allclose(
            state.probabilities(), [0, 0.5, 0, 0, 0, 0.5, 0, 0], rtol=0, atol=1e-14
        )

    def test_complex_amplitudes_and_independent_result(self):
        """Square complex magnitudes and keep the returned probabilities independent."""
        state = StateVector(2)
        vector = state.get_state_vector()
        vector[:] = np.array([1j, -2, 1 + 2j, 0]) / np.sqrt(10)
        before = vector.copy()
        probabilities = state.probabilities()
        self.assertEqual(probabilities.shape, (4,))
        self.assertEqual(probabilities.dtype, np.dtype(np.float64))
        np.testing.assert_allclose(probabilities, [0.1, 0.4, 0.5, 0], rtol=0, atol=1e-14)
        self.assertAlmostEqual(probabilities.sum(), 1)
        probabilities.fill(0)
        np.testing.assert_array_equal(vector, before)
        self.assertAlmostEqual(state.probabilities().sum(), 1)

    def test_bell_and_ghz_probabilities(self):
        """Check that a phase rotation preserves the two equal outcome probabilities."""
        for n in (2, 3, 6):
            with self.subTest(qubits=n):
                state = StateVector(n)
                state.apply_gate(gates.H, 0)
                for target in range(1, n):
                    state.apply_gate(gates.X, target, controllers=(0,))
                state.apply_gate(gates.RZ(0.73), n - 1)
                expected = np.zeros(2**n)
                expected[[0, -1]] = 0.5
                np.testing.assert_allclose(state.probabilities(), expected, rtol=0, atol=1e-14)

    def test_roundoff_correction_leaves_amplitudes_intact(self):
        """Correct small normalization errors only in the returned probabilities."""
        state = StateVector(1)
        vector = state.get_state_vector()
        for drift in (-1e-12, 1e-12):
            with self.subTest(drift=drift):
                vector[0] = 1 + drift
                np.testing.assert_array_equal(state.probabilities(), [1, 0])
                self.assertEqual(vector[0], 1 + drift)

    def test_invalid_states_are_rejected(self):
        """Reject invalid states during both probability calculation and sampling."""
        state = StateVector(1)
        for amplitude in (0, 0.99, 1.01, np.nan, np.inf, complex(0, np.inf), 1e300):
            with self.subTest(amplitude=amplitude):
                state.get_state_vector()[0] = amplitude
                with self.assertRaises(ValueError):
                    state.probabilities()
                with self.assertRaises(ValueError):
                    state.run_measurements(1)


if __name__ == "__main__":
    unittest.main()
