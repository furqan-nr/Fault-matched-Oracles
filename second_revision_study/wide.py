"""Real phase faults in wide circuits: 64-qubit circuits tiled from small generated circuits, linked by CX, compiled with default methods at level 2."""
import sys, json, random, time, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
from gen import *; from strict_qcec import strict, qc; import qiskit
out = []
for s in range(20):
    r = random.Random(f"wide/{s}"); n = 64; c = QuantumCircuit(n); w = 0
    while w < n:
        f = r.choice(["ctrl", "mixed", "diag", "runs", "clifft", "blocks"]); P = make(f, 7000 + r.randrange(10**6)); k = P.num_qubits
        if k > 4 or w + k > n or P.parameters: 
            if n - w < 1: break
            if w + 1 >= n: break
            continue
        c.compose(P, range(w, w+k), inplace=True); w += k
    for q in range(0, n-1): c.cx(q, q+1)
    D = transpile(c, basis_gates=["u", "cx"], optimization_level=0, qubits_initially_zero=False); D._layout = None
    T = transpile(c, basis_gates=["rz", "sx", "x", "cx"], coupling_map=CouplingMap.from_line(n), optimization_level=2, seed_transpiler=s, qubits_initially_zero=False); d = dict(s=s, gates=len(T.data))
    for tag, g in (("plain", qc), ("strict", strict)):
        t = time.perf_counter()
        try: d[tag] = g(D, T, timeout=30.)
        except Exception as e: d[tag] = type(e).__name__
        d["t_"+tag] = time.perf_counter()-t
    out.append(d)
import collections, statistics as st
print(qiskit.__version__, collections.Counter((d["plain"], d["strict"]) for d in out), "gates", min(d["gates"] for d in out), max(d["gates"] for d in out), "t", st.median(d["t_plain"] for d in out), st.median(d["t_strict"] for d in out)); json.dump(out, open(f"runs/wide_{qiskit.__version__}.json", "w"), indent=0)
