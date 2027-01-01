# E-2: the strict check on wrong circuits at width
Written before the run. Reason: at 16 and 20 qubits an error on one basis state gave no verdict (third_revision_study/strict_check/dd20.txt).
Circuits: the six generators of second_revision_study/scale.py, unchanged; widths 8, 12, 16, 20, 32, 64, 96; seeds 0-4; stored input phase 0.3*seed;
transpile to a line, basis rz sx x cx, level 2, seed_transpiler = seed, Qiskit 2.6.3 (210 compilations).
Changes to the compiled circuit, one at a time: none; phase +0.3; phase +0.001; Rz(0.01) and Rz(pi) at a random place on a random wire that a program qubit uses;
one randomly chosen CX deleted; an unrecorded swap of two random program wires at the end; an inversion of one random basis state at the end
(multi-controlled Z between X gates, written in u and cx). All but "none" break the strict contract by construction, since the rest of the circuit is invertible.
Arm A: guarded strict QCEC 3.12.0, alternating checker only, 20 s limit, as in the archived scale study.
Arm B, only for cases without a verdict in arm A: the same rewriting, simulation checker only (16 random one-qubit product states, 20 s). It cannot confirm a correct circuit
and does not see a pure phase; it can only refute. It answers whether simulation closes the gap.
Outcome per case: detected as phase, detected as different, wrongly accepted, no verdict. A phase change reported as "different" is a detection with the wrong label.
Plain counts per width and change, five seeds by six types = 30 per cell. No interval, the set is designed.
