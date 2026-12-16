"""Exercise statevector execution through the public circuit API."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister, qubit


class PublicExecutionTests(unittest.TestCase):
    def test_bell_state_without_sampling(self):
        circ = circuit()
        control, target = qubit(circ), qubit(circ)
        control.H()
        circ.barrier()
        target.cx(control)
        vector = circ.execute(backend="statevector")
        self.assertEqual(vector.dtype, np.complex128)
        np.testing.assert_allclose(vector, np.array([1, 0, 0, 1]) / np.sqrt(2), atol=1e-12)
        with self.assertRaises(RuntimeError):
            target.getValue()

    def test_three_control_rotation_in_circuit_order(self):
        circ = circuit()
        reg = qRegister(circ, initialize="1011", measured=False)
        reg[1].rotateXif([reg[3], reg[0], reg[2]], np.pi)
        expected = np.zeros(16, dtype=complex)
        expected[0b1111] = -1j
        np.testing.assert_allclose(
            circ.execute(backend="statevector"), expected, rtol=0, atol=1e-12
        )

    def test_each_run_starts_fresh_and_preserves_earlier_vectors(self):
        circ = circuit()
        reg = qRegister(circ, initialize="10")
        first = circ.execute(backend="statevector")
        second = circ.execute(backend="statevector")
        self.assertFalse(np.shares_memory(first, second))
        reg[1].X()
        third = circ.execute(backend="statevector")
        np.testing.assert_array_equal(first, [0, 0, 1, 0])
        np.testing.assert_array_equal(second, first)
        np.testing.assert_array_equal(third, [0, 0, 0, 1])

    def test_empty_circuit_is_rejected(self):
        with self.assertRaises(TypeError):
            circuit().execute(backend="statevector")


if __name__ == "__main__":
    unittest.main()
