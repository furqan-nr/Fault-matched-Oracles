"""Agreement of three strict checks (independent simulator, materialised QCEC, decision-diagram check) on ordinary compilations and on copies with one change."""
import sys, json, random, collections, warnings, signal; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
from indep import *; from gen import *; from strict_qcec import strict, qc; import qiskit
def al(*a): raise TimeoutError
signal.signal(signal.SIGALRM, al); C = collections.Counter(); bad = []
N = {"accept": "accept", "phase": "phase", "semantic": "semantic_or_layout", "record": "record"}
for s in range(int(sys.argv[1]), int(sys.argv[2])):
    for fam in FAM:
        if fam in ("dyn", "param"): continue
        P = make(fam, s); r = random.Random(f"agree/{fam}/{s}"); P.global_phase = P.global_phase + r.uniform(-3, 3)
        for _ in range(3):
            c = config(r, P.num_qubits, False)
            try:
                signal.alarm(20); T = compile_(P, c); D = transpile(P, basis_gates=["u", "cx"], optimization_level=0, qubits_initially_zero=False); signal.alarm(0)
                # QCEC has no import for gates with modifiers, so the input is first lowered to u and cx, and the lowering is verified with the independent simulator
                if compare_static(P, D, list(range(P.num_qubits)), list(range(P.num_qubits)))[0] != "accept": C["lowering not exact"] += 1; continue
            except BaseException as e: signal.alarm(0); C["no compilation"] += 1; continue
            D._layout = None; f = layouts(P.num_qubits, T)[1]
            for tag in ("none", "phase", "rz", "swap"):
                M = T.copy()
                if tag == "phase": M.global_phase = M.global_phase + r.choice([math.pi, math.pi/2, .3, 1e-3])
                if tag == "rz": M.rz(r.choice([math.pi, .3, .01]), f[0])
                if tag == "swap":
                    if len(f) < 2: continue
                    M.swap(f[0], f[1])
                a = N[compare_static(P, M)[0]]
                try: signal.alarm(40); b = strict(D, M); signal.alarm(0)
                except BaseException as e: signal.alarm(0); b = type(e).__name__
                try: p = qc(D, M)
                except BaseException as e: p = type(e).__name__
                C[f"{tag}|{a}|{b}|{p}"] += 1
                if a != b: bad.append((fam, s, c, tag, a, b, p, compare_static(P, M)[1]))
print(qiskit.__version__, sum(v for k, v in C.items() if "|" in k)); [print(v, k) for k, v in sorted(C.items())]; json.dump(dict(version=qiskit.__version__, counts=C, bad=bad), open(sys.argv[3], "w"), indent=0, default=float); [print(b) for b in bad[:8]]
