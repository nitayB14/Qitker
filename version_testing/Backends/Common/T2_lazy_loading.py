"""Check the first backend import and braid database read in fresh interpreters."""

import subprocess
import sys
from pathlib import Path


def check_first_use(backend, first_method):
    """Check imports and braid data access before and after the first run."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    database_reads = []

    def track_open(event, args):
        """Record each attempt to open the braid database."""
        if event == "open" and str(args[0]).endswith("braid_sequences.json"):
            database_reads.append(args[0])

    def assert_unloaded():
        """Verify that both engines and the braid database are still unused."""
        assert "qitker.backends.anyons" not in sys.modules
        assert "qitker.backends.statevector" not in sys.modules
        assert not database_reads

    sys.addaudithook(track_open)
    from qitker import circuit, qubit
    assert_unloaded()

    from qitker.QuantumMath import gates
    assert gates.H.shape == (2, 2)
    assert_unloaded()

    circ = circuit()
    qubit(circ).H()
    assert_unloaded()
    circ.exportCircuit("qiskit")
    assert_unloaded()

    for name, error in (("unknown", ValueError), (None, TypeError)):
        try:
            circ.measure(1, backend=name)
        except error:
            assert_unloaded()
        else:
            raise AssertionError(f"Unexpected execution for {name!r}")

    def assert_only_selected_backend():
        """Check engine isolation and the number of braid database reads."""
        if backend == "statevector":
            assert "qitker.backends.statevector.execution" in sys.modules
            assert "qitker.backends.anyons" not in sys.modules
            assert "qitker.QuantumMath.HilbertSpace" not in sys.modules
            assert "qitker.QuantumMath.constant" not in sys.modules
            assert "qitker.compiler.reporter.reporterObject" not in sys.modules
            assert not database_reads
        else:
            assert "qitker.backends.anyons.parser.execution" in sys.modules
            assert "qitker.backends.statevector" not in sys.modules
            assert len(database_reads) == 1

    if first_method == "execute":
        if backend == "anyons":
            circ.execute()
        else:
            circ.execute(backend=backend)
    else:
        circ.measure(1, backend=backend)
    assert_only_selected_backend()

    circ.execute(backend=backend)
    circ.measure(1, backend=backend)
    assert_only_selected_backend()


def test_lazy_loading():
    """Start a fresh interpreter for each backend and entry point."""
    # Each entry point must be the first to load the backend in its process.
    for backend in ("anyons", "statevector"):
        for method in ("execute", "measure"):
            subprocess.run([sys.executable, "-B", __file__, backend, method], check=True)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        check_first_use(sys.argv[1], sys.argv[2])
    else:
        test_lazy_loading()
        print("T2_lazy_loading: PASS")
