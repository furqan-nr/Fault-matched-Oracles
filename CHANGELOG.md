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
