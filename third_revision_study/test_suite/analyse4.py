"""Task 11 tables from res4/. Rules in PROTOCOL_t11.md."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import json,glob,collections,statistics as st,csv
D={}
for f in glob.glob("res4/*.json"): k,a,q,_=_os.path.basename(f).split("."); D[k,a,q]={i.split("/")[-1]:v for i,v in json.load(open(f)).items()}
prim={r["k"]:r for r in json.load(open(ROOT+"/second_revision_study/suite/summary_primary.json"))}
K=[k for k in prim]; miss=[(k,a,q) for k in K for a,q in(("A","none"),("A","phase"),("A","gate"),("B","none"),("B","phase"),("C","none"),("C","phase"),("D","none"),("D","phase")) if (k,a,q) not in D]; print("missing runs",miss)
G=lambda k,a,q:D.get((k,a,q),{})
def elig(k): return [i for i,(o,h) in G(k,"A","none").items() if o=="passed" and h>0]
def tab(ks):
    c=collections.Counter()
    for k in ks:
        E=elig(k); c["eligible"]+=len(E)
        for a in "BCD": c[a+" breaks"]+=sum(G(k,a,"none").get(i,["?"])[0]!="passed" for i in E)
        for i in E:
            m=lambda a,q:G(k,a,q).get(i,["missing",0])
            P={a:m(a,"phase") for a in "ABCD"}
            if P["A"][0]=="passed" and P["A"][1]>0:
                c["A misses"]+=1
                for a in "BCD":
                    clean=m(a,"none")[0]=="passed"; c[a+" finds"]+=P[a][0]!="passed" and clean
            elif P["A"][0]!="passed": c["A finds"]+=1
            else: c["A no hit"]+=1
            g=m("A","gate"); c["gate finds"]+=g[0]!="passed"; c["gate misses"]+=g[0]=="passed" and g[1]>0; c["gate no hit"]+=g[0]=="passed" and g[1]==0
            if g[1]>0 and P["A"][1]>0: c["matched"]+=1; c["matched phase found"]+=P["A"][0]!="passed"; c["matched gate found"]+=g[0]!="passed"
    return dict(c)
S=[k for k in K if k!="SubstitutePi4Rotations"]; print("PRIMARY",tab(S)); print("Substitute",tab(["SubstitutePi4Rotations"]))
w=csv.writer(open("task11_per_pass.csv","w")); cols=sorted(tab(S)); w.writerow(["pass"]+cols); [w.writerow([k]+[tab([k]).get(c,0) for c in cols]) for k in K]
pr=[tab([k]) for k in S]; pr=[t for t in pr if t["eligible"]]; print("passes with eligible tests",len(pr))
print("equal weight A phase found",round(st.mean(t.get("A finds",0)/t["eligible"] for t in pr),3),"gate",round(st.mean(t.get("gate finds",0)/t["eligible"] for t in pr),3))
for q in("phase","gate","phase_small","phase_pi","gate_front","gate_x","gate_drop","cond_phase","cond_gate"):
    e=f=h=fh=0; per=[]
    for k in S:
        if (k,"A",q) not in D: continue
        E=elig(k); a=[G(k,"A",q).get(i,["missing",0]) for i in E]; x=sum(o!="passed" for o,_ in a); e+=len(E); f+=x; h+=sum(n>0 for _,n in a); fh+=sum(o!="passed" and n>0 for o,n in a)
        if E: per.append(x/len(E))
    if e: print(f"{q:12s} eligible {e} found {f} ({f/e:.1%}) fired {h} found|fired {fh} ({fh/max(h,1):.1%}) passes {len(per)} equal-weight {st.mean(per):.1%}")
dif=[(k,n,prim[k][n],v) for k in K for n,v in(("n",len(elig(k))),) if prim[k][n]!=v]; print("differs from archive in eligible count",dif); print("archive totals",sum(prim[k]["n"] for k in S),sum(prim[k]["phase"] for k in S),sum(prim[k]["gate"] for k in S),sum(prim[k]["strict"] for k in S),sum(prim[k]["broken"] for k in S))
