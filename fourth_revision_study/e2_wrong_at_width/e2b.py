"""E-2b. usage: e2b.py out.jsonl seed [seed ...] | e2b.py ghz out.jsonl"""
from e2 import *; import strict_qcec as S; import mqt.qcec.pyqcec as pq
S.KEEP=set(S.KEEP)|{"mcphase"}; N={"equivalent":"accept","equivalent_up_to_global_phase":"phase","not_equivalent":"semantic_or_layout"}
def v(P,M,th): 
    r=str(qcec.verify(S.materialise(P),S.materialise(M),run_alternating_checker=True,run_construction_checker=False,run_simulation_checker=False,run_zx_checker=False,timeout=20.,trace_threshold=th).equivalence).split(".")[-1]; return N.get(r,r)
def one_state(T,f,th,r):
    b=[r.random()<.5 for _ in f]; M=T.copy(); [M.x(w) for w,x in zip(f,b) if not x]; M.mcp(th,f[:-1],f[-1]); [M.x(w) for w,x in zip(f,b) if not x]; M._layout=T._layout; return M
if __name__=="__main__":
    if sys.argv[1]=="ghz":
        F=open(sys.argv[2],"w")
        for n in range(24,66,2):
            P=ghz(n,random.Random(0))
            for th in(math.pi,.01): F.write(json.dumps(dict(n=n,th=th,A=limited(lambda:v(P,one_state(P,list(range(n)),th,random.Random(f"{n}{th}")),1e-8))))+"\n"); F.flush()
        sys.exit()
    F=open(sys.argv[1],"a")
    for s in map(int,sys.argv[2:]):
        for n in(8,12,16,20,32,64,96):
            for nm,g in GEN.items():
                P=g(n,random.Random(f"{nm}{n}{s}")); P.global_phase=.3*s
                T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=s); L=T.layout; f=list(L.final_index_layout(filter_ancillas=True)) if L else list(range(n))
                for tag in("none","phase 0.3","rz 0.01","one state pi","one state 0.01"):
                    M=one_state(T,f,math.pi if tag.endswith("pi") else .01,random.Random(f"e2b/{nm}/{n}/{s}/{tag}")) if tag.startswith("one") else change(T,f,tag,random.Random(f"e2/{nm}/{n}/{s}/{tag}"))
                    for th in(1e-8,1e-12,0.):
                        t=time.perf_counter(); F.write(json.dumps(dict(fam=nm,n=n,s=s,tag=tag,th=th,A=limited(lambda:v(P,M,th)),t=round(time.perf_counter()-t,3)))+"\n"); F.flush()
    print("done",sys.argv[2:])
