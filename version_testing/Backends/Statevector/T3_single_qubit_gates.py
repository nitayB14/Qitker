"""Check single-qubit amplitudes, phases, identities, and gate validation."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


class SingleQubitGateTests(unittest.TestCase):
    """Check fixed gates on a single qubit."""

    def test_basis_states(self):
        """Verify both columns of each gate, including their phases."""
        # Expected outputs for |0> and |1>, including the sign of each phase.
        h = 1 / np.sqrt(2)
        outputs = {
            "I": ([1, 0], [0, 1]),
            "H": ([h, h], [h, -h]),
            "X": ([0, 1], [1, 0]),
            "Y": ([0, 1j], [-1j, 0]),
            "Z": ([1, 0], [0, -1]),
            "S": ([1, 0], [0, 1j]),
            "T": ([1, 0], [0, h + 1j * h]),
        }
        for name, expected in outputs.items():
            for bit in (0, 1):
                with self.subTest(gate=name, bit=bit):
                    state = StateVector(1)
                    vector = state.get_state_vector()
                    vector[:] = [1 - bit, bit]
                    state.apply_gate(gates.GATE_MATRICES[name], target=0)
                    np.testing.assert_allclose(vector, expected[bit], rtol=0, atol=1e-14)

    def test_complex_input_and_shared_matrices(self):
        """Update complex amplitudes in place and preserve the shared gate matrix."""
        initial = np.array([1 + 2j, 3 - 4j]) / np.sqrt(30)
        for name, gate in gates.GATE_MATRICES.items():
            with self.subTest(gate=name):
                original = gate.copy()
                state = StateVector(1)
                vector = state.get_state_vector()
                vector[:] = initial
                self.assertIsNone(state.apply_gate(gate, 0))
                self.assertIs(vector, state.get_state_vector())
                np.testing.assert_allclose(vector, original @ initial, rtol=0, atol=1e-14)
                self.assertAlmostEqual(np.linalg.norm(vector), 1)
                np.testing.assert_array_equal(gate, original)

    def test_gate_squares(self):
        """Compare two applications of each gate with its expected square."""
        initial = np.array([1, 1j]) / np.sqrt(2)
        for name, square in (
            ("H", gates.I), ("X", gates.I), ("Y", gates.I),
            ("Z", gates.I), ("S", gates.Z), ("T", gates.S),
        ):
            with self.subTest(gate=name):
                state = StateVector(1)
                vector = state.get_state_vector()
                vector[:] = initial
                state.apply_gate(gates.GATE_MATRICES[name], 0)
                state.apply_gate(gates.GATE_MATRICES[name], 0)
                np.testing.assert_allclose(vector, square @ initial, rtol=0, atol=1e-14)

    def test_invalid_matrices_preserve_state(self):
        """Reject invalid matrices before changing any amplitude."""
        state = StateVector(1)
        state.apply_gate(gates.H, 0)
        before = state.get_state_vector().copy()
        for matrix in (
            np.ones(2), np.eye(4), np.ones((2, 2)),
            [[1, 0], [0, np.nan]], [[1, np.inf], [0, 1]],
        ):
            with self.subTest(matrix=matrix):
                with self.assertRaises(ValueError):
                    state.apply_gate(matrix, 0)
                np.testing.assert_array_equal(state.get_state_vector(), before)


if __name__ == "__main__":
    unittest.main()
