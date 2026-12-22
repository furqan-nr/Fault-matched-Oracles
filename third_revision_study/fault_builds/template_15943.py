import math,numpy as np,qiskit
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit.transpiler.passes import TemplateOptimization
t=QuantumCircuit(2); t.cx(0,1); t.cx(0,1)
for g in(0,math.pi/4,-2.1):
    c=QuantumCircuit(2,global_phase=g); c.cx(0,1); c.cx(0,1); o=TemplateOptimization([t])(c); M=Operator(o).data@Operator(c).data.conj().T
    print(qiskit.__version__,qiskit.__path__[0].split("/")[3],"input",round(g,4),"output",round(float(o.global_phase),4),"deviation",round(float(np.angle(np.trace(M))),6))
