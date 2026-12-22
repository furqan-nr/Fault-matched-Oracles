# Task 4, second protocol: the approved probe (written before the run, after decision D3 of 22 Dec 2026)
A. End to end on Qiskit 2.6.3, the pair of probe_v3.py, fresh seeds drawn from default_rng(20261224). Errors: phase inversion, phase 0.3 and phase 0.01 on one random
basis state; multi-controlled X; Rz of 1e-3, 1e-4, 1e-5 on one qubit. n = 8, 10, 13, 16 with 100 circuits, n = 18 with 20, n = 20 with 10. Plus the review's fixed string at n = 20 (10 seeds).
B. Results that used the released probe are rerun with the same circuits, releases and seeds, PROBE_SEED=20261224: replay (replay_probe.py), injected faults (mutants.py),
pipeline campaign (campaign_worker.py P and A) on 23 releases. Every changed verdict is listed. Unlabelled reference: exact_operator in the archived rows.
Stopping rule: all cells. A run that does not finish is reported as such.
