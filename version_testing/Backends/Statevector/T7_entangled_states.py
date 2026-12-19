"""Check entangled states and interference using only the statevector core."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


class EntangledStateTests(unittest.TestCase):
    """Check entanglement and phase interference in the amplitude array."""

    def test_bell_state_and_inverse(self):
        """Prepare a Bell pair and reverse the gates to recover the zero state."""
        state = StateVector(2)
        state.apply_gate(gates.H, target=0)
        state.apply_gate(gates.X, target=1, controllers=(0,))
        expected = np.array([1, 0, 0, 1]) / np.sqrt(2)
        np.testing.assert_allclose(state.get_state_vector(), expected, rtol=0, atol=1e-14)

        state.apply_gate(gates.X, target=1, controllers=(0,))
        state.apply_gate(gates.H, target=0)
        np.testing.assert_allclose(state.get_state_vector(), [1, 0, 0, 0], rtol=0, atol=1e-14)

    def test_ghz_chain(self):
        """Verify the two equal amplitudes produced by a chain of controlled X gates."""
        for n in (3, 5, 8):
            with self.subTest(qubits=n):
                state = StateVector(n)
                state.apply_gate(gates.H, target=0)
                for target in range(1, n):
                    state.apply_gate(gates.X, target, controllers=(target - 1,))
                expected = np.zeros(2**n, dtype=complex)
                expected[[0, -1]] = 1 / np.sqrt(2)
                np.testing.assert_allclose(state.get_state_vector(), expected, rtol=0, atol=1e-14)

    def test_relative_phase_and_interference(self):
        """Check that interference converts the relative phase into |100>."""
        state = StateVector(3)
        state.apply_gate(gates.H, 0)
        state.apply_gate(gates.X, 2, controllers=(0,))
        state.apply_gate(gates.Y, 1, controllers=(0, 2))
        expected = np.zeros(8, dtype=complex)
        expected[[0, 7]] = np.array([1, 1j]) / np.sqrt(2)
        np.testing.assert_allclose(state.get_state_vector(), expected, rtol=0, atol=1e-14)

        # A second factor of i makes the |111> branch negative. Uncompute
        # the targets and interfere the branches to recover |100>.
        state.apply_gate(gates.S, 1, controllers=(2, 0))
        state.apply_gate(gates.X, 1, controllers=(0, 2))
        state.apply_gate(gates.X, 2, controllers=(0,))
        state.apply_gate(gates.H, 0)
        expected.fill(0)
        expected[4] = 1
        np.testing.assert_allclose(state.get_state_vector(), expected, rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
