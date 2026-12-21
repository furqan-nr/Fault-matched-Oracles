"""Four common checks on the smallest wrong-result and phase examples."""
import sys, json; sys.path.insert(0,'.')
from indep import *; from passes import PASSES; from qiskit import QuantumCircuit; from qiskit.circuit.library import *; from qiskit.transpiler.passes import *; from qiskit.synthesis import adder_ripple_v95, adder_ripple_c04
def four(R, S, clean=0):                               # R, S: matrices; the top `clean` wires start in |0>
    N=len(R)>>clean; R=R[:,:N]; S=S[:,:N]; u=np.ones(N)/N**.5; p=lambda M,v: abs(M@v)**2; z=np.zeros(N); z[0]=1; t=np.vdot(R,S)/N
    return [bool(np.allclose(p(R,u),p(S,u))), bool(np.allclose(p(R,z),p(S,z))), bool(abs(abs(t)-1)<1e-9), bool(abs(t-1)<1e-9)]
out={}
A=adder_ripple_v95(2,"fixed"); n=A.num_qubits; R=np.zeros((2**n,)*2)
for x in range(2**n): a,b,h=x&3,(x>>2)&3,x>>4; R[a|((a+b)&3)<<2|h<<4,x]=1
out["Adder"]=four(R,of_circuit(A),1)
c=QuantumCircuit(2); c.append(UnitaryGate([[0,1],[1,0]]).control(1),[0,1]); c.append(UnitaryGate([[0,1j],[1j,0]]).control(1),[0,1]); d=QuantumCircuit(2); d.h(0); d.compose(c,inplace=True); d.h(0)
out["Hoare phase"]=four(of_circuit(d),of_circuit(HoareOptimizer()(d)),0); out["Hoare phase, from zero"]=four(of_circuit(d),of_circuit(HoareOptimizer()(d)),2)
c=QuantumCircuit(2); c.append(XGate().control(1,ctrl_state=0),[0,1]); T=HoareOptimizer()(c); out["Hoare open"]=four(of_circuit(c),of_circuit(T)); out["Hoare open, from zero"]=four(of_circuit(c),of_circuit(T),2)
c=QuantumCircuit(1); c.append(U2Gate(0,0),[0]); c.append(U2Gate(0,0),[0]); out["O1q"]=four(of_circuit(c),of_circuit(Optimize1qGates(["u1","u2","u3"])(c)))
print(json.dumps(out)); json.dump(out,open('runs/checks4.json','w'))
print(len({k.split('[')[0] for k in PASSES}), len(PASSES)); from gen import BASIS; print(len(BASIS))
