import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study/")
from indep import *; from gen import *
for r in map(json.loads,open(ROOT+"/second_revision_study/runs/pipe_2.6.3_0.jsonl")):
    if r["v"]=="quantum":
        P=make("dyn",r["s"]); print(r["s"],"as archived",compare_dyn(P,compile_(P,r["c"])),{f"level{l}":compare_dyn(P,compile_(P,dict(r["c"],level=l))) for l in(0,1,2)})
