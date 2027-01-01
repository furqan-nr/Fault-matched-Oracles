"""Exploratory, after the run: the same inversion of one basis state, left as one multi-controlled phase gate that the checker reads directly."""
from e2 import *; import strict_qcec as S
S.KEEP=set(S.KEEP)|{"mcphase"}
for n in(12,16,32,64,96):
    for nm in GEN:
        P=GEN[nm](n,random.Random(f"{nm}{n}0")); T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=0); L=T.layout; f=list(L.final_index_layout(filter_ancillas=True)) if L else list(range(n))
        r=random.Random(f"n/{nm}/{n}"); b=[r.random()<.5 for _ in f]; M=T.copy(); [M.x(w) for w,x in zip(f,b) if not x]; M.mcp(math.pi,f[:-1],f[-1]); [M.x(w) for w,x in zip(f,b) if not x]; M._layout=T._layout
        t=time.time(); print(n,nm,limited(lambda:S.strict(P,M,timeout=20.)),round(time.time()-t,2),flush=True)
