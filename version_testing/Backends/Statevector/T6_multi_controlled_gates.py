"""Compare multi-controlled tensor updates with a binary-index reference."""

import sys
import unittest
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


def control_layouts(n):
    """Enumerate each target with every set of two or more other qubits."""
    for target in range(n):
        others = [q for q in range(n) if q != target]
        for count in range(2, n):
            for controls in combinations(others, count):
                yield target, controls


def reference_update(initial, n, matrix, target, controls):
    """Find each active pair explicitly in Qitker's left-to-right bit order."""
    expected = initial.copy()
    for index in range(len(initial)):
        bits = format(index, f"0{n}b")
        if bits[target] == "0" and all(bits[c] == "1" for c in controls):
            partner = index + 2 ** (n - 1 - target)
            pair = [index, partner]
            expected[pair] = matrix @ initial[pair]
    return expected


class MultiControlledGateTests(unittest.TestCase):
    """Check gates with multiple controls on distinct qubits."""

    def test_all_target_and_control_layouts(self):
        """Check each control layout against a calculation using binary indices."""
        rng = np.random.default_rng(73)
        matrices = {**gates.GATE_MATRICES, "SH": gates.S @ gates.H}
        for n in (3, 4, 5):
            initial = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
            initial /= np.linalg.norm(initial)
            for target, controls in control_layouts(n):
                for name, gate in matrices.items():
                    with self.subTest(n=n, target=target, controls=controls, gate=name):
                        expected = reference_update(initial, n, gate, target, controls)
                        state = StateVector(n)
                        vector = state.get_state_vector()
                        vector[:] = initial
                        state.apply_gate(gate, target, controllers=controls)
                        np.testing.assert_allclose(vector, expected, rtol=0, atol=1e-14)
                        self.assertAlmostEqual(np.linalg.norm(vector), 1)

    def test_unsorted_controls_and_inverse(self):
        """Restore the input with the inverse gate and preserve the control order."""
        state = StateVector(6)
        for target in range(6):
            state.apply_gate(gates.H, target)
        vector = state.get_state_vector()
        before = vector.copy()
        controls = [5, 0, 3]
        gate = gates.S @ gates.H
        state.apply_gate(gate, target=2, controllers=controls)
        expected = reference_update(before, 6, gate, 2, controls)
        np.testing.assert_allclose(vector, expected, rtol=0, atol=1e-14)
        self.assertEqual(controls, [5, 0, 3])
        state.apply_gate(gate.conj().T, target=2, controllers=(0, 3, 5))
        np.testing.assert_allclose(vector, before, rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
