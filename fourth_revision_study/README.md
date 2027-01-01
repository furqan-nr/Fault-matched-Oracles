# Fourth revision study (versions 19 and 20 of the article, 23 December 2026)

| Folder | Question | Main files |
|---|---|---|
| e1_fuzzer | QuteFuzz programs under its own rule and under strict checks | `programs.py`, `e1.py`, `classify.py`, `attribute.py`, `rows_*.jsonl`, `summary.json` |
| e2_wrong_at_width | strict QCEC on wrong circuits, 8 to 96 qubits; false acceptance | `e2.py`, `e2b.py`, `e2*.jsonl`, `summary_*.json` |
| e3_old_suite | upstream tests of the time on parent and fix of five faults | `e3plug.py`, `e3.py`, `res/`, `summary.json` |
| e4_tket_real_faults | seven real tket fixes | `e4.py`, `e4.jsonl`, `README.md` |
| e5_audit | second judge on 600 archived cases | `judge2.py`, `sample.py`, `compare.py`, `cmp.jsonl` |
| e7_inputs_and_check | five faults on parent and fix: five input sets, comparison with and without phase | `circuits.py`, `e7.py`, `analyse.py`, `res/`, `summary.json` |
| statistics | spread of the test-suite result by whole passes | `cluster.py`, `cluster.txt` |

`PROTOCOLS.sha256` holds the hashes and times of the protocols. Each `NOTES.md` lists what happened during a run, retries included.
`python check_results.py` recomputes the summaries from the rows (needs numpy). It compiles nothing.

To run a study again: `FMO_ROOT` is the folder above this one, `QK_ENVS` holds one Python environment per Qiskit release with qiskit-aer, mqt.qcec 3.12.0,
z3-solver, scipy and matplotlib (`environment.txt`), `TKET_ENVS` one per pytket version. E-3 and E-7 need source builds of the parent and fix commits
(listed in ../third_revision_study/fault_builds/builds.txt and `e3_old_suite/builds_15943.txt`) and the `test` folder of both commits.
The QuteFuzz programs and its helper file are redistributed under the MIT licence of that project (`e1_fuzzer/tool/`).
