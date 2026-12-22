import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,warnings; warnings.filterwarnings("ignore"); sys.path[:0]=[ROOT+"/results/v2/account2",ROOT+"/second_revision_study"]
import fmo2,numpy as np,qiskit; from indep import *; from qiskit.quantum_info import Operator
m=0;b=[]
for f in fmo2.FAMILIES:
    for n in(3,4,5,6,8):
        for s in range(4):
            c=fmo2.build(f,n,s); 
            try: d=float(abs(of_circuit(c)-Operator(c).data).max())
            except Exception as e: b.append((f,n,s,repr(e)[:60])); continue
            m=max(m,d); 
            if d>1e-8: b.append((f,n,s,d))
print(qiskit.__version__,"second generator inputs, max entry difference",m,"exceptions",b[:6],len(b))
