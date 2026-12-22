import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,warnings,cmath; sys.argv=["x","0","0","/dev/null"]; exec(open("rerun.py").read().split("for s in range(lo,hi)")[0])
for r in map(json.loads,open(ROOT+"/second_revision_study/runs/pipe_2.6.3_0.jsonl")):
    if r["v"] in("semantic","phase"):
        d=raw(make(r["fam"],r["s"]),compile_(make(r["fam"],r["s"]),r["c"])); print(r["fam"],r["s"],"overlap dev %.1e spread %.1e phase %.1e"%(d["mag"],d["spread"],d["ph"]),"EXCEEDS amended" if d["mag"]>1e-6 or d["spread"]>1e-4 or abs(d["ph"])>1e-4 else "")
