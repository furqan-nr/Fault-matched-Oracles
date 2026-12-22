import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,math,numpy as np,qiskit
sys.path.insert(0,ROOT+"/third_revision_study/probe")
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit.transpiler import PassManager,passes
def d(c,p):
    try: t=PassManager([p]).run(c)
    except Exception as e: return repr(e)[:80]
    M=Operator(t).data@Operator(c).data.conj().T; tr=np.trace(M)/len(M); return f"|t|={abs(tr):.6f} phase={np.angle(tr):.4f}"
a=QuantumCircuit(1); a.x(0); a.rx(.2,0)
b=QuantumCircuit(1); b.p(math.pi,0); b.p(math.pi,0)
e=QuantumCircuit(1); e.u1 if 0 else None; from qiskit.circuit.library import U1Gate; e.append(U1Gate(math.pi),[0]); e.append(U1Gate(math.pi),[0])
print(qiskit.__version__,"X.RX(0.2)",d(a,passes.CommutativeCancellation()),"| P(pi)^2",d(b,passes.CommutativeCancellation()),"| U1(pi)^2",d(e,passes.CommutativeCancellation()))
