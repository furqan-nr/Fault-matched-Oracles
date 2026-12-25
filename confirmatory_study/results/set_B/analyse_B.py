"""Set B: population, draw, detection by arm and budget, Wilson intervals, McNemar. Writes result_B.json and set_B_result.csv."""
import csv,json,random,math,collections
from load_B import *
X={r["id"]:r["decision"] for r in csv.DictReader(open("examined_B.csv",encoding="utf-8"))}
P=[i for i in K if X.get(i) not in("equivalent","not a phase fault")]
S=sorted(random.Random(20261223).sample(sorted(P),200)) if len(P)>200 else P
def w(k,n,z=1.959963984540054): p=k/n; c=(p+z*z/2/n)/(1+z*z/n); h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return [k,n,round(100*k/n,1),round(100*(c-h),1),round(100*(c+h),1)]
def at(d,a,x,n): v=g(d,a,x); return v is not None and (v if isinstance(v,int) else v[0])<n
ARM={}
for n in(20,100,500): ARM[f"remedy_{n}"]=lambda d,n=n:at(d,"frozen","strict",n); ARM[f"up_to_phase_{n}"]=lambda d,n=n:at(d,"frozen","usual",n); ARM[f"qutefuzz_{n}"]=lambda d,n=n:at(d,"fuzz","strict",n)
ARM["upstream_tests"]=lambda d:bool(d["strict_new"]); ARM["retroq_frozen_100"]=lambda d:at(d,"retro","variant",100); ARM["retroq_whole_100"]=lambda d:at(d,"retro","whole",100)
def mc(b,c):
    n=b+c; return min(1,2*sum(math.comb(n,k) for k in range(min(b,c)+1))/2**n) if n else 1
R=dict(candidates=len(M),built=sum(d["built"] for d in B.values()),kept_first_run=sum(d["kept"] for d in A.values()),first_run=len(A),kept=len(K),decisions=dict(collections.Counter(X.values())),phase_affecting_or_unresolved=len(P))
f1=[i for i in A if A[i]["kept"]]; R["first_run_remedy_100"]=[sum(ARM["remedy_100"](A[i]) for i in f1),len(f1)]; R["first_run_remedy_500"]=[sum(ARM["remedy_500"](A[i]) for i in f1),len(f1)]
sets=dict(draw=S,all=P,draw_without_unresolved=[i for i in S if i not in X],all_without_unresolved=[i for i in P if i not in X],draw_with_call=[i for i in S if "frozen" in K[i]])
for nme,T in sets.items():
    R[nme]={a:w(sum(f(K[i]) for i in T),len(T)) for a,f in ARM.items()}
    for o in("retroq_frozen_100","qutefuzz_100","upstream_tests"):
        b=sum(ARM["remedy_100"](K[i]) and not ARM[o](K[i]) for i in T); c=sum(ARM[o](K[i]) and not ARM["remedy_100"](K[i]) for i in T); R[nme]["remedy_only_vs_"+o]=[b,c,mc(b,c)]
    b=[i for i in T if ARM["upstream_tests"](K[i]) or ARM["remedy_100"](K[i])]; R[nme]["remedy_or_tests"]=w(len(b),len(T))
pf={}
for i in S: q=pf.setdefault(K[i]["file"],[0,0,0,0]); q[0]+=1; q[1]+=ARM["remedy_100"](K[i]); q[2]+=ARM["remedy_500"](K[i]); q[3]+=ARM["upstream_tests"](K[i])
R["draw_per_file"]=dict(sorted(pf.items(),key=lambda x:-x[1][0])); R["draw_ids"]=S
R["errors"]={i:{a:g(K[i],a,"first_error") for a in("frozen","fuzz","retro") if g(K[i],a,"errors")} for i in P if any(g(K[i],a,"errors") for a in("frozen","fuzz","retro"))}
json.dump(R,open("result_B.json","w"),indent=1)
with open("set_B_result.csv","w",newline="") as f:
    q=csv.writer(f,lineterminator="\n"); q.writerow(["id","file","kept_first_run","kept","examined","in_set","in_draw"]+list(ARM))
    for i in sorted(M): d=B[i]; q.writerow([i,M[i]["file"],A[i]["kept"] if i in A else "not reached",d["kept"],X.get(i,""),i in P,i in S]+([int(h(K[i])) for h in ARM.values()] if i in K else [""]*len(ARM)))
for k,v in R.items():
    if k!="draw_ids": print(k,json.dumps(v,indent=None) if k!="draw_per_file" else ""); 
for k,v in R["draw_per_file"].items(): print("  ",k.split("/")[-1],v)
