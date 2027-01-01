"""Post hoc analysis of the archived rows of E-7: how many of the five faults does ONE batch of k consecutive circuits expose?
A circuit exposes a fault by the definition of E-7. Writes summary.json. Batches of 100 circuits are reported in the article."""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); R=H+"/../.."; ARMS=("R0","R1","R2","F0","F1")
E7=("17163","14956","16402","16362","15943")
def rows(p): return {(d["arm"],d["i"]):d for d in map(json.loads,open(p))}
def exposed(f,base):
    p,x=rows(f"{base}/{f}_parent.jsonl"),rows(f"{base}/{f}_fix.jsonl")
    return {a:{i for (b,i),d in p.items() if b==a and d.get("equal") is False and d.get("judge")=="phase" and x[a,i].get("equal") is True and x[a,i]["judge"]=="accept"} for a in ARMS}
def table(F,base):
    X={f:exposed(f,base) for f in F}; S={}
    for a in ARMS:
        for k in(20,50,100,250,500): n=[sum(any(i in X[f][a] for i in range(s,s+k)) for f in F) for s in range(0,500,k)]; S[f"{a}|{k}"]=dict(batches=len(n),all_faults=sum(v==len(F) for v in n),faults_per_batch=n)
    return S
if __name__=="__main__":
    out={"E-7":table(E7,R+"/fourth_revision_study/e7_inputs_and_check/res")}
    json.dump(out,open(H+"/summary.json","w"),indent=1)
    for k,S in out.items():
        for a in ARMS: print(k,a,{n:f"{S[f'{a}|{n}']['all_faults']}/{S[f'{a}|{n}']['batches']}" for n in(20,50,100,250,500)},"per batch of 100:",S[a+"|100"]["faults_per_batch"])
