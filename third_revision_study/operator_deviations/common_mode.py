import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import warnings; warnings.filterwarnings("ignore"); import sys; sys.path.insert(0,"."); from mini import *; from mqt import qcec
import os; os.environ["FMO_SRC"]=ROOT+"/src"; sys.path.insert(0,ROOT+"/release_campaign"); from comparators import probe
c,E=C["ctrl_sub_SX"](); T=transpile(c,basis_gates=["u","cx"],optimization_level=1)
print(qiskit.__version__,"true overlap",abs(np.vdot(E,mat(T)))/4,"Operator.equiv",Operator(c).equiv(Operator.from_circuit(T)),"strict",np.allclose(Operator(c).data,Operator.from_circuit(T).data),"probe",probe(c,T)[0],"QCEC",str(qcec.verify(c,T).equivalence))
# user-visible: phase kickback. control in |+>, target in |+> (eigenstate of sqrt X, eigenvalue 1): control must return to 0 after H
h=QuantumCircuit(2); h.h(0); h.h(1); h.append(c.to_gate(),[0,1]); h.h(0); T=transpile(h,basis_gates=["u","cx"],optimization_level=2)
p=mat(T)[:,0]; print("P(control=0): expected 1, observed",round(float(abs(p[0])**2+abs(p[2])**2),4))
c,E=C["two_perms"](); T=transpile(c,basis_gates=["u","cx"],optimization_level=2); print("two permutations level 2:",dict(T.count_ops()),"Operator.equiv",Operator(c).equiv(Operator.from_circuit(T)))
