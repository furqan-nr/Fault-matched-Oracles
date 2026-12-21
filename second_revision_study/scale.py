"""Strict checking of wide circuits: verdict and time with and without phase materialisation, with an injected 0.3 rad phase as control."""
import sys, json, time, random, math, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
import qiskit; from qiskit import QuantumCircuit, transpile; from qiskit.transpiler import CouplingMap; from strict_qcec import *
def ghz(n, r):
    c = QuantumCircuit(n); c.h(0); [c.cx(q, q+1) for q in range(n-1)]; return c
def qft(n, r):
    c = QuantumCircuit(n)
    for j in range(n-1, -1, -1):
        c.h(j); [c.cp(math.pi/2**(j-m), m, j) for m in range(max(0, j-8), j)]          # banded: smallest angle pi/256
    return c
def layered(n, r):
    c = QuantumCircuit(n)
    for _ in range(3):
        for q in range(n): c.u(r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3), q)
        for q in range(r.randint(0, 1), n-1, 2): c.cx(q, q+1)
    return c
def toffoli(n, r):
    c = QuantumCircuit(n)
    for q in range(n-2): c.ccx(q, q+1, q+2); c.cx(q, q+1)
    return c
def clifft(n, r):
    c = QuantumCircuit(n)
    for _ in range(4*n):
        if r.random() < .5: getattr(c, r.choice(["h", "s", "t", "x", "z", "sdg"]))(r.randrange(n))
        else: q = r.randrange(n-1); getattr(c, r.choice(["cx", "cz", "cy"]))(q, q+1)
    return c
def ising(n, r):
    c = QuantumCircuit(n)
    for _ in range(2):
        [c.rzz(r.choice([math.pi, math.pi/2, .4]), q, q+1) for q in range(n-1)]; [c.p(r.choice([math.pi, math.pi/2, .3]), q) for q in range(n)]; [c.rx(.6, q) for q in range(n)]
    return c
out = []; F = open(sys.argv[1], "w")
for nm, g in dict(ghz=ghz, qft=qft, layered=layered, toffoli=toffoli, clifft=clifft, ising=ising).items():
    for n in (8, 16, 32, 64, 96):
        miss = 0
        for s in range(5):
            P = g(n, random.Random(f"{nm}{n}{s}")); P.global_phase = .3*s
            T = transpile(P, coupling_map=CouplingMap.from_line(n), basis_gates=["rz", "sx", "x", "cx"], optimization_level=2, seed_transpiler=s)
            M = T.copy(); M.global_phase += .3; d = dict(v=qiskit.__version__, fam=nm, n=n, s=s, gates=len(T.data))
            for tag, f, x in (("plain", qc, T), ("strict", strict, T), ("plain_ph", qc, M), ("strict_ph", strict, M)):
                t = time.perf_counter()
                try: r = f(P, x, timeout=20.)
                except Exception as e: r = type(e).__name__
                d[tag] = r; d["t_"+tag] = time.perf_counter()-t
                if r in ("no_information",): miss += 1; break
            F.write(json.dumps(d)+"\n"); F.flush()
            if miss >= 2: break
print(qiskit.__version__, "done")
