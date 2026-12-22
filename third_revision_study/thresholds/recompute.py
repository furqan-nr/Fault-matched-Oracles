"""Tasks 6/7: archived rows of the family study and search under frozen, amended and swept thresholds. No new compilations."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import json,collections,random,sys,math
S=ROOT+"/second_revision_study/"; sys.path.insert(0,S)
from gen import *
def wil(k,n,z=1.959964): p=k/n; d=1+z*z/n; c=(p+z*z/2/n)/d; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return 100*max(0,c-h),100*(c+h)
FM=[f for f in FAM if f!="dyn"]; opt=lambda c:any(k.endswith("_method") for k in c); J=lambda c:json.dumps(c,sort_keys=True)
base=[]
for s in range(100):
    for fam in FM:
        r=random.Random(f"cfg/{fam}/{s}"); P=make(fam,s); base.append((fam,s,[config(r,P.num_qubits,False) for _ in range(6)]))
nd=sum(any(not opt(c) for c in cf) for _,_,cf in base); print("circuits",len(base),"with >=1 default config",nd)
out={}
for v in "2.0.0 2.1.2 2.2.0 2.4.2 2.5.2 2.6.3".split():
    R=[json.loads(l) for l in open(S+f"runs/pipe_{v}_0.jsonl")]; D={(r["fam"],r["s"],J(r["c"])):r for r in R if r["s"]<100}
    def rate(tm,tp,default,kinds=("phase","semantic")):
        b=set(); elig=set(); alljudged=set()
        for fam,s,cf in base:
            js=0; use=[c for c in cf if not(default and opt(c))]
            for c in use:
                r=D.get((fam,s,J(c)))
                if r is None: js+=1; continue
                if r["v"]=="error": continue
                js+=1
                if r["v"]=="phase" and "phase" in kinds and abs(r["d"])>tp: b.add((fam,s))
                if r["v"]=="semantic" and "semantic" in kinds and 1-r["d"]>tm: b.add((fam,s))
            if js: elig.add((fam,s))
            if use and js==len(use): alljudged.add((fam,s))
        return len(b),len(elig),len(alljudged)
    o={}
    for nm,(tm,tp) in dict(frozen=(1e-8,1e-6),amended=(1e-6,1e-4)).items():
        for df in (True,False):
            for kd in (("phase",),("semantic",),("phase","semantic")):
                k,e,a=rate(tm,tp,df,kd); N=nd if df else 1000; o[f"{nm}|{'default' if df else 'all'}|{'+'.join(kd)}"]=dict(k=k,N=N,eligible=e,all_judged=a,pct=100*k/N,wilson=wil(k,N))
    # sensitivity
    o["sweep_default_phase"]={f"{t:g}":rate(1,t,True,("phase",))[0] for t in(1e-7,1e-6,1e-5,1e-4,1e-3)}
    o["sweep_all_phase"]={f"{t:g}":rate(1,t,False,("phase",))[0] for t in(1e-7,1e-6,1e-5,1e-4,1e-3)}
    o["sweep_default_semantic"]={f"{t:g}":rate(t,9,True,("semantic",))[0] for t in(1e-9,1e-8,1e-7,1e-6,1e-5,1e-4)}
    out[v]=o; print("==",v)
    for k,x in o.items(): print("  ",k,x if "sweep" in k else f"{x['k']}/{x['N']} {x['pct']:.2f}% [{x['wilson'][0]:.2f},{x['wilson'][1]:.2f}] elig {x['eligible']} alljudged {x['all_judged']}")
json.dump(out,open("family_rates.json","w"),indent=1)
# full search on 2.6.3 and main
for v in("2.6.3","main"):
    R=[json.loads(l) for l in open(S+f"runs/pipe_{v}_0.jsonl")]; err=collections.defaultdict(int); typ=collections.Counter(); 
    for r in R:
        if r["v"]=="error": err[(r["fam"],r["s"])]+=1; t=r["d"]; typ["translation" if "Unable to translate" in t else t[:90]]+=1
    print(v,"circuits with any missing verdict",len(err),"with none judged",sum(x==6 for x in err.values()),"all six judged",4400-len(err)); print("  ",dict(typ))
    dev={ (r["fam"],r["s"]) for r in R if r["v"] in("phase","semantic","quantum","classical")}
    print("   deviation rows",sum(r["v"]!="error" for r in R),"circuits",len(dev),"upper bound 0 of N:", {N:round(wil(0,N)[1],4) for N in (4400,4400-len(err))}, "dev circuits all wilson",wil(len(dev),4400))
    for r in R:
        if r["v"]=="phase": print("   phase row",r)
print({k:tuple(round(x,2) for x in wil(*k)) for k in ((4,40),(2,40),(0,40),(8,1000),(94,144),(24,180),(1,180),(4,180),(11,180),(0,985))})
