# Fibonacci Braid Research

`Braids_search/` is Qitker’s research workspace for finding, refining, composing, and evaluating Fibonacci-anyon braid sequences that approximate quantum gates. The evaluation tools cover one to three logical qubits, with four anyons per qubit. Qitker’s anyonic backend executes circuits using its own [packaged braid database](../qitker/backends/anyons/parser/braid_sequences.json).

## Evaluate a saved braid

From the repository root, start Python in an environment with Qitker’s [source dependencies](../README.md#install-from-source). The example below reads the saved Hadamard seed and evaluates it against the ideal H gate. It prints the results and leaves the sequence files untouched.

A braid sequence is a list of signed integers applied in list order. A positive `i` applies `σᵢ` to the anyons currently at positions `i` and `i + 1`, using one-based positions. A negative `-i` applies the inverse braid to the same pair.

```python
import json
from pathlib import Path

from Braids_search.search_engine import braid_searching

seed_file = Path("Braids_search/braid_sequences_primitive.json")
sequence = json.loads(seed_file.read_text(encoding="utf-8"))["H"]["sequence"]

engine = braid_searching(qubits_num=1, gate="H", target=0)
result = engine.evaluate(sequence)

print(f"Braid length: {len(sequence)}")
print(f"Average gate fidelity: {result['average_gate_fidelity']:.6f}%")
print(f"Maximum leakage: {result['maximum_leakage']:.3e}")
print(f"Final anyon order: {result['final_anyon_order']}")
```

```text
Braid length: 65
Average gate fidelity: 99.952340%
Maximum leakage: 0.000e+00
Final anyon order: (1, 3, 2, 4)
```

This sequence leaves no amplitude outside the computational subspace for logical inputs and exchanges the second and third anyons. When comparing candidates, use the same evaluator for each sequence. The H seed’s stored `gate fidelity` is `99.9642`, while the current evaluator reports `99.952340%` average gate fidelity.

## Choose a research workflow

| Goal | Script | Method |
| --- | --- | --- |
| Refine a single-qubit braid | [solovay_kitaev.py](solovay_kitaev.py) | Starts from saved seed sequences and uses Solovay–Kitaev refinement and meet-in-the-middle approximation. |
| Generate a singly controlled braid | [one_controlled_braid_search.py](one_controlled_braid_search.py) | Builds controlled Pauli and phase gates using weaves and local corrections. |
| Compose a doubly controlled braid | [two_controllers_braid_search.py](two_controllers_braid_search.py) | Builds three-qubit candidates from saved single-qubit and controlled sequences. |
| Score or replay a candidate | [search_engine.py](search_engine.py) | Evaluates a supplied sequence against a target gate and can verify it by replaying the physical F- and R-moves. |

The search workflows use SciPy, which is listed in the repository’s [requirements.txt](../requirements.txt). Running the three search scripts directly can update `braid_sequences_SK.json`. Single-qubit refinement can save a verified result even when it falls short of the requested fidelity. Check the saved `target reached` field before using a result as evidence that a threshold was met.

## Interpret evaluation results

- **Fidelity.** `average_gate_fidelity` and `process_fidelity` are percentages. Both use the computational block without renormalizing away lost amplitude, so leakage can reduce the reported fidelity.
- **Leakage.** Leakage values are probabilities from 0 to 1. `leakage_by_input` gives the value for each logical basis state. `maximum_leakage` also considers superpositions and can exceed `maximum_basis_leakage`.
- **Anyon order.** `final_anyon_order` records the endpoint permutation. `order_restored` indicates whether it matches the starting order.
- **Physical replay.** `verify_with_qitker(sequence)` compares the evaluator’s amplitudes and final anyon order with direct F/R replay for every logical basis input. It returns the largest amplitude discrepancy when the checks pass.

## Saved sequences and verification

| File or directory | Role |
| --- | --- |
| [braid_sequences_primitive.json](braid_sequences_primitive.json) | Starting sequences for single-qubit refinement. |
| [braid_sequences_SK.json](braid_sequences_SK.json) | Saved research results, including refined single-qubit sequences and controlled-gate sequences. |
| [qitker/backends/anyons/parser/braid_sequences.json](../qitker/backends/anyons/parser/braid_sequences.json) | The database loaded during ordinary anyonic circuit execution. |
| [VERIFY/](VERIFY/) | Physical replay examples for Bell and GHZ state preparation and a CCX input with both controls active. These examples report results for specific input states. Use the evaluator for gate fidelity across the logical input space. |
