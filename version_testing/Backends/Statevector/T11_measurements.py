"""Check full-width shot counts and repeatable sampling without state collapse."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector


class MeasurementTests(unittest.TestCase):
    """Check sampling from a fixed state without changing its amplitudes."""

    def test_deterministic_states_and_leading_zeros(self):
        """Preserve the full bit width when only one outcome is possible."""
        state = StateVector(4)
        self.assertEqual(state.run_measurements(1), {"0000": 1})
        state.apply_gate(gates.X, 1)
        state.apply_gate(gates.X, 3)
        counts = state.run_measurements(17)
        self.assertEqual(counts, {"0101": 17})
        self.assertIs(type(counts["0101"]), int)

    def test_seeded_sampling_uses_born_weights(self):
        """Compare seeded draws with the known probabilities of a rotated qubit."""
        state = StateVector(3)
        state.apply_gate(gates.X, 2)
        state.apply_gate(gates.RY(np.pi / 3), 0)
        # |001> has probability 3/4 and |101> has probability 1/4.
        shots = 1024
        draws = np.random.default_rng(75).choice([1, 5], size=shots, p=[0.75, 0.25])
        low = int(np.count_nonzero(draws == 1))
        result = state.run_measurements(shots, rng=np.random.default_rng(75))
        self.assertEqual(result, {"001": low, "101": shots - low})

    def test_entangled_shots_do_not_collapse_the_state(self):
        """Reuse one distribution per call and preserve the entangled state."""
        for n in (2, 3, 6):
            with self.subTest(qubits=n):
                state = StateVector(n)
                state.apply_gate(gates.H, 0)
                for target in range(1, n):
                    state.apply_gate(gates.X, target, controllers=(0,))
                before = state.get_state_vector().copy()
                with patch.object(state, "probabilities", wraps=state.probabilities) as probs:
                    counts = state.run_measurements(256, rng=np.random.default_rng(11))
                    probs.assert_called_once_with()
                self.assertEqual(set(counts), {"0" * n, "1" * n})
                self.assertEqual(sum(counts.values()), 256)
                repeated = state.run_measurements(256, rng=np.random.default_rng(11))
                self.assertEqual(counts, repeated)
                np.testing.assert_array_equal(state.get_state_vector(), before)

    def test_interference_after_sampling(self):
        """Recover the zero state by applying a second Hadamard after sampling."""
        state = StateVector(1)
        state.apply_gate(gates.H, 0)
        state.run_measurements(32, rng=np.random.default_rng(9))
        state.apply_gate(gates.H, 0)
        self.assertEqual(state.run_measurements(32), {"0": 32})

    def test_invalid_shots(self):
        """Require a positive integer number of shots."""
        state = StateVector(1)
        for error, values in (
            (TypeError, (False, True, 1.0, "2", None)),
            (ValueError, (0, -1)),
        ):
            for shots in values:
                with self.subTest(shots=shots):
                    with self.assertRaisesRegex(error, "shots"):
                        state.run_measurements(shots)

    def test_invalid_generator(self):
        """Reject an unsupported random number generator."""
        with self.assertRaisesRegex(TypeError, "rng"):
            StateVector(1).run_measurements(4, rng=75)


if __name__ == "__main__":
    unittest.main()
