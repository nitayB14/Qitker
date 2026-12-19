"""Check single-control gates, phases, and control validation."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


class ControlledGateTests(unittest.TestCase):
    """Check which amplitudes a single control selects."""

    def test_both_control_directions_on_complex_amplitudes(self):
        """Update only the active pair for each choice of control qubit."""
        initial = np.array([1 + 2j, -3j, 4 - 1j, -2 + 3j])
        initial /= np.linalg.norm(initial)
        for control, target, active, inactive in (
            (0, 1, [2, 3], [0, 1]),
            (1, 0, [1, 3], [0, 2]),
        ):
            for name, gate in gates.GATE_MATRICES.items():
                with self.subTest(control=control, target=target, gate=name):
                    state = StateVector(2)
                    vector = state.get_state_vector()
                    vector[:] = initial
                    original = gate.copy()
                    state.apply_gate(gate, target, controllers=(control,))

                    self.assertIs(vector, state.get_state_vector())
                    np.testing.assert_array_equal(vector[inactive], initial[inactive])
                    np.testing.assert_allclose(
                        vector[active], original @ initial[active], rtol=0, atol=1e-14
                    )
                    np.testing.assert_array_equal(gate, original)
                    self.assertAlmostEqual(np.linalg.norm(vector), 1)

    def test_empty_controls_match_unconditional_gate(self):
        """Treat an empty list or tuple as an unconditional gate."""
        for controls in ([], ()):
            with self.subTest(controls=controls):
                state = StateVector(1)
                state.apply_gate(gates.Y, 0, controllers=controls)
                np.testing.assert_array_equal(state.get_state_vector(), [0, 1j])

    def test_invalid_controls_preserve_state(self):
        """Reject invalid controls before updating the state."""
        state = StateVector(3)
        for target in range(3):
            state.apply_gate(gates.H, target)
        before = state.get_state_vector().copy()
        for error, cases in (
            (TypeError, (None, 0, "0", {0}, [False], (True,), [0.0], [0, "2"])),
            (ValueError, ([-1], (3,), [1], (0, 1), [2, 0, 2])),
        ):
            for controls in cases:
                with self.subTest(controls=controls):
                    with self.assertRaises(error):
                        state.apply_gate(gates.Z, target=1, controllers=controls)
                    np.testing.assert_array_equal(state.get_state_vector(), before)


if __name__ == "__main__":
    unittest.main()
