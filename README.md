# Fault-matched oracles for output-invisible quantum transpiler faults: reproducibility package

Reproducibility package for **"Matched oracles detect quantum transpiler faults invisible to output-equivalence testing"**
(Nasir, Shah, Alam; arXiv:2609.24230) **and for its revised and extended version** on 23 Qiskit releases.
This is release v1.9.0; see `CHANGELOG.md` and `ERRATUM_v1.2.1.md`. This repository holds the oracle implementations, every
verification and evaluation script, the already-executed evidence each reported number traces to,
and the environment/build protocol needed to rebuild any of it from source.

- **Repository:** https://github.com/furqan-nr/Fault-matched-Oracles
- **Archive (DOI):** [10.5281/zenodo.25625970](https://doi.org/10.5281/zenodo.25625970) (release v1.9.0). Release v1.8.0: [10.5281/zenodo.25587099](https://doi.org/10.5281/zenodo.25587099). Release v1.7.0: [10.5281/zenodo.25577340](https://doi.org/10.5281/zenodo.25577340). Release v1.6.0: [10.5281/zenodo.25531961](https://doi.org/10.5281/zenodo.25531961). Release v1.4.0: [10.5281/zenodo.25476714](https://doi.org/10.5281/zenodo.25476714). Release v1.3.0: [10.5281/zenodo.25418668](https://doi.org/10.5281/zenodo.25418668). Release v1.2.1: [10.5281/zenodo.23279100](https://doi.org/10.5281/zenodo.23279100). The earlier release v1.1.1 is archived as [10.5281/zenodo.23245090](https://doi.org/10.5281/zenodo.23245090).
- **License:** MIT (see `LICENSE`)

This is a **companion, independent artifact** to the empirical prevalence study behind it
("What output-equivalence oracles miss: an empirical study of equivalence-invisible bug fixes in quantum transpilers", preprint
arXiv:2609.13839, repository https://github.com/furqan-nr/quantum-observability). That companion
paper is cited here once, for the invisible-fault rate its mining study measures; none of its own
mining/coding data or scripts are duplicated in this repository, and none of this repository's
oracle code or fault-verification evidence is duplicated in that one.

Quantum compilers such as Qiskit's transpiler are usually checked with an **output-equivalence
oracle**: compare the compiled circuit's execution behaviour against a reference, modulo global
phase. The companion study above shows that check is systematically incomplete: roughly 28% of
merged Qiskit transpiler bug-fixes repair a fault that corrupts layout/permutation metadata, drops
a global phase, or breaks run-to-run determinism while the executed output stays correct — invisible
to an output-equivalence oracle by construction. This repository is the solution side: a family of
**fault-class-matched, layout-aware, width-tiered oracles** — a layout/permutation contract checker
and a contract-level metamorphic relation (MR-1) for the metadata channel, a global-phase tracker
for the phase channel, and a determinism runner for the reproducibility channel — verified from
source on nine real, merged Qiskit transpiler regressions (three per channel), on synthetic mutant
families built to each channel's own invariant, and on native pytket/tket ports of the global-phase tracker and the contract checker (synthetic faults
only).

## Start here (reviewers of the extended article)

    pip install qiskit==2.6.3 numpy scipy
    python third_revision_study/check_results.py      # recomputes the main results from the stored rows

- `release_campaign/`, `kaggle/` with `results/v2/`, `second_revision_study/`, `third_revision_study/`: the studies,
  each with its README or section below, protocols with hashes, and raw rows.
- `third_revision_study/strict_check/strict_safe.py`: the strict equivalence check to use.

The extended article corrects two statements of the earlier version that this README repeats above. Output
equivalence rejects two of the nine faults (#14919, and #14603 with a second trigger), and the main clause of the
contract checker is an identity in Qiskit 2.x. See `ERRATUM_v1.2.1.md`.

## What's inside

- `src/cart/` — the oracle library and the minimal harness the scripts below import. This paper's own
  contribution is `src/cart/oracles/` (`contract_differ.py`, `metamorphic.py`, `global_phase.py`,
  `semantic.py` — the output-equivalence baseline the family is compared against, plus the
  determinism and layout-property helpers) and `src/cart/events/mutations.py` (the mutation operators
  behind the synthetic mutant families). `metrics/curves.py` supplies the effect-size helpers used by the H4 performance check; `events/`, `labels/` and `manifest/` hold the historical-event
  table, the per-event from-source runner and the circuit manifests the scripts import at run time;
  `cli.py` exposes `events` and `historical-run`.
- `scripts/` — every verification and evaluation script behind a reported number, including the
  clean-compilation phase check (`phase_spec_check.py`), and the downstream-use simulations
  (`consequence_demo.py`); see `REPRODUCE.md` for which ones
  you can re-run directly and which need a from-source Qiskit build.
- `expansion/` — the post hoc replication on further faults (build and probe scripts, saved results).
- `harvest/` — the prospective harvest of later fixes: frozen protocol, the mechanical screen and its
  frozen output, probe scripts and saved results.
- `docs/` — the static mapping of the tket real faults to the contract checker.
- `results/` — the already-executed evidence: `results/source_validation/` and the `results/sv-*/`
  directories (from-source build outputs and register/phase/DAG diffs for the nine real faults plus
  three investigated-but-not-promoted candidates), `results/bisect-*/` (every attempted automated
  bisection — none converged, which is why the paper reports these faults as manually source-traced,
  not bisected), `results/phase*/` and `results/analyze-*/` (the H4 performance-regression staged
  protocol), `results/retro_detect/` (the release-wheel breadth study), `results/contract_differ/`
  (the 675-configuration false-positive sweep), and the `*_eval.json` summaries for the mutant
  families, held-out oracle evaluation, cost/scaling measurement, and tket transfer.
- `environment/` — `ENV.md` (locked build decisions), `requirements.*` (the harness lockfile),
  `setup/` (build/setup scripts and instructions for rebuilding any from-source Qiskit event).
- `data/events/` — the H1–H5 historical-event ledger (`events.csv`/`.json`) with its audit trail
  and provenance backlog, cited for the paper's historical-events table.
- `data/mining_validation/` — the specific mining-study files this paper's own claims depend on:
  `label_source_validation.csv` and `source_validation_targets.csv` (which candidate faults were
  source-checked and why), `retro_detect_targets.csv`/`RETRO_DETECT_NOTES.md` (the release-wheel
  breadth study's target list and the structural reason it found no bracketing release),
  `tket_worksheet_R1.csv`/`_R2.csv` and `cross_sdk_adjudication.csv` (the 7/21 = 33% tket
  replication-rate figure cited for the transfer result). This is a curated subset, not the full
  mining corpus — the companion prevalence study's own repository is the authoritative source for
  the mining/coding evidence itself.

## Added after release 1.9.0

- `fourth_revision_study/` and `fifth_revision_study/` - the studies on the fuzzer, the upstream tests of the time, the five
  input sets and wrong circuits at large width, and two later analyses of their rows. Start with the README of each folder.

## Release 1.9.0 additions

- `confirmatory_study/results/` - rows, scripts and results of the confirmatory study. The registered claim is not
  confirmed. See `confirmatory_study/results/RESULTS.md`.

## Release 1.8.0 additions

- `confirmatory_study/lists/` - fault lists, exclusions, builds and calls of the confirmatory study, published before its
  first run. See `confirmatory_study/lists/LISTS.md`.

## Release 1.7.0 additions

- `confirmatory_study/` - registration of a confirmatory study with its decision rule, and the frozen test circuits and
  comparison with SHA-256 hashes. Published before the fault list is compiled and before any run. It contains no results.
  See `confirmatory_study/README.md`.

## Release 1.6.0 additions

- `third_revision_study/` - protocols with SHA-256 hashes, scripts and raw results of the last revision: probe in finite
  precision and rerun of all earlier probe studies, origin of the operator deviations of release 2.0.0, thresholds,
  parent and fix builds, second strict reference, cost of the strict check, four arms of the test-suite study,
  first differing pass in repeated calls, `check_results.py`. See `third_revision_study/README.md`.
- Two session values were removed from `results/v2/account1-3/machine.json`; see `CHANGELOG.md`.

## Release 1.5.0 additions

- `second_revision_study/` - scripts, frozen search protocol (with SHA-256 hashes) and raw results of the
  second-revision study: strict search of six releases and the development branch, synthesis-plugin check,
  fault injection into Qiskit's own transpiler tests, strict equivalence checking with its agreement and
  cost (up to 96 qubits, 64-qubit circuits). See `second_revision_study/README.md`.
- `kaggle/r2/` - three self-contained Kaggle notebooks (Account 1-3) that rerun that study.
- `results/r2_kaggle/` - outputs of the rerun and a per-result comparison with the original run.
  See `results/r2_kaggle/README.md`.

## Release 1.4.0 additions

- `release_campaign/` - scripts, frozen protocol (with SHA-256 hashes) and raw results of the release campaign
  on all 23 Qiskit 2.x releases (pipeline, ancilla, single-pass and repeatability stages), the replay of the
  historical fault triggers on every release, the injected-change matrix, the two-qubit synthesis sign-fault
  study, the sampled-mode test at 13 qubits, cost on Qiskit 2.4.2, and the pytket 2.18.1/2.18.6 study.
  See `release_campaign/README.md`.

## Release 1.3.0 additions

- `kaggle/` - three self-contained notebooks (`Account1_Paper1B_v2.ipynb`, `Account2_...`, `Account3_...`)
  and the shared harness `fmo2.py` they embed; `make_notebooks.py` regenerates them. Each runs on a free
  Kaggle CPU session (Internet on, no dataset) and writes one `accountN_results.zip`.
- `results/v2/account1-3/` - the executed outputs of those notebooks: one JSONL row per compilation,
  `machine.json` (CPU, memory, Python, configuration), `envs/*.txt` (exact packages per isolated Qiskit
  environment), `run_index.jsonl` (every step with return code and duration), `logs/`, and the exact
  `fmo2.py` used. Contents:
  - `campaign/qiskit-X/` - 2160 clean compilations per release for all 23 Qiskit 2.x releases
    (2.0.0-2.6.3), each checked by operator equivalence, phase-sensitive equality, Frobenius and
    relative-unitary phase, a layout-aware state-vector check with ancillas, clauses K0-K2, three
    fingerprints and an in-process repeat;
  - `trace16201/` - input-relative phase of the archived #16201 trigger on every release;
  - `account1/probe/` - sampled-mode counterexamples, angle-boundary tests, Frobenius vs relative-unitary;
  - `account2/mutations/mutations.jsonl.gz` - 14 change classes x 15 checks on Qiskit 2.6.3, including
    MQT QCEC 3.12 in default and partial-equivalence configurations;
  - `account3/determinism/`, `account3/scaling/`, `account3/source14730/` - repeatability across hash seeds
    and threads, cost and memory versus width, and PR #14730 rebuilt from source.
- `analysis/v2/` - `an_campaign.py` (per-release summary of the campaign), `det_detail.py` with its outputs
  for 2.0.0 and 2.6.3 (in-process repeatability, three calls per configuration),
  `repro_inprocess_nondeterminism.py` (minimal reproducer, Qiskit issue #17859) and
  `trace_first_divergent_pass.py` (locates the first pass that differs between two identical calls).

## Reproduce the headline results

    # Contract/metadata + global-phase mutant families and false-positive sweep (anchor Qiskit, no build)
    python scripts/channel_matched_eval.py
    python scripts/heldout_oracle_eval.py
    python scripts/contract_mutant_eval.py
    python scripts/determinism_mutant_eval.py
    python scripts/contract_differ_sweep.py --widths 4,6,8 --opts 1,2,3 --seeds 25

    # Cost/scaling measurement across the family's own width tiers (anchor Qiskit, no build)
    python scripts/cost_scaling_eval.py

    # tket cross-SDK transfer of the global-phase mechanism (needs pytket installed)
    python scripts/tket_global_phase_port.py
    python scripts/tket_contract_port.py

    # Clean-compilation phase check (2,400 correct compilations) and downstream-use simulations
    python scripts/phase_spec_check.py
    python scripts/consequence_demo.py

    # Release-wheel retro-detection breadth study (pip-installs two Qiskit releases per fix, no compiler)
    python scripts/retro_detect_release.py

    # The nine real, from-source-verified faults themselves are the expensive tier: each needs two
    # from-source Qiskit builds (baseline + candidate). Their already-executed evidence is in
    # results/source_validation/ and results/sv-*/ and needs no rebuild to inspect; see REPRODUCE.md
    # for the full per-fault rebuild protocol using environment/setup/.

See `REPRODUCE.md` for the full protocol, expected output for each command, and exactly which
result file every reported number traces to. Citation metadata is in `CITATION.cff`.
