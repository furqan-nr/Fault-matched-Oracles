import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,sys.argv[1])
from indep import *; from gen import *
from qiskit.quantum_info import Operator
def okc(b):  # does controlling the circuit gate give the right matrix?
    M=of_circuit(b); g=b.to_gate().control(1); c=QuantumCircuit(b.num_qubits+1); c.append(g,range(b.num_qubits+1))
    T=transpile(c,basis_gates=["u","cx"],optimization_level=0); return abs(np.vdot(ctrl(M),of_circuit(T)))/2**c.num_qubits
for s in(9,44,61):
    for o in make("blocks",s).data:
        b=getattr(o.operation,"base_gate",None)
        if b is None or b.definition is None or "circuit" not in b.name: continue
        d=b.definition; print("seed",s,"full",okc(d),"gp",float(d.global_phase)); go=True
        while go:
            go=False
            for i in range(len(d.data)):
                e2=d.copy(); del e2.data[i]
                if okc(e2)<1-1e-6: d=e2; go=True; break
        d2=d.copy(); d2.global_phase=0
        print("   reduced",[(x.operation.name,[str(p)[:8] for p in x.operation.params],[d.find_bit(q).index for q in x.qubits]) for x in d.data],float(d.global_phase),okc(d),"with zero gp:",okc(d2))
