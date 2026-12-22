# Task 6.8 protocol: false alarms on compilations that are correct by construction (written before the run)
500 circuits (seed 0-499), n = 2..6, 10-40 gates, stored phase uniform in (-3,3). "Compiled" circuits are not produced by any compiler: each gate is replaced
by a hand-derived identity with its exact phase (list in valid.py), commuting disjoint neighbours are exchanged at random, the qubits are placed on a random line of n+0..2 wires,
swaps are inserted at random and tracked by hand, and the layout record is written by hand. No circuit is dropped because of a verdict.
Checks: Operator equality up to phase, strict Operator equality, released probe, probe_v2 and the 1+1 probe, QCEC, materialised QCEC, indep.py.
Result: rejections per check (false alarms) with a 95% Wilson interval; unsupported and errors counted apart.
