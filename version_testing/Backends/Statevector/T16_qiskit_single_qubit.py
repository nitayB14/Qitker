"""Compare basis order, fixed gates, and rotations with direct Qiskit circuits."""

import sys
import unittest
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister
from statevector_test_helpers import assert_matches_qiskit


class QiskitSingleQubitTests(unittest.TestCase):
    """Check basis order and single-qubit gates against direct Qiskit circuits."""

    def test_all_basis_states_through_five_qubits(self):
        """Verify each binary index before comparing the full state with Qiskit."""
        for width in range(1, 6):
            for index in range(1 << width):
                bits = format(index, f"0{width}b")
                with self.subTest(bits=bits):
                    circ = circuit()
                    qRegister(circ, initialize=bits)
                    reference = QuantumCircuit(width)
                    for position, bit in enumerate(bits):
                        if bit == "1":
                            reference.x(position)
                    actual = circ.execute(backend="statevector")
                    self.assertEqual(np.argmax(np.abs(actual)), index)
                    assert_matches_qiskit(actual, reference)

    def test_gates_at_every_target_on_complex_inputs(self):
        """Compare fixed gates and rotations at all three target positions."""
        cases = [(name, ()) for name in ("H", "X", "Y", "Z", "S", "T")]
        for name in ("RX", "RY", "RZ"):
            for angle in (0, -0.73, np.pi / 2, np.pi, 2 * np.pi):
                cases.append((name, (angle,)))

        for target in range(3):
            for name, args in cases:
                with self.subTest(target=target, gate=name, args=args):
                    circ = circuit()
                    reg = qRegister(circ, initialize="100")
                    reference = QuantumCircuit(3)
                    reference.x(0)
                    reg[target].RY(0.91)
                    reg[target].T()
                    reference.ry(0.91, target)
                    reference.t(target)
                    getattr(reg[target], name)(*args)
                    getattr(reference, name.lower())(*args, target)
                    assert_matches_qiskit(circ.execute(backend="statevector"), reference)

    def test_comparison_accepts_only_global_phase(self):
        """Accept a common phase and reject a sign change on just one amplitude."""
        reference = QuantumCircuit(1)
        reference.h(0)
        plus = np.array([1, 1]) / np.sqrt(2)
        assert_matches_qiskit(1j * plus, reference)
        with self.assertRaises(AssertionError):
            assert_matches_qiskit(plus * [1, -1], reference)


if __name__ == "__main__":
    unittest.main()
