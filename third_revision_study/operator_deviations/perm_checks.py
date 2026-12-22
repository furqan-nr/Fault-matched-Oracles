import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import warnings,sys,os; warnings.filterwarnings("ignore"); sys.path.insert(0,"."); os.environ["FMO_SRC"]=ROOT+"/src"; sys.path.insert(0,ROOT+"/release_campaign")
from mini import *; from comparators import all_verdicts
for k in ("two_perms","perm_swap"):
    c,E=C[k](); T=transpile(c,basis_gates=["u","cx"],optimization_level=2,seed_transpiler=0); print(qiskit.__version__,k,"ops",dict(T.count_ops()),"final",T.layout.final_index_layout() if T.layout else None)
    try: print("   ",all_verdicts(c,T))
    except Exception as e: print(repr(e)[:200])
    from qiskit.transpiler import PassManager; from qiskit.transpiler.passes import ElidePermutations
    pm=PassManager([ElidePermutations()]); R=pm.run(c); print("    pass alone: virtual_permutation_layout",{(q._index if hasattr(q,'_index') else str(q)):v for v,q in pm.property_set["virtual_permutation_layout"].get_physical_bits().items()} if pm.property_set["virtual_permutation_layout"] else None)
# user-visible: x on qubit 0, two swaps written as permutation gates, measure
c=QuantumCircuit(2,2); c.x(0); c.append(L.PermutationGate([1,0]),[0,1]); c.append(L.PermutationGate([1,0]),[0,1]); c.measure([0,1],[0,1]); T=transpile(c,basis_gates=["u","cx"],optimization_level=2); print("measured circuit:",[(i.operation.name,[T.find_bit(q).index for q in i.qubits],[T.find_bit(q).index for q in i.clbits]) for i in T.data],"expected: clbit 0 reads 1")
