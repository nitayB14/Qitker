# Qitker: Project Overview

## Origin and motivation

Over the past two years, I have studied quantum computing and often found it difficult to connect an algorithm's ideas with its implementation in code. Managing qubit indices inside a circuit made it harder to follow the meaning of each operation. In one project, a single incorrect qubit index was enough to make the entire algorithm produce the wrong result. That experience helped motivate Qitker.

## What is Qitker?

Qitker is a Python library for building quantum circuits while reducing the need to manage qubit indices manually. Its interface centers on `circuit`, `qubit`, and `qreg`, allowing users to express operations and relationships directly through qubit and register objects.

Alongside this interface, the project explores computation with Fibonacci anyons. Users describe an algorithm at the qubit level and can run the same recorded circuit locally with physical braids or ideal gate matrices. They can also export the circuit to Qiskit.

## From algorithm to execution

Qitker records gates, targets, and controls when building a circuit. The choice of execution path determines how those operations are applied.

| Path | What it simulates | Results |
| --- | --- | --- |
| Qitker anyonic backend | Stored braid sequences acting on fusion states | Measurement results, output-state fidelity, and leakage probability |
| Qitker statevector backend | Ideal gate matrices acting on computational-basis amplitudes | Final state vector and sampled bitstrings |
| Qiskit export | Logical gates, simulated with tools such as Qiskit Aer | Results from the external simulator |

`network.measure()` uses the anyonic backend by default. Use `network.execute(backend="statevector")` for ideal amplitudes or `network.measure(backend="statevector")` for a report with the amplitudes and sampled counts. The backend choice applies to one call.

`network.exportCircuit("qiskit")` returns a Qiskit circuit. The [Qiskit Aer walkthrough](../../API_Reference.md#64-complete-qiskit-aer-example) adds measurement instructions and samples the exported circuit.

## Physical model

Qitker simulates a model of topological quantum computation based on Fibonacci anyons. Information is encoded in their possible fusion outcomes, with the system state expressed in a fusion-tree basis.

An R-move describes the exchange of anyons. F-moves change the fusion basis so that exchanges can be evaluated in the appropriate basis. Together, these operations determine the action of braids on the simulated state.

## Approximation and leakage

A logical gate can be approximated by a sequence of anyon braids. The sequence's action is calculated using F- and R-moves, but it may only approximate the desired gate. Braiding can also move part of the state outside the computational subspace that encodes the qubits; this is called leakage.

The anyonic backend therefore reports both the output state's fidelity relative to the ideal logical result and the probability of leakage.

The research code in `Braids_search/` explores Solovay–Kitaev refinement for single-qubit gates, searches for controlled-gate braids using seed sequences and fidelity measures, and composition of existing gates into sequences with two controls. The anyonic backend runs circuits using previously stored sequences. Research results are separate from capabilities integrated into the runtime.

## Current scope and limitations

Qitker is software for circuit construction and simulation. It does not operate quantum hardware.

- **Stored gates:** The version 1 anyonic backend supports gates with stored braid sequences, including CX, CY, CZ, CS, CT, CCX, CCY, CCZ, CCS, and CCT. The limit of two controls applies to an individual gate, not to the total number of qubits in a circuit.
- **Conditions.** The interface supports equality expressions (`==`) between qubits, between registers, and between a register and a pattern or integer. Other condition operators, such as inequality, ordering comparisons, and general logical combinations, have no dedicated support. An equality expression can generate a gate with more than two controls. The statevector backend can apply that gate locally, and the Qiskit exporter preserves its controls.
- **Rotation angles.** The statevector backend applies RX, RY, and RZ at the supplied angle in radians, including controlled rotations. Qiskit export preserves these angles. Parameterized rotations are outside the scope of the version 1 anyonic backend.

## Documentation map

Start with the [project README](../../README.md) for installation, then follow the examples in order:

| Document | Focus | Execution |
| --- | --- | --- |
| [D1: Bell and GHZ States](D1_Bell_and_GHZ_States.md) | Create entangled states with qubits and registers, then measure them. | Qitker anyonic backend |
| [D2: Simple Grover Search](D2_Simple_Grover.md) | Mark a two-bit target, amplify it, and select a measurement result. | Qitker anyonic backend |
| [D3: Constrained Grover Search](D3_advanced_grover.md) | Combine register patterns and ordered qubit comparisons in a Grover oracle. | Qitker statevector sampling |
| [D4: 3x3 Sudoku with Hybrid QAOA](D4_sudoku3x3.md) | Optimize QAOA angles using the exact expected number of violations, then sample boards. | Qitker statevector backend and SciPy |

## References

- Carnahan, C., Zeuch, D., and Bonesteel, N. E. (2016). *Systematically generated two-qubit anyon braids.*
- Reichardt, B. W. (2012). *Systematic distillation of composite Fibonacci anyons using one mobile quasiparticle.*
- Dawson, C. M., and Nielsen, M. A. (2006). *The Solovay–Kitaev algorithm.*
- Trebst, S., Troyer, M., Wang, Z., and Ludwig, A. W. W. (2008). *A short introduction to Fibonacci anyon models.*
- Pedersen, L. H., Møller, N. M., and Mølmer, K. (2007). *Fidelity of quantum operations.*
- Barenco, A., et al. (1995). *Elementary gates for quantum computation.*
- Bonesteel, N. E., Hormozi, L., Zikos, G., and Simon, S. H. (2005). *Braid Topologies for Quantum Computation.*
- Hormozi, L., Zikos, G., Bonesteel, N. E., and Simon, S. H. (2007). *Topological Quantum Compiling.*
- Nayak, C., Simon, S. H., Stern, A., Freedman, M., and Das Sarma, S. (2008). *Non-Abelian Anyons and Topological Quantum Computation.*
- Amy, M., Maslov, D., Mosca, M., and Roetteler, M. (2013). *A meet-in-the-middle algorithm for fast synthesis of depth-optimal quantum circuits.*
- Xu, H., and Wan, X. (2008). *Constructing Functional Braids for Low-Leakage Topological Quantum Computing.*
- Simon, S. H., Bonesteel, N. E., Freedman, M. H., Petrovic, N., and Hormozi, L. (2006). *Topological Quantum Computing with Only One Mobile Quasiparticle.*
- Wood, C. J., and Gambetta, J. M. (2018). *Quantification and Characterization of Leakage Errors.*
- Bennett, C. H. (1973). *Logical Reversibility of Computation.*
- Grover, L. K. (1996). *A fast quantum mechanical algorithm for database search.*
- Farhi, E., Goldstone, J., and Gutmann, S. (2014). *A Quantum Approximate Optimization Algorithm.*
- Powell, M. J. D. (1994). *A Direct Search Optimization Method That Models the Objective and Constraint Functions by Linear Interpolation.*
