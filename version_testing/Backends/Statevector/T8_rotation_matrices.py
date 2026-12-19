"""Check ideal rotation matrices, their phases, and their action on a qubit."""

import cmath
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


ROTATIONS = (gates.RX, gates.RY, gates.RZ)


class RotationMatrixTests(unittest.TestCase):
    """Check the ideal rotation matrices for all three Pauli axes."""

    def test_explicit_matrices_and_complex_input(self):
        """Compare the entries and action of each rotation with its explicit formula."""
        initial = np.array([1 + 2j, 3 - 4j]) / math.sqrt(30)
        for angle in (0, math.pi / 2, math.pi, -math.pi / 3, 2 * math.pi, 0.731):
            c, s = math.cos(angle / 2), math.sin(angle / 2)
            expected = (
                np.array([[c, -1j * s], [-1j * s, c]]),
                np.array([[c, -s], [s, c]]),
                np.diag([cmath.exp(-0.5j * angle), cmath.exp(0.5j * angle)]),
            )
            for rotation, reference in zip(ROTATIONS, expected):
                with self.subTest(axis=rotation.__name__, angle=angle):
                    matrix = rotation(angle)
                    self.assertEqual(matrix.shape, (2, 2))
                    self.assertEqual(matrix.dtype, np.dtype(np.complex128))
                    np.testing.assert_allclose(matrix, reference, rtol=0, atol=1e-14)
                    state = StateVector(1)
                    vector = state.get_state_vector()
                    vector[:] = initial
                    state.apply_gate(matrix, 0)
                    np.testing.assert_allclose(vector, reference @ initial, rtol=0, atol=1e-14)

    def test_unitarity_inverse_and_full_turn(self):
        """Verify unitarity, negative-angle inverses and the sign of a full turn."""
        for rotation in ROTATIONS:
            with self.subTest(axis=rotation.__name__):
                angle = 1.234
                matrix = rotation(angle)
                adjoint = matrix.conj().T
                np.testing.assert_allclose(adjoint @ matrix, np.eye(2), rtol=0, atol=1e-14)
                np.testing.assert_allclose(rotation(-angle), adjoint, rtol=0, atol=1e-14)
                np.testing.assert_allclose(rotation(2 * math.pi), -np.eye(2), rtol=0, atol=1e-14)

    def test_independent_matrices_and_fixed_gate_table(self):
        """Check that rotations allocate new arrays and preserve fixed gates."""
        self.assertEqual(set(gates.GATE_MATRICES), {"I", "H", "X", "Y", "Z", "S", "T"})
        originals = {name: gate.copy() for name, gate in gates.GATE_MATRICES.items()}
        for rotation in ROTATIONS:
            matrix = rotation(np.float32(0.5))
            expected = matrix.copy()
            matrix.fill(0)
            np.testing.assert_array_equal(rotation(np.float64(0.5)), expected)
        for name, original in originals.items():
            np.testing.assert_array_equal(gates.GATE_MATRICES[name], original)

    def test_invalid_angles(self):
        """Reject nonreal angles and values outside the finite floating-point range."""
        for rotation in ROTATIONS:
            for value in (True, False, np.bool_(True), None, "0.5", 1 + 0j, [1], np.array([1])):
                with self.subTest(axis=rotation.__name__, value=value):
                    with self.assertRaises(TypeError):
                        rotation(value)
            for value in (math.nan, math.inf, -math.inf, 10**400):
                with self.subTest(axis=rotation.__name__, value=value):
                    with self.assertRaises(ValueError):
                        rotation(value)


if __name__ == "__main__":
    unittest.main()
