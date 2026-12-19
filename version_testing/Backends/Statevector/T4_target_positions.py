"""Check target-axis ordering against small full-system operators."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


class TargetPositionTests(unittest.TestCase):
    """Check how a gate acts on each axis of the state tensor."""

    def test_left_middle_and_right_flips(self):
        """Match the three possible single-bit flips to indices 4, 2 and 1."""
        for target, index in enumerate((4, 2, 1)):
            with self.subTest(target=target):
                state = StateVector(3)
                state.apply_gate(gates.X, target)
                expected = np.zeros(8, dtype=complex)
                expected[index] = 1
                np.testing.assert_array_equal(state.get_state_vector(), expected)

    def test_all_targets_against_kronecker_products(self):
        """Compare every target with the corresponding full-system operator."""
        rng = np.random.default_rng(72)
        # This asymmetric complex gate distinguishes transpose from adjoint.
        matrices = {**gates.GATE_MATRICES, "SH": gates.S @ gates.H}
        for n in (2, 3, 4, 5):
            initial = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
            initial /= np.linalg.norm(initial)
            for target in range(n):
                left = np.eye(2**target)
                right = np.eye(2**(n - 1 - target))
                for name, gate in matrices.items():
                    with self.subTest(qubits=n, target=target, gate=name):
                        expected = np.kron(np.kron(left, gate), right) @ initial
                        state = StateVector(n)
                        vector = state.get_state_vector()
                        vector[:] = initial
                        state.apply_gate(gate, target)
                        self.assertIs(vector, state.get_state_vector())
                        np.testing.assert_allclose(vector, expected, rtol=0, atol=1e-14)
                        self.assertAlmostEqual(np.linalg.norm(vector), 1)

    def test_invalid_targets_preserve_state(self):
        """Reject invalid target indices without modifying the vector."""
        state = StateVector(3)
        before = state.get_state_vector().copy()
        for error, targets in (
            (TypeError, (True, False, 1.0, "1", None)),
            (ValueError, (-1, 3)),
        ):
            for target in targets:
                with self.subTest(target=target):
                    with self.assertRaisesRegex(error, "target"):
                        state.apply_gate(gates.X, target)
                    np.testing.assert_array_equal(state.get_state_vector(), before)


if __name__ == "__main__":
    unittest.main()
