import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import json,sys,random; S=ROOT+"/second_revision_study/"; sys.path.insert(0,S); from gen import *
opt=lambda c:any(k.endswith("_method") for k in c)
def f(p): 
    R=[json.loads(l) for l in open(p)]; R=[r for r in R if r["s"]<100 and r["fam"]!="dyn"]; b=[r for r in R if r["v"]=="phase" and abs(r["d"])>1e-4]
    return len({(r["fam"],r["s"]) for r in b}),len({(r["fam"],r["s"]) for r in b if not opt(r["c"])}),sum(r["v"]=="error" and r["d"].startswith("Timeout") for r in map(json.loads,open(p))),sum(r["v"]=="semantic" for r in R)
for v in "2.0.0 2.1.2 2.2.0 2.4.2 2.5.2 2.6.3".split(): print(v,"original (all,default,timeouts,semantic)",f(S+f"runs/pipe_{v}_0.jsonl"),"rerun",f(ROOT+f"/results/r2_kaggle/account1/runs/pipe_{v}_0.jsonl"))
import glob,collections
for p in sorted(glob.glob(ROOT+"/results/r2_kaggle/*/runs/agree_*.json")): d=json.load(open(p)); print(p[-30:],sum(n for k,n in d["counts"].items() if "|" in k),"QCEC timeouts",sum(n for k,n in d["counts"].items() if "Timeout" in k),"disagree",len(d["bad"]),{k:n for k,n in d["counts"].items() if "|" not in k})
