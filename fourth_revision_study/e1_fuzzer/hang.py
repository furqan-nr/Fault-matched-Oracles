from e1 import *; import faulthandler
L=json.load(open("selected.json")); k=[x[0] for x in L].index(230)+1; P,t=own(k); print(qiskit.__version__,L[k],t,[(i.operation.name,i.operation.num_qubits) for i in P.data],flush=True)
PassManager(h.opt_passes[L[k][2]]).run(P); print("finished")
