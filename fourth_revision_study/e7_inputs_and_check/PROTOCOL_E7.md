# E-7: inputs and comparison, separately and together
Written before any run on a parent or fix build. Pilot: 12 circuits per arm on the released Qiskit 2.6.3 wheel, where all five faults are fixed, to test the script. All were accepted. No faulty build had been run on these circuits.

Question. E-3 found that the old upstream tests expose none of the five phase faults, with or without a comparison that reads the phase. The article then recommends other inputs together with a phase-aware comparison. Would that have exposed the faults on the commit just before each fix?

Design. Two factors on the same compilations.
Comparison: `Operator.equiv` (up to phase, the usual one) and `Operator ==` (with phase), as a unit test would write them, on `Operator.from_circuit` of the output. The independent simulator (indep.py, frozen tolerances 1e-8 and 1e-6 rad) judges every case again.
Inputs, 500 circuits per arm:
 R0 `qiskit.circuit.random.random_circuit`, 2 to 5 qubits, depth 10, gates on up to 3 qubits, seeds 70000 to 70499, input phase 0;
 R1 the same circuits, input phase uniform in (0.1, 2*pi-0.1);
 R2 as R1, every angle rounded to a multiple of pi/4;
 F0 the first 500 QuteFuzz programs of E-1, unchanged; F1 the same programs with the phase of R1.
Units: parent and fix build of #17163, #14956, #16402, #16362 and #15943. Component: `transpile` at level 2 to cx, rz, sx, x for #17163; CommutativeCancellation, BasicSwap on a line, and TemplateOptimization alone for the others.
Circuits are drawn once and stored, so all builds read the same ones.

Reported per fault, build and arm: circuits rejected by each comparison, errors, and the share of consecutive batches of 20 and of 100 circuits with at least one rejection (25 and 5 batches). A batch stands for one unit test with that many circuits. Median time per circuit.
A fault counts as exposed by an arm if at least one circuit is rejected on the parent and none of the rejected circuits is rejected on the fix for the same reason. Every rejection on a fix build is examined and reported.

Limits stated in advance. R1 and R2 follow our recommendation, which was drawn from these same five faults, so they test whether the advice works on its own examples and not on unseen faults. R0 and F0 were not written with any fault in mind. F0 programs come from a tool whose programs reached some of these faults in E-1.
All arms are reported whatever the outcome. No arm, seed or tolerance is changed after the run. Time limit 60 s per circuit; one repeat only for an infrastructure failure.
