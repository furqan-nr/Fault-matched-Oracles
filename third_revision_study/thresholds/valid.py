import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import os,sys,random,math,json,collections,warnings; warnings.filterwarnings("ignore"); os.environ["FMO_SRC"]=ROOT+"/src"
sys.path[:0]=[ROOT+"/second_revision_study",ROOT+"/release_campaign",ROOT+"/third_revision_study/probe"]
import numpy as np
from qiskit import QuantumCircuit,QuantumRegister; from qiskit.transpiler import Layout; from qiskit.transpiler.layout import TranspileLayout; from qiskit.quantum_info import Operator
from comparators import probe; from probe_v2 import probe_v2; from strict_qcec import qc,strict; import indep
P2=math.pi/2; P4=math.pi/4; pi=math.pi
# (gate, arity, n params) -> replacement: list of (name, params, local qubits), phase. Derived by hand.
def rep(g,p,r):
    t=p[0] if p else 0; a=r.uniform(-3,3)
    O={"h":[([("rz",[P2],[0]),("sx",[],[0]),("rz",[P2],[0])],P4)],
     "s":[([("rz",[P2],[0])],P4),([("t",[],[0]),("t",[],[0])],0)], "t":[([("rz",[P4],[0])],pi/8)], "z":[([("rz",[pi],[0])],P2),([("s",[],[0]),("s",[],[0])],0)],
     "x":[([("sx",[],[0]),("sx",[],[0])],0),([("h",[],[0]),("z",[],[0]),("h",[],[0])],0)], "y":[([("x",[],[0]),("z",[],[0])],-P2)],   # circuit order x then z gives ZX = iY
     "p":[([("rz",[t],[0])],t/2),([("p",[a],[0]),("p",[t-a],[0])],0)], "rz":[([("p",[t],[0])],-t/2),([("rz",[a],[0]),("rz",[t-a],[0])],0),([("x",[],[0]),("rz",[-t],[0]),("x",[],[0])],0)],
     "rx":[([("h",[],[0]),("rz",[t],[0]),("h",[],[0])],0)], "ry":[([("sdg",[],[0]),("rx",[t],[0]),("s",[],[0])],0)],
     "cx":[([("h",[],[1]),("cz",[],[0,1]),("h",[],[1])],0),([("h",[],[0]),("h",[],[1]),("cx",[],[1,0]),("h",[],[0]),("h",[],[1])],0)],
     "cz":[([("h",[],[1]),("cx",[],[0,1]),("h",[],[1])],0),([("cz",[],[1,0])],0)],
     "cp":[([("rz",[t/2],[0]),("rz",[t/2],[1]),("cx",[],[0,1]),("rz",[-t/2],[1]),("cx",[],[0,1])],t/4)],
     "swap":[([("cx",[],[0,1]),("cx",[],[1,0]),("cx",[],[0,1])],0)], "rzz":[([("cx",[],[0,1]),("rz",[t],[1]),("cx",[],[0,1])],0)]}
    return r.choice(O[g])
A1=["h","s","t","z","x","y"]; A1p=["p","rz","rx","ry"]; A2=["cx","cz","swap"]; A2p=["cp","rzz"]
def build(s):
    r=random.Random(f"valid/{s}"); n=r.randint(2,6); gp=r.uniform(-3,3); P=QuantumCircuit(n,global_phase=gp); G=[]
    for _ in range(r.randint(10,40)):
        g=r.choice(A1+A1p+2*A2+A2p); p=[r.uniform(-3,3)] if g in A1p+A2p else []; q=r.sample(range(n),1 if g in A1+A1p else 2); G.append((g,p,q)); getattr(P,g)(*p,*q)
    for i in range(len(G)-1):                      # exchange of neighbours on disjoint qubits
        if not set(G[i][2])&set(G[i+1][2]) and r.random()<.5: G[i],G[i+1]=G[i+1],G[i]
    m=n+r.randint(0,2); a=r.sample(range(m),n); a_full=a+[w for w in range(m) if w not in a]; pos=list(a_full); T=QuantumCircuit(QuantumRegister(m,"q")); ph=gp
    for g,p,q in G:
        if r.random()<.25 and m>1:
            x,y=r.sample(range(m),2); (T.swap(x,y) if r.random()<.5 else (T.cx(x,y),T.cx(y,x),T.cx(x,y))); pos=[y if w==x else x if w==y else w for w in pos]
        L,f=rep(g,p,r) if r.random()<.8 else ([(g,p,list(range(len(q))))],0); ph+=f
        for nm,pp,lq in L: getattr(T,nm)(*pp,*[pos[q[k]] for k in lq])
    T.global_phase=ph
    v=QuantumRegister(n,"v"); an=QuantumRegister(m-n,"ancilla") if m>n else []; virt=list(v)+list(an)
    init=Layout({virt[i]:a_full[i] for i in range(m)}); fin=Layout({T.qubits[a_full[i]]:pos[i] for i in range(m)})
    T._layout=TranspileLayout(init,{q:i for i,q in enumerate(virt)},fin,_input_qubit_count=n,_output_qubit_list=T.qubits)
    assert T.layout.initial_index_layout(filter_ancillas=True)==a and T.layout.final_index_layout(filter_ancillas=True)==pos[:n]
    return P,T
if __name__=="__main__":
    C=collections.defaultdict(collections.Counter); F=open("valid.jsonl","w")
    for s in range(int(sys.argv[1])):
        P,T=build(s); d=dict(s=s,n=P.num_qubits,m=T.num_qubits)
        E=QuantumCircuit(T.num_qubits); E.compose(P,range(P.num_qubits),inplace=True); O,W=Operator(E),Operator.from_circuit(T)
        d["output"]="accept" if W.equiv(O) else "reject"; d["strict"]="accept" if np.allclose(O.data,W.data,atol=1e-8) else "reject"
        d["indep"]=indep.compare_static(P,T)[0]; d["probe_released"]=probe(P,T)[0]; d["probe_haar"]=probe_v2(P,T,seed=s)[0]
        d["probe_1p1"]="accept" if probe(P,T,k=1,seed=s)[0]=="accept" and probe_v2(P,T,k=1,seed=s)[0]=="accept" else "reject"
        for k,f in(("qcec",qc),("qcec_strict",strict)):
            try: d[k]=f(P,T,timeout=20.)
            except Exception as e: d[k]="error:"+type(e).__name__
        for k in list(d)[3:]: C[k][d[k]]+=1
        F.write(json.dumps(d)+"\n")
    for k,c in C.items(): print(k,dict(c))
