# Fifth revision study (version 22 of the article, 23 December 2026)

Two analyses of rows that were archived before. Nothing was compiled or run again. Both were done after the results were known, so they are exploratory.

| Folder | Question | Reads |
|---|---|---|
| `joint_batches` | How many of the five phase faults does one batch of circuits expose? (VI-D, Table S33) | `fourth_revision_study/e7_inputs_and_check/res/` |
| `qcec_threshold` | Does the documented acceptance rule of QCEC 3.12.0 predict the accepted wrong circuits? (VI-E, S24) | `fourth_revision_study/e2_wrong_at_width/e2b_ghz.jsonl`, `e2b_0.jsonl` |

`python check_results.py` repeats both. The rule is stated in the QCEC documentation of version 3.12.0 (`docs/equivalence_checking.md` at tag v3.12.0) and came with that version.
