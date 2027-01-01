"""Summary of E-7 from the rows: summary.json and table.txt"""
import json,collections,statistics as st
F=("17163","14956","16402","16362","15943"); ARMS=("R0","R1","R2","F0","F1"); S={}
L=lambda f,s:{(d["arm"],d["i"]):d for d in map(json.loads,open(f"res/{f}_{s}.jsonl"))}
rej=lambda D,a,k:{i for (b,i),d in D.items() if b==a and d.get(k) is False}
for f in F:
    p,x=L(f,"parent"),L(f,"fix")
    for a in ARMS:
        E,Q,fx=rej(p,a,"equal"),rej(p,a,"equiv"),rej(x,a,"equal"); new={i for i in E if x.get((a,i),{}).get("equal") is True and x[a,i]["judge"]=="accept"}; ph={i for i in new if p[a,i]["judge"]=="phase"}; n=sum(b==a for b,_ in p)
        bt=lambda k:sum(any(i in ph for i in range(s,s+k)) for s in range(0,500,k))
        S[f+"/"+a]=dict(n=n,n_fix=sum(b==a for b,_ in x),errors=sum("error" in d for (b,_),d in p.items() if b==a),errors_fix=sum("error" in d for (b,_),d in x.items() if b==a),strict_rejects=len(E),usual_rejects=len(Q),fix_strict_rejects=len(fx),fix_usual_rejects=len(rej(x,a,"equiv")),
            exposed_strict=len(ph),exposed_usual=len(ph&Q),other_new=len(new-ph),batches20=bt(20),batches100=bt(100),first=min(ph)+1 if ph else None,
            judge_disagrees=sum((d["judge"]!="accept")!=(d["equal"] is False) for D in(p,x) for (b,_),d in D.items() if b==a and "judge" in d),ms=round(1000*st.median(d["t_run"]+d["t_cmp"] for (b,_),d in p.items() if b==a and "t_cmp" in d),2))
a,b=L("14956","fix"),L("16402","parent"); A={k for k,d in a.items() if d.get("equal") is False and d["judge"]=="phase"}; B={k for k,d in b.items() if d.get("equal") is False and d["judge"]=="phase"}
c=L("14956","parent"); S["introduced"]=dict(fix_14956={r:sum(k[0]==r for k in A) for r in ARMS},also_wrong_on_parent_of_14956=len(A&{k for k,d in c.items() if d.get("equal") is False}),also_wrong_on_parent_of_16402=len(A&B),wrong_on_fix_of_16402=sum(L("16402","fix")[k].get("equal") is False for k in A))
json.dump(S,open("summary.json","w"),indent=1)
with open("table.txt","w") as o:
    for k,d in S.items(): print(k,d,file=o)
print(open("table.txt").read())
