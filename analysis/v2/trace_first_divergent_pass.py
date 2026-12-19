from qiskit import QuantumCircuit
from qiskit.circuit.library import PermutationGate
from qiskit.transpiler import CouplingMap, generate_preset_pass_manager
from qiskit.converters import dag_to_circuit
import qiskit, hashlib
qc = QuantumCircuit(3)
qc.rx(2.2368, 0); qc.rx(1.2016, 1); qc.rx(0.0882, 2)
qc.append(PermutationGate([1, 2, 0]), [0, 1, 2]); qc.cx(0, 2)
cm = CouplingMap.from_ring(5)
def run():
    log=[]
    def cb(pass_, dag, **kw):
        c=dag_to_circuit(dag)
        s=str([(i.operation.name, tuple(c.find_bit(q).index for q in i.qubits)) for i in c.data])
        lay=kw['property_set'].get('layout')
        log.append((type(pass_).__name__, hashlib.md5((s+str(lay and sorted((p,str(v)) for p,v in lay.get_physical_bits().items()))).encode()).hexdigest()[:8]))
    pm=generate_preset_pass_manager(optimization_level=2, coupling_map=cm, basis_gates=["cx","rz","sx","x"], seed_transpiler=0)
    out=pm.run(qc, callback=cb); return log, out
runs=[run() for _ in range(6)]
outs={str([(i.operation.name, tuple(r[1].find_bit(q).index for q in i.qubits)) for i in r[1].data]) for r in runs}
print(qiskit.__version__, 'distinct outputs', len(outs))
base=runs[0][0]
for k,(log,_) in enumerate(runs[1:],1):
    for i,(a,b) in enumerate(zip(base,log)):
        if a!=b: print('run',k,'first divergence at step',i,a[0]); break
    else: print('run',k,'identical')
