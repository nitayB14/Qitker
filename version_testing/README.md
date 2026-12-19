# Qitker tests and benchmarks

Each suite numbers its own correctness tests from `T1`. Performance benchmarks use the `B` prefix and have a separate output directory for each engine.

| Suite | Scripts | Coverage |
| --- | --- | --- |
| [Frontend](Frontend/README.md) | T1–T37 | Circuit construction, register operations, symbolic conditions, and Qiskit export |
| [Backends/Common](Backends/Common/README.md) | T1–T7 | Backend selection, lazy loading, execution, results, isolation, and switching between backends |
| [Backends/Anyons](Backends/Anyons/README.md) | T1–T22 | Fusion, leakage, braiding, caching, circuit execution, and anyonic reports |
| [Backends/Statevector](Backends/Statevector/README.md) | T1–T18 | State initialization, allocation limits, basis order, controlled gates and rotations, entanglement, probabilities, sampling, public execution, measurement reports, backend switching, and Qiskit comparisons |

When adding tests for a new engine, use `Backends/<Engine>/` for correctness and `Benchmarks/<Engine>/` for performance. Place checks for shared behavior such as backend selection and result handling in `Backends/Common/`.

## Run all 84 correctness tests

The full run covers 84 numbered Python scripts across the four suites. A script can contain multiple checks. Use PowerShell from the repository root with Python 3.11 or newer and NumPy installed. The export and comparison scripts also require Qiskit. Both Qitker backends run locally with NumPy, and the correctness suites run without Aer.

This command gives the local checkout priority over installed versions of Qitker and runs each script in a separate process. It stops at the first failure. Performance benchmarks are under `Benchmarks/` and are outside this run.

```powershell
$tests = Get-ChildItem -Path version_testing/Frontend, version_testing/Backends -Filter 'T*.py' -Recurse -File |
    Sort-Object DirectoryName, @{ Expression = { [int]([regex]::Match($_.BaseName, '^T(\d+)').Groups[1].Value) } }
$previousPythonPath = $env:PYTHONPATH
try {
    $env:PYTHONPATH = (Get-Location).Path + [IO.Path]::PathSeparator + $previousPythonPath
    foreach ($test in $tests) {
        python -B $test.FullName
        if ($LASTEXITCODE -ne 0) { throw "Failed $($test.FullName)" }
    }
    Write-Output "Passed $($tests.Count) test scripts."
}
finally {
    $env:PYTHONPATH = $previousPythonPath
}
```

## Check benchmark syntax

The following command parses the benchmark scripts without executing them or writing CSV files.

```powershell
@'
import ast
from pathlib import Path

for path in Path("version_testing/Benchmarks").rglob("B*.py"):
    ast.parse(path.read_bytes(), filename=str(path))
    print(f"{path}: syntax PASS")
'@ | python -B -
```

## Anyonic performance benchmark

[B1_performance_baseline.py](Benchmarks/Anyons/B1_performance_baseline.py) measures execution time for Hadamard circuits with one to four qubits. It also records braid counts, state dimensions, fidelity, leakage, and measurement counts.

An explicit benchmark run creates a new UTC-timestamped CSV in [results](Benchmarks/Anyons/results/). The historical measurements are [baseline.csv](Benchmarks/Anyons/results/baseline.csv) and [baseline_after_cache.csv](Benchmarks/Anyons/results/baseline_after_cache.csv).
