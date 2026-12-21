"""Per-call process time, single thread, after one warm-up call; median of 5; batches sized above 100 ms. Calls over 4 s are timed
once. QCEC is skipped at larger widths of a family once a call exceeds 30 s."""
import json, time, statistics, random, math
from comparators import *
from qiskit import transpile, QuantumCircuit
from campaign_defs import cmap, BASES
def ghz(n):
    c = QuantumCircuit(n); c.h(0)
    for q in range(n - 1): c.cx(q, q + 1)
    return c
def rnd(n):
    r = random.Random(n); c = QuantumCircuit(n)
    for _ in range(4):
        for q in range(n): c.u(r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3), q)
        for q in range(r.randint(0, 1), n - 1, 2): c.cx(q, q + 1)
    return c
def med(f):
    t = time.process_time(); f(); d0 = time.process_time() - t
    if d0 > 4: return d0 * 1e3                      # long calls: one timing, no repeats
    t = time.process_time(); f(); d = max(time.process_time() - t, 1e-7); k = max(1, int(0.1 / d)); L = []
    for _ in range(5):
        t = time.process_time()
        for _ in range(k): f()
        L.append((time.process_time() - t) / k * 1e3)
    return statistics.median(L)
rows = []; slow = set()
for fam, g in (("GHZ", ghz), ("random", rnd)):
    for n in (4, 6, 8, 10, 12, 14, 16, 18, 20):
        c = g(n); T = transpile(c, coupling_map=cmap("line", n), basis_gates=BASES["cx"], optimization_level=3, seed_transpiler=7)
        fs = {"contract": lambda: check_contracts(c, T), "probe": lambda: probe(c, T), "qcec": lambda: c_qcec(c, T)}
        if n <= 12: fs.update(output_equiv=lambda: check_semantic(c, T), tracker=lambda: check_global_phase(c, T), frobenius=lambda: phase_frobenius(c, T))
        elif n <= 16: fs["tracker"] = lambda: check_global_phase(c, T)
        for k, f in fs.items():
            if (fam, k) in slow: continue
            ms = med(f); rows.append({"family": fam, "n": n, "gates": len(T.data), "oracle": k, "ms": ms})
            if ms > 30000: slow.add((fam, k)); rows[-1]["verdict"] = c_qcec(c, T) if k == "qcec" and ms < 55000 else "timeout or slow"
        print(fam, n, {r["oracle"]: round(r["ms"], 3) for r in rows if r["family"] == fam and r["n"] == n}, flush=True)
print("JSON:" + json.dumps(rows))
