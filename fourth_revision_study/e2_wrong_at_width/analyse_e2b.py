"""Table of E-2b: outcomes by width, change and threshold; and by circuit type for correct circuits."""
import json,collections
D=[json.loads(l) for l in open("e2b_0.jsonl")]; C=collections.defaultdict(collections.Counter)
for d in D: C[d["tag"],d["th"],d["n"]][d["A"]]+=1
S={}
for tag in("none","phase 0.3","rz 0.01","one state pi","one state 0.01"):
    for th in(1e-8,1e-12,0.):
        print(f"{tag:15s} {th:g}"," | ".join(f"{n}: "+", ".join(f"{k} {v}" for k,v in C[tag,th,n].items()) for n in(8,12,16,20,32,64,96)))
        for n in(8,12,16,20,32,64,96): S[f"{tag}|{th:g}|{n}"]=dict(C[tag,th,n])
c=collections.Counter((d["fam"],d["th"],d["A"]) for d in D if d["tag"]=="none"); print(c)
json.dump(S,open("summary_e2b.json","w"),indent=0)
