"""The seven combinations of scale.py without a paired result: Ising, 96 qubits. Both modes are run independently, 20 s and 60 s limits."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,time,random,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/second_revision_study"); sys.argv=["x","/dev/null"]
src=open(ROOT+"/second_revision_study/scale.py").read().split("out = []; F")[0]; exec(src)
F=open(ROOT+f"/third_revision_study/strict_check/ising_{qiskit.__version__}.jsonl","w")
S={"2.1.2":[3],"2.5.2":[2,3,4],"2.6.3":[2,3,4]}[qiskit.__version__]; n=96
for s in S:
    P=ising(n,random.Random(f"ising{n}{s}")); P.global_phase=.3*s; T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=s)
    for lim in(20.,):
        d=dict(v=qiskit.__version__,s=s,limit=lim,gates=len(T.data),expanded=[len(materialise(P).data),len(materialise(T).data)])
        for tag,f in(("plain",qc),("strict",strict)):
            t=time.perf_counter()
            try: r=f(P,T,timeout=lim)
            except Exception as e: r=type(e).__name__
            d[tag]=r; d["t_"+tag]=round(time.perf_counter()-t,2)
        print(d,flush=True); F.write(json.dumps(d)+"\n"); F.flush()
