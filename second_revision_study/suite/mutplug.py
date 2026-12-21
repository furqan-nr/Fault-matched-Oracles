"""pytest plugin: injects one fault into one transformation pass, only when that pass changed its input, and logs each test."""
import os, json, importlib
CLS, KIND, OUT = os.environ["MUT_CLASS"], os.environ["MUT_KIND"], os.environ["MUT_OUT"]
hits = [0]; changes = [0]; log = {}
def sig(d): return [(n.name, tuple(d.find_bit(q).index for q in n.qargs), [str(p)[:60] for p in n.op.params] if len(n.qargs) < 4 else 0) for n in d.topological_op_nodes()], str(d.global_phase)
def pytest_configure(config):
    import qiskit.transpiler.passes as P; from qiskit.dagcircuit import DAGCircuit; from qiskit.circuit.library import RXGate
    if os.environ.get("MUT_STRICT"):                  # repair study: comparisons up to phase become comparisons with phase
        import numpy as np; from qiskit.quantum_info import Operator
        def strict(self, other, rtol=None, atol=None):
            try: other = other if isinstance(other, Operator) else Operator(other)
            except Exception: return False
            return self.dim == other.dim and bool(np.allclose(self.data, other.data, atol=1e-6, rtol=0))
        Operator.equiv = strict
    C = getattr(P, CLS); old = C.run
    def run(self, dag, *a, **k):
        try: s = sig(dag)
        except Exception: s = None
        r = old(self, dag, *a, **k); o = r if isinstance(r, DAGCircuit) else dag
        try:
            if s is not None and sig(o)[0] != s[0]:
                changes[0] += 1
                if KIND == "phase": o.global_phase = o.global_phase + 0.3; hits[0] += 1
                elif KIND == "gate" and o.num_qubits(): o.apply_operation_back(RXGate(0.3), (o.qubits[0],)); hits[0] += 1
                elif KIND == "none": hits[0] += 1
        except Exception: pass
        return r
    C.run = run
import pytest
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    if call.when == "setup": hits[0] = 0
    o = yield; r = o.get_result()
    if call.when == "call": log[item.nodeid] = [r.outcome, hits[0]]
def pytest_sessionfinish(session): json.dump(log, open(OUT, "w"))
