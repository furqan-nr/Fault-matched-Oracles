import sys; sys.path[:0]=['.','../comparative']
from indep import *
from qiskit.circuit.library import *; import qiskit.circuit.library as L
from qiskit.quantum_info import Operator
from qiskit.circuit.library.standard_gates import get_standard_gate_name_mapping
bad=[]; N=0
r=np.random.default_rng(1)
for nm,g in get_standard_gate_name_mapping().items():
    if nm in("measure","reset","delay"): continue
    g=g.copy(); 
    if g.params: g=type(g)(*r.uniform(-7,7,len(g.params)))
    c=QuantumCircuit(g.num_qubits) if (QuantumCircuit:=__import__('qiskit').QuantumCircuit) else 0
    c.append(g,range(g.num_qubits)); N+=1
    if not np.allclose(of_circuit(c),Operator(c).data): bad.append(nm)
for g in (C3XGate(),C4XGate(),L.XGate().control(2,ctrl_state=1),L.RZGate(.3).control(2,ctrl_state=2),L.CUGate(.1,.2,.3,.4,ctrl_state=0),L.SwapGate().control(1,ctrl_state=0),PermutationGate([2,0,1]),QFTGate(3),L.MCXGate(3,ctrl_state=5),L.UGate(1,2,3).control(1,annotated=True),L.MCPhaseGate(.4,2),L.RXGate(.4).control(3)):
    c=QuantumCircuit(g.num_qubits); c.append(g,range(g.num_qubits)); N+=1
    if not np.allclose(of_circuit(c),Operator(c).data): bad.append(g.name)
print(N,"checked; mismatches:",bad)
