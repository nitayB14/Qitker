# Backend selection, loading, execution, and result tests

- [T1_backend_selection.py](T1_backend_selection.py) checks the anyonic default, selection of either engine through `execute()` and `measure()`, case and whitespace handling, fresh execution state, and keyword-only arguments. Non-string names raise `TypeError`. Unknown names raise `ValueError` listing both choices.
- [T2_lazy_loading.py](T2_lazy_loading.py) starts a fresh Python process for each backend and entry point. It checks that package and gate imports, circuit construction, Qiskit export, and rejected backend choices leave both engines unloaded. Running one engine loads only that engine. Statevector runs leave the braid database untouched, and anyonic runs read it once per process.
- [T3_execution_interface.py](T3_execution_interface.py) supplies a test double with only the shared execution methods. It checks that `execute()` forwards the result of `convert()` and that `measure()` runs the circuit once, filters and combines counts, excludes barriers from the gate count, and stores and returns the backend's report.
- [T4_measurement_results.py](T4_measurement_results.py) checks engine-independent imports, counts, percentages, special labels, ranking, and the shared report text.
- [T5_result_selection.py](T5_result_selection.py) checks how selected values reach qubits and registers, how execution preserves selection, and when earlier results expire.
- [T6_backend_isolation.py](T6_backend_isolation.py) blocks engine imports, anyonic math and report dependencies, and access to the braid database in a fresh Python process. It exercises circuit construction, Qiskit export, execution, filtering, reporting, and register readout with a fixed test result.
- [T7_backend_switching.py](T7_backend_switching.py) switches from the anyonic backend to a test double and back to the default on one circuit. It checks fresh executions, selection lifetime, previous reports, operation records, shared gate matrices, and recovery after a rejected backend choice.

T6 and T7 provide their own test doubles through a temporary patch in the test process. The `"dummy"` name is local to those tests. The [statevector suite](../Statevector/README.md) also checks switching between the two real engines on one circuit.

Run all seven scripts from the repository root with NumPy and Qiskit installed.

```powershell
python -B version_testing/Backends/Common/T1_backend_selection.py
python -B version_testing/Backends/Common/T2_lazy_loading.py
python -B version_testing/Backends/Common/T3_execution_interface.py
python -B version_testing/Backends/Common/T4_measurement_results.py
python -B version_testing/Backends/Common/T5_result_selection.py
python -B version_testing/Backends/Common/T6_backend_isolation.py
python -B version_testing/Backends/Common/T7_backend_switching.py
```

The [full test command](../../README.md) includes all seven scripts.
