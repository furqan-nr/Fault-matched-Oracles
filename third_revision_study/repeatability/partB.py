from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import PermutationGate
from qiskit.transpiler import CouplingMap
import qiskit
qc = QuantumCircuit(3)
qc.rx(2.2368, 0); qc.rx(1.2016, 1); qc.rx(0.0882, 2)
qc.append(PermutationGate([1, 2, 0]), [0, 1, 2])
qc.cx(0, 2)
cm = CouplingMap.from_ring(5)
outs = []
for _ in range(20):
    t = transpile(qc, coupling_map=cm, basis_gates=["cx", "rz", "sx", "x"], optimization_level=2, seed_transpiler=0)
    outs.append((tuple((ci.operation.name, tuple(t.find_bit(q).index for q in ci.qubits)) for ci in t.data),
                 tuple(t.layout.initial_index_layout())))
print(qiskit.__version__, "distinct results in 20 identical calls:", len(set(outs)), " distinct gate lists:", len({o[0] for o in outs}))
