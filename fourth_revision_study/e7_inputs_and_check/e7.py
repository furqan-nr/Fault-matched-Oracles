"""usage: e7.py <fault> <label> [first] [last]    run with the Python of one source build; writes res/<fault>_<label>.jsonl
Every circuit goes through the component that held the fault. The result is compared the way a unit test would do it, with and without the phase,
and by the independent simulator of the second revision study."""
import json,math,os,sys,time,signal,warnings; warnings.filterwarnings("ignore")
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.environ.get("FMO_ROOT") or os.path.abspath(H+"/../.."); sys.path[:0]=[H,ROOT+"/second_revision_study"]
from circuits import get,ARMS,N
from indep import compare_static
from qiskit import transpile
from qiskit.quantum_info import Operator
from qiskit.transpiler import PassManager,CouplingMap
from qiskit.transpiler.passes import CommutativeCancellation,BasicSwap,TemplateOptimization
def flat(c):
    """BasicSwap wants one register: same gates and phase on a single register"""
    if len(c.qregs)==1: return c
    from qiskit import QuantumCircuit
    x=QuantumCircuit(c.num_qubits); x.compose(c,range(c.num_qubits),inplace=True); assert abs(float(x.global_phase)-float(c.global_phase))<1e-12; return x
CX=["cx","rz","sx","x"]
RUN={"17163":lambda c:transpile(c,basis_gates=CX,optimization_level=2,seed_transpiler=7),
 "14956":lambda c:PassManager([CommutativeCancellation(basis_gates=CX)]).run(c),"16402":lambda c:PassManager([CommutativeCancellation(basis_gates=CX)]).run(c),
 "16362":lambda c:PassManager([BasicSwap(CouplingMap.from_line(c.num_qubits))]).run(flat(c)),
 "15943":lambda c:PassManager([TemplateOptimization()]).run(c)}
class TO(BaseException): pass
def al(*a): raise TO
if __name__=="__main__":
    f,lab=sys.argv[1:3]; a,b=(int(x) for x in (sys.argv[3:5] or (0,N))); signal.signal(signal.SIGALRM,al); os.makedirs("res",exist_ok=True); fn=f"res/{f}_{lab}.jsonl"
    done={(d["arm"],d["i"]) for d in map(json.loads,open(fn))} if os.path.exists(fn) else set(); F=open(fn,"a")
    for arm in ARMS:
        for i in range(a,b):
            if (arm,i) in done: continue
            d=dict(arm=arm,i=i)
            try:
                signal.alarm(60); P=get(arm,i); d["n"]=P.num_qubits; t=time.perf_counter(); T=RUN[f](P); d["t_run"]=round(time.perf_counter()-t,5)
                t=time.perf_counter(); A,B=Operator(P),Operator.from_circuit(T); d["equiv"]=bool(A.equiv(B)); d["equal"]=bool(A==B); d["t_cmp"]=round(time.perf_counter()-t,5); d["judge"]=compare_static(P,T)[0]; signal.alarm(0)
            except TO: d["error"]="timeout"
            except Exception as x: signal.alarm(0); d["error"]=type(x).__name__+": "+str(x)[:120]
            F.write(json.dumps(d)+"\n"); F.flush()
    print(f,lab,"done",flush=True)
