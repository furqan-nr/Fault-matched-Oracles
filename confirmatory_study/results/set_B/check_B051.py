import numpy as np,sys,json,collections
from qiskit import QuantumCircuit; from qiskit.quantum_info import Operator
from qiskit.transpiler.passes import SolovayKitaev
from qiskit.synthesis.discrete_basis.generate_basis_approximations import generate_basic_approximations
R={}
from qiskit.circuit.library import HGate,get_standard_gate_name_mapping as nm
from qiskit.synthesis import SolovayKitaevDecomposition as SK
def ang(u,v): t=np.vdot(u,v)/len(u); return round(float(np.angle(t)),4),round(float(abs(t)),5)
g=nm(); H=Operator(HGate()).data
for basis in(["t","tdg","h"],["t","tdg","s","sdg"],["h","t"],["t","tdg","s","sdg","h"],["s","sdg","sx","t","tdg"],["sx","t","tdg"],["x","t","tdg","sx","sxdg"]):
  for depth in(1,3,5):
    for rec in(0,1,2,3):
        try:
            p=SolovayKitaev(recursion_degree=rec,basis_gates=basis,depth=depth)
            c=QuantumCircuit(1); c.h(0); R[f"H {basis} {depth} {rec}"]=ang(Operator(c).data,Operator(p(c)).data)
        except Exception as e: R[f"H {basis} {depth} {rec}"]=str(e)[:60]
rng=np.random.default_rng(20261225)
names=["h","t","s","sdg","tdg","rz","rx","ry","sx","x"]
p=SolovayKitaev(recursion_degree=2)
for k in range(300):
    c=QuantumCircuit(1+k%2,global_phase=float(rng.uniform(0,6)))
    for _ in range(int(rng.integers(1,5))):
        n=str(rng.choice(names)); q=int(rng.integers(c.num_qubits)); getattr(c,n)(*([float(rng.uniform(-6,6))] if n[0]=="r" else []),q)
    c.h(0); R[f"circuit {k}"]=ang(Operator(c).data,Operator(p(c)).data)
json.dump(R,open(sys.argv[1],"w"))
