"""Shrinks the operator errors that E-7 met besides the five faults, on the running Qiskit. usage: reduce.py"""
from e7 import *; import qiskit
from qiskit import QuantumCircuit
def bad(f,P):
    try: return compare_static(P,RUN[f](P))[0]
    except Exception as e: return "error "+type(e).__name__
def cut(f,P,want):
    ch=True
    while ch:
        ch=False
        for k in range(len(P.data)):
            Q=P.copy_empty_like()
            for j,x in enumerate(P.data):
                if j!=k: Q.append(x)
            if bad(f,Q)==want: P=Q; ch=True; break
    return P
print(qiskit.__version__)
for f,arm,I in(("15943","R0",(21,112,126,191,197,236,268,280)),("16402","R2",(430,))):
    for i in I:
        P=get(arm,i); v=bad(f,P); print(f,arm,i,v,end="  ")
        if v=="semantic": Q=cut(f,P,v); print([(g.operation.name,[round(p,4) for p in g.operation.params],[Q.find_bit(q).index for q in g.qubits]) for g in Q.data]); T=RUN[f](Q); print("    ->",[(g.operation.name,[round(float(p),4) for p in g.operation.params],[T.find_bit(q).index for q in g.qubits]) for g in T.data],T.global_phase)
        else: print()
