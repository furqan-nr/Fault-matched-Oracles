# Results of the confirmatory study

The registration is in release 1.7.0, the fault lists and calls are in release 1.8.0. All runs started after release 1.8.0.

**Decision by the registered rule: Narrowed.** Both conditions fail.

| | Set A, 23 real faults | Set B, 200 mutants (95% Wilson interval) |
|---|---|---|
| Frozen remedy, 20 circuits | 9 | 113 (56.5%; 49.6 to 63.2) |
| **Frozen remedy, 100 circuits (primary)** | **9 (39%)** | **129 (64.5%; 57.7 to 70.8)** |
| Frozen remedy, 500 circuits | 10 | 145 (72.5%; 65.9 to 78.2) |
| Same circuits, up to phase, 100 | 0 | 2 |
| RetroQ on the same circuits, 100 | 4 | 2 |
| QuteFuzz programs, strict, 100 | 2 | 85 |
| Upstream tests, unchanged | 0 of the 11 Qiskit faults | 160 |

Registered thresholds: at least 75% of set A, and a lower bound of at least 70% for set B, both with 100 circuits.

## Set A

`python3 set_A/analyse_A.py` computes `result_A.json` from `rows/`. Rules that the registration leaves open are in `NOTES_A.md`, fixed before the first run, with one amendment (`FROZEN_A_amended.sha256`). `NOTES_A_after.md` holds what came later.

## Set B

`python3 analyse_B.py` (run inside `set_B/`) computes `result_B.json` and `set_B_result.csv` from the stored rows.

- 482 candidates were built. 335 pass the upstream tests up to phase. 34 of them are equivalent, 2 are no phase faults, 299 remain, and 200 were drawn with seed 20261223.
- **Correction after the first run.** `lists/conftest_phase.py` of release 1.8.0 did not carry out the registered rule fully: in some assertions the reading "up to phase" still compared phases. This was found after the first counts had been seen. `conftest_phase2.py` corrects it. The rule, the mutants, the inputs and the arms are unchanged. `first_run/` holds the rows before the correction. For the 157 mutants that the first run kept, the arms come from it.
- **Check of the survivors.** The decisions on 61 mutants were prepared from the source with an AI tool and checked by an author after the first result was known. Three of them changed, all against the remedy (`examined_B.csv`). The draw was repeated. Before the check the result was 134 of 200 (`*_before_check.*`).
- `check_equivalence.py` tests the numerical claims behind the decisions. `check_B051.py` compares one mutant with the unchanged code.

The runners (`run_A.py`, `run_B.py`, `go.sh`, `tests_A.sh`, `setup_B.sh`) are stored as they ran. Some hold paths of the machine. `FROZEN_*.sha256` list the files that were fixed before each run. The two analysis scripts were changed later, as the notes say. `RESULTS.sha256` lists all files of this folder.
