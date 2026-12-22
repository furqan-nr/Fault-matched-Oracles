import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study/")
from indep import *; from gen import *; from qiskit.converters import dag_to_circuit
for fam,s in (("ctrl",157),("ctrl",259),("ctrl",219),("ctrl",327),("runs",105),("runs",16),("annot",278),("blocks",9),("blocks",224),("runs",139),("runs",239),("runs",257)):
    P=make(fam,s); st={"p":of_circuit(P)}; log=[]
    def cb(**k):
        try: M=of_circuit(dag_to_circuit(k["dag"]))
        except Exception: return
        d=float(np.linalg.norm(M-st["p"],2)) if M.shape==st["p"].shape else -1
        if d>1e-7: log.append((type(k["pass_"]).__name__,f"{d:.1e}"))
        st["p"]=M
    T=transpile(P,basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=0,callback=cb,qubits_initially_zero=False); print(fam,s,"n",P.num_qubits,[ (i.operation.name,[str(p)[:9] for p in i.operation.params if not hasattr(p,'shape')]) for i in P.data][:8],"\n    ",log)
