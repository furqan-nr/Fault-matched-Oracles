"""Second compiler: the campaign circuits through pytket passes and routed pipelines; the probe oracle re-derived for
pytket's big-endian order reads CompilationUnit.initial_map and final_map."""
import json, math, random, sys
import numpy as np, pytket
from pytket.circuit import Circuit, OpType, Op, UnitID
from pytket.architecture import Architecture
from pytket.predicates import CompilationUnit
from pytket import passes as ps
from qiskit import QuantumCircuit
import campaign_circ as cc
H = math.pi
def conv(q):
    c = Circuit(q.num_qubits); c.add_phase(float(q.global_phase) / H)
    one = dict(h=OpType.H, s=OpType.S, sdg=OpType.Sdg, t=OpType.T, tdg=OpType.Tdg, x=OpType.X, y=OpType.Y, z=OpType.Z, sx=OpType.SX,
               cx=OpType.CX, cz=OpType.CZ, swap=OpType.SWAP, ecr=OpType.ECR, cy=OpType.CY, ccx=OpType.CCX)
    rot = dict(rx=OpType.Rx, ry=OpType.Ry, rz=OpType.Rz, p=OpType.U1, cp=OpType.CU1, rzz=OpType.ZZPhase, rxx=OpType.XXPhase, ryy=OpType.YYPhase, crx=OpType.CRx)
    for i in q.data:
        w = [q.find_bit(b).index for b in i.qubits]; nme = i.operation.name
        if nme in one: c.add_gate(one[nme], w)
        elif nme in rot: c.add_gate(rot[nme], float(i.operation.params[0]) / H, w)
        elif nme == "iswap": c.add_gate(OpType.ISWAP, 1.0, w)
        else: raise KeyError(nme)
    return c
def probe(P, cu, k=2, seed=0, fm=None):
    R = cu.circuit; n, m = P.n_qubits, R.n_qubits; pos = {w: i for i, w in enumerate(R.qubits)}
    a = [pos[cu.initial_map[q]] for q in P.qubits]; f = fm or [pos[cu.final_map[q]] for q in P.qubits]
    U, V = P.get_unitary(), R.get_unitary(); rng = np.random.default_rng(seed); ph = []
    for _ in range(k):
        s = rng.normal(size=(n, 2)) + 1j * rng.normal(size=(n, 2)); s /= np.linalg.norm(s, axis=1, keepdims=True)
        psi = np.ones(1)
        for i in range(n): psi = np.kron(psi, s[i])
        w = [np.array([1, 0])] * m
        for i in range(n): w[a[i]] = s[i]
        chi = np.ones(1)
        for x in w: chi = np.kron(chi, x)
        v = (V @ chi).reshape([2] * m); rest = [x for x in range(m) if x not in f]
        v = v.transpose(list(f) + rest).reshape(2 ** n, -1)[:, 0]
        o = np.vdot(U @ psi, v)
        if abs(abs(o) - 1) > 1e-9: return "semantic_or_layout", float(abs(o))
        ph.append(o)
    d = float(np.angle(np.mean(ph)))
    return ("phase" if abs(d) > 1e-7 else "accept"), d
rebase = ps.AutoRebase({OpType.CX, OpType.Rz, OpType.SX, OpType.X})
rb2 = ps.AutoRebase({OpType.CX, OpType.Rz, OpType.Rx})      # PauliSimp passes need a plain gate set
line = lambda n: Architecture([(i, i + 1) for i in range(n - 1)])
single = {"FullPeepholeOptimise": lambda n: ps.FullPeepholeOptimise(), "PeepholeOptimise2Q": lambda n: ps.PeepholeOptimise2Q(), "CliffordSimp": lambda n: ps.CliffordSimp(),
  "KAKDecomposition": lambda n: ps.KAKDecomposition(), "RemoveRedundancies": lambda n: ps.RemoveRedundancies(), "CommuteThroughMultis": lambda n: ps.CommuteThroughMultis(),
  "SynthesiseTket": lambda n: ps.SynthesiseTket(), "OptimisePhaseGadgets": lambda n: ps.OptimisePhaseGadgets(), "PauliSimp": lambda n: [rb2, ps.PauliSimp()], "GreedyPauliSimp": lambda n: [rb2, ps.GreedyPauliSimp()],
  "AutoRebase": lambda n: rebase, "SquashRzPhasedX": lambda n: ps.SquashRzPhasedX()}
rem = ps.RemoveImplicitQubitPermutation
pipe = {"route": lambda n: ps.SequencePass([ps.DecomposeMultiQubitsCX(), ps.DefaultMappingPass(line(n)), rem()]), "route8": lambda n: ps.SequencePass([ps.DecomposeMultiQubitsCX(), ps.DefaultMappingPass(line(8)), rem()]),
        "peephole+route+rebase": lambda n: ps.SequencePass([ps.FullPeepholeOptimise(), ps.DefaultMappingPass(line(n)), rebase, rem()])}
rows = []
for name, q in cc.CIRC:
    c = conv(q)
    from qiskit.quantum_info import Operator
    ok = abs(np.vdot(Operator(q.reverse_bits()).data, c.get_unitary())) / 2 ** c.n_qubits     # converter self-check
    exact = np.allclose(Operator(q.reverse_bits()).data, c.get_unitary(), atol=1e-8)
    for nm, mk in {**single, **pipe}.items():
        r = {"circ": name, "pass": nm, "conv_ok": bool(exact)}
        try:
            cu = CompilationUnit(c.copy()); [x.apply(cu) for x in (lambda y: y if isinstance(y, list) else [y])(mk(c.n_qubits))]
            if nm in single: rem().apply(cu)
            r["wires"] = cu.circuit.n_qubits; r["probe"], r["delta"] = probe(c, cu)
            if nm in pipe and c.n_qubits > 1:
                pos = {w: i for i, w in enumerate(cu.circuit.qubits)}; f = [pos[cu.final_map[x]] for x in c.qubits]; f[0], f[1] = f[1], f[0]
                r["record_mutant"] = probe(c, cu, fm=f)[0]
                cu.circuit.add_phase(0); P2 = c.copy(); P2.add_phase(0.3 / H); r["phase_mutant"] = probe(P2, cu)[0]
        except Exception as e: r["raised"] = f"{type(e).__name__}: {str(e)[:100]}"
        rows.append(r)
print("JSON:" + json.dumps({"pytket": pytket.__version__, "rows": rows}))
