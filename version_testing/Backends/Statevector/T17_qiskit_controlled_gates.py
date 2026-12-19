"""Compare controlled gates, relative phases, and entanglement with Qiskit."""

import sys
import unittest
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RXGate, RYGate, RZGate, SGate, TGate, XGate, YGate, ZGate

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister
from statevector_test_helpers import assert_matches_qiskit


class QiskitControlledGateTests(unittest.TestCase):
    """Compare controlled gates and entangled states with Qiskit."""

    def test_one_to_four_controls_in_superposition(self):
        """Check controlled matrices with active and inactive branches present."""
        cases = (
            ("flipIf", XGate(), ()),
            ("flipPhaseIf", YGate(), ()),
            ("phaseIf", ZGate(), ()),
            ("halfPhaseIf", SGate(), ()),
            ("quarterPhaseIf", TGate(), ()),
            ("rotateXif", RXGate(-0.61), (-0.61,)),
            ("rotateYif", RYGate(1.27), (1.27,)),
            ("rotateZif", RZGate(-1.39), (-1.39,)),
            ("rotateXif", RXGate(2 * np.pi), (2 * np.pi,)),
        )
        layouts = (([4], 0), ([0], 4), ([4, 0], 2), ([3, 0, 2], 1), ([4, 1, 0, 3], 2))
        for controls, target in layouts:
            for method, gate, args in cases:
                with self.subTest(controls=controls, target=target, gate=gate.name, args=args):
                    circ = circuit()
                    reg = qRegister(circ, size=5)
                    reference = QuantumCircuit(5)
                    for index in controls:
                        reg[index].H()
                        reference.h(index)
                    reg[target].RY(0.87)
                    reg[target].S()
                    reference.ry(0.87, target)
                    reference.s(target)
                    getattr(reg[target], method)([reg[i] for i in controls], *args)
                    controlled = gate.control(len(controls), annotated=False)
                    reference.append(controlled, [*controls, target])
                    assert_matches_qiskit(circ.execute(backend="statevector"), reference)

    def test_zero_controls_wildcards_and_swap(self):
        """Check the zero control, wildcard and swap against Qiskit."""
        circ = circuit()
        reg = qRegister(circ, size=4)
        reg.H()
        reg[0].T()
        reg[2].rotateYif([reg[3], reg[0], reg[1]], -0.42, where="0x1")
        reg[0].swap(reg[2])

        reference = QuantumCircuit(4)
        reference.h(range(4))
        reference.t(0)
        reference.x(3)
        reference.append(RYGate(-0.42).control(2, annotated=False), [3, 1, 2])
        reference.x(3)
        reference.swap(0, 2)
        assert_matches_qiskit(circ.execute(backend="statevector"), reference)

    def test_bell_and_ghz_with_interference(self):
        """Compare Bell and GHZ amplitudes before and after phase interference."""
        for width in (2, 3, 6):
            with self.subTest(width=width):
                circ = circuit()
                reg = qRegister(circ, size=width)
                reference = QuantumCircuit(width)
                reg[0].H()
                reference.h(0)
                for i in range(1, width):
                    reg[i].cx(reg[i - 1])
                    reference.cx(i - 1, i)
                assert_matches_qiskit(circ.execute(backend="statevector"), reference)

                reg[width - 1].T()
                reference.t(width - 1)
                for i in reversed(range(1, width)):
                    reg[i].cx(reg[i - 1])
                    reference.cx(i - 1, i)
                reg[0].H()
                reference.h(0)
                assert_matches_qiskit(circ.execute(backend="statevector"), reference)


if __name__ == "__main__":
    unittest.main()
