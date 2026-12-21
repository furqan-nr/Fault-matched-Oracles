# Protocol of the bug search (written after pilots on seeds 900000-900029, before any campaign seed was run)

Goal: find faults in the newest release (Qiskit 2.6.3) and in the development branch (commit 5714156ac, 17 December 2026).

1. Circuits: `gen.py`, eleven families (mixed, cliff, diag, clifft, runs, unitary, ctrl, annot, blocks, param, dyn), 1-8 qubits.
   Pipelines: seeds 0-399 per family (4,400 circuits). Single passes: seeds 0-99 per family (1,100 circuits).
2. Pipelines: six random configurations per circuit (level, seed, basis, topology or heterogeneous target, methods), `qubits_initially_zero=False`.
   Single passes: every entry of `passes.py`.
3. Judge: `indep.py`, which does not use qiskit.quantum_info. Static circuits: two random product inputs, overlap 1 within 1e-8, phase 0 within 1e-6 rad.
   Circuits with measurement, reset or control flow: distribution of all classical bits and conditional density matrices within 1e-8, so a global phase is not judged there.
4. Verdicts: semantic, phase, classical, quantum, error (exception or 20 s limit). `cut` runs (loops over 40 rounds) are not judged.
5. Triage of each distinct (pass or configuration, verdict) group: reduce to the smallest circuit by deletion; confirm by hand-computed matrices;
   locate the pass; check documentation (is the behaviour intended?); check the issue tracker and git log (is it known or fixed?).
   A group counts as a NEW fault only if the behaviour is not documented and no issue or commit describes it as of 18 December 2026.
6. Reported whatever the outcome: number of compilations, every group, and groups that turn out to be intended, known or harness errors.
7. Historical reach: the same pipeline generator, seeds 0-99, on releases 2.0.0, 2.1.2, 2.2.0, 2.4.2, 2.5.2 and 2.6.3.
Pilot findings already seen when this was written: Optimize1qGates (phase) and OptimizeSwapBeforeMeasure (removes swaps that no measurement follows).
