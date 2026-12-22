import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,random,math,warnings,collections,signal; warnings.filterwarnings("ignore"); sys.path[:0]=[".",ROOT+"/second_revision_study"]
from indep import *; from gen import *; from strict_qcec import strict; import dd_trace as D; import qiskit
def al(*a): raise TimeoutError
signal.signal(signal.SIGALRM,al); C=collections.Counter(); bad=[]; dev=[]
N={"accept":"accept","phase":"phase","semantic":"semantic_or_layout","record":"record"}
A,B=int(sys.argv[1]),int(sys.argv[2]); F=open(sys.argv[3],"w")
def inv1(M,f,m):          # phase inversion on the basis state |1..1> of the program wires, ancillas |0>
    from qiskit.circuit.library import ZGate
    M=M.copy(); L_=M._layout
    if len(f)==1: M.z(f[0])
    else: 
        t=transpile(QuantumCircuit(len(f)).compose(ZGate().control(len(f)-1),range(len(f))),basis_gates=["u","cx"],optimization_level=1); M.compose(t,f,inplace=True)
    M._layout=L_; return M
for s in range(A,B):
    for fam in FAM:
        if fam in("dyn","param"): continue
        P=make(fam,s); r=random.Random(f"t10/{fam}/{s}"); P.global_phase=P.global_phase+r.uniform(-3,3)
        for _ in range(3):
            c=config(r,P.num_qubits,False)
            try:
                signal.alarm(30); T=compile_(P,c); Q=transpile(P,basis_gates=["u","cx"],optimization_level=0,qubits_initially_zero=False); signal.alarm(0)
                if compare_static(P,Q,list(range(P.num_qubits)),list(range(P.num_qubits)))[0]!="accept": C["lowering not exact"]+=1; continue
            except BaseException as e: signal.alarm(0); C["no compilation"]+=1; continue
            Q._layout=None; f=layouts(P.num_qubits,T)[1]
            for tag in("none","phase","rz","swap","one state"):
                M=T.copy()
                if tag=="phase": M.global_phase=M.global_phase+r.choice([math.pi,math.pi/2,.3,1e-3])
                if tag=="rz": M.rz(r.choice([math.pi,.3,.01]),f[0])
                if tag=="swap":
                    if len(f)<2: continue
                    M.swap(f[0],f[1])
                if tag=="one state": M=inv1(T,f,T.num_qubits)
                v=[]; x=None
                for g in(lambda:N[compare_static(P,M)[0]],lambda:strict(Q,M),lambda:D.check(Q,M)):
                    try: signal.alarm(60); o=g(); signal.alarm(0)
                    except BaseException as e: signal.alarm(0); o=type(e).__name__
                    if isinstance(o,tuple): x=o[2]; o=o[0]
                    v.append(o)
                C["|".join([tag]+v)]+=1
                if len(set(v))>1: bad.append((fam,s,c,tag,v,x)); F.write(json.dumps(bad[-1])+"\n"); F.flush()
print(qiskit.__version__,A,B); [print(n,k) for k,n in sorted(C.items())]; print("disagree",len(bad)); [print(b[0],b[1],b[3],b[4],b[5]) for b in bad[:30]]
