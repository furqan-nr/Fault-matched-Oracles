"""usage: selftest_adapters.py ref (Qiskit) | tket | cirq_ | penny     checks every circuit against Qiskit's operator, phase included. No pass of any tool is run."""
import sys,numpy as np,remedy,adapters
if sys.argv[1]=="ref":
    from qiskit.quantum_info import Operator
    np.savez_compressed("/tmp/ref.npz",**{str(i):Operator(remedy.circuit(i)).data for i in range(500)})
else:
    T=getattr(adapters,sys.argv[1]); R=np.load("/tmp/ref.npz"); ok=0; w=0.
    for i in range(500):
        c=T.circuit(i); M=T.matrix(c); w=max(w,abs(M-R[str(i)]).max()); ok+=np.allclose(M,R[str(i)],atol=1e-8,rtol=1e-5) and T.strict(c,c)
    print(sys.argv[1],"equal to Qiskit with phase:",ok,"of 500, largest entry difference %.1e"%w)
