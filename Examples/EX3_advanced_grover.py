#==============================================
#        Fibonacci Anyons Quantum DSL 
#==============================================
#creator: Nitay Bahliker
#Date: 29/09/2026
#Rule: Independent researcher
#
#

"""Demonstrate Grover search with register patterns and equality, on Qitker's statevector backend."""



from qitker import circuit, qreg

import matplotlib.pyplot as plt


ITERATIONS = 12
SHOTS = 2048


def oracle(message_a, message_b, flags):
    """Phase-mark message pairs satisfying all three constraints.

    A must match "1xx0", B must match "x0x1", and A must equal B after
    a cyclic left shift by one and a swap of its first two qubits.
    The flags must start in |000> and return to |000> after marking.
    """

    flag_a, flag_b, flag_equal = flags[:]

    # Compare A with B in the order produced by the shift and swap.
    reordered_b = [message_b[2], message_b[1], message_b[3], message_b[0]]

    flag_a.flipIf(message_a, where="1xx0")
    flag_b.flipIf(message_b, where="x0x1")
    flag_equal.flipIf(message_a, where=reordered_b)
    flag_equal.phaseIf([flag_a, flag_b])

    # Uncompute the flags in reverse order.
    flag_equal.flipIf(message_a, where=reordered_b)
    flag_b.flipIf(message_b, where="x0x1")
    flag_a.flipIf(message_a, where="1xx0")


def diffuser(search):
    """Apply Grover's diffusion operator to the combined search qubits."""
    for current_qubit in search:
        current_qubit.mix()
        current_qubit.flip()

    search[-1].phaseIf(search[:-1])

    for current_qubit in search:
        current_qubit.flip()
        current_qubit.mix()


def build_circuit():
    """Return a Qitker circuit with two four-qubit messages, three flags, and ITERATIONS Grover iterations."""

    vault = circuit()

    message_a = qreg(vault, size=4)
    message_b = qreg(vault, size=4)
    flags = qreg(vault, size=3, measured=False)

    # Prepare all 256 pairs of messages.
    message_a.mix()
    message_b.mix()

    search = message_a[:] + message_b[:]

    for _ in range(ITERATIONS):
        vault.barrier()
        oracle(message_a, message_b, flags)
        vault.barrier()
        diffuser(search)

    return vault


def main():
    """Sample the circuit and display the most frequent pair and measurement counts."""
    vault = build_circuit()
    result = vault.measure(SHOTS, backend="statevector")
    counts = result.getCounts()
    best_pair = result.getOutcome()

    vault.draw()
    print(f"A = {best_pair[:4]}")
    print(f"B = {best_pair[4:]}")
    print(f"Measured {best_pair} in {counts[best_pair]}/{SHOTS} shots")

    outcomes = sorted(counts)
    plt.bar(outcomes, [counts[outcome] for outcome in outcomes])
    plt.xlabel("Measured pair (AAAABBBB)")
    plt.ylabel("Shots")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
