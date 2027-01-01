"""Compares the gate matrices of judge2.py with Qiskit's on every standard gate, at three angle settings."""
import warnings; warnings.filterwarnings("ignore"); import numpy as np,judge2 as J
from qiskit.quantum_info import Operator; from qiskit.circuit.library.standard_gates import get_standard_gate_name_mapping as g
n=bad=0
for k,q in g().items():
    if k in("measure","reset","delay"): continue
    for z in(.7,-2.3,9.1):
        o=type(q)(*[z*(i+1) for i,_ in enumerate(q.params)]) if q.params else q; n+=1; d=np.abs(J.mat(o)-Operator(o).data).max()
        if d>1e-9: bad+=1; print(k,z,d)
print(n,"comparisons, different:",bad)
