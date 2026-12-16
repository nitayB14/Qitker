"""Compare Qitker vectors with Qiskit in the same computational basis."""

import numpy as np
from qiskit.quantum_info import Statevector


def assert_matches_qiskit(actual, reference):
    """Check probabilities and complex amplitudes up to one global phase."""
    # Qitker places qubit 0 on the left. Qiskit places it on the right.
    expected = Statevector.from_instruction(reference).reverse_qargs()
    np.testing.assert_equal(actual.shape, expected.data.shape)
    np.testing.assert_allclose(np.linalg.norm(actual), 1, rtol=0, atol=1e-12)
    np.testing.assert_allclose(
        np.abs(actual) ** 2, expected.probabilities(), rtol=0, atol=1e-12
    )

    # Align the entire vector at once so relative phase errors remain visible.
    phase = np.angle(np.vdot(expected.data, actual))
    np.testing.assert_allclose(
        actual, np.exp(1j * phase) * expected.data, rtol=0, atol=1e-12
    )
