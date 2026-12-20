# EX3: Constrained Grover Search

[Example source](../../Examples/EX3_advanced_grover.py)

This example searches 256 pairs of four-bit messages for pairs satisfying three constraints. The example builds and samples the Grover circuit with Qitker.

## Prepare the registers

`build_circuit()` creates two four-qubit registers, `message_a` and `message_b`, plus three flag qubits with `measured=False`. Applying `mix()` to both message registers prepares an equal superposition of all message pairs. The flags start in `000`.

## Oracle: combine three constraints

The oracle marks pairs where all of these conditions hold:

| Condition | Meaning |
| --- | --- |
| A matches `1xx0` | A starts with `1` and ends with `0`. |
| B matches `x0x1` | B's second bit is `0` and its last bit is `1`. |
| A equals transformed B | Shift B cyclically left by one, then swap its first two qubits. |

In a pattern, `x` accepts either bit value. Two flags record the pattern matches. The third compares A with the qubits of B in the order produced by the shift and swap.

```python
reordered_b = [message_b[2], message_b[1], message_b[3], message_b[0]]
flag_equal.flipIf(message_a, where=reordered_b)
```

The reordered list contains references to the original qubits of B. Creating it adds zero circuit gates. `flag_equal.phaseIf([flag_a, flag_b])` reverses the phase only when all three flags are `1`.

## Restore and repeat

The oracle reverses the three flag computations, returning the flags to `000` and preserving the phase marking.

The diffuser applies `mix()` and `flip()` to all eight search qubits, then a controlled phase, followed by `flip()` and `mix()`. The constraints mark exactly one of 256 pairs. With `ITERATIONS = 12`, the circuit reaches the first amplification peak, with an ideal success probability of about 99.995%.

## Run with Qitker's statevector backend

Install Qitker from the checkout and install Matplotlib for the plot. From the repository root, run:

```powershell
python -B -X utf8 -m Examples.EX3_advanced_grover
```

The diffuser's phase gate has seven controls, so the example uses Qitker's statevector backend. The script takes 2,048 shots with `vault.measure(SHOTS, backend="statevector")`.

## Read the output

The measurement result returns bitstrings in allocation order, `AAAABBBB`, and excludes the three flag qubits. The script prints a text circuit diagram and the most frequent pair, expected to be A = `1010` and B = `0011`. It also shows the shot counts in a Matplotlib histogram.

## Try it

Change `ITERATIONS` and compare the histogram. More Grover iterations do not always improve success: amplification can overshoot. Change `SHOTS` to compare sampling fluctuations.
