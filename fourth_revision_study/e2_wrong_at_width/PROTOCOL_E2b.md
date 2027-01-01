# E-2b: does an acceptance by strict QCEC hold at width?
Written after an exploratory look and before this run. What was seen: with the change "inversion of one basis state" kept as ONE multi-controlled phase gate
(`explore_native.txt` and a peek at GHZ circuits), QCEC 3.12.0 rejects at 12 to 32 qubits and answers "equivalent" at 64 and 96. With its option trace_threshold (default 1e-8)
set to 0 it rejected at 64 too. The likely cause is that the checker compares a normalized trace, in which an error on one of 2^n states vanishes.
Question: at which widths does the default accept such wrong circuits, does a smaller threshold repair it, and does the smaller threshold reject correct circuits?
Circuits: the 210 compilations of E-2. Changes: none; phase +0.3; Rz(0.01) at the place used in E-2; one basis state multiplied by exp(i pi), and by exp(0.01 i),
each as X gates and one multi-controlled phase gate, which the rewriting passes on unexpanded. Thresholds: 1e-8 (default), 1e-12, 0.
Limit 20 s per call, child process stopped after 40 s. Outcomes and counts as in E-2. The article reports the default first. No threshold is recommended beyond what these rows show.
In addition: GHZ circuits (identity plus error) at every width from 24 to 64 in steps of 2, default threshold, to locate the change of verdict.
