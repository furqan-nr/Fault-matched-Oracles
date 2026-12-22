# Erratum for release v1.2.1 (DOI 10.5281/zenodo.23279100)

Release 1.3.0 corrects the following statements in the v1.2.1 documentation and results. Each item
points to the evidence in this repository.

1. **Contract checker clause K2.** In Qiskit 2.x, `TranspileLayout.final_index_layout()` is computed
   from the initial layout and the routing permutation, so K2 (`final == routing o initial`) cannot
   fire on compilations without ancillas unless an accessor itself is altered. The 36/36 detections in
   `results/contract_mutant_eval.json` therefore exercise the checker's code, not compiler faults.
   Across 49,680 compilations on 23 releases K1 and K2 never fired
   (`results/v2/account*/campaign/*/campaign.jsonl`, fields `C07`-`C09`).
2. **Sampled phase mode (13-22 qubits).** Five computational-basis probes cannot separate a global
   phase from a diagonal error. A single-entry diagonal error was missed in 29,998 of 30,000 draws at
   13-22 qubits (`results/v2/account1/probe/`). The sampled mode should not be used.
3. **#16201 release trigger** (`results/retro_detect/20260703T235635Z/pr16201`) never reaches the
   fault: its input-relative phase is below 3e-15 on all 23 Qiskit 2.x releases
   (`results/v2/account*/trace16201/`).
4. **#14730** was marked BLOCKED. Rebuilt from source (bug 056c6413, fix d33ef533) and compiled on
   noisy `GenericBackendV2` targets, 28 of 240 configurations return more than one circuit over ten
   hash seeds before the fix and 0 after (`results/v2/account3/source14730/`).
5. **"Faults lived only between releases"** (`data/mining_validation/RETRO_DETECT_NOTES.md`) is
   unsound: it dates the fix, not the defect. For example the two-qubit synthesis sign error is
   present in released wheels 2.5.0-2.5.2 (`results/v2/account1/campaign/`).

Added in release 1.6.0:

6. **"Invisible to output equivalence" holds for seven of the nine faults, not for all nine.** With the trigger used for
   MR-1, output equivalence rejects #14919 on releases 2.0.0-2.1.1. With two permutation gates in a row it also
   rejects #14603 on 2.0.0-2.0.2 (`release_campaign/replay_releases.json`,
   `third_revision_study/fault_builds/14603_parent_fix.txt`).
7. **MR-1** is valid only when the initial layout is the identity. The released code did not test this.
