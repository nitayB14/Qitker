# Qitker

Qitker runs circuits built with `circuit`, `qubit`, and `qreg` on two backends. The default `anyons` backend simulates Fibonacci anyons in fusion spaces and performs braiding through F- and R-moves. The `statevector` backend applies ideal gate matrices to a NumPy state vector. Circuits can also be exported to Qiskit.

For the complete circuit-building API, see the [API reference](https://github.com/nitayB14/Qitker/blob/main/API_Reference.md).

## Current status

- The version 1 frontend and Qiskit export are implemented and tested.
- The anyonic backend models computational and leakage states and supports physical cross-qubit braiding.
- Anyonic execution includes stored braid sequences for CX, CY, CZ, CS, CT, CCX, CCY, CCZ, CCS, and CCT.
- The source checkout includes the statevector backend and a shared measurement result API.

`Braids_search/` is Qitker’s research workspace for finding, refining, composing, and evaluating Fibonacci braid sequences that approximate quantum gates. The [braid research guide](https://github.com/nitayB14/Qitker/blob/main/Braids_search/README.md) explains how to evaluate a saved sequence, interpret fidelity and leakage, and choose a search workflow.

## Choosing a backend

Use `"anyons"` to simulate physical braiding and inspect fidelity, leakage, or fusion trees. Use `"statevector"` to simulate the ideal logical circuit, including parameterized rotations.

| Capability | `"anyons"` | `"statevector"` |
| --- | --- | --- |
| Simulation model | Fibonacci anyons and stored braid sequences | Ideal gate matrices |
| State representation | Fusion-space amplitudes | Computational-basis amplitudes |
| Default backend | Yes | Selected explicitly |
| H, X, Y, Z, S, T | Supported | Supported |
| RX, RY, RZ, including controlled rotations | Unsupported | Supported |
| Controls per supported gate | Up to two active controls | Any valid number of distinct controls |
| Measurement report | `AnyonicReport` with fidelity, leakage, braid history, and fusion trees | `MeasurementResult` with counts and the full state vector |
| Qiskit required for local execution | No | No |

The anyonic control limit applies to each generated gate. See the [API reference](https://github.com/nitayB14/Qitker/blob/main/API_Reference.md#49-translation) for gate support and [state-space limits](https://github.com/nitayB14/Qitker/blob/main/API_Reference.md#57-limits) for circuit sizes.

## Installation

Qitker requires Python 3.11 or newer. Run the installation commands with the same Python interpreter that you use to run your programs. Installation is needed once per Python environment.

### Install from source

Install from the repository root to use both backends and the measurement API shown in the quick starts.

```powershell
python -m pip install .
python -m pip check
```

To install the checkout with Qiskit export support, use the optional extra.

```powershell
python -m pip install ".[qiskit]"
```

### Install from PyPI

Qitker `1.0.2` includes the `anyons` and `statevector` backends, the `backend` argument, and `getCounts()`. Use `qreg` for quantum registers. `qRegister` remains available as an alias.

```powershell
python -m pip install "qitker==1.0.2"
python -m pip check
```

To install the published release with Qiskit export support, use its optional extra.

```powershell
python -m pip install "qitker[qiskit]==1.0.2"
```

### Install dependencies for examples and plots

Install Matplotlib for advanced Grover (EX3) and SciPy for Sudoku (EX4). To install the dependencies for both examples and the Qiskit Aer walkthrough below, run the following from the repository root.

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

[requirements.txt](https://github.com/nitayB14/Qitker/blob/main/requirements.txt) supplies Qiskit with visualization support, Qiskit Aer for sampling, SciPy for optimization, and Matplotlib for plots. The Qiskit visualization extra supplies `pylatexenc` for `draw("mpl")`. Use the example scripts and requirements file from the checkout.

## Quick start: anyonic execution

The quick starts work with Qitker `1.0.2` or a source installation. By default, `measure()` runs the anyonic backend and returns an `AnyonicReport`.

```python
from qitker import circuit, qubit

party = circuit()
aliza = qubit(party)
baruch = qubit(party)

aliza.mix()
baruch.flipIf(aliza)

result = party.measure(shots=1024)
print(result)
print(result.getCounts())
```

`AnyonicReport` extends the shared measurement result with physical details. Use `getLeakageProbability()` for the probability computed from the physical state and `getCounts()` for sampled counts. Use `getInitialStructure()` and `getFinalStructure()` to inspect the fusion tree before and after execution. Both `getStructure()` and an anyonic call to `execute()` return the initial tree.

## Quick start: ideal statevector execution

Run the same Bell circuit from the preceding example with `backend="statevector"`. A single call to `measure()` gives both the sampled counts and the final state.

```python
ideal = party.measure(shots=1024, backend="statevector")
print(ideal)  # Samples 00 and 11.
print(ideal.getFinalStateVector())  # (|00> + |11>) / sqrt(2)
```

For the state vector alone, call `party.execute(backend="statevector")`. It returns a flat complex NumPy array in computational-basis order with qubit 0 on the left. Measurement counts include the qubits marked for measurement. The state vector includes all qubits.

Each call starts a fresh run from the all-zero state and applies any recorded initialization gates. Backend selection applies to one call, with `"anyons"` as the default. Names are case-insensitive and surrounding whitespace is ignored.

### Run a rotation

The statevector backend supports RX, RY, and RZ with angles in radians. This example prepares one qubit with a 25% chance of measuring `0` and a 75% chance of measuring `1`.

```python
from math import pi
from qitker import circuit, qubit

rotation = circuit()
q = qubit(rotation)
q.ry(2 * pi / 3)

result = rotation.measure(shots=4096, backend="statevector")
print(result)
```

Both `qubit` and `qreg` support the controlled rotations `rxIf`, `ryIf`, and `rzIf`. In this example the control starts in `|1⟩`, so `rzIf` rotates the target around Z by π/3. The target starts in superposition, making the relative phase visible in the final amplitudes.

```python
from math import pi
from qitker import circuit, qubit

phase = circuit()
control = qubit(phase, initialize=1)
target = qubit(phase)
target.mix()
target.rzIf(control, angle=pi / 3)
print(phase.execute(backend="statevector"))
```

### Read measurement results

`print(result)`, `result.report()`, and `result.getPercentage()` display bitstrings from most to least frequent. Equal counts are ordered by increasing binary value. In an anyonic report, sampled `LEAKAGE` appears last and contributes to the total used for percentages.

The single-qubit `q.ry` example can produce the following results section. Shot counts can vary from run to run.

```text
[Results]
----------------------------------------------
1: 3100 shots  ;  75.68%
0: 996 shots  ;  24.32%
```

`getCounts()` returns the underlying counts dictionary. The original spelling `getPercentageOpbject()` returns the same dictionary. Both `getOutcome()` and `selectResult()` use the bitstring ranking and exclude `LEAKAGE`. After calling `selectResult()` on the current report, read the selected bits with `q.getValue()` or `register.getBitstring()`.

## Backend execution interface

`circuit.execute()` and `circuit.measure()` load the selected backend on first use. The anyonic backend also loads the braid database and reuses it across runs. Circuit construction and Qiskit export work independently of both backends.

<details>
<summary>Backend implementation details</summary>

`backends/loader.py` selects the backend and creates a fresh execution for each call. The circuit owns the operation records, measures execution time, counts gates, filters sampled bits, and tracks the selected outcome. Each backend owns its state, gate implementation, sampling, and report construction.

| Execution method | Responsibility |
| --- | --- |
| `__init__(circuit)` | Initialize a fresh state for the circuit's qubits. |
| `convert()` | Read `circuit.getOperationVector()` in order, skip barriers, and apply the gates. The circuit forwards the return value through `execute()`. |
| `measure(shots)` | Return full-width shot counts with qubit 0 on the left. The circuit filters unmeasured positions and preserves backend labels. |
| `get_state_vector()` | Return the full state vector in the backend's basis. |
| `build_report(*, counts, shots, total_gates, execution_time)` | Combine filtered counts and execution details into a `MeasurementResult` or a backend-specific subclass. |

Backends share the operation records, `compiler/reporter/measurementResult.py`, and the ideal matrices in `QuantumMath/gates.py`. Copy a matrix before modifying it. Each backend should run independently of the others. The anyonic implementation owns the fusion model, braid database, and physical report. Its dependencies include `QuantumMath/HilbertSpace.py` and `QuantumMath/constant.py`. The legacy `compiler/reporter/reporterObject.py` import also points to the anyonic report.

### Statevector gates, sampling, and circuit execution

The statevector backend uses the internal `StateVector` class to start in the all-zero state, apply gates with optional controls, and sample the resulting state. The following examples illustrate the underlying operations.

```python
from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector

state = StateVector(3)
amplitudes = state.get_state_vector()
assert amplitudes.shape == (8,) and amplitudes[0] == 1

state.apply_gate(gates.X, target=0)  # |000⟩ becomes |100⟩
assert amplitudes[4] == 1
state.apply_gate(gates.H, target=2)  # (|100⟩ + |101⟩) / sqrt(2)
```

Qubit 0 is the leftmost bit, so `|100⟩` corresponds to index 4 and `|001⟩` to index 1. The getter returns the live array. Use `.copy()` for an independent snapshot.

`apply_gate(matrix, target, controllers=())` accepts a finite 2×2 unitary matrix and a zero-based target index. The shared `gates` module provides `I`, `H`, `X`, `Y`, `Z`, `S`, and `T`. The method uses a NumPy tensor view to pair amplitudes that differ only in the target bit. It writes the result back into the same array and returns `None`.

Pass a tuple or list of distinct control indices, excluding the target. The gate acts only on amplitudes where every control bit is 1. Empty controls apply the gate unconditionally. An `n`-qubit state supports up to `n - 1` controls. For example, the first two gates below create a Bell pair on qubits 0 and 1. A doubly controlled X then entangles the third qubit.

```python
ghz = StateVector(3)
ghz.apply_gate(gates.H, target=0)
ghz.apply_gate(gates.X, target=1, controllers=(0,))    # (|000⟩ + |110⟩) / sqrt(2)
ghz.apply_gate(gates.X, target=2, controllers=(0, 1))  # (|000⟩ + |111⟩) / sqrt(2)
```

`gates.RX(angle)`, `gates.RY(angle)`, and `gates.RZ(angle)` each return a fresh 2×2 complex matrix for a finite real angle in radians. Pass the matrix to `apply_gate` with or without controls. For example, a controlled X rotation through π contributes a factor of −i to the active branch.

```python
from math import pi

pair = StateVector(2)
pair.apply_gate(gates.RY(pi / 2), target=0)
pair.apply_gate(gates.RX(pi), target=1, controllers=(0,))  # (|00⟩ - i|11⟩) / sqrt(2)
pair.apply_gate(gates.RZ(pi / 2), target=1)
```

The rotation functions preserve the full phase, including the minus sign from a 2π rotation. With a control in superposition, this sign changes the relative phase between branches. The `GATE_MATRICES` dictionary still holds only the seven fixed gates.

#### Probabilities and measurement counts

`probabilities()` returns a new array of squared amplitude magnitudes in computational basis order. It corrects rounding errors up to an absolute deviation of `1e-10` from unit squared norm. Larger deviations and nonfinite probabilities raise `ValueError`.

`run_measurements(shots)` takes a positive integer and samples one distribution for all shots. It returns only observed outcomes, with one bit per qubit including leading zeros. Both methods leave the state intact, so you can continue applying gates after sampling.

```python
import numpy as np
from qitker.QuantumMath import gates
from qitker.backends.statevector.stateVector import StateVector

bell = StateVector(2)
bell.apply_gate(gates.H, 0)
bell.apply_gate(gates.X, 1, controllers=(0,))
print(bell.probabilities())  # [0.5 0.  0.  0.5]
counts = bell.run_measurements(1024, rng=np.random.default_rng(75))
assert set(counts) <= {"00", "11"} and sum(counts.values()) == 1024
```

The optional `rng` keyword accepts a NumPy `Generator` for reproducible sampling. Omitting it creates a fresh generator for the call.

#### Running a frontend circuit directly

Create a fresh execution for each run and call `convert()` once. It applies the recorded operations in order, skips barriers, and returns the live state vector with qubit 0 on the left. Initialization, swaps, and conditions such as `where` already appear in the recording as gates.

```python
from qitker import circuit, qubit
from qitker.backends.statevector.execution import execution

circ = circuit()
control = qubit(circ)
target = qubit(circ)
control.H()
circ.barrier()
target.cx(control)

run = execution(circ)
vector = run.convert()
counts = run.measure(1024)
assert set(counts) <= {"00", "11"} and sum(counts.values()) == 1024
```

`run.measure(shots)` samples the current state without changing it. Counts include every qubit, even those declared with `measured=False`. Use `circ.filtered(counts)` to keep only measured bits. The shared execution interface passes filtered counts to `build_report()`, which returns a `MeasurementResult` with the full state vector and the circuit's run statistics.

#### Statevector memory

The contiguous NumPy `complex128` array requires `16 * 2**n` bytes for `n` qubits. The default budget is 1 GiB per vector (up to 26 qubits). Set `max_bytes` when constructing a state to change this budget. Requests over the limit raise `MemoryError` before allocation. Actual allocation also depends on available memory.

With `k` controls, the tensor view selects `2**(n - k - 1)` amplitude pairs. The temporary result holds `2**(n - k)` amplitudes. Sampling also requires a probability array of `8 * 2**n` bytes and temporary storage for drawing and counting shots. Allow for this extra memory separately from `max_bytes`.

</details>

## Export to Qiskit

With the Qiskit dependency installed, export a circuit as a Qiskit `QuantumCircuit`:

```python
from qitker import circuit, qubit

sample = circuit()
qubit(sample).mix()

qiskit_circuit = sample.exportCircuit("qiskit")
print(qiskit_circuit)
```

Qiskit export preserves the rotation angles and controls recorded by the circuit. Use the statevector backend to run those rotations locally in Qitker.

The [statevector comparison tests](https://github.com/nitayB14/Qitker/blob/main/version_testing/Backends/Statevector/README.md#qiskit-comparisons) run Qitker's `statevector` backend and compare its amplitudes and probabilities with Qiskit. Qitker puts qubit 0 on the left, so the tests reverse the Qiskit qubit order before comparing vectors. Qiskit is optional for running the statevector backend itself.

Export builds a Qiskit circuit from the recorded gates. Add measurement instructions to that circuit before sampling with Qiskit Aer.

## Simulate and plot with Qiskit Aer

Install `requirements.txt` before running this example. It exports a Bell circuit, draws it with Matplotlib, samples it in Aer, and displays a histogram:

```python
from qitker import circuit, qubit
from qiskit import transpile
from qiskit_aer import Aer
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

party = circuit()
aliza = qubit(party)
baruch = qubit(party)
aliza.mix()
baruch.flipIf(aliza)

qc = party.exportCircuit("qiskit")
qc.measure(*party.getMeasuredLists())
qc.draw("mpl")

simulator = Aer.get_backend("qasm_simulator")
compiled = transpile(qc, simulator)
counts = simulator.run(compiled, shots=1024).result().get_counts()

# Display the first Qitker qubit on the left of each bitstring.
qitker_counts = {bits[::-1]: count for bits, count in counts.items()}
print(qitker_counts)
plot_histogram(qitker_counts)
plt.show()
```

Aer simulates the exported logical gates. Its results do not include Qitker's physical braiding fidelity or leakage. Use `party.measure()` for those quantities. `plt.show()` displays figures in a desktop environment with a graphical Matplotlib backend.

## Examples and tests

See the [project overview (D0)](https://github.com/nitayB14/Qitker/blob/main/Documentation/English/D0_Project_Overview.md) for the project's motivation and the [API reference](https://github.com/nitayB14/Qitker/blob/main/API_Reference.md#66-execution-paths) for execution paths and current limitations.

After installing the example dependencies, run an example from the repository root:

```powershell
python -B -X utf8 -m Examples.EX3_advanced_grover
```

| Example | Guide | Execution and output |
| --- | --- | --- |
| [Bell and GHZ states](https://github.com/nitayB14/Qitker/blob/main/Examples/EX1_Bell_State.py) | [D1](https://github.com/nitayB14/Qitker/blob/main/Documentation/English/D1_Bell_and_GHZ_States.md) | Qitker anyonic execution, text circuit drawings, and measurement reports |
| [Simple Grover search](https://github.com/nitayB14/Qitker/blob/main/Examples/EX2_simple_grover.py) | [D2](https://github.com/nitayB14/Qitker/blob/main/Documentation/English/D2_Simple_Grover.md) | Qitker anyonic execution and text output |
| [Advanced Grover search](https://github.com/nitayB14/Qitker/blob/main/Examples/EX3_advanced_grover.py) | [D3](https://github.com/nitayB14/Qitker/blob/main/Documentation/English/D3_advanced_grover.md) | Qitker statevector sampling, a text circuit drawing, and a Matplotlib histogram |
| [Sudoku with QAOA](https://github.com/nitayB14/Qitker/blob/main/Examples/EX4_sudoku3x3.py) | [D4](https://github.com/nitayB14/Qitker/blob/main/Documentation/English/D4_sudoku3x3.md) | Exact statevector cost evaluation with SciPy optimization and final statevector sampling |

- [Running all correctness tests and checking benchmark syntax](https://github.com/nitayB14/Qitker/blob/main/version_testing/README.md)
- [Frontend tests](https://github.com/nitayB14/Qitker/blob/main/version_testing/Frontend/README.md)
- [Backend selection, execution, and measurement result tests](https://github.com/nitayB14/Qitker/blob/main/version_testing/Backends/Common/README.md)
- [Anyonic backend tests](https://github.com/nitayB14/Qitker/blob/main/version_testing/Backends/Anyons/README.md)
- [Statevector gates, sampling, circuit execution, and Qiskit comparisons](https://github.com/nitayB14/Qitker/blob/main/version_testing/Backends/Statevector/README.md)

Licensed under the [MIT License](https://github.com/nitayB14/Qitker/blob/main/LICENSE).
