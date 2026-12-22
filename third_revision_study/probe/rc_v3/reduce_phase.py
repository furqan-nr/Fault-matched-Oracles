"""Delta-debugging of the pipeline phase rejects: remove input gates while the probe still reports 'phase' and the
baseline still accepts; then name the first pass whose output changes the phase."""
import json, sys
from campaign_defs import *
def comp(c, b, o, t): return transpile(c, coupling_map=cmap(t, c.num_qubits), basis_gates=BASES[b], optimization_level=o, seed_transpiler=7)
def bad(c, b, o, t):
    try: T = comp(c, b, o, t); return c_out(c, T) == "accept" and probe(c, T)[0] == "phase"
    except Exception: return False
def mk(c, g):
    R = c.copy_empty_like()
    for i in g: R.append(i.operation, i.qubits, i.clbits)
    return R
out = []
for name, c in CIRC:
    for b in BASES:
        for o in (1, 2, 3):
            if not bad(c, b, o, "none"): continue
            g = list(c.data); ch = True
            while ch:
                ch = False
                for k in range(len(g)):
                    h = g[:k] + g[k + 1:]
                    if bad(mk(c, h), b, o, "none"): g = h; ch = True; break
            m = mk(c, g); last = [None]; culprit = []
            def cb(**kw):
                from qiskit.converters import dag_to_circuit
                q = dag_to_circuit(kw["dag"])
                if q.num_qubits != m.num_qubits: return
                try:
                    U = Operator(m).data; V = Operator(q).data; z = np.vdot(U, V) / U.shape[0]
                    if abs(abs(z) - 1) < 1e-8:
                        d = round(float(np.angle(z)), 9)
                        if last[0] is not None and abs(d - last[0]) > 1e-7 and not culprit: culprit.append(type(kw["pass_"]).__name__)
                        last[0] = d
                except Exception: pass
            last[0] = 0.0
            transpile(m, basis_gates=BASES[b], optimization_level=o, seed_transpiler=7, callback=cb)
            T = comp(m, b, o, "none")
            out.append({"circ": name, "basis": b, "opt": o, "delta": probe(m, T)[1], "pass": culprit, "gates": [(i.operation.name, [float(p) for p in i.operation.params], [m.find_bit(q).index for q in i.qubits]) for i in m.data]})
print("JSON:" + json.dumps({"qiskit": qiskit.__version__, "cases": out}))
