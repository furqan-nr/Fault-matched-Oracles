# Fault lists and calls of the confirmatory study

This is the addendum that Section 3 of the registration asks for. It is published before the first run. No fault of set A and no mutant of set B has been built or run for it.

**Check by a person:** Furqan Nasir (author), together with a colleague who is not an author, 24 December 2026. The open points of that check were then settled from the source code, and #17274 was added on its advice.

## Set A

- `set_A.csv` holds the 23 faults: Qiskit 11, PennyLane 8, Cirq 4, tket 0. Each row gives the component, the commits before and after the fix, and the call.
- `set_A_excluded.csv` holds the 310 other commits that the screens found, each with its reason.
- `screen_setA.py` lists every merged commit in the window that changes source code, speaks of a repair, and names a global phase in its description, release note or tests. `screen_setA_second.py` adds commits that use other words for a phase or change a source line about one. `issues.py` searches the four issue trackers. `build_set_A.py` applies the decisions.
- The mining corpus, QuSema and Table S31 add no fault in the window that the screens miss. The paper on Irene gives no issue or pull request numbers, so its bugs could not be matched.
- In doubt a fault was included. This holds for #17746, where the operator is changed in place, and for #17274, where only the base gate lacks a global phase.
- The column `difference_expected_from_reading` was filled from the source code before any run. It says yes for 10 of the 23. The other 13 sit in components that take no circuit, return approximations, or need inputs that the frozen circuits do not contain. All 23 count for the decision.
- The fix of PennyLane #10695 reached the main branch with #10725, so its two builds also differ in other files.

## Set B

- `set_B_candidates.csv` lists the 482 candidates (38, 112 and 332). They were listed, not built. `build_set_B.py` writes the file.
- `calls_B.py` fixes how each of the 39 mutated files is reached and names its upstream tests. `set_B_calls.csv` is the same in short form. Eleven files with 83 candidates belong to components that take neither a circuit nor the operator of one. Phase-affecting mutants in them count as missed.
- `smoke_B.py` tried the calls on the code without mutants, with 40 circuits that belong to no study. The output is in `smoke_B_2.7.0.dev0.txt`.
- A circuit exposes a mutant only if the strict comparison accepts the output of the code without the mutant and rejects that of the mutant. This matters for SolovayKitaev, which approximates, and for Optimize1qGates, which has the known open fault #17797.
- `conftest_phase.py` runs the upstream tests strictly or up to phase. Up to phase, tests with an assertion that reads the attribute `global_phase` are left out. In both readings, tests that already fail without a mutant are ignored.
