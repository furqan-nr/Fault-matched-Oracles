"""Fault-class by oracle matrix. One compilation per circuit (40 circuits, line map, cx basis, level 3), so circuits
are the independent units. Corruptions are made in the STORED metadata where possible, because that is what a
compiler defect changes; class 'accessor_routing' reproduces the v1.2.1 construction (getter patched, storage intact)."""
import json, math, random, sys, os
from comparators import *
from campaign_defs import CIRC, cmap, BASES, fp
from qiskit import transpile, QuantumCircuit
from qiskit.transpiler.layout import Layout, TranspileLayout
from cart.oracles.semantic import _structural_valid
sys.path.insert(0, os.environ["FMO_SRC"] + "/../scripts")
from contract_mutant_eval import _CorruptedLayout, _patched_layout
SEED = 7
def comp(c, seed=SEED): return transpile(c, coupling_map=cmap("line", c.num_qubits), basis_gates=BASES["cx"], optimization_level=3, seed_transpiler=seed)
def relabel(lay, i, j):                       # transpose two physical positions in a Layout
    d = {v: (j if p == i else i if p == j else p) for v, p in lay.get_virtual_bits().items()}
    return Layout(d)
def newlayout(T, init=None, final=None):
    L = T.layout
    return TranspileLayout(initial_layout=init or L.initial_layout, input_qubit_mapping=L.input_qubit_mapping,
        final_layout=final or L.final_layout, _input_qubit_count=L._input_qubit_count, _output_qubit_list=L._output_qubit_list)
def rebuild(T, data):
    R = T.copy_empty_like()
    for op, q, c in data: R.append(op, q, c)
    R._layout = T._layout; return R
def gates(T): return [(i.operation, list(i.qubits), list(i.clbits)) for i in T.data]
class Dup(_CorruptedLayout):
    def __init__(s, o, f): s._orig = o; s._f = f
    def routing_permutation(s, *a, **k): return list(s._orig.routing_permutation())
    def final_index_layout(s, *a, **k): return list(s._f)
def mutate(kind, c, T, r):
    n = T.num_qubits; i, j = r.sample(range(n), 2); M = T.copy()
    g = gates(T)
    if kind == "phase_stored": M.global_phase += 0.3; return M, None
    if kind == "phase_gate":
        for k, (op, q, cl) in enumerate(g):
            if op.name == "rz" and abs(math.sin(float(op.params[0]) / 2)) > 1e-3:
                from qiskit.circuit.library import PhaseGate
                g[k] = (PhaseGate(op.params[0]), q, cl); return rebuild(T, g), None
        return None, None
    if kind == "final_record":
        base = T.layout.final_layout or Layout({q: k for k, q in enumerate(T.layout._output_qubit_list)})
        M._layout = newlayout(T, final=relabel(base, i, j)); return M, None
    if kind == "initial_record": M._layout = newlayout(T, init=relabel(T.layout.initial_layout, i, j)); return M, None
    if kind == "accessor_routing":
        rp = list(T.layout.routing_permutation()); rp[i], rp[j] = rp[j], rp[i]; return M, _CorruptedLayout(M.layout, rp)
    if kind == "record_not_permutation":
        f = list(T.layout.final_index_layout()); f[i] = f[j]; return M, Dup(M.layout, f)
    if kind == "dropped_cx":
        ks = [k for k, x in enumerate(g) if x[0].name == "cx"]
        if not ks: return None, None
        del g[r.choice(ks)]; return rebuild(T, g), None
    if kind == "angle_error":
        from qiskit.circuit.library import RZGate
        ks = [k for k, x in enumerate(g) if x[0].name == "rz"]
        if not ks: return None, None
        k = r.choice(ks); g[k] = (RZGate(float(g[k][0].params[0]) + 0.01), *g[k][1:]); return rebuild(T, g), None
    if kind == "connectivity":
        if n < 3: return None, None
        M = T.copy(); M.cx(0, n - 1); M.cx(0, n - 1); return M, None
    if kind == "order_only":
        ks = [k for k in range(len(g) - 1) if not set(g[k][1]) & set(g[k + 1][1])]
        if not ks: return None, None
        k = r.choice(ks); g[k], g[k + 1] = g[k + 1], g[k]; return rebuild(T, g), None
    if kind == "layout_choice":
        for s in range(100, 130):
            M = comp(c, s)
            if M.layout.final_index_layout() != T.layout.final_index_layout(): return M, None
        return None, None
def judge(c, M, T, n):
    v = all_verdicts(c, M)
    v["structural"] = _v(_structural_valid(M, cmap("line", n), BASES["cx"] + ["p"])[0])
    v["mr1_guarded"] = v["mr1"] if list(M.layout.initial_index_layout()) == list(range(n)) else "n/a"
    v["raw_fp"] = _v(fp(M) == fp(T)); v["dag_fp"] = _v(dag_hash(M) == dag_hash(T) and M.layout.final_index_layout() == T.layout.final_index_layout())
    return v
KINDS = ["phase_stored", "phase_gate", "final_record", "initial_record", "accessor_routing", "record_not_permutation", "dropped_cx", "angle_error", "connectivity", "order_only", "layout_choice"]
rows = []
for idx, (name, c) in enumerate(CIRC):
    T = comp(c); n = c.num_qubits; rows.append({"circ": name, "kind": "clean", **judge(c, T, T, n)})
    for ki, kind in enumerate(KINDS):
        M, patch = mutate(kind, c, T, random.Random(1000 * ki + idx))
        if M is None: continue
        if patch is None: v = judge(c, M, T, n)
        else:
            with _patched_layout(M, patch): v = judge(c, M, T, n)
        rows.append({"circ": name, "kind": kind, **v})
print("JSON:" + json.dumps(rows))
