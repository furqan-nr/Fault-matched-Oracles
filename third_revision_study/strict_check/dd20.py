import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,math; sys.path[:0]=[".",ROOT+"/second_revision_study"]
from qiskit import QuantumCircuit; from qiskit.circuit.library import ZGate; from qiskit import transpile; import dd_trace as D
from strict_qcec import strict
for n in(8,16,20,24):
    b=0b101100100001010011101100&(2**n-1)
    for th,tag in((math.pi,"inversion"),(.01,"phase 0.01"),(0,"none")):
        T=QuantumCircuit(n); z=[q for q in range(n) if not b>>q&1]
        if th:
            T.x(z) if z else 0; T.mcp(th,list(range(n-1)),n-1); T.x(z) if z else 0
        T=transpile(T,basis_gates=["u","cx"],optimization_level=1) if th else T
        try: r=D.check(QuantumCircuit(n),T,max_nodes=10**6,timeout=120)
        except Exception as e: r=type(e).__name__
        print(n,tag,len(T.data),r,"QCEC strict",strict(QuantumCircuit(n),T,timeout=60.),flush=True)
