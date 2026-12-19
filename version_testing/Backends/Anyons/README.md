# Qitker Anyonic Backend Tests

The 22 scripts in this suite cover Fibonacci fusion, physical braiding, caching, and execution through the circuit API. See the [testing overview](../../README.md) for the full test command and the separate performance benchmark.

## Part A - Fusion Space and Leakage

- [T1_fusion_rules.py](T1_fusion_rules.py) - Checks the Fibonacci fusion rules and invalid charge inputs.
- [T2_qubit_path_metadata.py](T2_qubit_path_metadata.py) - Checks fusion-tree paths for logical qubits in systems of different sizes.
- [T3_fusion_state_enumeration.py](T3_fusion_state_enumeration.py) - Checks recursive enumeration of valid fusion states.
- [T4_total_charge_filtering.py](T4_total_charge_filtering.py) - Checks global vacuum-charge filtering and physical-space dimensions.
- [T5_stable_state_index_mapping.py](T5_stable_state_index_mapping.py) - Checks stable state keys, index round trips, and invalid mappings.
- [T6_computational_leakage_classification.py](T6_computational_leakage_classification.py) - Checks the split between computational and leakage states.
- [T7_fusion_basis_integration.py](T7_fusion_basis_integration.py) - Checks FusionBasis ownership and its use by FusionSystem and HilbertSpace.
- [T8_physical_hilbert_space.py](T8_physical_hilbert_space.py) - Checks physical-space dimensions, the initial logical state, and normalization.
- [T9_leakage_probability_and_measurement.py](T9_leakage_probability_and_measurement.py) - Checks computational and leakage probabilities, measurement decoding, and deterministic logical measurement.

## Part B - F-Moves, R-Moves, and Braiding

- [T10_braiding_convention.py](T10_braiding_convention.py) - Checks moving anyon identities, positional qubit blocks, and basis reindexing.
- [T11_quantum_r_move.py](T11_quantum_r_move.py) - Checks Fibonacci R phases, inverse R moves, norm preservation, validation, and rollback.
- [T12_quantum_f_move.py](T12_quantum_f_move.py) - Checks F-move unitarity, amplitude mixing, temporary bases, inverse sequences, validation, and rollback.
- [T13_atomic_f_r_operations.py](T13_atomic_f_r_operations.py) - Checks that public F/R operations update the tree, basis, state, and history atomically.
- [T14_single_qubit_sigma_regression.py](T14_single_qubit_sigma_regression.py) - Checks local sigma generators, inverses, stored single-qubit gate sequences, and rollback.
- [T15_braid_relations.py](T15_braid_relations.py) - Checks Yang-Baxter, commutation, and inverse relations on physical states.
- [T16_global_sigma_api.py](T16_global_sigma_api.py) - Checks global sigma indices, routing to local braids, and cross-qubit boundary handling.
- [T17_adjacent_anyon_recoupling.py](T17_adjacent_anyon_recoupling.py) - Checks reversible F-move plans for adjacent anyons, including cross-qubit boundaries and rollback.
- [T18_cross_qubit_sigma.py](T18_cross_qubit_sigma.py) - Checks sigma4 in the full two-qubit physical space, leakage, inverses, braid relations, history, and rollback.

## Part C - Cache and Circuit Execution

- [T19_cache_behavior.py](T19_cache_behavior.py) - Checks cache ownership, statistics, enabled and disabled behavior, physical equivalence, and rejection of foreign basis objects.
- [T20_barrier_execution.py](T20_barrier_execution.py) - Checks that barriers preserve the physical state and measurement results and do not count as gates or braids.
- [T21_controlled_gate_execution.py](T21_controlled_gate_execution.py) - Checks gates with one or two controls, routing, fidelity, leakage, and measurement reports.
- [T22_anyonic_report.py](T22_anyonic_report.py) - Checks the initial and final fusion trees, including compatibility between `getStructure()` and `getInitialStructure()`. It verifies physical leakage probability separately from sampled leakage counts, checks that `LEAKAGE` appears last even when it has the highest count, and checks that selecting an outcome raises `ValueError` when every shot leaks.

## Running the Tests

Run a single script from the repository root with Python, NumPy, and Qiskit available.

```powershell
python -B version_testing/Backends/Anyons/T1_fusion_rules.py
```

Run all 22 scripts in numerical order with PowerShell.

```powershell
$tests = Get-ChildItem version_testing/Backends/Anyons -Filter 'T*.py' -File |
    Sort-Object { [int]([regex]::Match($_.BaseName, '^T(\d+)').Groups[1].Value) }
foreach ($test in $tests) {
    python -B $test.FullName
    if ($LASTEXITCODE -ne 0) { throw "Failed $($test.Name)" }
}
```
