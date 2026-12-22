# Third-revision study (release 1.6.0)

Protocols, scripts and raw results of the last revision of the extended article. Nothing here replaces a
file of an earlier release. Archived rows, frozen protocols and hash lists were read and not changed.

## Check the results without compiling anything

    pip install qiskit==2.6.3 numpy scipy
    python third_revision_study/check_results.py

This recomputes the main results from the stored rows and compares them with the stored results. It takes a few minutes on a laptop. Expected last line: `all results reproduced`.

## Studies

| Folder | Question | Protocol | Main results |
|---|---|---|---|
| `probe/` | Which errors does the layout-and-phase probe miss in finite precision? Do earlier verdicts change with the revised pair of states? | `PROTOCOL_t04.md`, `PROTOCOL_t04_amend1.md`, `PROTOCOL_t04_v3.md` | `partA.json`, `partBC*.jsonl`, `partD.jsonl`, `rc_v3_out.tar.gz`, `probe_v3_changed_verdicts.csv` (empty: no change) |
| `operator_deviations/` | What causes the 40 operator deviations of release 2.0.0? | `PROTOCOL_t05.md` | `triage_40_semantic_rows_2.0.0.csv`, `origin_all.txt`, `replay_all.txt` |
| `thresholds/` | Rates under the frozen, amended and swept tolerances; correct circuits built by hand | `PROTOCOL_t06.md`, `PROTOCOL_valid.md` | `fam_<release>.jsonl`, `rest_2.6.3.jsonl`, `family_rates_frozen_amended_sweep.csv`, `measure_<release>.json`, `valid.jsonl` |
| `fault_builds/` | Does the parent commit show the fault and the fix not? | `PROTOCOL_t08.md` | `builds.txt` (commits), `signfault_17163_*.json`, `small_*.txt`, `cc_*.txt`, `14603_parent_fix.txt` |
| `qcec/` | QCEC on dirty ancillas and full outcome counts | none | `race.jsonl`, `table_S5_full_outcomes.csv`, `table_Fig2_full_outcomes.csv` |
| `strict_check/` | Correctness, supported inputs and cost of the strict check; second strict reference | `PROTOCOL_t10.md` | `partABC.txt`, `partD.jsonl`, `partE.jsonl`, `task10_cost.csv`, `mem.txt` |
| `test_suite/` | Four arms of comparison and other injected faults in the upstream tests | `PROTOCOL_t11.md` | `res4.tar.gz`, `analysis.txt`, `task11_per_pass.csv` |
| `repeatability/` | First pass that differs between repeated calls | `PROTOCOL_t12.md` | `A_<release>.json`, `B.txt`, `B_main.txt` |
| `theory/` | The layout identity on 616 pairs of permutations per release | none | `prop5.txt` |
| `contracts/` | Small examples for the contract of single passes | none | (printed) |

## Use the strict check

`strict_check/strict_safe.py` is the entry point to use. It reports circuits outside its scope (symbolic
parameters, measurement, reset, control flow, gates without a definition) as `unsupported`.
`../second_revision_study/strict_qcec.py`, the version of release 1.5.0, accepts such a circuit even when its
stored phase is wrong. No reported result used a circuit of that kind.

## Run a study again

- `QK_ENVS`: a folder with one Python environment per release, `<QK_ENVS>/<release>/bin/python`. The versions
  used are in `environment/releases_example_2.6.3.txt` (Python 3.12.3); only the Qiskit version differs.
- `QK_BUILDS`: a folder with the source builds `e_<PR>_parent`, `e_<PR>_fix` and `e_suite`. The commits are in
  `fault_builds/builds.txt`. The packages of the test-suite build are in `environment/test_suite.txt`. Use pytest 8:
  pytest 9 counts a test with a failed subtest as passed, which this study would misread.
- Unpack `test_suite/res4.tar.gz` in `test_suite/` and `probe/rc_v3_out.tar.gz` in `probe/` before running an
  analysis script there by hand.

Then, for example:

    QK_ENVS=... bash thresholds/runall.sh
    QK_ENVS=... bash probe/runall_v3.sh
    QK_BUILDS=... bash test_suite/run.sh

## Status of the protocols

- Each protocol was written and hashed before the run it covers. `PROTOCOLS.sha256` lists the hashes in order,
  with times. This is not a registration with a third party.
- `dd_trace.py` appears twice in that list, because a call was corrected after debugging on seeds 5990-5991.
  Only the second version was used and is kept.
- The scripts originally held absolute paths. They now find the repository from their own location. The scripts whose
  hashes are listed are also kept byte for byte in `hashed_originals/`.
- "Task", "decision" and "review" in protocols and comments refer to the internal revision plan of the authors.
  They do not refer to a journal review.
- `test_suite/discarded_runs.tar.gz` holds two discarded runs (pytest 9, and missing test dependencies). They are
  kept for the record and enter no result. See `test_suite/NOTE_environment.txt`.
