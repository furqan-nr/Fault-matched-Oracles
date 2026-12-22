import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study")
from indep import *; from gen import *; from qiskit.circuit.library import CUGate
I_,C1,Pw=InverseModifier,ControlModifier,PowerModifier
def ov(op):
    c=QuantumCircuit(op.num_qubits); c.append(op,range(op.num_qubits)); T=transpile(c,basis_gates=["u","cx"],optimization_level=0); v=compare_static(c,T); return v
A=(-7.398574404,7.1260082230,10.886284153,-4.712388980)
for nm,op in dict(orig=make("annot",29).data[5].operation, icI=AnnotatedOperation(CUGate(*A),[I_(),C1(1,1),I_()]), ic=AnnotatedOperation(CUGate(*A),[I_(),C1(1,1)]), cI=AnnotatedOperation(CUGate(*A),[C1(1,1),I_()]), c=AnnotatedOperation(CUGate(*A),[C1(1,1)]),
   g0=AnnotatedOperation(CUGate(*A[:3],0),[C1(1,1),I_()]), simple=AnnotatedOperation(CUGate(0,0,0,.5),[C1(1,1),I_()]), t0=AnnotatedOperation(CUGate(math.pi,0,0,0.),[I_(),C1(1,1),I_()]),simple2=AnnotatedOperation(CUGate(0,0,0,.5),[I_(),C1(1,1),I_()]),cp=AnnotatedOperation(L.CPhaseGate(.5),[I_(),C1(1,1),I_()]),cx=AnnotatedOperation(L.CXGate(),[I_(),C1(1,1),I_()]),x=AnnotatedOperation(L.XGate(),[I_(),C1(1,1),I_()]),s=AnnotatedOperation(L.SGate(),[I_(),C1(1,1),I_()]),csx=AnnotatedOperation(L.CSXGate(),[I_(),C1(1,1),I_()])).items():
    try: print(nm,getattr(op,"modifiers",None),ov(op))
    except Exception as e: print(nm,repr(e)[:150])
