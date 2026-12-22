"""D2 correction: where does the wrong operator appear? Stages: (a) matrix of the object as qiskit reports it before any transpile call,
(b) its stored definition evaluated with indep.py, (c) HighLevelSynthesis alone, (d) transpile level 0. Reference: hand-written matrix."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,warnings; warnings.filterwarnings("ignore"); sys.path[:0]=[".",ROOT+"/second_revision_study"]
from mini import *; import indep
from qiskit.transpiler import PassManager; from qiskit.transpiler.passes import HighLevelSynthesis,UnrollCustomDefinitions
def M3(z=0.5):
    c=QuantumCircuit(3); c.append(AnnotatedOperation(L.CUGate(0,0,0,z),[ControlModifier(1,1),InverseModifier()]),[0,1,2]); return c,np.diag([1,1,1,np.exp(-1j*z)]*2)
def eager_M3():      # same operation without annotation: built eagerly by control() and inverse()
    c=QuantumCircuit(3); c.append(L.CUGate(0,0,0,.5).control(1).inverse(),[0,1,2]); return c,M3()[1]
def eager_ctrl():
    c=QuantumCircuit(3); c.append(L.CUGate(0,0,0,.5).control(1),[0,1,2]); return c,M3(-.5)[1]
def lib_csx():       # library gate, no composite block
    c=QuantumCircuit(2); c.append(L.SXGate().control(1),[0,1]); return c,C["ctrl_sub_SX"]()[1]
def annot_block():   # the same block, control kept as an annotation: only synthesis can expand it
    s=QuantumCircuit(1); s.sx(0); c=QuantumCircuit(2); c.append(AnnotatedOperation(s.to_gate(),[ControlModifier(1,1)]),[0,1]); return c,C["ctrl_sub_SX"]()[1]
T_=dict(M2_block_control=C["ctrl_sub_SX"],M2_library_CSX=lib_csx,M2_annotated_block=annot_block,M2_annotated_SX_power2=C["annot_pow2_ctrl_SX"],M2_seed42=C["annot_seed42"],M3_annotated=M3,M3_eager=eager_M3,M3_eager_control_only=eager_ctrl)
def j(M,E):
    if M is None: return "-"
    o=abs(np.trace(E.conj().T@M))/len(E); return "exact" if np.allclose(M,E) else f"phase" if o>1-1e-9 else f"WRONG {o:.4f}"
def tr(f):
    try: return f()
    except Exception as e: return None
for k,f in T_.items():
    c,E=f(); op=c.data[0].operation; d=getattr(op,"definition",None)
    pm=PassManager([HighLevelSynthesis(basis_gates=["u","cx"],qubits_initially_zero=False)])
    print(qiskit.__version__,f"{k:24s} object",j(tr(lambda:Operator(c).data),E),"| definition",j(tr(lambda:indep.of_circuit(d)),E) if d is not None else "none stored","| after HLS",j(tr(lambda:indep.of_circuit(pm.run(c))),E),"| transpile L0",j(tr(lambda:indep.of_circuit(transpile(c,basis_gates=["u","cx"],optimization_level=0))),E))
