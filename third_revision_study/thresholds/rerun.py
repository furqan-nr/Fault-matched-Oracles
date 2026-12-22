import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,random,warnings,signal,time,cmath; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study/")
from indep import *; from gen import *; import qiskit
from qiskit.quantum_info import Operator
def al(*a): raise TimeoutError
signal.signal(signal.SIGALRM,al); lo,hi,out,dynq=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],len(sys.argv)>4; F=open(out,"w"); t0=time.time()
def bind(P,T,r):
    v={p.name:r.uniform(-6,6) for p in P.parameters}; return P.assign_parameters({p:v[p.name] for p in P.parameters}),T.assign_parameters({p:v[p.name] for p in T.parameters})
def raw(A,B):   # same inputs as indep.compare_static(seed=0,k=2)
    n,m=A.num_qubits,B.num_qubits; a,f=layouts(n,B)
    if sorted(set(a))!=sorted(a) or len(a)!=n or len(set(f))!=n: return dict(record=1)
    r=np.random.default_rng(0); z=r.normal(size=(2,n,2))+1j*r.normal(size=(2,n,2)); z/=np.linalg.norm(z,axis=2,keepdims=True); s=np.ones((1,2),complex)
    for i in range(n): s=np.stack([np.kron(z[j,i],s[:,j]) for j in range(2)],1)
    x=np.zeros((2**m,2),complex); x[wires(n,a)]=s; u=run_static(A,s); v=run_static(B,x)[wires(n,f)]; o=(u.conj()*v).sum(0)
    return dict(mag=float(abs(abs(o)-1).max()),spread=abs(cmath.phase(o[0]*o[1].conjugate())),ph=cmath.phase(o.mean()))
for s in range(lo,hi):
    for fam in FAM:
        if fam=="dyn" and not dynq: continue
        r=random.Random(f"cfg/{fam}/{s}"); P0=make(fam,s); n=P0.num_qubits
        for j,c in enumerate([config(r,n,fam=="dyn") for _ in range(6)]):
            d=dict(f=fam,s=s,j=j,df=int(not any(k.endswith("_method") for k in c)),L=c["level"])
            try:
                signal.alarm(20); T=compile_(P0,c); P=P0
                if P.parameters or T.parameters: P,T=bind(P,T,r)
                if fam=="dyn": v,x=compare_dyn(P,T); d.update(dyn=v,x=x)
                else: d.update(raw(P,T))
                signal.alarm(0)
                if fam!="dyn" and ("record" in d or d["mag"]>1e-8 or d["spread"]>1e-6 or abs(d["ph"])>1e-6):
                    d["c"]=c
                    if T.num_qubits==n:
                        try: signal.alarm(60); d["base"]=bool(Operator(P).equiv(Operator.from_circuit(T))); signal.alarm(0)
                        except BaseException as e: signal.alarm(0); d["base"]=type(e).__name__
            except BaseException as ex:
                signal.alarm(0)
                if isinstance(ex,KeyboardInterrupt): raise
                d["err"]=type(ex).__name__+": "+str(ex).replace("\n"," ")[:90]
            F.write(json.dumps(d)+"\n")
    F.flush()
print(qiskit.__version__,lo,hi,round(time.time()-t0),"s")
