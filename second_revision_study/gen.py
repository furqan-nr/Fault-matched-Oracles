"""Seeded circuit generator and configuration generator of the bug search."""
import math, random
import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile
from qiskit.circuit import Parameter, AnnotatedOperation, ControlModifier, InverseModifier, PowerModifier, Delay
from qiskit.circuit.library.standard_gates import get_standard_gate_name_mapping
import qiskit.circuit.library as L
from qiskit.transpiler import CouplingMap, Target, InstructionProperties
PI = math.pi
STD = {k: g for k, g in get_standard_gate_name_mapping().items() if k not in ("measure", "reset", "delay", "global_phase")}
def ang(r):
    u = r.random()
    if u < .55: return r.choice([-4, -3, -2, -1.5, -1, -.75, -.5, -.25, 0, .25, .5, .75, 1, 1.5, 2, 3, 4])*PI
    return r.uniform(-4*PI, 4*PI) if u < .9 else r.choice([1e-3, -1e-3, PI-1e-3, 2*PI+1e-3])
def haar(d, g):
    z = g.normal(size=(d, d)) + 1j*g.normal(size=(d, d)); q, t = np.linalg.qr(z); return q*(np.diag(t)/abs(np.diag(t)))
def gate(r, names, n):
    while True:
        g = STD[r.choice(names)]
        if g.num_qubits <= n: break
    g = type(g)(*[ang(r) for _ in g.params]) if g.params else type(g)()
    return g
def put(c, r, g): c.append(g, r.sample(range(c.num_qubits), g.num_qubits))
ONE = [k for k, g in STD.items() if g.num_qubits == 1]; TWO = [k for k, g in STD.items() if g.num_qubits == 2]
MANY = [k for k, g in STD.items() if g.num_qubits > 2]; ALL = list(STD)
CLIFF = ["h", "s", "sdg", "x", "y", "z", "sx", "sxdg", "cx", "cy", "cz", "swap", "iswap", "ecr", "dcx"]; DIAG = ["z", "s", "sdg", "t", "tdg", "p", "rz", "u1", "cz", "cp", "crz", "cs", "csdg", "rzz", "ccz", "cu1"]
def fam_mixed(r, n):
    c = QuantumCircuit(n)
    for _ in range(r.randint(2, 14)): put(c, r, gate(r, ALL, n))
    return c
def fam_cliff(r, n):
    c = QuantumCircuit(n)
    for _ in range(r.randint(2, 18)): put(c, r, gate(r, CLIFF, n))
    return c
def fam_diag(r, n):
    c = QuantumCircuit(n)
    for _ in range(r.randint(3, 18)): put(c, r, gate(r, DIAG + ["h", "x", "cx"], n))
    return c
def fam_clifft(r, n):
    c = QuantumCircuit(n)
    for _ in range(r.randint(3, 18)): put(c, r, gate(r, ["h", "t", "tdg", "s", "sdg", "cx", "cz", "x", "z"], n))
    return c
def fam_runs(r, n):                                  # long runs on one pair: resynthesis and cancellation
    c = QuantumCircuit(n); p = r.sample(range(n), 2)
    for _ in range(r.randint(4, 16)):
        if r.random() < .5: c.append(gate(r, TWO, 2), r.sample(p, 2))
        else: c.append(gate(r, ONE, 1), [r.choice(p)])
    return c
def fam_unitary(r, n):
    g = np.random.default_rng(r.randrange(2**31)); c = QuantumCircuit(n); K = {}
    for _ in range(r.randint(1, 5)):
        k = r.choice([1, 2, 2, 2, 3]); k = min(k, n); m = r.random()
        if m < .4 or k == 3: U = haar(2**k, g)
        elif k == 1: U = L.UGate(ang(r), ang(r), ang(r)).to_matrix()
        else:                                        # special interaction classes, dressed by Cliffords or Haar local gates
            a, b, z = [r.choice([0, .25, .5, 1, .125, -.25, r.random()])*PI for _ in range(3)]
            X, Y, Z = (np.array(q, complex) for q in ([[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]))
            rt = lambda P, t: math.cos(t)*np.eye(4) + 1j*math.sin(t)*np.kron(P, P)
            lo = (lambda: haar(2, g)) if r.random() < .5 else (lambda: r.choice([np.eye(2), X, Y, Z, L.HGate().to_matrix(), L.SGate().to_matrix()]))
            U = np.kron(lo(), lo()) @ rt(X, a) @ rt(Y, b) @ rt(Z, z) @ np.kron(lo(), lo())*np.exp(1j*ang(r))
        u = L.UnitaryGate(U)
        if r.random() < .2 and k < n and k < 3: u = u.control(1, ctrl_state=r.randint(0, 1))
        put(c, r, u)
        if r.random() < .4: put(c, r, gate(r, ALL, n))
    return c
def fam_ctrl(r, n):
    c = QuantumCircuit(n)
    for _ in range(r.randint(1, 6)):
        b = gate(r, ONE + (TWO if n > 3 else []), n-1); k = r.randint(1, min(3, n-b.num_qubits))
        try: g = b.control(k, ctrl_state=r.randrange(2**k), annotated=r.random() < .4)
        except Exception: continue
        put(c, r, g)
        if r.random() < .5: put(c, r, gate(r, ONE, n))
    return c
def fam_annot(r, n):
    c = QuantumCircuit(n)
    for _ in range(r.randint(1, 5)):
        b = gate(r, ALL, max(1, n-1)); mods = []; left = n-b.num_qubits
        for _ in range(r.randint(1, 3)):
            k = r.choice("icp")
            if k == "i": mods.append(InverseModifier())
            elif k == "p": mods.append(PowerModifier(r.randint(-3, 4)))
            elif left > 0: mods.append(ControlModifier(1, r.randint(0, 1))); left -= 1
        if mods: put(c, r, AnnotatedOperation(b, mods))
        if r.random() < .5: put(c, r, gate(r, ALL, n))
    return c
def fam_blocks(r, n):                                # library blocks and nested definitions
    c = QuantumCircuit(n, global_phase=ang(r))
    for _ in range(r.randint(1, 4)):
        u = r.random(); k = r.randint(2, n)
        if u < .25: g = L.QFTGate(k)
        elif u < .4: p = list(range(k)); r.shuffle(p); g = L.PermutationGate(p)
        elif u < .55 and n > 2: k = r.randint(2, min(4, n-1)); g = L.MCXGate(k, ctrl_state=r.randrange(2**k))
        elif u < .7 and n > 2: g = L.MCPhaseGate(ang(r), r.randint(1, n-1))
        else:
            s = fam_mixed(r, min(k, 3)); s.global_phase = ang(r); g = s.to_gate()
            if r.random() < .5: g = g.inverse()
            if r.random() < .5 and g.num_qubits < n: g = g.control(1, ctrl_state=r.randint(0, 1))
        put(c, r, g)
        if r.random() < .5: put(c, r, gate(r, ALL, n))
    return c
def fam_param(r, n):
    c = QuantumCircuit(n); ps = [Parameter(f"t{i}") for i in range(r.randint(1, 3))]; c.global_phase = r.choice([0, ps[0], 2*ps[0]+.3])
    for _ in range(r.randint(3, 12)):
        g = gate(r, ALL, n)
        if g.params: g = type(g)(*[r.choice(ps)*r.choice([1, -1, 2, .5]) + r.choice([0, 0, PI/2, ang(r)]) if r.random() < .7 else ang(r) for _ in g.params])
        put(c, r, g)
    return c
def fam_dyn(r, n):
    q = [QuantumRegister(max(1, n//2), "a"), QuantumRegister(n-max(1, n//2), "b")]; k1, k2 = ClassicalRegister(2, "c"), ClassicalRegister(1, "d")
    c = QuantumCircuit(*[x for x in q if len(x)], k1, k2); bud = [r.randint(1, 3)]
    for i in range(n): c.u(ang(r)*.3+.2, ang(r), ang(r), i)
    def body(d, m):
        for _ in range(m):
            u = r.random(); w = r.randrange(n)
            if u < .55: put(c, r, gate(r, ALL, n))
            elif u < .63 and bud[0] > 0: c.measure(w, r.randrange(3)); bud[0] -= 1
            elif u < .67 and bud[0] > 0: c.reset(w); bud[0] -= 1
            elif u < .70: c.barrier()
            elif d < 2 and u < .86:
                t = r.choice([(k1, r.randint(0, 3)), (c.clbits[r.randrange(3)], r.randint(0, 1)), (k2, r.randint(0, 1))])
                with c.if_test(t) as els: body(d+1, r.randint(1, 3))
                if r.random() < .5:
                    with els: body(d+1, r.randint(1, 3))
            elif d < 2 and u < .91:
                p = Parameter(f"i{r.randrange(10**9)}")
                with c.for_loop(range(r.randint(1, 3)), p) as i: c.rx(i*r.choice([.5, PI/2, PI]), w); body(d+1, r.randint(1, 2))
            elif d < 2 and u < .95:
                with c.switch(k1) as case:
                    with case(0): body(d+1, 1)
                    with case(1, 2): body(d+1, 2)
                    with case(case.DEFAULT): c.x(w)
            elif d == 0 and bud[0] > 0:
                b = r.randrange(3); bud[0] -= 1
                with c.while_loop((c.clbits[b], 0)): c.x(w); c.measure(w, b)   # ends after at most two rounds
    body(0, r.randint(4, 10)); 
    if r.random() < .5: c.measure(range(min(2, n)), range(min(2, n)))
    return c
FAM = {k[4:]: v for k, v in list(globals().items()) if k.startswith("fam_")}
BASIS = {"cx": ["rz", "sx", "x", "cx"], "ecr": ["rz", "sx", "x", "ecr"], "cz_rzz": ["rz", "rx", "sx", "x", "cz", "rzz"], "u_cx": ["u", "cx"], "u3_cz": ["u3", "cz"], "u1u2u3": ["u1", "u2", "u3", "cx"],
         "r_cz": ["r", "cz"], "ion": ["rx", "ry", "rz", "rxx"], "rzx": ["rz", "sx", "rzx"], "p_cp": ["p", "h", "cp"], "rxry_cx": ["rx", "ry", "cx"], "none": None}
def topo(kind, n, r):
    if kind == "full": return None
    if kind == "line": return CouplingMap.from_line(n)
    if kind == "line+2": return CouplingMap.from_line(n+2)
    if kind == "star": return CouplingMap([[0, i] for i in range(1, n)] + [[i, 0] for i in range(1, n)]) if n > 1 else None
    if kind == "dir_line": return CouplingMap([[i, i+1] if r.random() < .5 else [i+1, i] for i in range(n-1)]) if n > 1 else None
def hetero(n, r, dur=False):
    """Target with a different native two-qubit gate per edge,."""
    t = Target(num_qubits=n, dt=1e-9) if dur else Target(num_qubits=n); one = {(i,): InstructionProperties(duration=5e-8, error=1e-4) for i in range(n)}; a = Parameter("a")
    t.add_instruction(L.RZGate(a), {(i,): InstructionProperties(duration=0, error=0) for i in range(n)}); t.add_instruction(L.SXGate(), dict(one)); t.add_instruction(L.XGate(), dict(one))
    E = {}
    for i in range(n-1):
        d = E.setdefault(r.choice(["cx", "cz", "ecr", "rzz"]), {}); p = InstructionProperties(duration=3e-7, error=r.uniform(1e-3, 1e-2)); d[(i, i+1)] = p; d[(i+1, i)] = p
    for g, ed in E.items(): t.add_instruction(L.RZZGate(a) if g == "rzz" else STD[g], ed)
    if "rzz" in E: t.add_instruction(L.RXGate(a), dict(one))
    from qiskit.circuit import Measure
    t.add_instruction(Measure(), {(i,): InstructionProperties(duration=1e-6, error=1e-2) for i in range(n)})
    if dur: t.add_instruction(Delay(a), {(i,): None for i in range(n)})
    return t
def config(r, n, dyn):
    c = {"level": r.choice([0, 1, 2, 2, 3, 3]), "seed": r.randrange(10**6)}
    if n > 1 and r.random() < .2 and not dyn: c["target"] = r.randrange(10**6); return c
    c["basis"] = r.choice(list(BASIS)); c["topo"] = r.choice(["full", "line", "line+2", "star", "dir_line"]); c["tseed"] = r.randrange(10**6)
    if c["basis"] == "none" : c["topo"] = r.choice(["full", "line"])
    if c["basis"] in ("p_cp", "rzx", "ion", "r_cz") and c["topo"] == "dir_line": c["topo"] = "line"
    if r.random() < .3: c["layout_method"] = r.choice(["trivial", "dense", "sabre"])
    if r.random() < .25: c["routing_method"] = "sabre" if dyn else r.choice(["basic", "lookahead", "sabre"])
    if r.random() < .25 and c["basis"] != "none": c["translation_method"] = "translator"
    return c
def compile_(P, cfg):
    n = P.num_qubits; kw = {k: v for k, v in cfg.items() if k.endswith("_method")}; kw.update(optimization_level=cfg["level"], seed_transpiler=cfg["seed"], qubits_initially_zero=False)
    if "target" in cfg: return transpile(P, target=hetero(n, random.Random(cfg["target"])), **kw)
    cm = topo(cfg["topo"], n, random.Random(cfg["tseed"])); b = BASIS[cfg["basis"]]
    if cfg["basis"] == "none": b = None if cm is None else None
    return transpile(P, basis_gates=b, coupling_map=cm, **kw)
def make(fam, seed):
    r = random.Random(f"{fam}/{seed}"); n = r.choice([1, 2, 2, 3, 3, 4, 5, 6, 8]) if fam != "dyn" else r.choice([1, 2, 3, 4])
    n = max(n, {"mixed": 1}.get(fam, 2)) if fam != "dyn" else n
    return FAM[fam](r, n)
