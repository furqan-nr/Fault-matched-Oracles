# Second-revision study: strict search, upstream test suite, strict equivalence checking

Scripts, frozen search protocol and raw results of the second-revision study. Everything ran on Qiskit
2.x releases installed per release with `pip install --no-deps --target wheels/<version> qiskit==<version>`,
and on the development branch built from commit 5714156acd14b1db5c42fbff9f9a2cd1e2bec07f (17 Dec 2026),
in a Python 3.11 environment described in `environment/`.

## Frozen search
- `PROTOCOL_search.md` and `PROTOCOL_search.sha256`: the protocol and the SHA-256 hashes of `gen.py`,
  `indep.py`, `passes.py` and `search.py`, fixed before the search ran.
- `gen.py` (eleven circuit families), `indep.py` (comparisons, strict and plain), `passes.py` (single passes),
  `search.py`: `python search.py pipe|single <lo> <hi> <out.jsonl> 6`.
- `runs/pipe_<version>_0.jsonl`, `runs/single_<version>_0.jsonl` and their `.sum` files: non-accepted
  records and counts per release (2.0.0, 2.1.2, 2.2.0, 2.4.2, 2.5.2, 2.6.3, main).
- `reach.py`, `faults.py`, `triage.py`, `reduce2.py`, `summ.py`: analysis and reduction of the search output.

## Other studies
- `plugins.py`: synthesis-plugin check (`runs/plugins_<version>.json`).
- `checks4.py`: four checks on one set of circuits (`runs/checks4.json`).
- `strict_qcec.py`, `agree.py`: equivalence checking that compares the stored phase, and its agreement with
  an independent simulator (`runs/agree_<version>.json`).
- `scale.py`, `wide.py`, `wide_red.py`: cost up to 96 qubits and 64-qubit circuits, with reduction.
- `suite/`: fault injection into Qiskit's own transpiler tests (`mutplug.py`, `suite.py`, `suite_strict.py`,
  `primary.py`, `why.py`), per-test results in `res/` and `res_strict/`, and summaries.
- `adder.py`, `o1q.py`, `hoare.py`, `crash.py`, `dd_strict.py`, `dev.py`, `more.py`, `upstream_test.py`,
  `t1.py`-`t8.py`: targeted checks of individual faults.

An independent rerun on Kaggle is in `../kaggle/r2/` and `../results/r2_kaggle/`.
