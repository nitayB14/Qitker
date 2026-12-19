"""Ideal single-qubit gates in the computational basis (|0>, |1>)."""

from numbers import Real

import numpy as np


I = np.eye(2, dtype=complex)

# Hadamard
H = (1 / np.sqrt(2)) * np.array([
    [1, 1],
    [1, -1],
], dtype=complex)

# Pauli gates
X = np.array([
    [0, 1],
    [1, 0],
], dtype=complex)

Y = np.array([
    [0, -1j],
    [1j, 0],
], dtype=complex)

Z = np.array([
    [1, 0],
    [0, -1],
], dtype=complex)

# Phase gates
S = np.array([
    [1, 0],
    [0, 1j],
], dtype=complex)

T = np.array([
    [1, 0],
    [0, np.exp(1j * np.pi / 4)],
], dtype=complex)

# Both backends share these fixed matrices. Copy a matrix before modifying it.
GATE_MATRICES = {
    "I": I,
    "H": H,
    "X": X,
    "Y": Y,
    "Z": Z,
    "S": S,
    "T": T,
}


def _rotation(pauli: np.ndarray, angle: Real) -> np.ndarray:
    """Compute exp(-i * angle * pauli / 2) for a Pauli matrix.

    A full turn gives -I. Under a control, this sign changes the phase
    of the active branch relative to the other branches.

    Raises:
        TypeError: If the angle is not a real scalar.
        ValueError: If the angle cannot be represented as a finite float.
    """
    if isinstance(angle, bool) or not isinstance(angle, Real):
        raise TypeError("angle must be a real scalar in radians.")
    try:
        radians = float(angle)
    except OverflowError as exc:
        raise ValueError("angle is outside the floating-point range.") from exc
    if not np.isfinite(radians):
        raise ValueError("angle must be finite.")

    half = radians / 2
    return np.cos(half) * I - 1j * np.sin(half) * pauli


def RX(angle: Real) -> np.ndarray:
    """Return the 2x2 X-axis rotation matrix for a real angle in radians."""
    return _rotation(X, angle)


def RY(angle: Real) -> np.ndarray:
    """Return the 2x2 Y-axis rotation matrix for a real angle in radians."""
    return _rotation(Y, angle)


def RZ(angle: Real) -> np.ndarray:
    """Return the 2x2 Z-axis rotation matrix for a real angle in radians."""
    return _rotation(Z, angle)
