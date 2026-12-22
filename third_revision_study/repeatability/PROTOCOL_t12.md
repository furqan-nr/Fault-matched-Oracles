# Task 12 protocol (written before the runs, 22 Dec 2026)
PYTHONHASHSEED=0, RAYON_NUM_THREADS=1, one machine, one process per release.
A. Every configuration that the archived second generator flagged in process (det_raw) on 2.1.0-2.6.3 is compiled six times in one process. Classes as in det_detail.py: stable, ancilla_labels_only, virtual_map_differs, gates_differ.
 For each one that differs, the first pass whose output differs from the first call is recorded (callback; DAG gate list, or layout).
B. The three-qubit reproducer of #17859, 20 calls, in three fresh processes, on all 23 releases.
All results are reported. "Stable" in six calls does not prove stability.
