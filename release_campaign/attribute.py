"""For every pipeline phase reject of one release, name the first pass after which the phase (up to output relabelling) changes."""
import itertools, collections
from campaign_defs import *
from qiskit.converters import dag_to_circuit
def phase(U, V, n):
    x = np.arange(2 ** n)
    for p in itertools.permutations(range(n)):
        w = sum(((x >> i) & 1) << p[i] for i in range(n)); z = np.vdot(U, V[w, :]) / 2 ** n
        if abs(abs(z) - 1) < 1e-8: return float(np.angle(z))
cnt = collections.Counter()
for name, c in CIRC:
    n = c.num_qubits
    for b in BASES:
        for o in (2, 3):
            T = transpile(c, basis_gates=BASES[b], optimization_level=o, seed_transpiler=7)
            if probe(c, T)[0] != "phase": continue
            U = Operator(c).data; st = {"last": 0.0, "hit": None}
            def cb(**kw):
                if st["hit"]: return
                q = dag_to_circuit(kw["dag"])
                if q.num_qubits != n: return
                d = phase(U, Operator(q).data, n)
                if d is None: return
                if abs(np.angle(np.exp(1j * (d - st["last"])))) > 1e-7: st["hit"] = type(kw["pass_"]).__name__
                st["last"] = d
            transpile(c, basis_gates=BASES[b], optimization_level=o, seed_transpiler=7, callback=cb); cnt[f"{name} {b} {st['hit']}"] += 1
print("JSON:" + json.dumps({"qiskit": qiskit.__version__, "first_changing_pass": cnt}))
