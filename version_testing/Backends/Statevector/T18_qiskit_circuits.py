"""Compare complete statevector runs and measurement reports with Qiskit."""

import sys
import unittest
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qRegister, qubit
from statevector_test_helpers import assert_matches_qiskit


def build_random_circuit(width, seed):
    """Generate one reproducible circuit independently of the other cases."""
    rng = np.random.default_rng(seed)
    circ = circuit()
    reg = qRegister(circ, size=width, initialize=int(rng.integers(1 << width)))
    reg.H()
    for step in range(10):
        target, *others = rng.permutation(width).tolist()
        controls = [reg[i] for i in others[:1 + step % 3]]
        angle, controlled_angle = rng.uniform(-2 * np.pi, 2 * np.pi, size=2)
        axis = "XYZ"[step % 3]
        getattr(reg[target], "R" + axis)(float(angle))
        getattr(reg[target], "rotate" + axis + "if")(controls[0], float(controlled_angle))
        reg[target].flipIf(controls)
        getattr(reg[target], ("cy", "cz", "cs", "ct")[step % 4])(controls[0])
        if step == 4:
            circ.barrier()
    reg[0].swap(reg[width - 1])
    return circ


class QiskitCircuitTests(unittest.TestCase):
    """Check complete circuits against Qiskit state vectors."""

    def test_seeded_mixed_circuits(self):
        """Check seeded circuits against Qiskit and retain the vector after sampling."""
        for width in range(2, 7):
            for case in range(10):
                seed = 7800 + 10 * width + case
                with self.subTest(width=width, seed=seed):
                    circ = build_random_circuit(width, seed)
                    reference = circ.exportCircuit("qiskit")
                    vector = circ.execute(backend="statevector")
                    assert_matches_qiskit(vector, reference)
                    result = circ.measure(32, backend="statevector")
                    np.testing.assert_allclose(
                        result.getFinalStateVector(), vector, rtol=0, atol=1e-12
                    )
                    self.assertEqual(sum(result.getCounts().values()), 32)
                    for bits in result.getCounts():
                        self.assertEqual(len(bits), width)
                        self.assertRegex(bits, "^[01]+$")

    def test_grover_with_register_equality_and_uncomputed_marker(self):
        """Check the equality oracle against a phase flip and read the search bits."""
        circ = circuit()
        search = qRegister(circ, size=2)
        value = qRegister(circ, initialize="10", measured=False)
        marker = qubit(circ, measured=False)
        search.H()
        marker.flipIf(search == value)
        marker.Z()
        marker.flipIf(search == value)
        search.H()
        search.X()
        search[1].cz(search[0])
        search.X()
        search.H()

        # A direct phase oracle for |10> leaves the reference and marker intact.
        reference = QuantumCircuit(5)
        reference.x(2)
        reference.h([0, 1])
        reference.x(1)
        reference.cz(0, 1)
        reference.x(1)
        reference.h([0, 1])
        reference.x([0, 1])
        reference.cz(0, 1)
        reference.x([0, 1])
        reference.h([0, 1])

        result = circ.measure(32, backend="statevector")
        assert_matches_qiskit(result.getFinalStateVector(), reference)
        self.assertEqual(result.getCounts(), {"10": 32})
        self.assertEqual(result.selectResult(), "10")
        self.assertEqual(search.getBitstring(), "10")


if __name__ == "__main__":
    unittest.main()
