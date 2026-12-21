"""Single passes. Each entry maps (P, n, r) to (before, after, {a, f}) or None when the pass does not apply."""
import math
import qiskit.transpiler.passes as p
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import PassManager, CouplingMap, Target, InstructionDurations
from qiskit.circuit.library import XGate, YGate, ZGate, SXGate, HGate, TGate, TdgGate, SGate, SdgGate, RZGate, CXGate, CZGate, ECRGate, RXGate, RYGate, UGate
from qiskit.circuit.equivalence_library import SessionEquivalenceLibrary as SEL
from gen import BASIS, hetero
DYN = {"if_else", "for_loop", "while_loop", "switch_case", "measure", "reset", "box"}
CF = sorted(DYN | {"break_loop", "continue_loop", "barrier", "delay"})
isdyn = lambda c: any(i.operation.name in DYN for i in c.data)
low = lambda c, b: transpile(c, basis_gates=b, optimization_level=0, qubits_initially_zero=False)
def one(f, pre=None, dyn=True, maxn=9):
    def g(P, n, r):
        if n > maxn or (isdyn(P) and not dyn): return None
        A = low(P, pre if isinstance(pre, list) else BASIS[pre]) if pre else P
        A._layout = None; B = PassManager(f(n, r) if isinstance(f(n, r), list) else [f(n, r)]).run(A); i = list(range(n)); return A, B, dict(a=i, f=i)
    return g
def zero(f):                                         # the pass assumes that all wires start in |0>
    def g(*x): q = f(*x); return q and (q[0], q[1], dict(q[2], zero=True))
    return g
def route(f):
    def g(P, n, r):
        if n < 2 or isdyn(P): return None
        A = low(P, BASIS["cx"]); A._layout = None; pm = PassManager([f(CouplingMap.from_line(n), r)]); B = pm.run(A)
        L = pm.property_set["final_layout"]; i = list(range(n)); return A, B, dict(a=i, f=[L[q] for q in B.qubits] if L is not None else i)
    return g
b1 = lambda r: r.choice([k for k in BASIS if k != "none"]); W = list("uxyz")
PI4 = ["t", "tdg", "s", "sdg", "h", "cx", "x", "z", "cz"]
durs = InstructionDurations([(g, [q], t, "dt") for q in range(9) for g, t in dict(rz=0, sx=160, x=160, y=160, z=0, h=160, u=160, u3=160, measure=1000, reset=1000).items()] + [("cx", [a, b], 700, "dt") for a in range(9) for b in range(9) if a != b], dt=1e-9)
def dd(n, r):
    s = r.choice([[XGate(), XGate()], [XGate(), YGate(), XGate(), YGate()], [XGate()], [YGate(), YGate()], [YGate(), ZGate(), YGate(), ZGate()]]); return [p.TimeUnitConversion(durs), p.ALAPScheduleAnalysis(durs), p.PadDynamicalDecoupling(durs, s)]
PASSES = {
 "CommutativeCancellation": one(lambda n, r: p.CommutativeCancellation()), "CommutativeCancellation[rz,cx]": one(lambda n, r: p.CommutativeCancellation(basis_gates=["rz", "sx", "x", "cx"]), "cx"),
 "CommutativeCancellation[u1]": one(lambda n, r: p.CommutativeCancellation(basis_gates=["u1", "u2", "u3", "cx"]), "u1u2u3"), "CommutativeCancellation[p]": one(lambda n, r: p.CommutativeCancellation(basis_gates=["p", "h", "cp"])),
 "CommutativeInverseCancellation": one(lambda n, r: p.CommutativeInverseCancellation()), "CommutativeInverseCancellation[matrix]": one(lambda n, r: p.CommutativeInverseCancellation(matrix_based=True)),
 "CommutativeOptimization": one(lambda n, r: p.CommutativeOptimization()), "CommutativeOptimization[matrix]": one(lambda n, r: p.CommutativeOptimization(matrix_max_num_qubits=3)),
 "InverseCancellation": one(lambda n, r: p.InverseCancellation(run_default=True)), "OptimizeAnnotated": one(lambda n, r: p.OptimizeAnnotated()),
 "OptimizeAnnotated[basis]": one(lambda n, r: p.OptimizeAnnotated(equivalence_library=SEL, basis_gates=["u", "cx"])), "HighLevelSynthesis": one(lambda n, r: p.HighLevelSynthesis(qubits_initially_zero=False)),
 "HighLevelSynthesis[basis]": one(lambda n, r: p.HighLevelSynthesis(equivalence_library=SEL, basis_gates=["u", "cx"], qubits_initially_zero=False)),
 "RemoveIdentityEquivalent": one(lambda n, r: p.RemoveIdentityEquivalent()), "RemoveDiagonalGatesBeforeMeasure": one(lambda n, r: p.RemoveDiagonalGatesBeforeMeasure()), "OptimizeSwapBeforeMeasure": one(lambda n, r: p.OptimizeSwapBeforeMeasure()),
 "ResetAfterMeasureSimplification": one(lambda n, r: p.ResetAfterMeasureSimplification()), "ContractIdleWiresInControlFlow": one(lambda n, r: p.ContractIdleWiresInControlFlow()), "UnrollForLoops": one(lambda n, r: p.UnrollForLoops()),
 "RemoveResetInZeroState": one(lambda n, r: p.RemoveResetInZeroState()), "ConsolidateBlocks": one(lambda n, r: [p.Collect2qBlocks(), p.ConsolidateBlocks(force_consolidate=True)]),
 "ConsolidateBlocks[basis]": one(lambda n, r: [p.Collect2qBlocks(), p.ConsolidateBlocks(basis_gates=["rz", "sx", "x", "cx"])], "cx"), "Split2QUnitaries": one(lambda n, r: [p.Collect2qBlocks(), p.ConsolidateBlocks(force_consolidate=True), p.Split2QUnitaries()]),
 "Optimize1qGatesSimpleCommutation": one(lambda n, r: p.Optimize1qGatesSimpleCommutation(basis=["rz", "sx", "x", "cx"], run_to_completion=True), "cx"),
 "Optimize1qGates": one(lambda n, r: p.Optimize1qGates(["u1", "u2", "u3", "cx"]), "u1u2u3"), "Optimize1qGates[u,p]": one(lambda n, r: p.Optimize1qGates(["p", "u", "cx"]), ["u1", "u2", "u3", "cx"]),
 "TemplateOptimization": one(lambda n, r: p.TemplateOptimization(), "cx", False, 4), "HoareOptimizer": zero(one(lambda n, r: p.HoareOptimizer(size=4), None, False, 4)),
 "OptimizeCliffords": one(lambda n, r: [p.CollectCliffords(), p.OptimizeCliffords()], None, False), "CollectCliffords": one(lambda n, r: p.CollectCliffords(), None, False), "CollectCliffords[matrix]": one(lambda n, r: p.CollectCliffords(matrix_based=True), None, False),
 "CollectLinearFunctions": one(lambda n, r: p.CollectLinearFunctions(), None, False), "OptimizeCliffordT": one(lambda n, r: p.OptimizeCliffordT(), PI4, False), "ConvertToPauliRotations": one(lambda n, r: p.ConvertToPauliRotations(), PI4+["rz"], False),
 "LitinskiTransformation": one(lambda n, r: p.LitinskiTransformation(), PI4+["rz"], False), "LitinskiTransformation[ppr]": one(lambda n, r: p.LitinskiTransformation(use_ppr=True), PI4+["rz"], False), "SubstitutePi4Rotations": one(lambda n, r: p.SubstitutePi4Rotations()),
 "Decompose": one(lambda n, r: p.Decompose()), "UnrollCustomDefinitions": one(lambda n, r: p.UnrollCustomDefinitions(SEL, basis_gates=["u", "cx"])), "Unroll3qOrMore": one(lambda n, r: p.Unroll3qOrMore(basis_gates=["u", "cx"])),
 "PadDynamicalDecoupling": one(dd, "cx", False), "PadDelay": one(lambda n, r: [p.TimeUnitConversion(durs), p.ASAPScheduleAnalysis(durs), p.PadDelay(durations=durs)], "cx", False),
 "GateDirection": one(lambda n, r: p.GateDirection(CouplingMap([[i, i+1] if r.random() < .5 else [i+1, i] for i in range(n-1)]) if n > 1 else CouplingMap([[0, 1]])), ["cx", "cz", "ecr", "rzz", "rxx", "ryy", "rzx", "swap", "u"], True, 2),
 "BasicSwap": route(lambda c, r: p.BasicSwap(c)), "LookaheadSwap": route(lambda c, r: p.LookaheadSwap(c)), "SabreSwap": route(lambda c, r: p.SabreSwap(c, seed=r.randrange(1000))),
 "MergeAdjacentBarriers": one(lambda n, r: p.MergeAdjacentBarriers()),
}
for k, b in BASIS.items():
    if b is None: continue
    PASSES[f"BasisTranslator[{k}]"] = one(lambda n, r, b=b: [p.UnitarySynthesis(b), p.HighLevelSynthesis(equivalence_library=SEL, basis_gates=b, qubits_initially_zero=False), p.UnrollCustomDefinitions(SEL, b + CF), p.BasisTranslator(SEL, b + CF)])
    PASSES[f"Optimize1qGatesDecomposition[{k}]"] = one(lambda n, r, b=b: p.Optimize1qGatesDecomposition(b))
    if k != "p_cp": PASSES[f"UnitarySynthesis[{k}]"] = one(lambda n, r, b=b: [p.Collect2qBlocks(), p.ConsolidateBlocks(force_consolidate=True), p.UnitarySynthesis(b)])
PASSES["TwoQubitPeephole[hetero]"] = lambda P, n, r: None if n < 2 else one(lambda n, q: p.TwoQubitPeepholeOptimization(hetero(n, q)), None)(P, n, r)
PASSES["UnitarySynthesis[hetero]"] = lambda P, n, r: None if n < 2 else one(lambda n, q: [p.Collect2qBlocks(), p.ConsolidateBlocks(force_consolidate=True), p.UnitarySynthesis(target=hetero(n, q))])(P, n, r)
