#==============================================
#        Fibonacci Anyons Quantum DSL
#==============================================
#creator: Nitay Bahliker
#Date: 29/09/2026
#Rule: Independent researcher

"""Solve a partially filled 3x3 Sudoku with Qitker and hybrid QAOA.

Fixed cells stay classical; each unknown uses a two-qubit qreg with
01 -> 1, 10 -> 2, 11 -> 3. Penalize 00 and every equal pair in a row or
column. ITERATIONS sets the number of QAOA layers sharing gamma and beta.
COBYLA minimizes the exact expected number of violations using Qitker's
statevector backend. A final sampled run ranks the TOP_RESULTS boards by
measurement frequency.
"""

import math
from itertools import combinations

import numpy as np
from scipy.optimize import minimize

from qitker import circuit, qubit, qreg


BOARD_TEMPLATE = [
    [1, None, None],
    [None, 2, None],
    [None, None, 3],
]

ITERATIONS = 5  # QAOA layers per circuit, during optimization and final sampling.
TOP_RESULTS = 3  # Number of most frequent measurement outcomes to print as boards.

def applyPenalty(cell, other, marker, gamma):
    """Apply a relative phase exp(i * gamma) when cell equals other.

    other may be a register or an integer. The marker must start in |0>
    and remains there; controlled RZ(-2 * gamma) supplies the phase.
    """

    marker.rzIf(cell == other, angle=-2 * gamma)


def applyConstraint(cell1, cell2, marker, gamma):
    """Penalize quantum equality or reject conflicting fixed clues."""
    if isinstance(cell1, qreg):
        applyPenalty(cell1, cell2, marker, gamma)
    elif isinstance(cell2, qreg):
        applyPenalty(cell2, cell1, marker, gamma)
    elif cell1 == cell2:
        raise ValueError("invalid Sudoku: equal fixed values share a row or column")


def mixer(quantumCells, beta):
    """Apply RX to both qubits of each unknown cell."""
    for cell in quantumCells:
        cell.rx(beta)


def costLayer(cells, quantumCells, marker, gamma):
    """Penalize invalid encodings, then equal pairs in rows and columns."""
    for cell in quantumCells:
        applyPenalty(cell, 0, marker, gamma)

    for line in [*cells, *zip(*cells)]:
        for cell1, cell2 in combinations(line, 2):
            applyConstraint(cell1, cell2, marker, gamma)


def buildCircuit(gamma, beta):
    """Build ITERATIONS QAOA layers with shared gamma and beta."""
    if isinstance(ITERATIONS, bool) or not isinstance(ITERATIONS, int) or ITERATIONS < 1:
        raise ValueError("ITERATIONS must be a positive integer")
    sudoku = circuit()
    cells = [
        [value if value is not None else qreg(sudoku, size=2) for value in row]
        for row in BOARD_TEMPLATE
    ]
    marker = qubit(sudoku, measured=False)

    quantumCells = [
        cell for row in cells for cell in row if isinstance(cell, qreg)
    ]

    for cell in quantumCells:
        cell.superPosition()

    for _ in range(ITERATIONS):
        costLayer(cells, quantumCells, marker, gamma)
        mixer(quantumCells, beta)

    return sudoku


def decodeBoard(bitstring):
    """Decode Qitker-ordered bit pairs into unknown cells in row order."""
    measuredValues = iter(
        int(bitstring[index:index + 2], 2)
        for index in range(0, len(bitstring), 2)
    )
    return [
        [value if value is not None else next(measuredValues) for value in row]
        for row in BOARD_TEMPLATE
    ]


def countViolations(bitstring):
    """Count zeros and equal pairs; three equal values contribute three pairs."""
    grid = decodeBoard(bitstring)
    invalid = sum(value == 0 for row in grid for value in row)
    duplicates = sum(
        a == b
        for line in [*grid, *zip(*grid)]
        for a, b in combinations(line, 2)
    )
    return invalid + duplicates


def costFunction(params, violations):
    """Return the exact mean violations for the given circuit angles."""
    gamma, beta = params
    sudoku = buildCircuit(gamma, beta)
    state = sudoku.execute(backend="statevector")
    # Each row fixes the board bits. Its two columns hold the final marker bit.
    probabilities = np.sum(np.abs(state.reshape(-1, 2)) ** 2, axis=1)
    averageViolations = float(probabilities @ violations)
    successProbability = probabilities[violations == 0].sum()
    print(
        f"gamma={gamma:.4f}, beta={beta:.4f}, "
        f"cost={averageViolations:.4f}, success={successProbability:.4f}"
    )
    return averageViolations


def optimize():
    """Optimize the two shared angles with at most 50 COBYLA evaluations."""
    boardBits = 2 * sum(value is None for row in BOARD_TEMPLATE for value in row)
    # Match statevector row order and score each encoded board once.
    violations = np.array([
        countViolations(format(index, f"0{boardBits}b"))
        for index in range(1 << boardBits)
    ])
    result = minimize(
        costFunction,
        x0=[math.pi / 2, math.pi / 4],
        args=(violations,),
        method="COBYLA",
        bounds=[(0, 2 * math.pi), (0, math.pi)],
        options={"maxiter": 50},
    )
    return result.x


def printBoards(counts, limit):
    """Reconstruct the most frequent outcomes; report validity for each board."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("The number of displayed results must be a positive integer")
    topResults = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:limit]
    totalShots = sum(counts.values())
    for rank, (bitstring, count) in enumerate(topResults, start=1):
        board = decodeBoard(bitstring)
        violations = countViolations(bitstring)
        status = "valid solution" if violations == 0 else f"{violations} violations"
        print(f"\nResult {rank}: {count} shots ({count / totalShots:.2%}) - {status}")
        border = "+" + "---+" * len(board[0])
        print(border)
        for row in board:
            print("| " + " | ".join(str(value) for value in row) + " |")
            print(border)


def main():
    """Optimize gamma and beta, print the top sampled boards, and report the observed valid-board fraction."""

    bestGamma, bestBeta = optimize()
    print(f"\nBest gamma: {bestGamma}")
    print(f"Best beta: {bestBeta}")
    sudoku = buildCircuit(bestGamma, bestBeta)
    counts = sudoku.measure(16000, backend="statevector").getCounts()
    printBoards(counts, TOP_RESULTS)
    validShots = sum(count for bits, count in counts.items() if countViolations(bits) == 0)
    successProbability = validShots / sum(counts.values())
    print(f"Final success probability: {successProbability:.2%}")


if __name__ == "__main__":
    main()
