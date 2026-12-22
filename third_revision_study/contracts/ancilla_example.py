import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import os,sys,warnings; warnings.filterwarnings("ignore"); os.environ["FMO_SRC"]=ROOT+"/src"; sys.path.insert(0,ROOT+"/release_campaign")
from comparators import probe,c_out; from qiskit import QuantumCircuit,transpile; from qiskit.transpiler import CouplingMap; from qiskit.quantum_info import Operator
import qiskit
P=QuantumCircuit(1); P.h(0); T=transpile(P,coupling_map=CouplingMap.from_line(3),basis_gates=["u","cx"],optimization_level=0,initial_layout=[0])
D=T.copy(); D.x(2)                     # ancilla left in |1>
Z=T.copy(); Z.cx(2,0)                  # harmless only if the ancilla starts in |0>
E=QuantumCircuit(3); E.h(0)            # the input padded with idle wires = input tensor identity
for n,X in(("clean",T),("ancilla left in |1>",D),("correct only for ancilla |0>",Z)): print(n,"| Operator.from_circuit equals input x identity:",Operator.from_circuit(X).equiv(Operator(E)),"| probe:",probe(P,X)[0])
I=QuantumCircuit(2); I.cx(0,1); 
for z in(True,False): 
    from qiskit import transpile as t
    X=t(I,basis_gates=["u","cx"],optimization_level=3,qubits_initially_zero=z); print("CX alone, qubits_initially_zero",z,dict(X.count_ops()),"operator equal:",Operator(I).equiv(Operator.from_circuit(X)))
R=QuantumCircuit(1); R.reset(0); R.h(0)
