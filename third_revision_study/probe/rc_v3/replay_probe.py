"""Replay of every fault trigger in the v1.2.1 package against ONE installed Qiskit release.
Trigger circuits are copied from the package's own verifiers (scripts/verify_*.py, targeted.py,
expansion/probe.py). Prints one JSON object."""
import json, math, random, sys, hashlib
import numpy as np
from comparators import *
from qiskit import QuantumCircuit, QuantumRegister, AncillaRegister, transpile
from qiskit.circuit.library import PermutationGate
from qiskit.transpiler import PassManager, CouplingMap, passes
R = {}
def rec(pr, fn):
    try: R[pr] = fn()
    except Exception as e: R[pr] = {"raised": f"{type(e).__name__}: {str(e)[:160]}"}

def t14603():
    qc = QuantumCircuit(5); qc.h(1); qc.swap(1, 2); qc.swap(4, 3); qc.append(PermutationGate([1, 2, 0]), [1, 2, 3])
    full = transpile(qc, coupling_map=CouplingMap.from_line(5), basis_gates=["cx", "rz", "sx", "x"], optimization_level=3, seed_transpiler=1234)
    d = {"full_pipeline": all_verdicts(qc, full)}
    try: PassManager([passes.ElidePermutations()]).run(qc); d["adapter"] = "accept"
    except Exception as e: d["adapter"] = "reject"; d["isolated_error"] = f"{type(e).__name__}: {str(e)[:100]}"
    return d
def t14919():
    def rl(n, rng):
        l = list(range(n)); rng.shuffle(l); cm = CouplingMap([[a, b] for a, b in zip(l[:-1], l[1:])]); cm.make_symmetric(); return cm
    d = {}
    for name in ("sabre", "lookahead", "basic"):
        rng = random.Random(0); n = 5; qc = QuantumCircuit(n)
        for i in range(n):
            for j in range(n):
                if i != j: qc.cx(i, j)
        qc.barrier(); qc.compose(qc.inverse(), qc.qubits, inplace=True)
        try:
            g = {"sabre": lambda c, s: passes.SabreSwap(c, seed=s, trials=1), "lookahead": lambda c, s: passes.LookaheadSwap(c),
                 "basic": lambda c, s: passes.BasicSwap(c)}[name]
            pm = PassManager([passes.SetLayout(list(range(n))), passes.ApplyLayout()]) + PassManager([g(rl(n, rng), i) for i in range(5)])
            r = pm.run(qc); d[name] = all_verdicts(qc, r); d[name]["routing_permutation"] = [int(x) for x in r.layout.routing_permutation()]
        except Exception as e: d[name] = {"raised": f"{type(e).__name__}: {str(e)[:120]}"}
    return d
def t15024():
    a = QuantumRegister(2, "a"); b = AncillaRegister(1, "b"); qc = QuantumCircuit(b, a); qc.x(0); d = {}
    for o in range(4):
        t = transpile(qc, initial_layout=[0, 1, 2], optimization_level=o, seed_transpiler=1234)
        v = all_verdicts(qc, t); s = sorted((r.name, len(r)) for r in t.layout.initial_layout.get_registers())
        v["adapter"] = _v(s == [("a", 2), ("b", 1)]); d[f"opt{o}"] = v
    return d
def t14956():
    qc = QuantumCircuit(1); qc.x(0); qc.rx(0.2, 0)
    return all_verdicts(qc, PassManager([passes.CommutativeCancellation()]).run(qc))
def t16201():
    from qiskit.transpiler.passes import UnrollForLoops
    body = QuantumCircuit(1, global_phase=math.pi / 7); body.x(0)
    qc = QuantumCircuit(1); qc.for_loop(range(3), None, body, [0], [])
    out = PassManager([UnrollForLoops()]).run(qc)
    ref = QuantumCircuit(1)
    for _ in range(3): ref.compose(body, inplace=True)      # semantics of the loop written out by hand
    ref.global_phase = 3 * math.pi / 7
    v = all_verdicts(ref, out); v["note"] = "reference is the loop body repeated three times; the input has control flow"
    v["tracker_on_input"] = c_phase(qc, out)[0]; return v
def t16215():
    from qiskit.transpiler.passes.routing.commuting_2q_gate_routing import SwapStrategy, Commuting2qGateRouter
    c = QuantumCircuit(4, global_phase=0.3); c.h(0); c.cx(0, 1)
    return all_verdicts(c, PassManager([Commuting2qGateRouter(SwapStrategy.from_line([0, 1, 2, 3]))]).run(c))
def t15943():
    from qiskit.transpiler.passes import TemplateOptimization
    t = QuantumCircuit(2); t.cx(0, 1); t.cx(0, 1); c = QuantumCircuit(2, global_phase=math.pi / 4); c.cx(0, 1); c.cx(0, 1)
    return all_verdicts(c, TemplateOptimization([t])(c))
def t16237():
    from qiskit.transpiler.passes import ConsolidateBlocks
    return {"names": [ConsolidateBlocks(basis_gates=b).basis_gate_name for b in (["ryy", "rzz"], ["ecr", "cx", "cz"])]}
def fp(c):
    ops = [(i.operation.name, tuple(c.find_bit(q).index for q in i.qubits), [str(p) for p in i.operation.params]) for i in c.data]
    try: lay = c.layout.final_index_layout()
    except Exception: lay = None
    return hashlib.sha1((repr(ops) + repr(lay)).encode()).hexdigest()[:12]
def t14730():
    from qiskit.circuit import ParameterVector
    from qiskit.transpiler import generate_preset_pass_manager
    from qiskit.providers.fake_provider import GenericBackendV2
    ps = ParameterVector("t", 3); c = QuantumCircuit(3)
    for i, p in enumerate(ps): c.rx(p, i)
    c.measure_all(); be = GenericBackendV2(10, noise_info=True, seed=123); L = []
    for _ in range(10):
        L.append(fp(generate_preset_pass_manager(optimization_level=3, target=be.target, seed_transpiler=123).run(c)))
    return {"raw": L}
def t15040():
    from qiskit.circuit import Barrier
    from qiskit.converters import circuit_to_dag
    qc = QuantumCircuit(100); L = circuit_to_dag(qc); L.apply_operation_back(Barrier(100), qc.qubits, []); Q = circuit_to_dag(qc); Q.apply_operation_back(Barrier(100), qc.qubits, [])
    return {"structurally_equal": bool(L.structurally_equal(Q))}
def t14763():
    from qiskit.converters import circuit_to_dag
    qc = QuantumCircuit(21)
    for _ in range(2):
        for a, b in zip(qc.qubits[:-1], qc.qubits[1:]): qc.cz(a, b)
    qc.cz(qc.qubits[-1], qc.qubits[0]); P = passes.CommutativeCancellation(); f = P.run(circuit_to_dag(qc))
    return {"structurally_unequal": sum(not f.structurally_equal(passes.CommutativeCancellation().run(circuit_to_dag(qc))) for _ in range(10))}
import os
which = sys.argv[1].split(",")
for pr in which: rec(pr, globals()["t" + pr])
import qiskit
print("JSON:" + json.dumps({"qiskit": qiskit.__version__, "hashseed": os.environ.get("PYTHONHASHSEED"), "res": R}))
