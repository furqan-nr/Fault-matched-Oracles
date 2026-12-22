import math,sys,warnings; warnings.filterwarnings("ignore")
import numpy as np, qiskit
from qiskit import QuantumCircuit,transpile
from qiskit.quantum_info import Operator
from qiskit.transpiler import CouplingMap,PassManager
from qiskit.transpiler import passes as P
v=qiskit.__version__
def ph(a,b): z=np.vdot(Operator(a).data,Operator(b).data)/2**a.num_qubits; return round(abs(z),6),round(float(np.angle(z)),6)
o=[]
for L in (0,1,2,3,5):        # layers; every CX is on a coupled pair, except in the 'swap' rows
    for g in (.1,.7):
        c=QuantumCircuit(3,global_phase=g)
        for i in range(L): c.cx(i%2,i%2+1)
        T=PassManager([P.BasicSwap(CouplingMap.from_line(3))]).run(c); o.append((L,g,"out gp",round(float(T.global_phase),6)))
print(v,"BasicSwap no swap needed",o); o=[]
for L in (1,2,3,5):
    c=QuantumCircuit(3,global_phase=.1)
    for i in range(L): c.cx(0,2)if i%2==0 else c.cx(0,1)
    T=PassManager([P.BasicSwap(CouplingMap.from_line(3))]).run(c); o.append((L,"in 0.1 out",round(float(T.global_phase),6)))
print(v,"BasicSwap with swaps",o)
q=QuantumCircuit(1); q.p(math.pi,0); q.p(math.pi,0); print(v,"16402 P(pi)P(pi)",ph(q,PassManager([P.CommutativeCancellation()]).run(q)))
r=[]
for th in (math.pi/2,math.pi,.3):
    for a in ("rz_rz","rx_rx","x_x","z_rz","sx_sx","x_rx","s_rz"):
        q=QuantumCircuit(1)
        for n in a.split("_"): getattr(q,n)(*(([th] if n in("rz","rx") else [])+[0]))
        T=PassManager([P.CommutativeCancellation(basis_gates=["rz","sx","x","cx","rx"])]).run(q); x=ph(q,T)
        if abs(x[1])>1e-6: r.append((a,round(th,3),x))
print(v,"14956 single-qubit pairs with phase error",r)
from qiskit.circuit.library import SXGate,CUGate
from qiskit.circuit import AnnotatedOperation,InverseModifier,ControlModifier
s=QuantumCircuit(1); s.sx(0); c=QuantumCircuit(2); c.append(s.to_gate().control(1),[0,1]); E=np.kron(np.eye(2),np.diag([1,0]))+np.kron(np.array([[1+1j,1-1j],[1-1j,1+1j]])/2,np.diag([0,1]))
print(v,"14180 controlled {sx}",round(abs(np.vdot(E,Operator(c).data))/4,4))
c=QuantumCircuit(3); c.append(AnnotatedOperation(CUGate(0,0,0,.5),[ControlModifier(1,1),InverseModifier()]),[0,1,2]); T=transpile(c,basis_gates=["u","cx"],optimization_level=0); E=np.diag([1,1,1,np.exp(-.5j)]*2)
print(v,"13916 annotated CU inverse",round(abs(np.vdot(E,Operator(T).data))/8,4))
