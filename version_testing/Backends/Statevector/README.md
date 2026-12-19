# Statevector tests

## State vector, gates, and sampling

T1–T11 check the internal `StateVector` class and the shared gate matrices.

- [T1_state_initialization.py](T1_state_initialization.py) checks the normalized all-zero state, shape, dtype, contiguous storage, independent buffers, and input validation. It uses a small byte budget and a mock allocator to check the memory limit without allocating large arrays.
- [T2_basis_order.py](T2_basis_order.py) checks that the tensor view shares memory with the flat vector and that each qubit maps to the corresponding axis. For three qubits, the amplitudes of `|100⟩`, `|010⟩`, and `|001⟩` occupy indices 4, 2, and 1 respectively.
- [T3_single_qubit_gates.py](T3_single_qubit_gates.py) checks the seven fixed gates on both basis states and complex inputs, including phases, gate squares, normalization, and preservation of the input matrix. It also checks that invalid matrices leave the state unchanged.
- [T4_target_positions.py](T4_target_positions.py) checks qubit order with individual bit flips and compares every target on two to five qubits against small Kronecker products. It also checks rejection of invalid targets before state updates.
- [T5_controlled_gates.py](T5_controlled_gates.py) checks both control directions on a complex two-qubit state, unchanged inactive amplitudes, empty controls, and rejection of invalid controls before any state update.
- [T6_multi_controlled_gates.py](T6_multi_controlled_gates.py) compares all layouts with at least two controls on three to five qubits against an independent binary-index calculation. It also checks unsorted, nonadjacent controls and an inverse gate on six qubits.
- [T7_entangled_states.py](T7_entangled_states.py) checks Bell state preparation and reversal, GHZ chains, and interference after controlled phase changes.
- [T8_rotation_matrices.py](T8_rotation_matrices.py) compares RX, RY, and RZ with their explicit matrices and checks complex inputs, unitarity, inverses, full-turn phases, independent matrices, and invalid angles.
- [T9_controlled_rotations.py](T9_controlled_rotations.py) compares controlled rotations with small full-system operators and checks that controlled RX(π) and 2π rotations preserve relative phases through interference.
- [T10_probabilities.py](T10_probabilities.py) checks basis order, complex amplitudes, Hadamard, Bell and GHZ distributions, rounding corrections, invalid states, and independence of the returned probabilities.
- [T11_measurements.py](T11_measurements.py) checks deterministic and seeded sampling, full-width counts, shot totals, input validation, and interference after sampling. It verifies that each call computes the distribution once and preserves the amplitudes.

## Circuit execution

T12 and T13 run frontend circuits through the statevector `execution` class.

- [T12_execution.py](T12_execution.py) checks fresh runs, initialization, barriers, Bell state sampling, and full-width counts. It supplies an execution in place of the loader to test the circuit's filtering, report metadata, full state vector, and outcome selection.
- [T13_operation_translation.py](T13_operation_translation.py) checks fixed gates, rotations, controls, swaps, wildcard patterns, register equality, and ancilla cleanup. It also checks that unsupported gates raise an error naming the gate.

## Public circuit API

T14 and T15 use the public circuit methods with `backend="statevector"` and the real backend loader.

- [T14_public_execution.py](T14_public_execution.py) checks Bell amplitudes, a rotation with three controls, independent vectors across repeated runs and circuit changes, and empty-circuit rejection.
- [T15_public_measurement.py](T15_public_measurement.py) checks filtered counts, full state vectors, outcome selection, GHZ sampling, invalid requests, and switching from statevector to the default anyonic backend and back. It also checks that filtering merges counts before ranking and that the printed order agrees with `getOutcome()` and `selectResult()`.

## Qiskit comparisons

T16–T18 run the public Qitker statevector backend. The [comparison helper](statevector_test_helpers.py) computes the reference with Qiskit `Statevector.from_instruction()` and calls `reverse_qargs()` to put qubit 0 on the left. It checks the vector shape, normalization, every basis probability, and complex amplitudes with an absolute tolerance of `1e-12` and zero relative tolerance. One global phase is allowed. Relative phase differences fail the comparison.

- [T16_qiskit_single_qubit.py](T16_qiskit_single_qubit.py) checks every basis state from one through five qubits. It compares H, X, Y, Z, S, T, RX, RY, and RZ on complex inputs at each of three target positions against independently built Qiskit circuits. It also checks that the helper distinguishes global and relative phases.
- [T17_qiskit_controlled_gates.py](T17_qiskit_controlled_gates.py) uses direct Qiskit circuits for controlled fixed gates and rotations with one to four controls, including a controlled full turn. It checks nonadjacent controls, a wildcard and a zero control, SWAP, Bell and GHZ states, and interference.
- [T18_qiskit_circuits.py](T18_qiskit_circuits.py) runs 50 seeded circuits with two to six qubits and compares each result with Qiskit simulation of its export. Each failure identifies the width and seed. It also checks that the measurement report preserves the full vector and compares a Grover search using register equality with a direct Qiskit phase oracle.

The numerical comparisons use state vectors and exact basis probabilities. Sampling checks cover shot totals, bitstring format, and the deterministic filtered Grover outcome. They require no agreement between random samples from two simulators.

## Running the tests

Run the scripts from the repository root with Python 3.11 or newer and NumPy installed. T16–T18 also require Qiskit. Install the optional export dependency with `python -m pip install ".[qiskit]"` to run the complete suite.

```powershell
python -B version_testing/Backends/Statevector/T1_state_initialization.py
python -B version_testing/Backends/Statevector/T2_basis_order.py
python -B version_testing/Backends/Statevector/T3_single_qubit_gates.py
python -B version_testing/Backends/Statevector/T4_target_positions.py
python -B version_testing/Backends/Statevector/T5_controlled_gates.py
python -B version_testing/Backends/Statevector/T6_multi_controlled_gates.py
python -B version_testing/Backends/Statevector/T7_entangled_states.py
python -B version_testing/Backends/Statevector/T8_rotation_matrices.py
python -B version_testing/Backends/Statevector/T9_controlled_rotations.py
python -B version_testing/Backends/Statevector/T10_probabilities.py
python -B version_testing/Backends/Statevector/T11_measurements.py
python -B version_testing/Backends/Statevector/T12_execution.py
python -B version_testing/Backends/Statevector/T13_operation_translation.py
python -B version_testing/Backends/Statevector/T14_public_execution.py
python -B version_testing/Backends/Statevector/T15_public_measurement.py
python -B version_testing/Backends/Statevector/T16_qiskit_single_qubit.py
python -B version_testing/Backends/Statevector/T17_qiskit_controlled_gates.py
python -B version_testing/Backends/Statevector/T18_qiskit_circuits.py
```

The [full test command](../../README.md) includes all eighteen scripts.
