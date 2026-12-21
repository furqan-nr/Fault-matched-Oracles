# Release campaign, historical replay and related studies (Qiskit 2.0.0-2.6.3)

Scripts and raw results of the studies run on all 23 stable Qiskit 2.x releases with one fixed base
environment (Python 3.11) and the 23 wheels unpacked side by side.

| Study | Script(s) | Raw results |
|---|---|---|
| Release campaign: pipeline (P, 1440 per release), ancilla (A, 320), single pass (S), repeatability (D, 160 configurations x 4 hash seeds) | `campaign_worker.py`, `campaign_defs.py`, `campaign_circ.py`, `comparators.py`, `campaign_run.py`, `analyse.py` | `campaign/<release>_<stage>_<n>.json`, `summary_campaign.json` |
| Frozen protocol | `PROTOCOL_campaign.md` | `PROTOCOL_freeze.sha256` (hashes of the protocol, worker, comparators and probe, 2026-12-18T10:24Z) |
| Replay of historical fault triggers on every release | `replay_probe.py`, `finish.py` | `replay_releases.json`, `replay_13945/` |
| Injected changes (11 classes, 13 checks) | `mutants.py` | `mutants_2.4.2.json`, `mutants_2.6.3.json` |
| Two-qubit synthesis sign fault: reach, decomposer, Hadamard test | `signfault.py`, `reduce_phase.py`, `trace_phase.py`, `attribute.py` | `signfault_<release>.json`, `attribution.json` |
| Sampled phase mode at 13 qubits | `sampled_tier.py` | `sampled_tier_2.4.2.json` |
| Cost per call (Qiskit 2.4.2) | `cost.py` | `cost_2.4.2.json` |
| pytket 2.18.1 and 2.18.6 | `tket_campaign.py` | `tket_2.18.1.json`, `tket_2.18.6.json` |
| CommutativeCancellation trigger for #16402 | `t16402.py` | (printed) |
| Figures | `figures.py`, `draw.py` | `figures/fig1-4.png` |

Reproduce:

    bash environment/install.sh                 # env/base (Python 3.11) + env/wheels/<23 releases>
    python campaign_run.py                      # all stages, all releases -> campaign/
    python analyse.py                           # -> summary_campaign.json
    python finish.py                            # cost, mutants, attribution, replay
    FMO_LAB=env FMO_SRC=../src env/base/bin/python figures.py

`replay_run.py` runs each script under one release: `PYTHONPATH=env/wheels/<release>`, one thread,
a fixed `PYTHONHASHSEED`. Oracle code is imported from `../src/cart` (unchanged from release v1.2.1).
`environment/` lists the exact package versions (`python_packages.txt`, `requirements_*.txt`) and the
releases tested. pytket runs need `environment/requirements_tket_<version>.txt`.

Path note: the scripts were run in a different directory layout; absolute paths were replaced by paths
relative to this folder, and the protocol-hashed files (`PROTOCOL_campaign.md`, `campaign_worker.py`,
`comparators.py`, `replay_probe.py`) are byte-identical to the hashed versions.
