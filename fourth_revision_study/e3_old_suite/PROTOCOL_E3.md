# E-3: would the test suite of the time have exposed the five phase faults?
Written before the run. Faults: #17163, #14956, #16402, #16362, #15943. Builds: parent commit and fix commit of each.
Test files, taken from the parent commit: 17163: synthesis/test_synthesis.py, transpiler/test_unitary_synthesis.py, transpiler/test_consolidate_blocks.py, compiler/test_transpiler.py;
14956 and 16402: transpiler/test_commutative_cancellation.py, compiler/test_transpiler.py; 16362: transpiler/test_basic_swap.py, dagcircuit/test_dagcircuit.py;
15943: transpiler/test_template_matching.py, converters/test_circuit_to_dagdependency.py.
Arms: A original comparison; B Operator.equiv compares with phase at its own tolerance (the arm B of the test-suite study, same plug-in code).
Runs: parent build with old tests, A and B; fix build with old tests, A and B; parent build with the tests of the fix commit, A and B.
"Reached": during the test the faulty component returned an operator that differs from its input by a phase above 1e-6 rad (circuits up to 8 qubits, unitary part only).
Component: TwoQubitBasisDecomposer call and UnitarySynthesis for 17163, the pass itself for the other four.
"Strict comparison would have exposed it": a test passes in arm A on the parent, fails in arm B on the parent, and passes in arm B on the fix.
Tests that fail in B on both builds are reported as clean failures, not as detections. pytest 8.4.2, QISKIT_PARALLEL=FALSE, 40 min limit per file and run.
Plain counts, no interval.
