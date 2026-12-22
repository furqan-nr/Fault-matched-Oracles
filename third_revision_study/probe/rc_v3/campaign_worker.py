import json, math, os, random, sys, time, hashlib, inspect
from comparators import *
import qiskit
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import PassManager, CouplingMap, passes
from qiskit.transpiler.basepasses import TransformationPass
PH = [0.0, 0.3, -2.1, math.pi / 7]
BASES = {"cx": ["cx", "rz", "sx", "x"], "cz": ["cz", "rz", "sx", "x"], "rzz": ["rzz", "rx", "ry", "rz"]}
def rand(i):
    r = random.Random(1000 + i); n = 3 + i % 3; c = QuantumCircuit(n, global_phase=PH[i % 4])
    one = ["h", "s", "sdg", "t", "tdg", "x", "y", "z", "sx"]; rot = ["rx", "ry", "rz", "p"]
    two = ["cx", "cz", "swap", "iswap", "ecr", "cy"]; tr = ["cp", "rzz", "rxx", "ryy", "crx"]
    for _ in range(r.randint(12, 30)):
        k = r.random()
        if k < .3: getattr(c, r.choice(one))(r.randrange(n))
        elif k < .5: getattr(c, r.choice(rot))(r.choice([math.pi / 2, math.pi / 4, math.pi, r.uniform(-3, 3)]), r.randrange(n))
        elif k < .8: getattr(c, r.choice(two))(*r.sample(range(n), 2))
        elif k < .97: getattr(c, r.choice(tr))(r.choice([math.pi / 2, math.pi, r.uniform(-3, 3)]), *r.sample(range(n), 2))
        else: c.ccx(*r.sample(range(n), 3))
    return c
def struct(i):
    n = [3, 4, 5, 6][i % 4]; c = QuantumCircuit(n, global_phase=PH[i % 4]); k = i % 3
    if k == 0:
        c.h(0)
        for q in range(n - 1): c.cx(0, q + 1)
    elif k == 1:
        for j in range(n - 1, -1, -1):
            c.h(j)
            for m in range(j): c.cp(math.pi / 2 ** (j - m), m, j)
        for q in range(n // 2): c.swap(q, n - 1 - q)
    else:
        r = random.Random(i)
        for _ in range(8): c.swap(*r.sample(range(n), 2)); c.rx(r.uniform(-3, 3), r.randrange(n))
    return c
CIRC = [(f"rand{i}", rand(i)) for i in range(30)] + [(f"struct{i}", struct(i)) for i in range(10)]
def cmap(t, n): return {"none": None, "line": CouplingMap.from_line(n), "ring": CouplingMap.from_ring(n)}[t]
def fp(c):
    ops = [(i.operation.name, tuple(c.find_bit(q).index for q in i.qubits), [repr(p) for p in i.operation.params]) for i in c.data]
    lay = c.layout.final_index_layout() if c.layout else None
    return hashlib.sha1((repr(ops) + repr(lay)).encode()).hexdigest()[:12]
def P():
    out = []
    for name, c in CIRC:
        for t in ("none", "line", "ring"):
            for b in BASES:
                for o in range(4):
                    row = {"circ": name, "top": t, "basis": b, "opt": o}
                    try:
                        T = transpile(c, coupling_map=cmap(t, c.num_qubits), basis_gates=BASES[b], optimization_level=o, seed_transpiler=7)
                        row.update(all_verdicts(c, T)); init = T.layout.initial_index_layout() if T.layout else None
                        row["init_trivial"] = init is None or list(init) == list(range(c.num_qubits))
                    except Exception as e: row["raised"] = f"{type(e).__name__}: {str(e)[:150]}"
                    out.append(row)
    return out
def build(cls, n):
    from qiskit.transpiler import Target
    from qiskit.transpiler.passes.routing.commuting_2q_gate_routing import SwapStrategy
    gen = {"coupling_map": CouplingMap.from_line(n), "basis_gates": BASES["cx"], "target": None, "seed": 7, "swap_strategy": SwapStrategy.from_line(list(range(n)))}
    kw = {}
    for p in list(inspect.signature(cls.__init__).parameters.values())[1:]:
        if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD): continue
        if p.name == "coupling_map" and p.default is not p.empty: continue
        if p.name in ("basis_gates", "target") and p.default is not p.empty: continue
        if p.default is p.empty or p.name == "seed":
            if p.name not in gen or gen[p.name] is None: raise LookupError(p.name)
            kw[p.name] = gen[p.name]
    return cls(**kw)
NOT_PRESERVING = {"SolovayKitaev": "approximate by design", "LightCone": "keeps only the light cone of final measurements"}
TIMES = {}
def S():
    out, skipped = [], dict(NOT_PRESERVING)
    for pn in sorted(dir(passes)):
        cls = getattr(passes, pn)
        if not (inspect.isclass(cls) and issubclass(cls, TransformationPass)): continue
        if pn in NOT_PRESERVING: continue
        _t0 = time.time()
        try: build(cls, 3)
        except LookupError as e: skipped[pn] = f"needs {e}"; continue
        except Exception as e: skipped[pn] = f"{type(e).__name__}: {str(e)[:60]}"; continue
        for name, c in CIRC[:30]:
            row = {"pass": pn, "circ": name}
            try:
                pm = PassManager([build(cls, c.num_qubits)]); T = pm.run(c)
                if pm.property_set.get("virtual_permutation_layout") is not None and T.layout is None: row["elides"] = True
                else: row.update(all_verdicts(c, T))
            except Exception as e: row["raised"] = f"{type(e).__name__}: {str(e)[:150]}"
            out.append(row)
        TIMES[pn] = round(time.time() - _t0, 2)
    return {"rows": out, "skipped": skipped, "times": TIMES}
def backend():
    from qiskit.providers.fake_provider import GenericBackendV2
    return GenericBackendV2(8, coupling_map=CouplingMap.from_line(8), noise_info=True, seed=11)
def A():
    out = []; tg = backend().target
    for name, c in CIRC:
        for dev in ("line8", "backend8"):
            for o in range(4):
                kw = {"coupling_map": CouplingMap.from_line(8), "basis_gates": BASES["cx"]} if dev == "line8" else {"target": tg}
                row = {"circ": name, "dev": dev, "opt": o}
                try:
                    T = transpile(c, optimization_level=o, seed_transpiler=7, **kw)
                    row["ancilla"] = T.num_qubits - c.num_qubits
                    row["old_phase"] = c_phase(c, T)[0]; row["old_out"] = c_out(c, T); row["old_contract"] = c_contract(c, T); row["probe"], row["delta"] = probe(c, T)
                except Exception as e: row["raised"] = f"{type(e).__name__}: {str(e)[:150]}"
                out.append(row)
    return out
def D():
    out = {}; tg = backend().target
    for name, c in CIRC:
        for dev in ("line", "backend8"):
            for o in (1, 3):
                kw = {"coupling_map": cmap("line", c.num_qubits), "basis_gates": BASES["cx"]} if dev == "line" else {"target": tg}
                try:
                    T = transpile(c, optimization_level=o, seed_transpiler=7, **kw)
                    out[f"{name}/{dev}/{o}"] = {"raw": fp(T), "dag": dag_hash(T), "lay": T.layout.final_index_layout() if T.layout else None, "n2": T.num_nonlocal_gates(), "depth": T.depth()}
                except Exception as e: out[f"{name}/{dev}/{o}"] = {"raw": f"raised {type(e).__name__}"}
    return out
t0 = time.time(); r = {"P": P, "S": S, "D": D, "A": A}[sys.argv[1]]()
print("JSON:" + json.dumps({"qiskit": qiskit.__version__, "stage": sys.argv[1], "hashseed": os.environ.get("PYTHONHASHSEED"), "seconds": time.time() - t0, "out": r}))
