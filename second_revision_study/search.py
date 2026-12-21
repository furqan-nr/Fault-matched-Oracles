import sys, json, time, random, collections, warnings, signal, traceback; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
from indep import *; from gen import *
import qiskit
mode, lo, hi, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; NCFG = int(sys.argv[5]) if len(sys.argv) > 5 else 6
def al(*a): raise TimeoutError
signal.signal(signal.SIGALRM, al)
F = open(out, "w"); cnt = collections.Counter(); t0 = time.time()
def bind(P, T, r):
    v = {p.name: r.uniform(-6, 6) for p in P.parameters}; return P.assign_parameters({p: v[p.name] for p in P.parameters}), T.assign_parameters({p: v[p.name] for p in T.parameters})
def judge(P, T, dyn, r, **k):
    if P.parameters or T.parameters: P, T = bind(P, T, r)
    return compare_dyn(P, T, **{q: z for q, z in k.items() if q == "f"}) if dyn else compare_static(P, T, **k)
if mode == "single": from passes import PASSES
for s in range(lo, hi):
    for fam in FAM:
        r = random.Random(f"cfg/{fam}/{s}"); dyn = fam == "dyn"
        try: P = make(fam, s)
        except Exception as ex: cnt["gen_error"] += 1; F.write(json.dumps(dict(fam=fam, s=s, v="gen_error", e=repr(ex)[:200])) + "\n"); continue
        cnt["circuits"] += 1; n = P.num_qubits
        jobs = [("pipe", config(r, n, dyn)) for _ in range(NCFG)] if mode == "pipe" else [("pass", k) for k in PASSES]
        for kind, c in jobs:
            try:
                signal.alarm(20)
                if kind == "pipe": T = compile_(P, c); v, d = judge(P, T, dyn, r)
                else:
                    q = PASSES[c](P, n, random.Random(f"{s}{c}"))
                    if q is None: cnt[("na", c)] += 1; signal.alarm(0); continue
                    A, B, kw = q; v, d = judge(A, B, dyn, r, **kw)
                signal.alarm(0)
            except BaseException as ex:
                signal.alarm(0)
                if isinstance(ex, KeyboardInterrupt): raise
                v, d = "error", type(ex).__name__ + ": " + str(ex).strip().replace("\n", " ")[:160]
            cnt[(v, fam if kind == "pipe" else c)] += 1
            if v != "accept": F.write(json.dumps(dict(fam=fam, s=s, c=c, v=v, d=d)) + "\n"); F.flush()
json.dump(dict(version=qiskit.__version__, seconds=time.time()-t0, counts={"|".join(map(str, k)) if isinstance(k, tuple) else k: v for k, v in cnt.items()}), open(out + ".sum", "w"), indent=0)
print(qiskit.__version__, time.time()-t0, cnt)
