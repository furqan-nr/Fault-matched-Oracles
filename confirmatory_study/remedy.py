"""Frozen remedy of the confirmatory study: random circuits with a random input phase, compared strictly.
make : python remedy.py make        draws 500 circuits once (Qiskit 2.6.3) and writes circuits.json
use  : from remedy import circuit, strict, usual
Parameters are those of arm R1 of study E-7 (2-5 qubits, requested depth 10, gates on up to 3 qubits, phase uniform in (0.1, 2 pi - 0.1)).
Only the seeds are new, so that none of these circuits was used when the remedy was developed.
Budget: a test with b circuits uses the FIRST b circuits. The primary budget is 100, the secondary ones are 20 and 500."""
import json,math,os,random,sys
H=os.path.dirname(os.path.abspath(__file__)); N=500; SEED=90000; BUDGETS=(20,100,500); PRIMARY=100
def make():
    from qiskit.circuit.random import random_circuit
    out=[]
    for i in range(N):
        n=2+i%4; c=random_circuit(n,10,max_operands=min(n,3),seed=SEED+i)
        out.append(dict(n=n,phase=random.Random(f"confirmatory/{i}").uniform(0.1,2*math.pi-0.1),gates=[[g.operation.name,[float(p) for p in g.operation.params],[c.find_bit(q).index for q in g.qubits]] for g in c.data]))
    json.dump(out,open(os.path.join(H,"circuits.json"),"w"))
_c=None
def circuit(i):
    global _c
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import get_standard_gate_name_mapping as names
    if _c is None: _c=json.load(open(os.path.join(H,"circuits.json")))
    d=_c[i]; g=names(); c=QuantumCircuit(d["n"],global_phase=d["phase"])
    for nm,p,q in d["gates"]: c.append(g[nm].base_class(*p),q)
    return c
def _ops(before,after):
    from qiskit.quantum_info import Operator
    return Operator(before),Operator.from_circuit(after)      # expands every gate; from_circuit undoes the recorded layout
def strict(before,after): a,b=_ops(before,after); return bool(a==b)          # the remedy: phase included, default tolerances of Operator
def usual(before,after): a,b=_ops(before,after); return bool(a.equiv(b))     # baseline 1: same inputs, phase ignored
if __name__=="__main__" and sys.argv[1:]==["make"]: make()
