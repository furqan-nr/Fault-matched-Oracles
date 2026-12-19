Paper 1B v2 experiments, Account 1.
Releases in the campaign shard: 2.0.0, 2.0.1, 2.4.0, 2.4.1, 2.4.2, 2.5.0, 2.5.1, 2.5.2.
Extra experiments: E2 phase probe: sampled-tracker counterexamples, angle boundaries, Frobenius vs relative-unitary; #16201 input-relative phase trace on every release in this shard (2.4.2 -> 2.5.0 is the archived pair).

Layout: machine.json (CPU, memory, Kaggle image, config), run_index.jsonl (every step, rc, seconds),
envs/*.txt (exact package set per isolated environment), logs/ (full stdout/stderr),
fmo2.py (exact code used), campaign/qiskit-X/campaign.jsonl (one row per compilation),
trace16201/qiskit-X/trace16201.jsonl, plus the extra experiment folders.
Check codes: C01 operator equivalence up to phase (baseline); C02 exact operator equality;
C03 input-relative phase via Frobenius inner product; C04 same via relative unitary;
C05 independent layout-aware statevector check (MR-1 generalised), C05p its phase-sensitive form;
C06 K0 getters; C07 K1 permutations; C08 K2 permissive; C09 K2 strict; C10 raw snapshot vs clean;
C11/C12 QCEC default (up-to-phase / strict); C13 commutation-aware snapshot; C14/C15 QCEC partial.
det_raw / det_dag / det_comm: repeatability at three fingerprint levels.
