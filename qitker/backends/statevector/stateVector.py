"""Dense computational-basis state for the ideal statevector backend."""

import sys

import numpy as np


DEFAULT_MAX_BYTES = 1 << 30  # 1 GiB per amplitude buffer
_NORMALIZATION_ATOL = 1e-10


class StateVector:
    """Store a pure state in binary order with qubit 0 as the leftmost bit.

    Each instance starts in |00...0>. The amplitude at index i belongs to
    the n-bit binary representation of i, including leading zeros.

    Attributes:
        qubits_num (int): Number of qubits, including unmeasured qubits.
        dimension (int): Number of basis states, equal to 2**qubits_num.
        state_vector (np.ndarray): Flat array of complex128 amplitudes.
    """

    def __init__(self, qubits_num: int, *, max_bytes: int = DEFAULT_MAX_BYTES):
        """Allocate 2**qubits_num complex128 amplitudes within the byte budget.

        Args:
            qubits_num (int): Positive number of qubits.
            max_bytes (int): Byte limit for the amplitude array alone.
                Defaults to 1 GiB. Gates and sampling use additional memory.

        Raises:
            TypeError: If either argument is not an integer.
            ValueError: If either argument is less than 1.
            MemoryError: If the vector exceeds the limit or cannot be allocated.
        """
        for name, value in (("qubits_num", qubits_num), ("max_bytes", max_bytes)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer.")
            if value < 1:
                raise ValueError(f"{name} must be positive.")

        # Bound the exponent before computing 2**n, even for huge inputs.
        limit = min(max_bytes, sys.maxsize)
        max_amplitudes = limit // np.dtype(np.complex128).itemsize
        if qubits_num >= max_amplitudes.bit_length():
            raise MemoryError(f"State vector exceeds the limit of {limit} bytes.")

        self.qubits_num = qubits_num
        self.dimension = 1 << qubits_num
        self.state_vector = np.zeros(self.dimension, dtype=np.complex128)
        self.state_vector[0] = 1.0

    def apply_gate(
        self,
        matrix: np.ndarray,
        target: int,
        controllers: tuple[int, ...] | list[int] = (),
    ) -> None:
        """Apply a finite 2x2 unitary in place wherever all controls are 1.

        The tensor view pairs amplitudes that differ only in the target bit.
        With n qubits and k controls, the gate updates 2**(n - k - 1) pairs.
        Only those pairs need temporary storage for the product.

        Args:
            matrix (np.ndarray): Gate in the |0>, |1> basis.
            target (int): Index of the qubit to update, counting from the left.
            controllers (tuple[int, ...] | list[int]): Distinct control indices.
                An empty sequence applies the gate unconditionally.

        Raises:
            TypeError: If the indices or control sequence have invalid types.
            ValueError: If an index is invalid or repeated, the target is a
                control, or the matrix is not a finite 2x2 unitary.
        """
        if isinstance(target, bool) or not isinstance(target, int):
            raise TypeError("target must be an integer.")
        if not 0 <= target < self.qubits_num:
            raise ValueError(f"target must be between 0 and {self.qubits_num - 1}.")

        if not isinstance(controllers, (tuple, list)):
            raise TypeError("controllers must be a tuple or list.")
        for control in controllers:
            if isinstance(control, bool) or not isinstance(control, int):
                raise TypeError("Control indices must be integers.")
            if not 0 <= control < self.qubits_num:
                raise ValueError(f"Control index {control} is out of range.")
            if control == target:
                raise ValueError("The target cannot also be a control.")
        if len(set(controllers)) != len(controllers):
            raise ValueError("Control indices must be unique.")

        gate = np.asarray(matrix, dtype=np.complex128)
        if gate.shape != (2, 2):
            raise ValueError("A single-qubit gate must be a 2x2 matrix.")
        if not np.isfinite(gate).all():
            raise ValueError("Gate entries must be finite.")
        if not np.allclose(gate.conj().T @ gate, np.eye(2), rtol=0, atol=1e-12):
            raise ValueError("The gate matrix must be unitary.")

        active = self._tensor_view()
        if controllers:
            # Length-one slices keep the original axis numbers and share the buffer.
            selection = [slice(None)] * self.qubits_num
            for control in controllers:
                selection[control] = slice(1, 2)
            active = active[tuple(selection)]

        # Each row is a pair of amplitudes differing only in the target bit.
        # Transpose U because the column-vector update U @ v becomes v.T @ U.T.
        pairs = np.moveaxis(active, target, -1)
        pairs[...] = pairs @ gate.T

    def probabilities(self) -> np.ndarray:
        """Return a new array of computational-basis probabilities in index order.

        Each entry is the squared magnitude of the corresponding amplitude.
        Only the returned probabilities are adjusted for rounding errors.

        Raises:
            ValueError: If the squared norm is nonfinite or differs from
                one by more than the normalization tolerance.
        """
        with np.errstate(over="ignore", invalid="ignore", under="ignore"):
            probabilities = np.abs(self.state_vector)
            np.square(probabilities, out=probabilities)
            total = probabilities.sum()

        if not np.isfinite(total):
            raise ValueError("State probabilities must be finite.")
        if abs(total - 1.0) > _NORMALIZATION_ATOL:
            raise ValueError(f"State must be normalized. Squared norm is {total}.")

        probabilities /= total
        return probabilities

    def run_measurements(
        self, shots: int, *, rng: np.random.Generator | None = None
    ) -> dict[str, int]:
        """Sample the unchanged state and count observed full-width bitstrings.

        All shots use the same probability distribution.

        Args:
            shots (int): Number of samples, at least 1.
            rng (np.random.Generator | None): Optional generator for reproducible
                sampling. A fresh generator is used when omitted.

        Returns:
            dict[str, int]: Counts for observed bitstrings, with qubit 0 on
            the left and leading zeros preserved.

        Raises:
            TypeError: If shots is not an integer or rng has an invalid type.
            ValueError: If shots is less than 1 or the state is invalid.
        """
        if isinstance(shots, bool) or not isinstance(shots, int):
            raise TypeError("shots must be an integer.")
        if shots < 1:
            raise ValueError("shots must be positive.")
        if rng is None:
            rng = np.random.default_rng()
        elif not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be a NumPy Generator or None.")

        probabilities = self.probabilities()
        samples = rng.choice(self.dimension, size=shots, p=probabilities)
        indices, counts = np.unique(samples, return_counts=True)
        return {
            format(index, f"0{self.qubits_num}b"): int(count)
            for index, count in zip(indices, counts)
        }

    def get_state_vector(self) -> np.ndarray:
        """Return the live one-dimensional amplitude array without copying."""
        return self.state_vector

    def _tensor_view(self) -> np.ndarray:
        """Expose one axis per qubit in circuit order, sharing the flat buffer."""
        return self.state_vector.reshape((2,) * self.qubits_num, order="C")
