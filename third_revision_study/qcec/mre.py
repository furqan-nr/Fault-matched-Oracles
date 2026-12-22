"""Minimal example: an ancilla left in |1>. ZX and decision-diagram checkers of one verify() call disagree."""
import logging,collections,json
from qiskit import QuantumCircuit,transpile
from qiskit.transpiler import CouplingMap
from mqt import qcec
import mqt.qcec,importlib.metadata as md,qiskit
print("mqt.qcec",md.version("mqt.qcec"),"mqt.core",md.version("mqt.core"),"qiskit",qiskit.__version__)
def pair(n,m,gates):
    a=QuantumCircuit(n); gates(a)
    b=transpile(a,coupling_map=CouplingMap.from_line(m),initial_layout=list(range(n)),basis_gates=["u","cx"],optimization_level=0); clean=b.copy(); b.x(m-1); return a,clean,b
def run(a,b,N=50,**k):
    v=collections.Counter(); c=collections.Counter()
    for _ in range(N):
        r=qcec.verify(a,b,**k); v[str(r.equivalence).split(".")[-1]]+=1
        for q in r.json()["checkers"]: c[q["checker"]+": "+q["equivalence"]]+=1
    return dict(v),dict(c)
for nm,n,m,g in(("H",1,2,lambda c:c.h(0)),("GHZ2",2,3,lambda c:(c.h(0),c.cx(0,1))),("GHZ3",3,4,lambda c:(c.h(0),c.cx(0,1),c.cx(1,2))),("GHZ3 u",3,4,lambda c:(c.u(1.570796,0,3.141593,0),c.cx(0,1),c.cx(1,2)))):
    a,clean,b=pair(n,m,g); a=transpile(a,basis_gates=["u","cx"],optimization_level=0)
    print(nm,"clean:",run(a,clean,5)[0],"| dirty default:",run(a,b),"| nthreads 2:",run(a,b,nthreads=2))
    for o in("alternating","zx","construction","simulation"):
        k={f"run_{x}_checker":x==o for x in("alternating","zx","construction","simulation")}
        try: print("     only",o,run(a,b,5,**k)[0])
        except Exception as e: print("     only",o,repr(e)[:80])
