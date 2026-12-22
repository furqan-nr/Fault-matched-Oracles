"""Does an explicit annotation of the ancilla change QCEC's verdict? H on one qubit against H plus an added ancilla flipped by X. 30 calls each."""
import collections,warnings; warnings.filterwarnings("ignore")
from qiskit import QuantumCircuit; from mqt import qcec; from mqt.core import load
def run(tag,anc,garb,**k):
    C=collections.Counter()
    for _ in range(30):
        a=QuantumCircuit(1); a.h(0); b=QuantumCircuit(2); b.h(0); b.x(1); A,B=load(a),load(b)
        if anc: B.set_circuit_qubit_ancillary(1)
        if garb: B.set_circuit_qubit_garbage(1)
        try: C[str(qcec.verify(A,B,**k).equivalence).split(".")[-1]]+=1
        except Exception as e: C[type(e).__name__+": "+str(e)[:60]]+=1
    print(tag,dict(C),flush=True)
ALT=dict(run_zx_checker=False,run_simulation_checker=False,run_construction_checker=False)
for t,a,g in(("no annotation",0,0),("ancillary",1,0),("ancillary and garbage",1,1)):
    run(t+" | default",a,g); run(t+" | alternating only",a,g,**ALT); run(t+" | partial equivalence on",a,g,check_partial_equivalence=True)
