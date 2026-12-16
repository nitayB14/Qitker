"""Select a backend and load its implementation on first use."""


def create_execution(backend, circuit):
    """Create a fresh execution for one circuit run."""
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
