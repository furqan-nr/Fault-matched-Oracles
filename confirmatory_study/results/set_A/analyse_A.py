"""Detection per fault, arm and budget, by the rule of NOTES_A.md. Writes result_A.json."""
import csv,json,os,collections
H=os.path.dirname(os.path.abspath(__file__)); L=os.environ.get("FMO",H+"/../../..")+"/confirmatory_study/lists/set_A.csv"
def rows(p,l,a):
    f=f"{H}/rows/{p}_{l}_{a}.jsonl"; return {d["i"]:(d if d.get("t_call",0)<=60 and not ("flagged" in d and d["t"]>60.5) else dict(i=d["i"],error="time limit")) for d in map(json.loads,open(f))} if os.path.exists(f) else None   # compiled code can swallow the alarm, so the limit of 60 s is applied here once more
def first(hit): return min(hit)+1 if hit else None
out=[]
for r in csv.DictReader(open(L)):
    p=r["pull_request"][1:]; o=dict(tool=r["tool"],pr=p,component=r["component"],call=not r["call"].startswith("none")); out.append(o)
    for a in("frozen","fuzz"):
        B,A=rows(p,"before",a),rows(p,"after",a)
        if B is None: continue
        c=collections.Counter("refused" if "refused" in d else "error" if "error" in d else d["judge"] for d in B.values()); o[a+"_before"]=dict(c)
        if A is None: continue
        ok=lambda d,k:d is not None and d.get(k) is True
        for k,n in(("strict","strict"),("usual","up_to_phase")):
            hit=[i for i,d in B.items() if d.get(k) is False and ok(A.get(i),k) and (d["judge"]=="phase" or k=="usual")]; o[f"{a}_{n}"]=dict(hits=len(hit),first=first(hit),of=len(B))
        o[a+"_rejected_after"]=dict(strict=sum(d.get("strict") is False for d in A.values()),of=len(A),errors=sum("error" in d for d in A.values()))
    for a in("retro","retro_own"):
        B,A=rows(p,"before",a),rows(p,"after",a)
        if B is None or A is None: continue
        g=lambda D,i:D.get(i,{}).get("flagged")
        v=[i for i in B if g(B,i) is not None and g(A,i) is not None and set(g(B,i))-set(g(A,i))]; w=[i for i in B if g(B,i) and g(A,i)==[]]
        o[a]=dict(per_variant=len(v),first=first(v),whole_tool=len(w),first_whole=first(w),of=len(B),flagged_after=sum(bool(d.get("flagged")) for d in A.values()),not_run=sum("flagged" not in d for d in B.values()))
json.dump(out,open(H+"/result_A.json","w"),indent=1)
for o in out: print(o["tool"][:6],o["pr"],"CALL" if o["call"] else "no call",{k:v for k,v in o.items() if k not in("tool","pr","component","call")})
