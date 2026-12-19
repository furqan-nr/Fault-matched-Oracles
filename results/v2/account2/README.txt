Paper 1B v2 experiments, Account 2.
Releases in the campaign shard: 2.0.2, 2.0.3, 2.1.0, 2.1.1, 2.1.2, 2.2.0, 2.2.1, 2.2.2.
Extra experiments: E1 comparison: 14 change classes x 15 checks on Qiskit 2.6.3, including MQT QCEC in its default and partial-equivalence configurations; #16201 trace on this shard.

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
