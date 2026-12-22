import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study/")
from indep import *; from gen import *; from qiskit.converters import dag_to_circuit; import qiskit
from qiskit.quantum_info import Operator
P=make("ctrl",157); G={}
def cb(**k):
    n=type(k["pass_"]).__name__; 
    if n=="TwoQubitPeepholeOptimization" and "after" not in G: G["after"]=dag_to_circuit(k["dag"])
    elif "after" not in G: G["before"]=dag_to_circuit(k["dag"])
kw=dict(basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=0,qubits_initially_zero=False)
transpile(P,callback=cb,**kw); B=G["before"]; B=QuantumCircuit.from_instructions(B.data) if 0 else B
from qiskit.transpiler import PassManager
def dev(c):
    try: T=transpile(c,**kw)
    except Exception: return 0
    r=layouts(c.num_qubits,T)[1]; n=c.num_qubits; W=run_static(T,np.eye(2**n,dtype=complex))
    if T.layout is not None: a,f=layouts(n,T); X_=np.zeros((2**T.num_qubits,2**n),complex); X_[wires(n,a),np.arange(2**n)]=1; W=run_static(T,X_)[wires(n,f)]
    return float(np.linalg.norm(W-of_circuit(c),2))
B._layout=None; print(qiskit.__version__,"dev of pre-pass circuit",dev(B),len(B.data))
go=dev(B)>1.5e-4
while go:
    go=False
    for i in range(len(B.data)-1,-1,-1):
        d=B.copy(); del d.data[i]
        if dev(d)>1.5e-4: B=d; go=True
q=[x for x in range(B.num_qubits) if any(B.find_bit(b).index==x for i in B.data for b in i.qubits)]
C=QuantumCircuit(len(q)); [C.append(i.operation,[q.index(B.find_bit(b).index) for b in i.qubits]) for i in B.data]
print("reduced",len(C.data),"dev",dev(C)); print([(i.operation.name,[float(p) for p in i.operation.params],[C.find_bit(b).index for b in i.qubits]) for i in C.data])
from qiskit import qpy; qpy.dump(C,open(ROOT+"/third_revision_study/thresholds/min157.qpy","wb"),version=13)
for l in range(4):
    T=transpile(C,**dict(kw,optimization_level=l)); print("level",l,[(i.operation.name,[round(float(p),7) for p in i.operation.params]) for i in T.data],float(T.global_phase)); 
