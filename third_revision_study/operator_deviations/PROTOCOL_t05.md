# Task 5 protocol: triage of semantic deviations (written before the run)
Question. What causes the 40 rows with verdict `semantic` in second_revision_study/runs/pipe_2.0.0_0.jsonl?
Inputs. The nine seeds (blocks 7,9,18,38,44,61; annot 29,42,45), circuits from the unchanged gen.py, configurations regenerated from the seed.
Already seen when written: the archived rows only (overlap magnitudes, configurations).
Steps. (1) Build the input under 2.0.0 and 2.1.2; compare instruction list and the matrix from indep.py. (2) Account for all six configurations.
(3) Judge the input and the output with three methods: indep.py (own gate matrices), Qiskit Operator, and a hand-built matrix for the reduced case.
(4) Reduce by gate deletion to the smallest circuit whose level-0 compilation still has overlap below 1-1e-6 (basis u,cx, no coupling map, qubits_initially_zero=False).
(5) Replay the reduced cases on every stable 2.x release.
Decision. The compiler is at fault if indep.py and the hand-built matrix agree on the input and both reject the output. The generator is at fault
if both releases build different circuits. The simulator is at fault if indep.py disagrees with Operator and the hand-built matrix on the input.
Stopping rule. All nine seeds; no seed is dropped. Outcome reported whatever it is.
