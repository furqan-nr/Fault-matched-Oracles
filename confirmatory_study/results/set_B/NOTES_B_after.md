# Set B: notes after the runs

## After the second run, 25 December 2026, written before the draw was made

- Every survivor of all arms was read in the source (`examined_B.csv`). It leaves the set only if it is shown to be equivalent: for every input the output has the same operator, phase included, up to rounding. All others stay and count as missed.
- Three mutants (B045, B047, B051) make the Solovay-Kitaev search return another, less accurate circuit. The strict and the up-to-phase comparison both report them, no output differs by a phase only, and they are no survivors. They are not phase-affecting and leave the set.
- Draw: the identifiers are sorted, and Python's `random.Random(20261223).sample(ids, 200)` takes 200 of them. The results for all are given beside the draw.
- Detected means that the comparison of the arm reports the mutant within the budget. For the upstream tests and RetroQ (first 100 circuits) there is one budget.

## Check by an author, 25 December 2026, after the numbers of the first draw were known

- Furqan Nasir checked the 61 decisions in `Set_B_check_sheet.xlsx`: 58 agree, 2 disagree (B369, B370), 1 unsure (B051).
- B369 and B370: the general case drops a phase below 1e-12. They stay in the set and count as missed.
- B051: we built the mutant and compared 384 outputs of the Solovay-Kitaev pass with the unchanged code. For converged approximations the phase is right. For the H gate with approximations of depth 1 (overlap 0.71 or less) the sign can differ. It stays in the set and is scored by what each arm reported.
- All three changes add mutants to the set. The set has 299 mutants in place of 296, so the draw was repeated with the same seed and method. The files `*_before_check.*` hold the numbers before.
- The release profile of Qiskit has no overflow checks, so the notes on B145 and B151 do not change the decision.

## Python mutants run again, 25 December 2026

`run_B.py` restores the source after a Rust mutant but does not build it again. A Python mutant that came next was therefore tested with the compiled code of the last Rust mutant. This concerns all 38 Python mutants. The point was raised in the reading of the scripts (action A1). We ran the 38 mutants again on a clean build with the unchanged script (`ONLY` set to these mutants, rows in `python_rerun/`). All 38 gave the same result in every arm: 21 kept, the same tests failing, the same first circuits. No number changes.

The remedy counts a mutant if the strict comparison rejects an output. For two mutants of the draw (B340, B344) the rejected outputs differ by more than a phase. Without them the remedy has 127 of 200 with 100 circuits in place of 129.
