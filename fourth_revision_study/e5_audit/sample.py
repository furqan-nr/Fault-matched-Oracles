"""Draws the 600 cases of PROTOCOL_E5 (numpy seed 20261223)."""
import json,glob,os,numpy as np
ROOT=os.environ.get("FMO_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../..")); r=np.random.default_rng(20261223); S=[]; bad=[]; ok=[]
for f in sorted(glob.glob(ROOT+"/release_campaign/campaign/*_P_0.json")):
    d=json.load(open(f))
    for i,x in enumerate(d["out"]):
        if "raised" in x: continue
        (ok if x["probe"]=="accept" else bad).append(dict(kind="campaign",v=d["qiskit"],row=i,old=x["probe"],circ=x["circ"],top=x["top"],basis=x["basis"],opt=x["opt"]))
print("campaign rejected",len(bad),"accepted",len(ok)); S+=[bad[i] for i in r.choice(len(bad),150,replace=False)]+[ok[i] for i in r.choice(len(ok),150,replace=False)]
bad=[]; ok=[]
for f in sorted(glob.glob(ROOT+"/third_revision_study/thresholds/fam_*.jsonl")):
    v=f.split("fam_")[1][:-6]
    for l in open(f):
        x=json.loads(l)
        if "mag" not in x or x["f"]=="dyn": continue
        o="semantic" if x["mag"]>1e-8 or x["spread"]>1e-6 else "phase" if abs(x["ph"])>1e-6 else "accept"
        (ok if o=="accept" else bad).append(dict(kind="family",v=v,f=x["f"],s=x["s"],j=x["j"],old=o,ph=x["ph"],mag=x["mag"]))
print("family rejected",len(bad),"accepted",len(ok)); S+=[bad[i] for i in r.choice(len(bad),150,replace=False)]+[ok[i] for i in r.choice(len(ok),150,replace=False)]
json.dump(S,open("sample.json","w"),indent=0)
