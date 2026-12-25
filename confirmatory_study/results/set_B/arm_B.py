"""One arm on the installed Qiskit for one mutated file.   usage: arm_B.py <file> <frozen|fuzz|retro> <base.json or -> <out.json> <n> <part> <of>
base "-": writes the verdict for every input, which is the reference without a mutant.
Otherwise it goes through the inputs in order, compares with the reference and stops at the first input that exposes the mutant."""
import json,os,sys,signal,time,types,warnings; warnings.filterwarnings("ignore")
H=os.path.dirname(os.path.abspath(__file__)); R=os.environ["FMO"]; sys.path[:0]=[R+"/confirmatory_study/lists",R+"/confirmatory_study",R+"/second_revision_study",os.environ["RETROQ"]]
import numpy as np; from qiskit import QuantumCircuit; from qiskit.quantum_info import Operator
import remedy,indep; from calls_B import CALLS,verdict
f,arm,base,out,N,PART,OF=sys.argv[1:8]; N,PART,OF=int(N),int(PART),int(OF); calls=CALLS[f][1]; ref=None if base=="-" else json.load(open(base))
class TO(BaseException): pass
def _al(*a): raise TO
signal.signal(signal.SIGALRM,_al)
def fuzz(k):
    global _T,_S
    if "_T" not in globals():
        import tarfile; t=tarfile.open(os.environ["FUZZ"]+"/qutefuzz_programs.tar.gz"); _T={m.name:t.extractfile(m).read().decode() for m in t.getmembers() if m.name.endswith(".py")}; _S=json.load(open(os.environ["FUZZ"]+"/selected.json"))
    t=_T[f"quantum_circuits/circuit{_S[k][0]}.py"]; b=t[:t.index("print(Path(__file__)")]; g={}; exec("\n".join(l for l in b.split("\n") if "helpers" not in l),g); c=g["main_circ"]
    x=QuantumCircuit(c.num_qubits); x.compose(c,range(c.num_qubits),inplace=True); return x
def judge(c,o):
    A=indep.of_circuit(c); B=indep.of_circuit(o) if isinstance(o,QuantumCircuit) else np.asarray(o); t=np.vdot(A,B)/len(A)
    return "different" if abs(abs(t)-1)>1e-7 or not np.allclose(A*t,B,atol=1e-6) else ("equal" if abs(t-1)<1e-7 else "phase")
def retro(c,g):
    from core.expectation import Expectation; import qiskit_files.qiskit_helpers as h; from qiskit.transpiler.basepasses import TransformationPass; from qiskit.converters import circuit_to_dag,dag_to_circuit
    class Z(TransformationPass):
        def run(self,dag):
            o=g(dag_to_circuit(dag))
            if not isinstance(o,QuantumCircuit): raise TypeError("RetroQ needs a circuit")
            return circuit_to_dag(o)
    r=h.run_qiskit_retroq(lambda:c.copy(),Z,Expectation("unchanged")); return sorted(d["detail"] for s in ("stage_1_differences","stage_2_differences") for d in r[s] if not d["differences"]["expectation_value"]["ok"])
def one(c,k,strict_only=False):
    """for a circuit comparison: 'strict/usual' as two letters, e.g. TT, FT, FF;  for RetroQ the list of reporting variants;  or an error text"""
    try:
        signal.alarm(60)
        if arm=="retro": v=retro(c,calls[k])
        else: o=calls[k](c.copy()); v="".join("FT"[x] for x in verdict(c,o)); one.o=o
        signal.alarm(0); return v
    except TO: return "error: time limit"
    except Exception as x: signal.alarm(0); return f"error: {type(x).__name__}: {str(x)[:100]}"
get=fuzz if arm=="fuzz" else remedy.circuit; t0=time.time()
if ref is None:
    rows=[]
    for i in range(PART,N,OF):
        c=get(i); rows.append([one(c,k) for k in range(len(calls))])
    json.dump(rows,open(out,"w"))
else:
    res=dict(n=N,strict=None,usual=None,judge=None,variant=None,whole=None,different=0,errors=0,first_error=None)
    ran=0
    for i in range(PART,N,OF):
        c=get(i); ran+=1
        for k in range(len(calls)):
            b=ref[i][k]
            if isinstance(b,str) and b.startswith("error"): continue           # the call cannot take this circuit without a mutant either
            v=one(c,k)
            if isinstance(v,str) and v.startswith("error"): res["errors"]+=1; res["first_error"]=res["first_error"] or [i,k,v]; continue
            if arm=="retro":
                if set(v)-set(b) and res["variant"] is None: res["variant"]=[i,k,v]
                if v and not b and res["whole"] is None: res["whole"]=[i,k,v]
            else:
                if b[1]=="T" and v[1]=="F": res["different"]+=1; res["usual"]=res["usual"] if res["usual"] is not None else i
                if b[0]=="T" and v[0]=="F":
                    j=judge(c,one.o)
                    if res["strict"] is None: res["strict"]=i; res["judge"]=j; res["call"]=k
                    if j=="phase" and res.get("first_phase") is None: res["first_phase"]=i
        if arm=="retro" and res["variant"] is not None: break
        if arm!="retro" and res["strict"] is not None and (i>=res["strict"]+20): break    # twenty more inputs show whether the difference is a phase only
    res["inputs_run"]=ran; res["t"]=round(time.time()-t0,1); json.dump(res,open(out,"w"))
