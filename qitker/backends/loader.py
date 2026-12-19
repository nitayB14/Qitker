"""Select a backend and load its implementation on first use."""


def create_execution(backend, circuit):
    """Import the selected backend and prepare one circuit run.

    Args:
        backend (str): "anyons" or "statevector". Case and surrounding
            whitespace are ignored.
        circuit: Circuit containing the qubits and recorded operations.

    Returns:
        A fresh execution whose convert() method applies the recorded gates.

    Raises:
        TypeError: If backend is not a string.
        ValueError: If the backend name is unknown.
    """
    if not isinstance(backend, str):
        raise TypeError("backend must be a string.")

    name = backend.strip().lower()
    if name == "anyons":
        from qitker.backends.anyons.parser.execution import execution

        return execution(circuit)

    if name == "statevector":
        from qitker.backends.statevector.execution import execution

        return execution(circuit)

    raise ValueError(f"Unknown backend: {backend!r}. Available backends: 'anyons', 'statevector'.")
