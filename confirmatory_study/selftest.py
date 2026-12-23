"""Checks the remedy on release 2.6.3 only, where the faults it was derived from are fixed. It must accept everything."""
import remedy as R,qiskit,collections
from qiskit import transpile
from qiskit.transpiler import PassManager,CouplingMap
from qiskit.transpiler.passes import CommutativeCancellation,BasicSwap
assert qiskit.__version__=="2.6.3"; B=["cx","rz","sx","x"]; C=collections.Counter()
for i in range(R.N):
    c=R.circuit(i)
    for n,t in(("identity",c.copy()),("level 2",transpile(c,basis_gates=B,optimization_level=2,seed_transpiler=7)),("CommutativeCancellation",PassManager([CommutativeCancellation(basis_gates=B)]).run(c)),("BasicSwap",PassManager([BasicSwap(CouplingMap.from_line(c.num_qubits))]).run(c))):
        C[n,"strict",R.strict(c,t)]+=1
    w=c.copy(); w.global_phase+=.01; C["phase 0.01 added","strict",R.strict(c,w)]+=1; C["phase 0.01 added","usual",R.usual(c,w)]+=1
for k,v in sorted(C.items(),key=str): print(*k,v)
