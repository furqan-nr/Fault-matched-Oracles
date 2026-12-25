"""All set B rows. For mutants that the second run gave only the tests up to phase, the arms come from the first run."""
import json,glob,os
H=os.path.dirname(os.path.abspath(__file__))
def L(b,ps):
    D={}
    for p in ps:
        for f in glob.glob(f"{b}/part{p}/out/B*.json"): d=json.load(open(f)); D[d["id"]]=d
    return D
A=L(H+"/first_run",(1,2,3)); B=L(H+"/second_run",(1,2,3,4))
M={m["id"]:m for m in json.load(open(H+"/mutants.json"))}
K={i:(A[i] if B[i]["only_tests"] else B[i]) for i in sorted(B) if B[i]["kept"]}
g=lambda d,a,x:(d.get(a) or {}).get(x)
def hit(d,a): return g(d,a,"strict") is not None
