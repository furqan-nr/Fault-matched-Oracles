# Unreleased

Added
- `fourth_revision_study/`: fuzzer, upstream tests of the time, five input sets, wrong circuits at large width, seven real
  tket fixes, second judge. `fifth_revision_study/`: two analyses of these rows. Each folder has a `check_results.py`.
- `confirmatory_study/results/set_B/python_rerun/`: the 38 Python mutants on a clean build. All results are the same
  (`NOTES_B_after.md`).

Changed
- `third_revision_study/check_results.py` and `test_suite/analyse4.py`: they run on Windows too, and the counts of the
  mutants are checked against the rows. No row or result changed.

# Release 1.9.0 (2026-12-25, DOI 10.5281/zenodo.25625970)

Added
- `confirmatory_study/results/`: all rows, scripts and results of the confirmatory study. The registered claim is not
  confirmed. By the registered rule the decision is "Narrowed" (`RESULTS.md`).
- A correction: `lists/conftest_phase.py` did not fully compare up to phase. The file is unchanged,
  `results/set_B/conftest_phase2.py` replaces it, and the affected mutants were run again.

# Release 1.8.0 (2026-12-24, DOI 10.5281/zenodo.25587099)

Added
- `confirmatory_study/lists/`: the full list of real faults with every exclusion, the list of mutant candidates, and the
  builds and calls of the confirmatory study. No results. The registration and the frozen files are unchanged.

# Release 1.7.0 (2026-12-23, DOI 10.5281/zenodo.25577340)

Added
- `confirmatory_study/`: registration of a confirmatory study and its frozen test circuits and comparison, with hashes.
  No results. Nothing else changed.

# Release 1.6.0 (2026-12-22, DOI 10.5281/zenodo.25531961)

Added
- `third_revision_study/`: protocols, scripts and raw results of the last revision of the extended article,
  and `check_results.py` (recomputes the main results from the stored rows).

Changed
- `results/v2/account{1,2,3}/machine.json`: the values of `KAGGLE_DATA_PROXY_TOKEN` and `KAGGLE_USER_SECRETS_TOKEN`,
  two values of the notebook session, are replaced by a note. No other field changed and no result uses them.
  `kaggle/make_notebooks.py` and the three notebooks no longer record such variables.
- README, REPRODUCE, CITATION and `ERRATUM_v1.2.1.md` describe the extended article.

Removed
- The scripts that draw the figures of the articles, and the drawn figures (`scripts/make_figures.py`, `figures/`,
  `release_campaign/figures.py`, `draw.py` and `figures/`). They reproduce no result. The data behind them stay.

Known limits of earlier files
- `second_revision_study/strict_qcec.py` accepts circuits with symbolic parameters even when the stored phase is wrong.
  Use `third_revision_study/strict_check/strict_safe.py`. No reported result is affected.
- The probe of release 1.4.0 (two product states) misses a phase inversion on one basis state in about 12% of
  cases at 20 qubits. All studies that used it were repeated with the revised pair, and no verdict changed.

Release 1.5.0 was not published on its own. Its content is part of this release.

# Release 1.5.0 (2026-12-21)

Added
- `second_revision_study/`: second-revision study (frozen strict search on 2.0.0, 2.1.2, 2.2.0, 2.4.2,
  2.5.2, 2.6.3 and the development branch at 5714156, single passes, synthesis plugins, four checks, strict
  equivalence checking and its agreement, scaling, 64-qubit circuits, fault injection into the upstream
  transpiler tests), with its environment description.
- `kaggle/r2/`: Kaggle notebooks (Account 1-3) and the driver `r2run.py` that rerun the study.
- `results/r2_kaggle/`: rerun outputs, logs, package lists and `COMPARISON.md` per account.

# Release 1.4.0 (2026-12-21, DOI 10.5281/zenodo.25476714)

Added
- `release_campaign/`: release campaign on 23 Qiskit 2.x releases (scripts, frozen protocol with hashes, raw
  per-stage results, summary), replay of historical fault triggers per release, injected-change matrix,
  sign-fault reach and Hadamard-test study, sampled-mode test, cost on 2.4.2, pytket study, figure scripts,
  and the environment description (`release_campaign/environment/`).

# Release 1.3.0 (2026-12-19, DOI 10.5281/zenodo.25418668)

Added
- `kaggle/`: three self-contained Kaggle notebooks (Account 1-3) and the shared harness `fmo2.py`.
- `results/v2/account{1,2,3}/`: raw JSONL rows, logs, machine descriptions (`machine.json`), package
  lists per environment, run index, for:
  - a second-generator release campaign on all 23 Qiskit 2.x releases (49,680 compilations),
  - 14 injected change classes x 15 checks on Qiskit 2.6.3 with MQT QCEC 3.12 (`mutations.jsonl.gz`),
  - #16201 trigger traces, phase-probe counterexamples, repeatability runs, cost versus width,
  - PR #14730 rebuilt from source (bug 056c6413, fix d33ef533).
- `analysis/v2/`: analysis scripts, the in-process repeatability reproducer (Qiskit issue #17859),
  pass-level localisation (first divergent pass: VF2Layout), reference and upstream-fix checks.
- `ERRATUM_v1.2.1.md`.
