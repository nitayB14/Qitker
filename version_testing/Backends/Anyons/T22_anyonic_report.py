"""Check anyonic report compatibility, tree snapshots, and leakage handling."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qitker import circuit, qubit
from qitker.backends.anyons.parser.execution import execution
from qitker.backends.anyons.reporterObject import AnyonicReport
from qitker.compiler.reporter.measurementResult import MeasurementResult
from qitker.compiler.reporter.reporterObject import reporterObject


class AnyonicReportTests(unittest.TestCase):
    """Check the physical details added to the shared measurement result."""

    def test_hadamard_report_and_tree_snapshots(self):
        """Verify the tree snapshots and braid history of a Hadamard run."""
        circ = circuit()
        qubit(circ).H()
        circ.barrier()
        initial = circ.execute()
        report = circ.measure(8)
        self.assertIsInstance(report, MeasurementResult)
        self.assertIsInstance(report, AnyonicReport)
        self.assertIsInstance(report, reporterObject)
        self.assertEqual(initial, ((1, 2), (3, 4)))
        self.assertEqual(report.getStructure(), initial)
        self.assertEqual(report.getInitialStructure(), initial)
        self.assertEqual(report.getFinalStructure(), ((1, 3), (2, 4)))
        self.assertEqual(report.getNumberOfAnyons(), 4)
        self.assertEqual(report.getTotalGates(), 1)
        self.assertEqual(report.getTotalBraids(), circ._ex._braidsNumber)
        self.assertGreater(report.getTotalBraids(), 0)
        self.assertEqual(report.getAnyonMove(), circ._ex._fusionSystem.get_operation_history())
        self.assertEqual(report.getFidelity(), circ._ex.getFidelity())
        self.assertIs(report.getFinalStateVector(), circ._ex.get_state_vector())
        self.assertEqual(sum(report.getCounts().values()), 8)
        self.assertIs(report.getCounts(), report.getPercentageOpbject())
        self.assertEqual(str(report), report.report())
        self.assertIn("Total braids", str(report))
        self.assertIn(report.getFidelity(), str(report))
        debug = report.report(debug=True)
        self.assertIn(f"Initial structure: {initial}", debug)
        self.assertIn(f"Final structure: {report.getFinalStructure()}", debug)
        self.assertIn(report.getAnyonMove(), debug)
        self.assertIn(str(report.getFinalStateVector()), debug)

    def test_legacy_constructor(self):
        """Check that the original constructor still accepts a single tree."""
        circ = circuit()
        qubit(circ)
        initial = ((1, 2), (3, 4))
        report = reporterObject(
            initial, "", 0, 0, 1, "100.000000%", {"0": 1}, [1, 0], 0.0, 0.1, circ
        )
        self.assertIs(reporterObject, AnyonicReport)
        self.assertEqual(report.getStructure(), initial)
        self.assertIsNone(report.getFinalStructure())
        self.assertEqual(report.getCounts(), {"0": 1})

    def test_filtered_leakage_and_physical_probability(self):
        """Keep leakage last and distinguish its sampled count from its probability."""
        circ = circuit()
        qubit(circ, measured=False)
        measured = qubit(circ)
        run = execution(circ)
        space = run._fusionSystem.hilbertSpace
        logical = space.basis.logical_to_physical
        leak = space.basis.leakage_indices[0]
        # Prepare 25% physical leakage and force a sample with 50% leakage.
        for index in (logical["00"], logical["10"], logical["01"], leak):
            space.state_vector[index] = 0.5
        samples = [logical["00"], logical["10"]] + [logical["01"]] * 3 + [leak] * 5
        with (
            patch("qitker.compiler.circuit.create_execution", return_value=run),
            patch.object(space, "measure_once", side_effect=samples),
        ):
            report = circ.measure(len(samples))

        self.assertEqual(report.getNumberOfAnyons(), 8)
        self.assertEqual(report.getFinalStateVector().size, 13)
        self.assertEqual(report.getLeakageProbability(), 0.25)
        self.assertIn("25.0000%", str(report))
        self.assertEqual(report.getCounts(), {"0": 2, "1": 3, "LEAKAGE": 5})
        self.assertEqual(report.getPercentage(), (
            "1: 3 shots  ;  30.00%\n"
            "0: 2 shots  ;  20.00%\n"
            "LEAKAGE: 5 shots  ;  50.00%\n"
        ))
        self.assertEqual(report.getOutcome(), "1")
        self.assertEqual(report.selectResult(2), "0")
        self.assertEqual(measured.getValue(), 0)
        with self.assertRaises(ValueError):
            report.selectResult(3)

    def test_only_leakage(self):
        """Display a leakage-only result without offering a selectable bitstring."""
        circ = circuit()
        qubit(circ)
        qubit(circ)
        run = execution(circ)
        space = run._fusionSystem.hilbertSpace
        space.state_vector[:] = 0
        space.state_vector[space.basis.leakage_indices[0]] = 1
        with patch("qitker.compiler.circuit.create_execution", return_value=run):
            report = circ.measure(4)
        self.assertEqual(report.getCounts(), {"LEAKAGE": 4})
        self.assertEqual(report.getPercentage(), "LEAKAGE: 4 shots  ;  100.00%\n")
        self.assertEqual(report.getLeakageProbability(), 1.0)
        with self.assertRaises(ValueError):
            report.getOutcome()
        with self.assertRaises(ValueError):
            report.selectResult()


if __name__ == "__main__":
    unittest.main()
