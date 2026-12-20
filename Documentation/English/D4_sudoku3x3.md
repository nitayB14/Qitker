# EX4: 3x3 Sudoku with Hybrid QAOA

[Example source](../../Examples/EX4_sudoku3x3.py)

This example uses the Quantum Approximate Optimization Algorithm (QAOA) to search for a completion of this board:

```text
1 . .
. 2 .
. . 3
```

Each row and column must contain 1, 2, and 3 without repetitions. This example has no additional box constraints. Qitker builds and runs the circuit on its statevector backend, and SciPy optimizes its angles.

## Encode the board

Fixed clues remain classical integers. Each `None` in `BOARD_TEMPLATE` becomes a two-qubit `qreg`:

| Bits | Cell value |
| --- | --- |
| `00` | Invalid |
| `01` | 1 |
| `10` | 2 |
| `11` | 3 |

The six unknown cells use 12 qubits, initialized in superposition with `superPosition()`. An additional, unmeasured marker starts in `0`.

## Apply QAOA layers

Each layer combines two operations:

- **Cost:** encode a phase penalty for each zero-valued cell and each equal pair in a row or column. `applyPenalty()` uses `marker.rzIf(cell == other, angle=-2 * gamma)`, leaving the marker in `0`.
- **Mixer:** apply `rx(beta)` to every unknown cell's qubits.

`ITERATIONS = 5` sets the number of layers. All five share the same two angles, `gamma` and `beta`.

## Optimize the angles

`optimize()` uses COBYLA to minimize the exact expected number of violations, with a budget of 50 evaluations. It scores all 4,096 encoded boards once. `countViolations()` counts zeros and equal pairs, so three equal values in one row contribute three pair violations.

At each evaluation, `execute(backend="statevector")` returns the amplitudes. The code squares their magnitudes and sums over the final marker bit to get one probability per board. The cost is the dot product of those probabilities and the precomputed violations. The displayed success probability sums the probabilities of boards with zero violations. Each evaluation uses five QAOA layers with the current angles.

## Run and decode measurements

Install Qitker from the checkout and install SciPy for optimization. From the repository root, run:

```powershell
python -B -m Examples.EX4_sudoku3x3
```

After optimizing, the script builds the circuit with the returned angles and uses `sudoku.measure(16000, backend="statevector")` for the final 16,000 shots. Its counts already omit the unmeasured marker. The script decodes consecutive pairs of bits into unknown cells in row order.

## Read the output

During optimization, the script prints `gamma`, `beta`, the exact expected violations (`cost`), and the exact probability of a valid board (`success`). After the final sampling run, `TOP_RESULTS = 3` prints the three most frequent boards with their counts, percentages, and validity. The reported final success probability is the fraction of sampled shots with zero violations.

## Try it

Change `ITERATIONS` to compare results with different circuit depths, or change `TOP_RESULTS` to display more or fewer boards. Both must be positive integers.
