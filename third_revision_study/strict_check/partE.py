import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,time,random,warnings,statistics as st,math; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study")
exec(open(ROOT+"/second_revision_study/scale.py").read().split("out = []; F")[0].replace('sys.path.insert(0, ".")','0'))
from mqt import qcec
F=open(ROOT+"/third_revision_study/strict_check/partE.jsonl","w"); f=qc(ghz(4,None),ghz(4,None))   # warm-up
def timed(fn):
    w,c=time.perf_counter(),time.process_time(); r=fn(); return r,time.perf_counter()-w,time.process_time()-c
for nm,g in dict(ghz=ghz,qft=qft,layered=layered,toffoli=toffoli,clifft=clifft,ising=ising).items():
    for n in(8,16,32,64,96):
        for s in range(5):
            P=g(n,random.Random(f"{nm}{n}{s}")); P.global_phase=.3*s
            T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=s)
            d=dict(fam=nm,n=n,s=s,gates=[len(P.data),len(T.data)],expand=[],plain=[],strict=[],plain_v=set(),strict_v=set())
            for k in range(5):
                (A,B),w,c=timed(lambda:(materialise(P),materialise(T))); d["expand"].append([w,c]); d["expanded"]=[len(A.data),len(B.data)]
                for tag,x,y in(("plain",P,T),("strict",A,B)):
                    if "no_information" in d[tag+"_v"]: continue
                    v,w,c=timed(lambda:qc(x,y,timeout=20.)); d[tag].append([w,c]); d[tag+"_v"].add(v)
            d["plain_v"]=sorted(d["plain_v"]); d["strict_v"]=sorted(d["strict_v"]); F.write(json.dumps(d)+"\n"); F.flush()
print("done")
