import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import os,sys,json,time,math,warnings,random; warnings.filterwarnings("ignore")
os.environ["FMO_SRC"]=ROOT+"/src"; sys.path.insert(0,ROOT+"/release_campaign")
import numpy as np
from comparators import probe
from qiskit import QuantumCircuit,transpile
from qiskit.transpiler import CouplingMap
import qiskit
R=open("partBC.jsonl","w"); rec=lambda **k:(R.write(json.dumps(k)+"\n"),R.flush())
def low(c): return transpile(c,basis_gates=["u","cx"],optimization_level=0)
def bz(n,b,phi=math.pi):   # e^{i phi} on basis state b (integer, qubit 0 = lowest bit)
    c=QuantumCircuit(n); z=[i for i in range(n) if not(b>>i)&1]; [c.x(i) for i in z]; c.mcp(phi,list(range(n-1)),n-1); [c.x(i) for i in z]; T=low(c); T._layout=None; return T
def bx(n,ctrl):
    c=QuantumCircuit(n); z=[i for i in range(n-1) if not(ctrl>>i)&1]; [c.x(i) for i in z]; c.mcx(list(range(n-1)),n-1); [c.x(i) for i in z]; T=low(c); T._layout=None; return T
if sys.argv[1]=="fixed":
    s="00100001010011101100"; n=20; P=QuantumCircuit(n)
    q=[]; rng=np.random.default_rng(0)
    for _ in range(2): x=rng.normal(size=(n,4)); x/=np.linalg.norm(x,axis=1,keepdims=True); q.append((x[:,0]**2+x[:,1]**2))
    for order,b in (("qiskit order (rightmost char = qubit 0)",int(s,2)),("leftmost char = qubit 0",int(s[::-1],2))):
        d=[2*float(np.prod([q0[i] if not(b>>i)&1 else 1-q0[i] for i in range(n)])) for q0 in q]
        t=time.time(); v=probe(P,bz(n,b)); print(order,"predicted 1-|z|:",d,"released probe:",v,"sec",round(time.time()-t,1)); rec(part="fixed",order=order,b=b,pred=d,verdict=v)
    # adversary: seed known -> choose b minimising the larger probability
    for n in (4,6,8,10,13,16,18,20,22,24):
        rng=np.random.default_rng(0); p0=[]
        for _ in range(2): x=rng.normal(size=(n,4)); x/=np.linalg.norm(x,axis=1,keepdims=True); p0.append(x[:,0]**2+x[:,1]**2)
        v=[np.ones(1),np.ones(1)]
        for i in range(n): v=[np.kron([p[i],1-p[i]],w) for p,w in zip(p0,v)]
        m=np.maximum(*v); b=int(m.argmin()); frac=float((m<=5e-10).mean()); ver=probe(QuantumCircuit(n),bz(n,b)) if n<=20 else None
        print("adversary n",n,"max p",float(m[b]),"share of basis states missed by seed 0:",frac,"probe:",ver); rec(part="adversary",n=n,b=b,maxp=float(m[b]),share=frac,verdict=ver)
if sys.argv[1]=="B":
    from probe_v2 import probe_v2
    for n,S in ((8,100),(10,100),(13,100),(16,100),(18,20)):
        P=QuantumCircuit(n); r=random.Random(n)
        for kind in ("mcz","mcx","mcp0.3","mcp0.01","rz1e-3","rz1e-4","rz3e-5","rz1e-5"):
            t0=time.time(); lab={}
            for s in range(S):
                b=r.randrange(2**n)
                if kind=="mcx": T=bx(n,b>>1)
                elif kind.startswith("rz"): T=QuantumCircuit(n); T.rz(float(kind[2:]),r.randrange(n))
                else: T=bz(n,b,{"mcz":math.pi}.get(kind) or float(kind[3:]))
                for nm,v in (("released_k2",probe(P,T,k=2,seed=s)[0]),("haar_k2",probe_v2(P,T,k=2,seed=s)[0])): lab[nm+"|"+v]=lab.get(nm+"|"+v,0)+1
            print(n,kind,S,lab,"sec",round(time.time()-t0),flush=True); rec(part="B",n=n,kind=kind,S=S,labels=lab)
if sys.argv[1]=="C":
    from qiskit.quantum_info import Statevector
    for n,S in ((4,30),(8,30),(12,30),(16,20),(20,3)):
        M=[];PH=[];G=[]
        for s in range(S):
            r=random.Random(s); P=QuantumCircuit(n)
            for _ in range(10*n):
                if r.random()<.5: P.u(r.uniform(-3,3),r.uniform(-3,3),r.uniform(-3,3),r.randrange(n))
                else: a,b=r.sample(range(n),2); (P.cp(r.uniform(-3,3),a,b) if r.random()<.5 else P.cx(a,b))
            T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=s); G.append(len(T.data))
            for k in range(1 if n==20 else 3):
                rng=np.random.default_rng(100*s+k); a=T.layout.initial_index_layout(filter_ancillas=True); f=T.layout.final_index_layout(filter_ancillas=True); x=np.arange(2**n)
                psi=rng.normal(size=2**n)+1j*rng.normal(size=2**n); psi/=np.linalg.norm(psi)
                wa=sum(((x>>i)&1)<<a[i] for i in range(n)); wf=sum(((x>>i)&1)<<f[i] for i in range(n)); chi=np.zeros(2**n,complex); chi[wa]=psi
                o=np.vdot(Statevector(psi).evolve(P).data,Statevector(chi).evolve(T).data[wf]); M.append(abs(abs(o)-1)); PH.append(abs(np.angle(o)))
        print(n,"gates",min(G),max(G),"| 1-|z|  median %.1e p95 %.1e max %.1e | phase max %.1e"%(np.median(M),np.quantile(M,.95),max(M),max(PH)),flush=True); rec(part="C",n=n,gates=[min(G),max(G)],mag=M,phase=PH)
