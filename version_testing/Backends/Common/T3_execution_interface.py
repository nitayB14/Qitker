"""Exercise the circuit interface with a backend that exposes only shared methods."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch, sentinel

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qubit


class ExecutionInterfaceTests(unittest.TestCase):
    """Check how the circuit delegates work to a backend."""

    def setUp(self):
        """Prepare a circuit with a hidden qubit, a barrier and a mock execution."""
        self.circ = circuit()
        qubit(self.circ, measured=False)
        qubit(self.circ).H()
        self.circ.barrier()

        self.execution = Mock(
            spec_set=["convert", "measure", "get_state_vector", "build_report"]
        )
        self.execution.convert.return_value = sentinel.execution_result
        self.execution.build_report.return_value = sentinel.report

    def test_execute_forwards_backend_result(self):
        """Verify that execute() returns the result of convert() without sampling."""
        with patch("qitker.compiler.circuit.create_execution", return_value=self.execution) as create:
            result = self.circ.execute(backend="dummy")

        create.assert_called_once_with("dummy", self.circ)
        self.assertIs(result, sentinel.execution_result)
        self.assertEqual(self.execution.method_calls, [call.convert()])
        self.assertIsNone(self.circ._lastMeasurement)

    def test_measure_filters_counts_and_returns_backend_report(self):
        """Check the filtered counts, gate count and time passed to build_report()."""
        self.execution.measure.return_value = {"00": 2, "10": 3, "11": 4}
        with (
            patch("qitker.compiler.circuit.create_execution", return_value=self.execution) as create,
            patch("qitker.compiler.circuit.time.perf_counter", side_effect=[1.0, 1.25]),
        ):
            report = self.circ.measure(9, backend="dummy")

        create.assert_called_once_with("dummy", self.circ)
        self.assertEqual(self.execution.method_calls, [
            call.convert(),
            call.measure(9),
            call.build_report(
                counts={"0": 5, "1": 4},
                shots=9,
                total_gates=1,
                execution_time=0.25,
            ),
        ])
        self.assertIs(report, sentinel.report)
        self.assertIs(self.circ._lastMeasurement, report)


if __name__ == "__main__":
    unittest.main()
