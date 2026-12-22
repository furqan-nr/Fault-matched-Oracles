import numpy as np, qiskit
from qiskit.circuit.library import CUGate
from qiskit.quantum_info import Operator
print(qiskit.__version__)
g=CUGate(.3,.4,.5,.7).control(1)
A=Operator(g).data; B=Operator(g.inverse()).data
print("eager ||B-A^dag||",np.abs(B-A.conj().T).max())
g=CUGate(.3,.4,.5,.7); A=Operator(g).data; B=Operator(g.inverse()).data
print("plain CU",np.abs(B-A.conj().T).max())
