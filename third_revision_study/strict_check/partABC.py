import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,random,math,warnings,collections; warnings.filterwarnings("ignore"); sys.path[:0]=[".",ROOT+"/second_revision_study"]
import numpy as np,qiskit; from gen import *; import indep,strict_qcec as S,strict_safe as G
from qiskit.quantum_info import Operator
from qiskit import transpile
C=collections.Counter(); worst=0; fails=[]; kinds=collections.Counter()
def one(c,tag):
    global worst
    try: m=S.materialise(c)
    except Exception as e: C[tag,"cannot expand: "+type(e).__name__]+=1; fails.append((tag,[i.operation.name for i in c.data][:3],type(e).__name__)); return
    d=float(abs(Operator(m).data-indep.of_circuit(c)).max()); worst=max(worst,d); C[tag,"ok" if d<=1e-9 else "WRONG"]+=1
    for i in c.data:
        if i.operation.name not in S.KEEP: kinds[i.operation.name.split("-")[0].split("_")[0] if i.operation.name.startswith("circuit") else i.operation.name]+=1
    if d>1e-9: fails.append((tag,[i.operation.name for i in c.data][:3],d))
r=random.Random(1)
for k,g in STD.items():
    for _ in range(5):
        h=type(g)(*[ang(r) for _ in g.params]) if g.params else type(g)(); c=QuantumCircuit(g.num_qubits,global_phase=r.uniform(-3,3)); c.append(h,range(g.num_qubits)); one(c,"standard gate")
for fam in FAM:
    if fam in("dyn","param"): continue
    for s in range(100):
        c=make(fam,s)
        if c.num_qubits<=6: c.global_phase=c.global_phase+1.1; one(c,"family "+fam)
print("A",{f"{a}|{b}":n for (a,b),n in C.items()},"worst",worst); print("composite gates seen",len(kinds),dict(kinds.most_common(60))); print("fails",fails[:12],len(fails))
# C
from qiskit.circuit import Gate,Parameter,Instruction
def q(n=2,k=0): return QuantumCircuit(n,k)
T={}
c=q(); c.h(0); c.global_phase=Parameter("a"); T["symbolic phase"]=c
c=q(); c.rz(Parameter("b"),0); T["symbolic angle"]=c
c=q(); c.append(Gate("mystery",1,[]),[0]); T["gate without definition"]=c
c=q(); c.append(Instruction("opaque",1,0,[]),[0]); T["opaque instruction"]=c
c=q(); c.append(AnnotatedOperation(L.SXGate(),[ControlModifier(1)]),[0,1]); T["annotated operation"]=c
c=q(2,1); c.h(0); c.measure(0,0)
with c.if_test((c.clbits[0],1)): c.x(1)
T["control flow"]=c
c=q(2,1); c.h(0); c.measure(0,0); T["measurement"]=c
c=q(); c.h(0); c.reset(0); T["reset"]=c
c=q(); c.append(L.UnitaryGate(np.diag([1,1j])),[0]); T["unitary matrix"]=c
c=q(); c.delay(10,0); c.h(0); T["delay"]=c
c=q(); c.h(0); c.barrier(); c.cx(0,1); T["barrier"]=c
c=q(); c.initialize([0,1],0); T["initialize"]=c
c=q(3); c.append(L.PermutationGate([1,2,0]),[0,1,2]); T["permutation gate"]=c
c=q(); c.append(L.SXGate().power(.3).control(1),[0,1]); T["controlled power"]=c
for k,c in T.items():
    o=[]
    for f in(S.strict,G.strict):
        for sh in(0,.3):
            M=c.copy(); 
            try: M.global_phase=M.global_phase+sh; v=str(f(c,M,timeout=10.))
            except Exception as e: v="exception "+type(e).__name__
            o.append(v)
    print("C",json.dumps([k]+o))
# B
def outer(c):
    r=QuantumCircuit(c.num_qubits); 
    def ex(d,qs):
        pos=dict(zip(d.qubits,qs))
        for i in d.data:
            w=[pos[x] for x in i.qubits]
            if i.operation.name in S.KEEP: r.append(i.operation,w)
            elif i.operation.name!="global_phase": ex(i.operation.definition,w)
    ex(c,list(range(c.num_qubits))); r.global_phase=c.global_phase; m=S.materialise(r); m._layout=c._layout; return m
import glob
n=0; res=collections.Counter()
for p in sorted(glob.glob(ROOT+"/second_revision_study/runs/first_agreement/*.json")):
    d=json.load(open(p)); n+=sum(v for k,v in d["counts"].items() if "|" in k); print("first agreement",p[-10:-5],len(d["bad"]),[b[:2]+b[3:6] for b in d["bad"]][:4])
print("first agreement total",n)
c=QuantumCircuit(1); c.append(L.SXdgGate().to_mutable() if 0 else L.UnitaryGate(np.exp(.7j)*np.eye(2)),[0]); e=QuantumCircuit(1)
print("B nested phase 0.7: outermost only",S.qc(outer(c),outer(e)),"| present",S.strict(c,e))
