# Task 11 protocol: tolerance against phase, and other faults (written before the run)
Code under test: Qiskit development commit 5714156acd14b1db5c42fbff9f9a2cd1e2bec07f, built from source, and its own tests. For each pass only its dedicated test file (as in primary.py).
Part 1, four arms, faults none and phase (0.3 rad). Operator.equiv is
 A original; B phase-sensitive, tolerances of the caller or the library default (rtol 1e-5, atol 1e-8); C phase-insensitive, atol 1e-6, rtol 0; D phase-sensitive, atol 1e-6, rtol 0 (the archived repair).
 qargs of the other operand are kept as the library does. Outcome: tests that miss the phase fault in A and notice it in B, C, D; tests that break without a fault in each arm.
 Attribution: phase effect = B against A; tolerance effect = C against A.
Part 2, arm A, further faults: phase 1e-3 and pi; gate RX(0.3) at the front instead of the end; an extra X at the end; the last gate removed; and conditional versions of the phase 0.3
 and RX(0.3) faults that fire on about one changed output in four (SHA-1 of the output's gate list, first byte < 64).
Eligible observation: the test passes without a fault in arm A and the pass changed the instruction list at least once in it (hits > 0). A matched observation also has hits > 0 under the injected fault.
For the conditional faults the denominator is all eligible observations and, separately, those in which the fault fired.
SubstitutePi4Rotations is run in Part 1 only and reported apart. Every pass counts once per test; equal-weight means per pass are reported too. No pass is dropped after the run.
Archived results (Python 3.11) are compared with arm A/none, phase, gate; differences are listed.
