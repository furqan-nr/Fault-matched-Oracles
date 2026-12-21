import sys; sys.path.insert(0,'.'); import warnings; warnings.filterwarnings("ignore")
from indep import *; import qiskit; from qiskit import QuantumCircuit; from qiskit.transpiler.passes import HoareOptimizer; from qiskit.circuit.library import UnitaryGate
c=QuantumCircuit(2); c.h(0); c.append(UnitaryGate(X).control(1),[0,1]); c.append(UnitaryGate(1j*X).control(1),[0,1]); c.h(0)
v=np.zeros((4,1),complex); v[0]=1
for s in (2,4,10): 
    B=HoareOptimizer(size=s)(c); p=lambda q: np.round(np.abs(run_static(q,v)[:,0])**2,6); print(qiskit.__version__,"size",s,"P(00..11) before",p(c),"after",p(B),dict(B.count_ops()))
B=HoareOptimizer()(c); print("default size", p(B), dict(B.count_ops()))
