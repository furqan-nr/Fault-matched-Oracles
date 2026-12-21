import qiskit
from qiskit.synthesis import adder_ripple_v95; from qiskit import QuantumCircuit; from qiskit.quantum_info import Statevector
print(qiskit.__version__)
for kind in ("fixed","half","full"):
  for n in (1,2,3,4):
    bad=0
    for a in range(2**n):
        for b in range(2**n):
            A=adder_ripple_v95(n,kind); c=QuantumCircuit(A.num_qubits); o=1 if kind=="full" else 0
            for i in range(n):
                if a>>i&1: c.x(o+i)
                if b>>i&1: c.x(o+n+i)
            c.compose(A,inplace=True); r=list(Statevector(c).probabilities_dict(decimals=6))[0][::-1]
            s=sum(int(r[o+n+i])<<i for i in range(n+(kind!="fixed"))); bad+= s!=((a+b)%2**n if kind=="fixed" else a+b)
    print(kind,n,"wrong sums",bad,"of",4**n,end="; ")
print()
