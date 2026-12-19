"""Check backend selection through the public circuit methods."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qubit


class BackendSelectionTests(unittest.TestCase):
    """Check backend names and the default choice for each circuit run."""

    def setUp(self):
        """Create a one-qubit circuit in the zero state."""
        self.circ = circuit()
        qubit(self.circ)

    def test_default_and_explicit_anyons(self):
        """Compare the default run with explicit choices of the anyonic backend."""
        initial_tree = self.circ.execute()
        self.assertEqual(initial_tree, ((1, 2), (3, 4)))
        self.assertEqual(self.circ.measure(3).getPercentageOpbject(), {"0": 3})

        for name in ("anyons", "Anyons", "ANYONS", "  AnYoNs  "):
            with self.subTest(backend=name):
                self.assertEqual(self.circ.execute(backend=name), initial_tree)
                report = self.circ.measure(3, backend=name)
                self.assertEqual(report.getStructure(), initial_tree)
                self.assertEqual(report.getPercentageOpbject(), {"0": 3})

    def test_explicit_statevector(self):
        """Accept statevector names with different case and surrounding spaces."""
        for name in ("statevector", "StateVector", "STATEVECTOR", "  StateVector  "):
            with self.subTest(backend=name):
                self.assertEqual(self.circ.execute(backend=name).tolist(), [1, 0])
                self.assertEqual(self.circ.measure(3, backend=name).getCounts(), {"0": 3})

    def test_fresh_execution_for_each_call(self):
        """Verify that each anyonic run creates a separate fusion system."""
        self.circ.execute()
        for run in (self.circ.execute, self.circ.measure, self.circ.measure):
            previous = self.circ._ex
            run(backend="anyons")
            self.assertIsNot(self.circ._ex, previous)
            self.assertIsNot(self.circ._ex._fusionSystem, previous._fusionSystem)

    def test_backend_is_keyword_only(self):
        """Require the backend keyword for both execution and measurement."""
        with self.assertRaises(TypeError):
            self.circ.execute("anyons")
        with self.assertRaises(TypeError):
            self.circ.measure(3, "anyons")

    def test_invalid_backends(self):
        """Reject invalid names and list the available engines for unknown names."""
        cases = (
            (None, TypeError),
            (123, TypeError),
            ("unknown", ValueError),
            ("  ", ValueError),
        )
        for run in (self.circ.execute, self.circ.measure):
            for name, error in cases:
                with self.subTest(method=run.__name__, backend=name):
                    with self.assertRaises(error) as raised:
                        run(backend=name)
                    if error is ValueError:
                        self.assertIn("anyons", str(raised.exception))
                        self.assertIn("statevector", str(raised.exception))
                    self.assertIsNone(self.circ._ex)


if __name__ == "__main__":
    unittest.main()
