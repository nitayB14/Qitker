"""Record circuit operations and run them on the selected backend."""

#==============================================
#        Fibonacci Anyons Quantum DSL 
#==============================================
#creator: Nitay Bahliker
#Date: 23/06/2026
#Rule: Independent researcher
#
#
#
from ctypes import Structure

import numpy as np
from qitker.compiler import qubit
from qitker.backends.loader import create_execution
from qitker.ExportCode.exportCode import export_to
from qitker.compiler.operations.operation import operation
from qitker.compiler.operations.opClasses import opType
from qitker.compiler.reporter.measurementResult import is_bitstring
import time


class circuit:
    """Represent a quantum circuit and its recorded operations.

    Attributes:
        _operationVector (np.ndarray): Recorded gates and barriers.
        _qubitsArray (list[qubit]): Qubits in circuit order.
        _qubitsNumber (int): Number of qubits in the circuit.
        _ex: Most recent backend execution, or None before the first run.
        _lastMeasurement: Most recent backend report, or None before measurement.
        _selectedOutcome (str | None): Selected measurement bitstring.
        _selectedValues (dict[qubit, int]): Selected bit for each measured qubit.
    """


    def __init__(self):
        """Initialize an empty circuit with no qubits, operations, or measurement result."""
        
        self._operationVector = np.array([])
        self._qubitsArray = []
        self._qubitsNumber = 0
        self._ex = None
        
        self._lastMeasurement = None
        self._selectedOutcome = None
        self._selectedValues = {}
    

    def addQubit(self, qubit):
        """Add a qubit to the circuit.

        Appends the qubit to the circuit's qubit list, increments the qubit
        count, and clears any previous measurement result and selection.

        Args:
            qubit (qubit): The qubit to add.
        """
        
        self._lastMeasurement = None
        self._selectedOutcome = None
        self._selectedValues = {}

        self._qubitsNumber += 1
        self._qubitsArray.append(qubit)
    

    def getQubitsNumber(self):
        """
        Return how many qubits circuit contain

        Returns:
            int: The number of qubits currently in the circuit.
        """
        
        return self._qubitsNumber


    def getQubitsNumberToMeasure(self):
        """
        Return how many qubits to measure circuit contain

        Returns:
            int: number of qubits to measure
        """

        num = 0
        for i in self._qubitsArray:
            if i.isToMeasure():
                num += 1
        return num


    def getQubitsArray(self):
        """
        Return the array of qubits

        Returns:
            array: qubits array
        """
        
        return self._qubitsArray


    def addOperation(self, op):
        """Add an operation to the circuit.

        Appending an operation clears the previous measurement result and any
        selected outcome, because they no longer describe the current circuit.

        Args:
            op (opType): The operation to append.
        """

        self._lastMeasurement = None
        self._selectedOutcome = None
        self._selectedValues = {}

        self._operationVector = np.append(self._operationVector, op)
    

    def getIndex(self, qubit):
        """Return the qubit's index in the circuit.

        Args:
            qubit (qubit): The qubit to locate.

        Returns:
            int: The qubit's zero-based index.

        Raises:
            ValueError: If the qubit is not in the circuit.
        """
        
        return self._qubitsArray.index(qubit)


    def getOperationVector(self):
        """
        Return vector of operations

        Returns:
            vector: operation vector
        """
        
        return self._operationVector
    

    def details(self):
        """Print how many qubits an draw the circuit"""

        print("\n[Circuit]")
        print("----------------------------------------------")
        print(f"Qubits:             : {self._qubitsNumber}\n")
        self.draw() 
        

    def barrier(self):
        """adding barrier to circuit"""
        operation().apply_barrier(self)



    def draw(self):
        """Print a text diagram of the circuit.

        Each row represents a qubit: ``q`` marks a qubit selected for
        measurement, and ``A`` marks one that is not. The diagram shows gate
        names and barriers, but does not show rotation angles.
        """

        if self._qubitsNumber == 0:
            print("")
            return


        labels = []

        for index, currentQubit in enumerate(self._qubitsArray):
            if currentQubit.isToMeasure():
                labels.append(f"q[{index}]: ")
            else:
                labels.append(f"A[{index}]: ")

        labelWidth = max(len(label) for label in labels)

        rows = [
            label.ljust(labelWidth) + "─"
            for label in labels
        ]

        for operation in self._operationVector:
            if operation.getName() == "barrier":
                for qubitIndex in range(self._qubitsNumber):
                    rows[qubitIndex] += "─@─"

                continue

            target = operation.getTarget()

            # A controlled operation is identified by the additional
            # interface supplied by controlledOpType.
            if hasattr(operation, "getControllers"):
                controllers = operation.getControllers()
                targetGate = operation.getName()

                involvedQubits = controllers + [target]

                firstInvolved = min(involvedQubits)
                lastInvolved = max(involvedQubits)

                cellWidth = max(3, len(targetGate) + 2)

                for qubitIndex in range(self._qubitsNumber):
                    if qubitIndex in controllers:
                        symbol = "●"

                    elif qubitIndex == target:
                        symbol = targetGate

                    elif firstInvolved < qubitIndex < lastInvolved:
                        symbol = "│"

                    else:
                        symbol = None

                    if symbol is None:
                        rows[qubitIndex] += "─" * cellWidth
                    else:
                        rows[qubitIndex] += symbol.center(
                            cellWidth,
                            "─"
                        )
                # Regular single-qubit operation.
            else:
                gateName = operation.getName()
                cellWidth = max(3, len(gateName) + 2)

                for qubitIndex in range(self._qubitsNumber):
                    if qubitIndex == target:
                        rows[qubitIndex] += gateName.center(
                            cellWidth,
                            "─"
                        )
                    else:
                        rows[qubitIndex] += "─" * cellWidth
        print("\n".join(rows))
        return





    def execute(self, *, backend="anyons"):
        """Run the circuit's operations on the selected backend.

        Stores a fresh execution on the circuit and applies the recorded
        operations without sampling measurement outcomes.

        Args:
            backend (str): "anyons" (default) or "statevector" for this run.

        Returns:
            tuple: Initial fusion tree of anyon IDs for "anyons".
            np.ndarray: Final amplitudes in binary order for "statevector",
                with qubit 0 on the left.

        Raises:
            TypeError: If the circuit has no qubits or backend is not a string.
            ValueError: If the backend name is unknown.
            NotImplementedError: If the selected backend cannot apply a gate.
            MemoryError: If the state vector exceeds the allocation limit.
        """

        if len(self._qubitsArray) == 0:
            raise TypeError("cannot execute algorithm without qubits")

        self._ex = create_execution(backend, self)
        return self._ex.convert()


    def getSelectedValue(self, currentQubit):
        """Return a qubit's bit in the selected measurement outcome.

        Args:
            currentQubit (qubit): The qubit whose selected value is requested.

        Returns:
            int: The selected bit, either 0 or 1.

        Raises:
            RuntimeError: If the circuit has not been measured or no outcome
                has been selected.
            ValueError: If the qubit is not marked for measurement.
        """

        if self._lastMeasurement is None:
            raise RuntimeError("The circuit has not been measured yet.")

        if self._selectedOutcome is None:
            raise RuntimeError(
                "No measurement outcome has been selected."
            )

        if not currentQubit.isToMeasure():
            raise ValueError(
                "This qubit was not included in the measurement."
            )

        return self._selectedValues[currentQubit]


    def _selectMeasurementOutcome(self, result, outcome):
        """Set the selected outcome for the circuit's latest measurement.

        Maps the bits in `outcome` to the qubits marked for measurement,
        in their circuit order.

        Args:
            result: The measurement report selecting the outcome.
            outcome (str): A bitstring with one bit per measured qubit.

        Raises:
            RuntimeError: If `result` is not the latest measurement report
                or the bitstring length does not match the measured qubits.
        """

        if result is not self._lastMeasurement:
            raise RuntimeError(
                "This measurement result is no longer the current result."
            )

        measuredQubits = [
            currentQubit
            for currentQubit in self._qubitsArray
            if currentQubit.isToMeasure()
        ]

        if len(outcome) != len(measuredQubits):
            raise RuntimeError(
                "Measurement outcome does not match the measured qubits."
            )

        self._selectedOutcome = outcome
        self._selectedValues = {
            currentQubit: int(bit)
            for currentQubit, bit in zip(measuredQubits, outcome)
        }


    def measure(self, shots=1024, *, backend="anyons"):
        """Execute the circuit and sample its measurement outcomes.

        Creates a fresh backend execution, samples the resulting state, and
        keeps counts only for qubits marked for measurement. Backend labels
        are retained separately. A previous measurement result and
        selected outcome are cleared.

        Args:
            shots (int): Number of samples to take. Defaults to 1024.
            backend (str): "anyons" (default) or "statevector" for this run.

        Returns:
            MeasurementResult: Filtered counts and the full state vector.
            The anyonic backend returns an AnyonicReport with additional
            braid history, fidelity and leakage information.

        Raises:
            TypeError: If the circuit has no qubits, shots is not an integer,
                or backend is not a string.
            ValueError: If shots is less than 1, no qubits are marked for
                measurement, or the backend name is unknown.
            NotImplementedError: If the selected backend cannot apply a gate.
            MemoryError: If the state vector exceeds the allocation limit.
        """

        self._lastMeasurement = None
        self._selectedOutcome = None
        self._selectedValues = {}
        

        start = time.perf_counter()
        self.execute(backend=backend)
        counts = self._ex.measure(shots)
        execution_time = time.perf_counter() - start

        filtered_counts = self.filtered(counts)
        total_gates = sum(
            1 for op in self._operationVector if op.getName() != "barrier"
        )
        report = self._ex.build_report(
            counts=filtered_counts,
            shots=shots,
            total_gates=total_gates,
            execution_time=execution_time,
        )
        self._lastMeasurement = report
        return report




    def filtered(self, measureOutput):
        """Keep measurement counts for qubits marked for measurement.

        Removes bits belonging to unmeasured qubits and combines counts
        that become the same bitstring. Nonbinary backend labels pass
        through unchanged.

        Args:
            measureOutput (dict[str, int]): Counts for full-circuit
                bitstrings and optional backend labels.

        Returns:
            dict[str, int]: Counts keyed by the measured qubits' bitstrings,
            in circuit order, plus any backend labels.

        Raises:
            ValueError: If no qubits are marked for measurement.
        """
        
        measuredIndexes = [qubit.getIndex() for qubit in self._qubitsArray if qubit.isToMeasure()]
        filteredOutput = {}

        if not measuredIndexes:
            raise ValueError("Cannot measure circuit: no qubits are marked for measurement.")

        for bitstring, count in measureOutput.items():
            if not is_bitstring(bitstring):
                filteredOutput[bitstring] = count
                continue

            filteredBitstring = "".join(
                bitstring[index]
                for index in measuredIndexes
            )

            filteredOutput[filteredBitstring] = (
                filteredOutput.get(filteredBitstring, 0) + count
            )

        return filteredOutput


    def exportCircuit(self, name):
        """
        export circuit to diffrent quantum lenguage 
        Supported lenguages: - Qiskit

        Args:
            name (string): name of quantum lenguage

        Returns:
            circuit exported from the quantum lenguage
        """

        return export_to(name, self)
    

    def getMeasuredLists(self):
        """Return the qubit and classical-bit indexes used for measurement.

        The first list contains the circuit indexes of qubits marked for
        measurement. The second contains their corresponding consecutive
        classical-bit indexes, starting at 0. Both lists follow circuit order.

        Returns:
            tuple[list[int], list[int]]: Qubit indexes and their corresponding
            classical-bit indexes.
        """

        LogicalRegister = []
        quantumRegister = []
        x = 0
        for i in self._qubitsArray:
            if i.isToMeasure():
                quantumRegister.append(i.getIndex())
                LogicalRegister.append(x)
                x += 1


        return quantumRegister, LogicalRegister



    #returning string with basic information on the circuit
    def __str__(self):
        """Return the qubit count followed by each qubit's string representation."""
        
        y = ""
        for j in self._qubitsArray:
            y += f"{j}\n"

        return f"number of qubits: {self._qubitsNumber}\n{y}"

    def __repr__(self):
        """Return the same circuit description as `__str__`."""
        return self.__str__()
