import sys,traceback,qiskit; from qiskit import QuantumCircuit,transpile; from qiskit.transpiler.passes import *; from qiskit.transpiler import PassManager
from qiskit.circuit import AnnotatedOperation, InverseModifier; from qiskit.circuit.library import SXGate, XGate; from qiskit.circuit.equivalence_library import SessionEquivalenceLibrary as S
print(qiskit.__version__)
c=QuantumCircuit(1,1)
with c.if_test((c.clbits[0],1)): c.x(0)
for nm,f in (("OA",lambda: OptimizeAnnotated(equivalence_library=S,basis_gates=["u","cx"])(c)),("OA_cf",lambda: OptimizeAnnotated(equivalence_library=S,basis_gates=["u","cx","if_else","for_loop","while_loop","switch_case"])(c)),):
    try: f(); print(nm,"ok")
    except Exception: print(nm); traceback.print_exc(limit=-2)
d=QuantumCircuit(1); d.append(AnnotatedOperation(SXGate(),InverseModifier()),[0]); d.h(0)
try: CollectCliffords(matrix_based=True)(d); print("CC ok")
except Exception: traceback.print_exc(limit=-2)
