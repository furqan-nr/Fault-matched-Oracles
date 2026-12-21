"""Exhaustive check of the built-in synthesis plugins against reference matrices built here from the documented action."""
import sys, json, warnings, itertools, random, signal; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
import indep; from indep import *; import qiskit, qiskit.circuit.library as L
from qiskit import QuantumCircuit; from qiskit.quantum_info import SparsePauliOp
from qiskit.transpiler import PassManager; from qiskit.transpiler.passes import HighLevelSynthesis, HLSConfig, UnitarySynthesis
from qiskit.transpiler.passes.synthesis.high_level_synthesis import HighLevelSynthesisPluginManager as M
_m = indep.matrix
def matrix(op):                                       # multi-controlled multi-target gates, which the frozen simulator lacks
    if op.name.split("_o")[0] == "mcmt":
        B = _m(op.base_gate); R = B
        for _ in range(op.num_target_qubits-1): R = np.kron(B, R)
        return ctrl(R, op.num_ctrl_qubits, op.ctrl_state)
    return _m(op)
indep.matrix = matrix
def perm(n, f):
    R = np.zeros((2**n,)*2, complex)
    for x in range(2**n): R[f(x), x] = 1
    return R
bits = lambda x, lo, n: (x >> lo) & ((1 << n)-1)
OPS = []
for k in range(1, 7):
    for cs in sorted({2**k-1, 0, 2**k//3}): OPS.append(("mcx", L.MCXGate(k, ctrl_state=cs) if k > 2 else L.XGate().control(k, ctrl_state=cs, annotated=False), perm(k+1, lambda x, k=k, cs=cs: x ^ (1 << k) if bits(x, 0, k) == cs else x)))
for n in (2, 3, 4, 5):
    OPS.append(("qft", L.QFTGate(n), np.array([[e(2*math.pi*a*b/2**n) for a in range(2**n)] for b in range(2**n)])/2**(n/2)))
    for s in range(3):
        p = list(range(n)); random.Random(s*10+n).shuffle(p); OPS.append(("permutation", L.PermutationGate(p), perm(n, lambda x, p=p: sum(((x >> p[i]) & 1) << i for i in range(len(p))))))
        g = np.random.default_rng(s*10+n)
        while True:
            A = g.integers(0, 2, (n, n)); 
            if round(np.linalg.det(A)) % 2: break
        OPS.append(("linear_function", L.LinearFunction(A.astype(bool)), perm(n, lambda x, A=A: sum((int(A[i] @ [(x >> j) & 1 for j in range(len(A))]) % 2) << i for i in range(len(A))))))
for n in (1, 2, 3):
    OPS.append(("ModularAdder", L.ModularAdderGate(n), perm(2*n, lambda x, n=n: bits(x, 0, n) | ((bits(x, 0, n)+bits(x, n, n)) % 2**n) << n)))
    OPS.append(("HalfAdder", L.HalfAdderGate(n), perm(2*n+1, lambda x, n=n: bits(x, 0, n) | (bits(x, 0, n)+bits(x, n, n)) << n if not x >> 2*n else x), [2*n])); OPS.append(("FullAdder", L.FullAdderGate(n), perm(2*n+2, lambda x, n=n: (x & 1) | bits(x, 1, n) << 1 | ((x & 1)+bits(x, 1, n)+bits(x, n+1, n)) << (n+1) if not x >> (2*n+1) else x), [2*n+1]))
    for v in range(0, 2**n+1): 
        try: OPS.append((f"IntComp", L.IntegerComparatorGate(n, v), perm(n+1, lambda x, n=n, v=v: x ^ (1 << n) if bits(x, 0, n) >= v else x)))
        except Exception: pass
for n in (1, 2): OPS.append(("Multiplier", L.MultiplierGate(n), perm(4*n, lambda x, n=n: x | (bits(x, 0, n)*bits(x, n, n)) << 2*n if not x >> 2*n else x), list(range(2*n, 4*n))))
for n, w in ((2, [1, 1]), (2, [1, 2]), (3, [1, 1, 2])): g_ = L.WeightedSumGate(n, w); OPS.append(("WeightedSum", g_, perm(g_.num_qubits, lambda x, n=n, w=w: x | sum(w[i]*((x >> i) & 1) for i in range(n)) << n if not x >> n else x), list(range(n, g_.num_qubits))))
for b in (L.XGate(), L.ZGate(), L.YGate(), L.PhaseGate(.3), L.SXGate(), L.HGate(), L.RZGate(.7)):
    for c, t in ((1, 1), (2, 1), (2, 2), (3, 1), (3, 2)):
        for cs in (None, 0, 1):
            B = matrix(b); R = B
            for _ in range(t-1): R = np.kron(B, R)
            OPS.append(("mcmt", L.MCMTGate(b, c, t, ctrl_state=cs), ctrl(R, c, cs)))
PA = dict(I=I2, X=X, Y=Y, Z=Z)
for lab in (["X"], ["ZZ"], ["XYZ"], ["XX", "YY"], ["XX", "YY", "ZZ"], ["ZI", "IZ", "II"], ["III"], ["ZZI", "IZZ", "ZIZ", "III"], ["XXX", "YYI"], ["XZY", "II" + "I"]):
    for t in (.3, math.pi/2, math.pi, 2*math.pi):
        R = 1
        for i, l in enumerate(lab):
            K = np.eye(1)
            for ch in l: K = np.kron(K, PA[ch])
            R = (math.cos(t*(i+1)*.5)*np.eye(len(K)) - 1j*math.sin(t*(i+1)*.5)*K) @ (R if i else np.eye(len(K)))
        OPS.append(("PauliEvolution", L.PauliEvolutionGate(SparsePauliOp(lab, [.5*(i+1) for i in range(len(lab))]), t), R))
def al(*a): raise TimeoutError
signal.signal(signal.SIGALRM, al); m = M(); out = []; cnt = {}
for kind, op, R, *zw in OPS:                         # zw: operand wires whose documented input is |0>
    for nm in m.method_names(op.name):
        for extra in (0, 2):
            for clean in (False, True):
                if extra == 0 and clean: continue
                n = op.num_qubits; q = QuantumCircuit(n+extra); q.append(op, range(n))
                try:
                    signal.alarm(30); T = PassManager([HighLevelSynthesis(HLSConfig(use_default_on_unspecified=False, **{op.name: [nm]}), qubits_initially_zero=clean)]).run(q); signal.alarm(0)
                    if any(i.operation.name == op.name and i.operation.num_qubits == n for i in T.data) and len(T.data) == 1: v = ("not applied", None)
                    else:
                        g = np.random.default_rng(1); N = n+extra; z = g.normal(size=(2, N, 2)) + 1j*g.normal(size=(2, N, 2)); z /= np.linalg.norm(z, axis=2, keepdims=True)
                        if clean: z[:, n:] = [1, 0]          # clean: idle and operand wires of the circuit are all |0>; only idle ones are tested so
                        if zw: z[:, zw[0]] = [1, 0]
                        s = np.ones((1, 2), complex)
                        for i in range(N): s = np.stack([np.kron(z[j, i], s[:, j]) for j in range(2)], 1)
                        o = (apply(s, R, list(range(n))).conj()*run_static(T, s)).sum(0)
                        v = ("semantic", float(abs(o).min())) if abs(abs(o)-1).max() > 1e-8 or abs(cmath.phase(o[0]*o[1].conjugate())) > 1e-6 else (("phase", cmath.phase(o[0])) if abs(cmath.phase(o[0])) > 1e-6 else ("accept", None))
                except BaseException as ex: signal.alarm(0); v = ("error", repr(ex)[:120])
                cnt[v[0]] = cnt.get(v[0], 0)+1
                if v[0] in ("semantic", "phase", "error"): out.append(dict(op=op.name, label=str(op.params)[:80], n=n, plugin=nm, extra=extra, clean=clean, ctrl=getattr(op, "ctrl_state", None), v=v[0], d=v[1]))
print(qiskit.__version__, cnt); json.dump(dict(version=qiskit.__version__, counts=cnt, fails=out), open(sys.argv[1], "w"), indent=0)
import collections
for k, c in collections.Counter((o["op"], o["plugin"], o["v"], o["extra"], o["clean"], str(o["d"])[:70] if o["v"] == "error" else "") for o in out).items(): print(c, k, next((o["label"], o["n"], o["ctrl"], o["d"]) for o in out if (o["op"], o["plugin"], o["v"], o["extra"], o["clean"]) == k[:5]))
