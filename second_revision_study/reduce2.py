"""Greedy deletion to a smaller circuit that keeps the verdict. usage: reduce2.py runs/file.jsonl 'pass or pipe' verdict [k]"""
import sys, json, random, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
from indep import *; from gen import *; from passes import PASSES
def verdict(P, c, dyn, s):
    try:
        r = random.Random(0); n = P.num_qubits
        if isinstance(c, str):
            q = PASSES[c](P, n, random.Random(f"{s}{c}"))
            if q is None: return None, None, None
            A, B, kw = q
        else: A, B, kw = P, compile_(P, c), {}
        if A.parameters or B.parameters:
            v = {p.name: r.uniform(-6, 6) for p in sorted(P.parameters, key=lambda p: p.name)}; A = A.assign_parameters({p: v[p.name] for p in A.parameters}); B = B.assign_parameters({p: v[p.name] for p in B.parameters})
        return (*(compare_dyn(A, B, **{k: z for k, z in kw.items() if k == "f"}) if dyn else compare_static(A, B, **kw)), B)
    except Exception as e: return "error", type(e).__name__ + ":" + str(e)[:60], None
def drop(P, i):
    Q = P.copy_empty_like()
    for j, x in enumerate(P.data):
        if j != i: Q.append(x.operation, x.qubits, x.clbits)
    return Q
def shrink(P, c, dyn, s, want):
    ok = lambda Q: verdict(Q, c, dyn, s)[0] == want
    ch = True
    while ch:
        ch = False
        for i in reversed(range(len(P.data))):
            Q = drop(P, i)
            if ok(Q): P = Q; ch = True
        if P.global_phase != 0:
            Q = P.copy(); Q.global_phase = 0
            if ok(Q): P = Q; ch = True
        if not dyn:
            u = [k for k, q in enumerate(P.qubits) if any(q in x.qubits for x in P.data)]
            if 0 < len(u) < P.num_qubits:
                Q = QuantumCircuit(len(u), global_phase=P.global_phase); m = {P.qubits[k]: i for i, k in enumerate(u)}
                for x in P.data: Q.append(x.operation, [m[q] for q in x.qubits])
                if ok(Q): P = Q; ch = True
    return P
def show(P): return [(x.operation.name, [str(p)[:22] for p in x.operation.params], [P.find_bit(q).index for q in x.qubits]) for x in P.data], "gp", P.global_phase
if __name__ == "__main__":
    f, c, v = sys.argv[1:4]; k = int(sys.argv[4]) if len(sys.argv) > 4 else 3; done = 0; seen = set()
    for l in open(f):
        r = json.loads(l)
        if r["v"] != v or (r["c"] != c if c != "pipe" else isinstance(r["c"], str)): continue
        P = make(r["fam"], r["s"]); dyn = r["fam"] == "dyn"; Q = shrink(P, r["c"], dyn, r["s"], v); w = verdict(Q, r["c"], dyn, r["s"])
        key = tuple(sorted(x.operation.name for x in Q.data))
        if key in seen: continue
        seen.add(key); done += 1; print(r["fam"], r["s"], r["c"], w[:2], *show(Q)); 
        if w[2] is not None: print("   ->", *show(w[2]))
        if done >= k: break
