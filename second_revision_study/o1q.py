import sys,itertools; sys.path.insert(0,'.')
from indep import *; from qiskit import QuantumCircuit; import qiskit; from qiskit.transpiler.passes import Optimize1qGates
from qiskit.circuit.library import U1Gate,U2Gate,U3Gate
pi=math.pi; G=[("u1",U1Gate(a),[a]) for a in (pi/2,pi)]+[("u2",U2Gate(a,b),[a,b]) for a in (0,pi/2,pi,.3) for b in (0,pi/2,pi,.4)]+[("u3",U3Gate(a,b,c),[a,b,c]) for a in (pi,.7,2*pi,3*pi) for b in (0,.3) for c in (0,pi)]
bad=0;tot=0;first=[];cls={}
for L in (1,2):
    for q in itertools.product(G,repeat=L):
        c=QuantumCircuit(1); [c.append(g[1],[0]) for g in q]; B=Optimize1qGates(["u1","u2","u3"])(c); z=np.trace(of_circuit(c).conj().T@of_circuit(B))/2; tot+=1
        if abs(z-1)>1e-9:
            bad+=1; k=tuple(g[0] for g in q); cls[k]=cls.get(k,0)+1
            if len([f for f in first if f[0]==k])<2: first.append((k,[g[2] for g in q],[(i.operation.name,[float(p) for p in i.operation.params]) for i in B.data],B.global_phase,abs(z),cmath.phase(z)))
print(qiskit.__version__,bad,"of",tot,cls); [print(f) for f in first]
