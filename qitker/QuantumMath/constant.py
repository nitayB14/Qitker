"""Constants and matrices for Fibonacci braiding and single-qubit gates."""

import numpy as np

from qitker.QuantumMath import gates


class math_constant():
    """Group the Fibonacci F/R matrices and ideal gate matrices."""
    
    # Golden ratio.
    phi = (1 + np.sqrt(5)) / 2

    # R phases for two τ anyons fusing to VACUUM or TAU.
    R_VACUUM = np.exp(-4j * np.pi / 5)
    R_TAU = np.exp(3j * np.pi / 5)

    # R matrix in (VACUUM, TAU) fusion-channel order.
    R = np.array([
        [R_VACUUM, 0],
        [0, R_TAU]

    ], dtype=complex)


    # F-move matrix in the same fusion-channel order.
    F = np.array([
        [1/phi, 1/np.sqrt(phi)],
        [1/np.sqrt(phi), -1/phi]
    ], dtype=complex)


    # Inverse matrices are the conjugate transposes.
    F_inv = F.conj().T
    R_inv = R.conj().T

 

    
    # Braiding matrix for σ₁.
    R12 = R

    # Inverse braiding matrix for σ₁⁻¹.
    R12_inv = R_inv

    # Braiding matrix for σ₂.
    R23 = F @ R @ F_inv

    # Inverse braiding matrix for σ₂⁻¹.
    R23_inv = F @ R_inv @ F_inv

    # Braiding matrix for σ₃.
    R34 = R

    # Inverse braiding matrix for σ₃⁻¹.
    R34_inv = R_inv


    # Positive keys select σ₁-σ₃; negative keys select their inverses.
    SIGMA_MATRICES = {
    1: R12,
    -1: R12_inv,
    2: R23,
    -2: R23_inv,
    3: R34,
    -3: R34_inv,
    }


    # Keep the existing math_constant API backed by the shared gate matrices.
    I = gates.I
    H = gates.H
    X = gates.X
    Y = gates.Y
    Z = gates.Z
    S = gates.S
    T = gates.T
    GATE_MATRICES = gates.GATE_MATRICES
