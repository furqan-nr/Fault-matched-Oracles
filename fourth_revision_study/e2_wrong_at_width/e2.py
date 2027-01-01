"""E-2: guarded strict QCEC on correct and on wrong circuits of 8 to 96 qubits. usage: e2.py out.jsonl seed [seed ...]"""
import os,sys,json,time,random,math,warnings; warnings.filterwarnings("ignore")
ROOT=os.environ.get("FMO_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../.."))
sys.path[:0]=[ROOT+"/third_revision_study/strict_check",ROOT+"/second_revision_study"]
import re,qiskit; from qiskit import QuantumCircuit,transpile; from qiskit.circuit.library import CXGate,RZGate,ZGate; from qiskit.transpiler import CouplingMap
from strict_safe import strict; from strict_qcec import materialise; from mqt import qcec; import mqt.qcec.pyqcec as pq
src=open(ROOT+"/second_revision_study/scale.py").read(); exec(src[src.index("def ghz"):src.index("out = []")])       # the six generators, unchanged
GEN=dict(ghz=ghz,qft=qft,layered=layered,toffoli=toffoli,clifft=clifft,ising=ising)
def rebuild(T,ops,phase=0.):
    M=T.copy_empty_like(); M.global_phase=T.global_phase+phase
    for i in ops: M.append(i.operation if hasattr(i,"operation") else i[0],i.qubits if hasattr(i,"operation") else i[1])
    M._layout=T._layout; return M
_z={}
def mcz(n):
    if n not in _z:
        q=QuantumCircuit(n); q.append(ZGate().control(n-1),range(n)); _z[n]=transpile(q,basis_gates=["u","cx"],optimization_level=1)
    return _z[n]
def change(T,f,tag,r):
    ops=list(T.data); Q=T.qubits
    if tag=="none": return T
    if tag=="phase 0.3": return rebuild(T,ops,.3)
    if tag=="phase 0.001": return rebuild(T,ops,.001)
    if tag in("rz 0.01","rz pi"): k=r.randint(0,len(ops)); return rebuild(T,ops[:k]+[(RZGate(.01 if tag=="rz 0.01" else math.pi),[Q[r.choice(f)]])]+ops[k:])
    if tag=="cx deleted": k=r.choice([j for j,i in enumerate(ops) if i.operation.name=="cx"]); return rebuild(T,ops[:k]+ops[k+1:])
    if tag=="swap": a,b=r.sample(f,2); return rebuild(T,ops+[(CXGate(),[Q[a],Q[b]]),(CXGate(),[Q[b],Q[a]]),(CXGate(),[Q[a],Q[b]])])
    if tag=="one state":
        b=[r.random()<.5 for _ in f]; M=T.copy(); [M.x(w) for w,x in zip(f,b) if not x]; M.compose(mcz(len(f)),f,inplace=True); [M.x(w) for w,x in zip(f,b) if not x]; M._layout=T._layout; return M
import multiprocessing as mp
def limited(g,hard=40):
    """The checker looks at its own limit only between steps and one step can run for minutes. A child process that is still busy after 40 s is stopped: 'stopped'."""
    a,b=mp.Pipe(False)
    def run():
        try: b.send(g())
        except Exception as e: b.send("error: "+type(e).__name__+" "+str(e)[:80])
    p=mp.get_context("fork").Process(target=run); p.start(); v="stopped"
    if a.poll(hard):
        try: v=a.recv()
        except EOFError: v="stopped"
    p.kill(); p.join(); return v
TAGS=("none","phase 0.3","phase 0.001","rz 0.01","rz pi","cx deleted","swap","one state")
if __name__=="__main__":
    F=open(sys.argv[1],"a"); done={(d["fam"],d["n"],d["s"],d["tag"]) for d in map(json.loads,open(sys.argv[1]))}
    for s in map(int,sys.argv[2:]):
        for n in(8,12,16,20,32,64,96):
            for nm,g in GEN.items():
                P=g(n,random.Random(f"{nm}{n}{s}")); P.global_phase=.3*s
                T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=s); L=T.layout
                f=list(L.final_index_layout(filter_ancillas=True)) if L else list(range(n))
                for tag in TAGS:
                    if (nm,n,s,tag) in done: continue
                    M=change(T,f,tag,random.Random(f"e2/{nm}/{n}/{s}/{tag}")); d=dict(fam=nm,n=n,s=s,tag=tag,gates=len(M.data)); t=time.perf_counter()
                    d["A"]=limited(lambda:strict(P,M,timeout=20.)); d["tA"]=round(time.perf_counter()-t,3)
                    if d["A"] not in("accept","phase","semantic_or_layout"):
                        t=time.perf_counter(); d["B"]=limited(lambda:str(qcec.verify(materialise(P),materialise(M),run_alternating_checker=False,run_construction_checker=False,run_simulation_checker=True,run_zx_checker=False,max_sims=16,state_type=pq.StateType.random_1q_basis,seed=20261223,timeout=20.).equivalence).split(".")[-1]); d["tB"]=round(time.perf_counter()-t,3)
                    F.write(json.dumps(d)+"\n"); F.flush()
    print("done",sys.argv[2:])
