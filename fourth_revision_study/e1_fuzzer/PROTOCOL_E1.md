# E-1: programs of a published fuzzer, judged by several checks
Written before the run. Pilot: 2,400 programs were generated and six were read, no program was compiled or judged.

Question: how does a phase-aware check compare with the acceptance rule of an established tool on the tool's own programs?
Tool: QuteFuzz, commit b53c2c3a8967690bf7edea97e5916f1f826f2923, `./gen -n 2400 -q`. The generator has no seed, so all programs are archived.
MorphQ and IterTestQ were not reachable under the repository names we tried.
Programs: in file-number order, the first 1,000 that (1) contain no control flow, because the unitary contract, the probe and QCEC do not cover it,
(2) build in all five releases, and (3) do not ask for CXCancellation, which Qiskit 2.x no longer has. Counts of skipped programs are reported.
Releases: 2.0.0, 2.2.0, 2.4.2, 2.5.2, 2.6.3.
Compilations: exactly those the program asks for on its last line (levels 0-3 for AerSimulator; levels 0-3 on a GenericBackendV2 with a random map;
or one named pass). The map and the backend seed (1234) follow the helper file of the tool. seed_transpiler and the map seed are fixed per program.
Reference budget: the same number of programs from our family generator (nine static families without free symbols, two or more qubits), each given the last line
of the QuteFuzz program with the same index.
Checks on each compilation, compiled without measurement:
 tool-native: the tool's own rule on its own measured compilation (KS p-value below 1e-4, the "e-" rule of the paper; or |<a|b>| not within 1e-8 of 1);
 tool-same: the same rule applied to the compilation that the other checks see, read through the record;
 output: equality up to phase; strict: equality with phase (independent simulator, frozen tolerances 1e-8 and 1e-6 rad);
 probe (epsilon 1e-9, delta 1e-7, seed derived from the case); strict QCEC (guarded, 20 s).
Reference verdict: the strict comparison of the independent simulator. Verdicts are grouped into phase, operator, record.
Triage: a rejection is attributed to the first pass that changes the operator, and to an upstream fix if the parent build shows it and the fix build does not.
Documented exceptions (HoareOptimizer assumes |0>, CollectCliffords drops the phase, a single pass that attaches no record) are listed apart, not counted as faults.
Reported: circuits and compilations with a fault, recognised by each check, false alarms on accepted cases, errors, median time. Unit: program. Wilson 95% intervals.
No tolerance or rule is changed after the run. One retry only for an infrastructure failure.
