Notes on E-1, in order of time
- 18 programs were run once on release 2.4.2 to debug the driver. No rule was changed afterwards; the rows of that trial are not used.
- Release 2.6.3 was finished first. It showed 35 programs (15 QuteFuzz, 20 own) whose compilation differs from the input at every level.
  All are correct from |0...0>, and all disappear with qubits_initially_zero=False. The compiler uses its documented default assumption that all
  qubits start in |0>; the strict contract does not. These cases are therefore listed as "assumes |0>" and not as faults. This class was
  not in the protocol. It was added after seeing the results of one release and is applied by one rule to all releases: accepted from |0>,
  and accepted for every input when the assumption is switched off (`classify.py`).
- The first run on release 2.5.2 stopped in the comparison arm: after 10 minutes without progress all threads waited for each other inside CommutationAnalysis.
  The process was killed and started again from the first unfinished program (the one permitted retry).
- The restarted run stopped at the same program (232, own circuit blocks/15700, pass CommutationAnalysis). `hang.py` shows that this pass alone never returns
  on release 2.5.2 for this circuit, also with one thread, while 2.2.0, 2.4.2 and 2.6.3 finish. So it is a property of the release and not of our machine.
  The rest of this arm ran under `watch.py`: when no program finishes for 45 s, the process is stopped, the program is recorded as "hang" without a verdict,
  and the run goes on with the next one. (A first form that forked a child per program was given up, because forked children of a process
  with worker threads can stop for that reason alone. Its rows were deleted.)

Added after a review of the code (23 December 2026, evening)
- `watch.py` stops a program when no row is written for 45 s. A program writes its rows only at the end, so slow checks were stopped too. Of the nine programs stopped on 2.5.2, eight
  name CommutationAnalysis. The ninth (1203) and both stops on 2.0.0 (1203, 1700) compile in seconds. `one_program.py` shows the time of each step.
- `rerun_stopped.py` ran these three with the unchanged function `one`. Rows in `rows_stopped_rerun.jsonl`. The archived rows and `summary.json` were not changed.
- 1203 has a wrong phase on 2.5.2 at levels 2 and 3. The own arm of 2.5.2 thus has 14 affected programs instead of 13.
- `input_circuits.py`: in 585, 675 and 1203 the circuit built by Qiskit 2.0.0 is already wrong before compilation. 777 is wrong after compilation only.
