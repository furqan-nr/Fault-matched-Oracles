"""Input circuits of E-7. `python circuits.py make` draws them once (Qiskit 2.6.3) and writes circuits.json; every build reads the same file.
R0  random_circuit of Qiskit (public, not written by us), input phase 0
R1  the same circuits with a random input phase
R2  the same circuits with a random input phase and every angle rounded to a multiple of pi/4
F0  the first 500 QuteFuzz programs of E-1, unchanged
F1  the same programs with a random input phase"""
import json,math,os,random,re,sys,tarfile
H=os.path.dirname(os.path.abspath(__file__)); N=500; ARMS=("R0","R1","R2","F0","F1")
def e1(): return os.environ.get("E1_DIR") or os.path.abspath(os.path.join(H,"../../fourth_revision_study/e1_fuzzer"))
def make():
    from qiskit.circuit.random import random_circuit
    out=[]
    for i in range(N):
        n=2+i%4; c=random_circuit(n,10,max_operands=min(n,3),seed=70000+i)
        out.append(dict(n=n,phase=random.Random(f"e7/{i}").uniform(0.1,2*math.pi-0.1),gates=[[g.operation.name,[float(p) for p in g.operation.params],[c.find_bit(q).index for q in g.qubits]] for g in c.data]))
    json.dump(out,open(H+"/circuits.json","w"))
_c=_t=_s=None
def get(arm,i):
    global _c,_t,_s
    from qiskit import QuantumCircuit
    if _c is None: _c=json.load(open(H+"/circuits.json"))
    d=_c[i]
    if arm[0]=="R":
        from qiskit.circuit.library import get_standard_gate_name_mapping as G
        g=G(); c=QuantumCircuit(d["n"],global_phase=0. if arm=="R0" else d["phase"])
        for nm,p,q in d["gates"]:
            if arm=="R2": p=[round(x/(math.pi/4))*(math.pi/4) for x in p]
            c.append(g[nm].base_class(*p),q)
        return c
    if _t is None:
        tar=tarfile.open(e1()+"/qutefuzz_programs.tar.gz"); _t={m.name:tar.extractfile(m).read().decode() for m in tar.getmembers() if m.name.endswith(".py")}
        _s=[x[0] for x in json.load(open(e1()+"/selected.json"))]
    t=_t[f"quantum_circuits/circuit{_s[i]}.py"]; b=t[:t.index("print(Path(__file__)")]; g={}; exec("\n".join(l for l in b.split("\n") if "helpers" not in l),g); c=g["main_circ"]
    if arm=="F1": c.global_phase=float(c.global_phase)+d["phase"]
    return c
if __name__=="__main__" and sys.argv[1:]==["make"]: make()
