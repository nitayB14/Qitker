"""Check controlled rotations on coherent inputs, including relative phase."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


ROTATIONS = (gates.RX, gates.RY, gates.RZ)


def controlled_operator(n, matrix, target, controls):
    """Build I + P_controls (U_target - I) for small reference systems."""
    correction = np.array([[1.0]])
    for qubit in range(n):
        if qubit == target:
            factor = matrix - np.eye(2)
        elif qubit in controls:
            factor = np.diag([0, 1])
        else:
            factor = np.eye(2)
        correction = np.kron(correction, factor)
    return np.eye(2**n) + correction


class ControlledRotationTests(unittest.TestCase):
    """Check controlled rotations on superpositions of active and inactive states."""

    def test_control_layouts_and_inverse(self):
        """Compare each layout with a full operator and undo the rotation."""
        rng = np.random.default_rng(74)
        for n, target, controls in (
            (2, 1, (0,)), (2, 0, (1,)), (4, 1, (3, 0)), (5, 2, (4, 0, 3, 1)),
        ):
            initial = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
            initial /= np.linalg.norm(initial)
            for rotation in ROTATIONS:
                for angle in (0, np.pi / 2, -0.43, np.pi, 2 * np.pi):
                    with self.subTest(axis=rotation.__name__, angle=angle, controls=controls):
                        state = StateVector(n)
                        vector = state.get_state_vector()
                        vector[:] = initial
                        matrix = rotation(angle)
                        expected = controlled_operator(n, matrix, target, controls) @ initial
                        state.apply_gate(matrix, target, controllers=controls)
                        np.testing.assert_allclose(vector, expected, rtol=0, atol=1e-14)
                        state.apply_gate(rotation(-angle), target, controllers=controls)
                        np.testing.assert_allclose(vector, initial, rtol=0, atol=1e-14)

    def test_controlled_rx_pi_keeps_minus_i(self):
        """Verify the relative phase of -i on the branch rotated by pi."""
        state = StateVector(2)
        state.apply_gate(gates.H, 0)
        state.apply_gate(gates.RX(np.pi), 1, controllers=(0,))
        expected = np.array([1, 0, 0, -1j]) / np.sqrt(2)
        np.testing.assert_allclose(state.get_state_vector(), expected, rtol=0, atol=1e-14)

    def test_controlled_full_turn_flips_control_after_interference(self):
        """Detect the sign of a controlled full turn with a final Hadamard."""
        # The minus sign on the active branch turns |+> into |-> on the control.
        for rotation in ROTATIONS:
            with self.subTest(axis=rotation.__name__):
                state = StateVector(2)
                state.apply_gate(gates.H, 0)
                state.apply_gate(rotation(2 * np.pi), 1, controllers=(0,))
                state.apply_gate(gates.H, 0)
                np.testing.assert_allclose(
                    state.get_state_vector(), [0, 0, 1, 0], rtol=0, atol=1e-14
                )


if __name__ == "__main__":
    unittest.main()
