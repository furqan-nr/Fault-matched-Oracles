# Set A: details fixed before the first run on a build with a fault (24 December 2026)

The registration (v1.7.0) and the lists (v1.8.0) hold the rules. This note settles what they leave open. The runner was tried on builds with the fix only.

- One circuit detects a fault if the comparison rejects its output before the fix and accepts it after the fix. A fault is detected with budget b if one of the first b circuits does so and the independent simulator calls the difference before the fix a phase (`judge` = phase).
- A circuit that the component refuses, an exception and the 60 s limit count as not detected.
- RetroQ runs unchanged (commit 437ada3). Its shipped check for Qiskit has a third variant that leaves out the inverse and so reports almost every circuit, also after the fix. To be fair to the tool, each of its five variants counts on its own: a fault is detected if one variant reports the circuit before the fix and not after it. The verdict of the whole tool, one variant or more, is given beside it.
- RetroQ's own circuits: two for Qiskit as registered. Its four PennyLane examples are run for the PennyLane faults in addition, because one of them was published for a fault of this list. They do not enter the main comparison.
- Arm 2 runs the upstream tests of the commit before the fix, unchanged, on both builds.
- The build with the fix is run on every input that at least one comparison rejected before the fix, and on the first 100 inputs for false alarms.
- #7793: the method reaches the 60 s limit on random circuits, so only the first 100 circuits are run, not 500.
- Python 3.13 for Qiskit, 3.11 or 3.13 for the others as in `ENV.txt`. Cirq and PennyLane run from source at the listed commits.

Amendment, 24 December 2026, 08:47 (after 32 circuits of #14217 and 4 of #7793 before the fix, whose verdicts had not been looked at): #14217 needs about 12 s per circuit. Like #7793 it is run on the first 100 inputs of each arm, not on 500. The primary budget is 100, so the decision is not affected. These two faults are run last.
