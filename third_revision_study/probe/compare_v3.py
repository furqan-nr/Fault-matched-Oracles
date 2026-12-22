"""Every verdict of the new probe against the archived verdict of the released probe."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import json,glob,os,collections,csv
O="rc_v3/out/"; A=ROOT+"/release_campaign/"
def J(f):
    for l in open(f):
        if l.startswith("JSON:"): return json.loads(l[5:])
def flat(d,p=()):
    if isinstance(d,dict):
        if "probe" in d and isinstance(d["probe"],str): yield p,d["probe"],d.get("exact_operator")
        for k,v in d.items(): yield from flat(v,p+(k,))
ch=[];tot=collections.Counter()
for v in sorted(os.listdir(_os.environ["QK_ENVS"]+"")):
    for s,keys in(("P",("circ","top","basis","opt")),("A",("circ","dev","opt"))):
        f=O+f"{v}_{s}.txt"; n=J(f) if os.path.exists(f) else None
        if not n: print("missing",v,s); continue
        a=json.load(open(A+f"campaign/{v}_{s}_0.json")); g=lambda x:x["out"]["rows"] if isinstance(x["out"],dict) else x["out"]
        a={tuple(r[k] for k in keys):r for r in g(a)}; b={tuple(r[k] for k in keys):r for r in g(n)}
        if set(a)!=set(b): print("KEYS differ",v,s,len(a),len(b))
        for k in set(a)&set(b):
            tot[s,"rows"]+=1
            if "probe" in b[k]: tot[s,b[k]["probe"]]+=1
            if a[k].get("probe")!=b[k].get("probe"): ch.append([v,s,*map(str,k),a[k].get("probe"),b[k].get("probe")])
            if s=="P" and (b[k].get("probe")=="accept")!=(a[k].get("exact_operator")=="accept"): tot["P","disagrees with exact operator"]+=1
    f=O+f"{v}_replay.txt"; n=J(f) if os.path.exists(f) else None
    if n:
        a=next(x for x in json.load(open(A+"replay_releases.json"))["deterministic"] if x["qiskit"]==v); a={k:x for k,x,_ in flat(a["res"])}
        for k,x,_ in flat(n["res"]):
            if k in a:
                tot["replay","rows"]+=1
                if a[k]!=x: ch.append([v,"replay",*k,a[k],x])
            else: tot["replay","not in archive"]+=1
n=J(O+"sampled_2.4.2.txt") if os.path.exists(O+"sampled_2.4.2.txt") else None
if n:
    a={(r["seed"],r["err"]):r["probe"] for r in json.load(open(A+"sampled_tier_2.4.2.json"))}; c=collections.Counter()
    for r in n: c[r["err"],r["probe"]]+=1; tot["sampled","rows"]+=1; a[r["seed"],r["err"]]==r["probe"] or ch.append(["2.4.2","sampled",r["seed"],r["err"],a[r["seed"],r["err"]],r["probe"]])
    print(dict(c))
for k in sorted(tot): print(k,tot[k])
print("changed",len(ch)); [print(c) for c in ch[:20]]
w=csv.writer(open("probe_v3_changed_verdicts.csv","w")); w.writerow(["release","study","key...","old","new"]); w.writerows(ch)
