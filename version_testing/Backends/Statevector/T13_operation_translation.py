"""Verify how frontend operations map to ideal gates and control indices."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister, qubit
from qitker.QuantumMath import gates
from qitker.backends.statevector.execution import execution
from qitker.compiler.operations.opClasses import gateOpType


class OperationTranslationTests(unittest.TestCase):
    """Check the translation from recorded operations to state updates."""

    def assert_basis(self, circ, bits):
        """Verify the full vector for a circuit with a known basis state."""
        expected = np.zeros(2 ** len(bits), dtype=complex)
        expected[int(bits, 2)] = 1
        np.testing.assert_allclose(execution(circ).convert(), expected, rtol=0, atol=1e-12)

    def test_fixed_gates_and_rotations(self):
        """Compare each gate applied to |1> with its second matrix column."""
        angle = -0.73
        for name in ("I", "H", "X", "Y", "Z", "S", "T", "RX", "RY", "RZ"):
            with self.subTest(gate=name):
                circ = circuit()
                target = qubit(circ, initialize=1)
                if name == "I":
                    circ.addOperation(gateOpType("I", 0))
                    matrix = gates.I
                elif name.startswith("R"):
                    getattr(target, name)(angle)
                    matrix = getattr(gates, name)(angle)
                else:
                    getattr(target, name)()
                    matrix = getattr(gates, name)
                np.testing.assert_allclose(
                    execution(circ).convert(), matrix[:, 1], rtol=0, atol=1e-12
                )

    def test_controlled_gates_preserve_inactive_branch(self):
        """Apply the matrix only to the branch where the control is one."""
        angle = 1.27
        for name in ("X", "Y", "Z", "S", "T", "RX", "RY", "RZ"):
            with self.subTest(gate=name):
                circ = circuit()
                control = qubit(circ)
                target = qubit(circ, initialize=1)
                control.H()
                if name.startswith("R"):
                    getattr(target, f"rotate{name[1]}if")(control, angle)
                    matrix = getattr(gates, name)(angle)
                else:
                    getattr(target, "c" + name.lower())(control)
                    matrix = getattr(gates, name)
                expected = np.array([0, 1, *matrix[:, 1]]) / np.sqrt(2)
                np.testing.assert_allclose(
                    execution(circ).convert(), expected, rtol=0, atol=1e-12
                )

    def test_three_controls_and_swap(self):
        """Check active and inactive three-control gates followed by a swap."""
        for bits, expected in (("1011", "1111"), ("1001", "0011")):
            with self.subTest(bits=bits):
                circ = circuit()
                reg = qRegister(circ, initialize=bits)
                reg[1].flipIf([reg[3], reg[0], reg[2]])
                reg[0].swap(reg[2])
                self.assert_basis(circ, expected)

    def test_where_restores_zero_controls_and_ignores_wildcards(self):
        """Restore inverted controls and allow either value at a wildcard."""
        for bits, result in (("001", "1"), ("011", "1"), ("111", "0"), ("010", "0")):
            with self.subTest(bits=bits):
                circ = circuit()
                controls = qRegister(circ, initialize=bits)
                qubit(circ).flipIf(controls, where="0x1")
                self.assert_basis(circ, bits + result)

    def test_equality_restores_both_registers(self):
        """Check the comparison bit and verify that both operands are restored."""
        for bits, result in (("10", "1"), ("11", "0")):
            with self.subTest(bits=bits):
                circ = circuit()
                left = qRegister(circ, initialize="10")
                right = qRegister(circ, initialize=bits)
                qubit(circ).flipIf(left == right)
                self.assert_basis(circ, "10" + bits + result)

    def test_register_operation_uncomputes_ancilla(self):
        """Return the helper qubit to zero after flipping the register."""
        circ = circuit()
        controls = qRegister(circ, initialize="11")
        targets = qRegister(circ, initialize="01")
        helper = qubit(circ, measured=False)
        targets.flipIf(controls, ancilla=helper)
        self.assert_basis(circ, "11100")

    def test_unsupported_gate_is_named(self):
        """Include the unknown gate name in the execution error."""
        circ = circuit()
        qubit(circ)
        circ.addOperation(gateOpType("UNKNOWN", 0))
        with self.assertRaisesRegex(NotImplementedError, "UNKNOWN"):
            execution(circ).convert()


if __name__ == "__main__":
    unittest.main()
