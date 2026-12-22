# Independent rerun of the second-revision study on Kaggle (21 Dec 2026)

Produced by the notebooks in `../../kaggle/r2/` (Account 1-3), each on 4 Kaggle CPUs with Python 3.11.18
and the package versions in `../../second_revision_study/environment/requirements_base.txt`
(`pip_freeze.txt` in each folder). The frozen-protocol hashes were checked before each run.
(`COMPARISON.md` prints the kernel's Python version, 3.13; the experiments ran in the 3.11 venv.)

Each `accountN/COMPARISON.md` compares every count with `../../second_revision_study/`, ignoring timing.
In those files and in the notebooks, "the supervisor's runs" means the original runs in that folder.

| Account | Study | Outcome |
|---|---|---|
| 1 | search on 2.6.3, reach on 2.0.0-2.5.2, plugins, four checks | plugins and four checks identical; search differs only by TimeoutError records (20 s limit, slower CPU) and three environment-dependent verdicts listed below |
| 2 | strict-check agreement, scaling, 64-qubit circuits | scaling 2.6.3 and 2.5.2 identical, 2.1.2 one qft-96 time-out; wide circuits identical on four releases, 2.2.0 seed 9 compiled to a different circuit; agreement differs by 1-2 time-outs per release and one 2.2.0 circuit |
| 3 | development branch: search, plugins, upstream test suite | test-suite summary identical for all 46 passes; plugins identical; search differs only by TimeoutError records |

Verdicts that changed without a time-out (all Qiskit `unitary` family, dense layout on a star topology):
2.2.0 seed 41 (level 2) and seed 92 (level 3) are phase faults here and accepted in the original run;
2.4.2 seed 41 (level 2) is accepted here and a phase fault in the original run. Rerunning seed 41 six times
and with 2 to 8 threads gave the same verdict each time, so these verdicts depend on the environment, not
on the run.
