"""Reduce the nine seeds by gate deletion (indep.py judge) under 2.0.0; try level 0 and level 2, basis u,cx."""
import sys,json,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,sys.argv[1])
from indep import *; from gen import *
from qiskit.quantum_info import Operator
def bad(c,lv):
    try: T=transpile(c,basis_gates=["u","cx"],optimization_level=lv,seed_transpiler=0,qubits_initially_zero=False)
    except Exception: return False
    v=compare_static(c,T); return v[0]=="semantic" and v[1]<1-1e-6
def red(c,lv):
    go=True
    while go:
        go=False
        for i in range(len(c.data)):
            d=c.copy(); del d.data[i]
            if bad(d,lv): c=d; go=True; break
    return c
for fam,ss in(("blocks",(7,9,18,38,44,61)),("annot",(29,42,45))):
    for s in ss:
        P=make(fam,s)
        for lv in(0,1,2):
            if bad(P,lv):
                R=red(P,lv); print(fam,s,"level",lv,"->",[(o.operation.name,[R.find_bit(q).index for q in o.qubits],[str(p)[:9] for p in o.operation.params if not hasattr(p,"shape")],str(getattr(o.operation,"modifiers",""))+(" base="+o.operation.base_op.name if hasattr(o.operation,"base_op") else ""),getattr(o.operation,"ctrl_state",None)) for o in R.data]); 
                for o in R.data:
                    b=getattr(o.operation,"base_gate",None)
                    if b is not None and b.definition is not None and "circuit" in b.name: print("     base def gp",float(b.definition.global_phase),"outer def gp",float(o.operation.definition.global_phase),[ (x.operation.name) for x in b.definition.data])
                break
        else: print(fam,s,"no level 0-2 u,cx failure")
