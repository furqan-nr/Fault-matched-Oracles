import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,random,json,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study")
from indep import *; from gen import *; import qiskit
o={}
for fam,s in [("blocks",s) for s in(7,18,38,9,44,61)]+[("annot",s) for s in(42,45,29)]:
    P=make(fam,s); r=random.Random(f"cfg/{fam}/{s}"); k=0
    for c in [config(r,P.num_qubits,False) for _ in range(6)]:
        try: v=compare_static(P,compile_(P,c)); k+=v[0]=="semantic" and v[1]<1-1e-6
        except Exception: pass
    o[f"{fam}{s}"]=k
print(sys.argv[1],o)
