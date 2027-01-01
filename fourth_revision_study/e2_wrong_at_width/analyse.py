"""Tables of E-2 (e2.jsonl, e2_seeds43.jsonl) -> summary_e2.json: per change and width: cases, right verdict, wrongly accepted, no verdict."""
import json,collections
D={}
for f in("e2.jsonl","e2_seeds43.jsonl"):
    for d in map(json.loads,open(f)): D.setdefault((d["fam"],d["n"],d["s"],d["tag"]),d)
S={}
for t in("none","phase 0.3","phase 0.001","rz 0.01","rz pi","cx deleted","swap","one state"):
    want="accept" if t=="none" else "phase" if t.startswith("phase") else "semantic_or_layout"
    for n in(8,12,16,20,32,64,96):
        c=[d["A"] for d in D.values() if d["tag"]==t and d["n"]==n]; S[f"{t}|{n}"]=dict(cases=len(c),right=c.count(want),wrongly_accepted=c.count("accept") if t!="none" else 0,other_label=sum(x in("accept","phase","semantic_or_layout") and x!=want and not(x=="accept" and t!="none") for x in c),no_verdict=sum(x not in("accept","phase","semantic_or_layout") for x in c))
    print(f"{t:12s}"," | ".join(f"{n}: {S[f'{t}|{n}']['right']}/{S[f'{t}|{n}']['cases']}" for n in(8,12,16,20,32,64,96)))
print("no verdict by circuit type",collections.Counter((d["tag"],d["fam"]) for d in D.values() if d["A"] not in("accept","phase","semantic_or_layout"))); json.dump(S,open("summary_e2.json","w"),indent=0)
