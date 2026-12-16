"""Check the first backend import and braid database read in fresh interpreters."""

import subprocess
import sys
from pathlib import Path


def check_first_use(first_method):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    database_reads = []

    def track_open(event, args):
        if event == "open" and str(args[0]).endswith("braid_sequences.json"):
            database_reads.append(args[0])

    def assert_unloaded():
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

    for name, error in (("unknown", ValueError), ("statevector", NotImplementedError)):
        try:
            circ.measure(1, backend=name)
        except error:
            assert_unloaded()
        else:
            raise AssertionError(f"Unexpected execution for {name!r}")

    if first_method == "execute":
        circ.execute()
    else:
        circ.measure(1, backend="anyons")

    assert "qitker.backends.anyons.parser.execution" in sys.modules
    assert len(database_reads) == 1
    circ.execute(backend="anyons")
    circ.measure(1)
    assert len(database_reads) == 1
    assert "qitker.backends.statevector" not in sys.modules


def test_lazy_loading():
    # Each entry point must be the first to load the backend in its process.
    for method in ("execute", "measure"):
        subprocess.run([sys.executable, "-B", __file__, method], check=True)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        check_first_use(sys.argv[1])
    else:
        test_lazy_loading()
        print("T2_lazy_loading: PASS")
