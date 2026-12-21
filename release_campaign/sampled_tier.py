"""13-qubit accept errors: released sampled tier (5 basis states) against product-state probes (k = 2)."""
import json, math, random
from comparators import *
from qiskit import transpile, QuantumCircuit
from qiskit.circuit.library import ZGate
from campaign_defs import cmap, BASES
def circ(seed, n=13):
    r = random.Random(seed); c = QuantumCircuit(n)
    for _ in range(4):
        for q in range(n): c.u(r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3), q)
        for q in range(r.randint(0, 1), n - 1, 2): c.cx(q, q + 1)
    return c
ERR = {"none": lambda e, n, r: None, "global phase 0.3": lambda e, n, r: setattr(e, "global_phase", 0.3),
  "RZ(0.01) on one qubit": lambda e, n, r: e.rz(0.01, r.randrange(n)), "CZ on two qubits": lambda e, n, r: e.cz(*r.sample(range(n), 2)),
  "CCZ on three qubits": lambda e, n, r: e.ccz(*r.sample(range(n), 3)), "Z with 5 controls": lambda e, n, r: e.append(ZGate().control(5), r.sample(range(n), 6)),
  "Z with 8 controls": lambda e, n, r: e.append(ZGate().control(8), r.sample(range(n), 9))}
rows = []
for s in range(30):
    c = circ(s); n = 13
    T = transpile(c, coupling_map=cmap("line", n), basis_gates=BASES["cx"], optimization_level=1, seed_transpiler=s)
    for name, f in ERR.items():
        e = QuantumCircuit(n); f(e, n, random.Random(s)); P = e.compose(c); P.global_phase = e.global_phase   # the reference differs from T by the error, applied at the input
        o = check_global_phase(P, T, seed=s); p = probe(P, T, k=2, seed=s)
        rows.append({"seed": s, "err": name, "released": _v(o.equivalent), "probe": p[0]})
print("JSON:" + json.dumps(rows))
