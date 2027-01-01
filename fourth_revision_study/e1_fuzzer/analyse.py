"""Tables of E-1 from the stored rows. Writes summary.json and rejected.json."""
import json,glob,collections,math,statistics as st
def wilson(k,n,z=1.959964):
    if not n: return (0,0)
    p=k/n; d=1+z*z/n; c=(p+z*z/2/n)/d; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return (max(0,c-h),c+h)
KNOWN={"HoareOptimizer":"assumes |0>","CollectCliffords":"drops the phase by design of its class"}      # exceptions named in the protocol
out={}; rej=[]
CL={}
for f in glob.glob("classified_*.jsonl"):
    for d in map(json.loads,open(f)): CL[f[11:-6],d["w"],d["i"],d["lab"]]=d
for w in("fuzz","own"):
    for v in "2.0.0 2.2.0 2.4.2 2.5.2 2.6.3".split():
        try: R=[json.loads(l) for l in open(f"rows_{w}_{v}.jsonl")]
        except FileNotFoundError: continue
        C=collections.Counter(); prog=collections.defaultdict(set); T=collections.defaultdict(list)
        seen=set(); R=[d for d in R if not((d["i"],d["lab"]) in seen or seen.add((d["i"],d["lab"])))]
        for d in R:
            C["compilations asked"]+=1; prog["all"].add(d["i"])
            if "error" in d: C["compile error"]+=1; prog["error"].add(d["i"]); continue
            C["judged"]+=1; g="accept" if d["v"]=="accept" else d["v"]; nat=d["native"][0]
            for k in("same","strict","probe","qcec"): T[k].append(d["t_"+k])
            T["native"].append(d["native"][-1])
            ex=d["lab"] in KNOWN and g!="accept"
            cl=CL.get((v,w,d["i"],d["lab"]))
            if g=="semantic" and cl and cl["zero"]=="accept" and cl.get("not_zero")=="accept": C["assumes |0>"]+=1; prog["assumes |0>"].add(d["i"]); rej.append(dict(why="strict rejects",v_rel=v,**{**d,"tag":d["w"],"w":w})); continue
            if g=="phase" and d["lab"]=="Optimize1qGates": prog["phase, Optimize1qGates"].add(d["i"]); C["phase, Optimize1qGates"]+=1
            C["ref "+g+(" (documented exception)" if ex else "")]+=1
            if g=="accept":
                for k,x in(("native",nat),("same",d["same"]),("probe",d["probe"]),("qcec",d["qcec"])):
                    if x in("reject","phase","semantic_or_layout","contract"): C["false alarm "+k]+=1; rej.append(dict(why="false alarm "+k,v_rel=v,**{**d,"tag":d["w"],"w":w}))
                    elif x not in("accept","reference"): C["no verdict "+k]+=1
            else:
                rej.append(dict(why="strict rejects",v_rel=v,**{**d,"tag":d["w"],"w":w}))
                if not ex:
                    prog[g].add(d["i"]); prog["fault"].add(d["i"]); C["fault compilations"]+=1
                    C["found native"]+=nat=="reject"; C["native is reference"]+=nat=="reference"; C["found same"]+=d["same"]=="reject"; C["found output"]+=g in("semantic","record"); C["found probe"]+=d["probe"] in("phase","semantic_or_layout","contract"); C["found qcec"]+=d["qcec"] in("phase","semantic_or_layout"); C["qcec unsupported"]+=str(d["qcec"]).startswith("unsupported")
                    for k,x in(("native",nat=="reject"),("probe",d["probe"]!="accept"),("qcec",d["qcec"] in("phase","semantic_or_layout")),("output",g!="phase")):
                        if x: prog["by "+k].add(d["i"])
        n=len(prog["all"]); f=len(prog["fault"]); o=dict(programs=n,**{("programs "+k):len(x) for k,x in prog.items() if k!="all"},**C,wilson_fault=[round(100*x,2) for x in wilson(f,n)],median_ms={k:round(1000*st.median(x),2) for k,x in T.items() if x}); out[f"{w} {v}"]=o; print(w,v,json.dumps(o))
json.dump(out,open("summary.json","w"),indent=1); json.dump(rej,open("rejected.json","w"),indent=0); print("rejected",len(rej))
c=collections.Counter((d["w"],d["v_rel"],d["why"],d["mode"],d["lab"],d["v"]) for d in rej); [print(*k,n) for k,n in sorted(c.items())]
