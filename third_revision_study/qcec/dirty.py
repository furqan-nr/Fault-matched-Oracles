import warnings; warnings.filterwarnings("ignore")
from mqt import qcec; from mqt.core import load
from qiskit import QuantumCircuit,transpile; from qiskit.transpiler import CouplingMap
import mqt.qcec as Q, importlib.metadata as md; print("qcec",md.version("mqt.qcec"),"core",md.version("mqt.core"))
import qiskit; print(qiskit.__version__)
def v(a,b,**k): return str(qcec.verify(a,b,run_construction_checker=False,run_simulation_checker=False,run_zx_checker=False,run_alternating_checker=True,**k).equivalence).split(".")[-1]
def show(nm,P,opt,anc_op,n):
    T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=opt,seed_transpiler=0)
    f=T.layout.final_index_layout(filter_ancillas=True); a=T.layout.initial_index_layout(filter_ancillas=True)
    M=T.copy(); w=[q for q in range(n) if q not in f][-1]; getattr(M,anc_op)(w)
    q=load(M); used=any(T.find_bit(b).index==w for i in T.data for b in i.qubits)
    print(nm,"opt",opt,"init",a,"final",f,"X on wire",w,"wire otherwise used:",used,"| clean:",v(P,T),"| dirty:",v(P,M),"partial:",v(P,M,check_partial_equivalence=True),"| qcec sees qubits",q.num_qubits,"ancilla",[int(x) if 0 else x for x in q.ancillary],"garbage",q.garbage, "init_layout",str(q.initial_layout),"out_perm",str(q.output_permutation))
    return P,M
g=QuantumCircuit(2); g.h(0); g.cx(0,1); 
for o in(0,1): show("bell on 3-line",g,o,"x",3)
g3=QuantumCircuit(3); g3.h(0); g3.cx(0,1); g3.cx(0,2)
for o in(0,1,2): show("ghz3 star on 5-line",g3,o,"x",5)
# split of the 403 accepted cases: does the accepted wire carry any gate in the clean compilation?
