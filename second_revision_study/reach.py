import json,collections,sys; sys.path.insert(0,'.')
from gen import *; import random
# configurations are regenerated from the seeds (the generator is deterministic), so every compilation has a denominator
FM=[f for f in FAM if f!="dyn"]; out={}
def opt(c): return sorted(k for k in c if k.endswith("_method"))
base=[]
for s in range(100):
    for fam in FM:
        r=random.Random(f"cfg/{fam}/{s}"); P=make(fam,s)
        cf=[config(r,P.num_qubits,False) for _ in range(6)]; base.append((fam,s,cf,P.num_qubits))
for v in "2.0.0 2.1.2 2.2.0 2.4.2 2.5.2 2.6.3".split():
    try: R=[json.loads(l) for l in open(f"runs/pipe_{v}_0.jsonl")]
    except Exception: continue
    R=[r for r in R if r["s"]<100 and r["fam"]!="dyn"]; key=lambda r:(r["fam"],r["s"],json.dumps(r["c"],sort_keys=True)); D={key(r):r for r in R}
    d=dict(comp=0,phase=0,sem=0,err=0,dc=0,dphase=0,round=0); cir=collections.defaultdict(set); cird=collections.defaultdict(set); circ_default=set()
    for fam,s,cf,n in base:
        for c in cf:
            r=D.get((fam,s,json.dumps(c,sort_keys=True))); df=not opt(c); d["comp"]+=1; d["dc"]+=df
            if df: circ_default.add((fam,s))
            if r is None: continue
            x=r["v"]; y=r["d"]
            if x=="error": d["err"]+=1
            elif x=="phase" and abs(y)>1e-4: d["phase"]+=1; cir[fam].add(s); d["dphase"]+=df; (cird[fam].add(s) if df else 0)
            elif x=="semantic" and y<1-1e-6: d["sem"]+=1
            else: d["round"]+=1
    out[v]=dict(d,circ=sum(map(len,cir.values())),circ_default=sum(map(len,cird.values())),n_default=len(circ_default),fam={f:len(cir[f]) for f in FM},famd={f:len(cird[f]) for f in FM})
    print(v,out[v])
json.dump(out,open("runs/reach.json","w"),indent=0)
