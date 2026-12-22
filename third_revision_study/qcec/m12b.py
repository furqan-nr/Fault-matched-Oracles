import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,collections,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/results/v2/account2")
import fmo2; from mqt import qcec; from qiskit import transpile
qc=fmo2.build("ghz",3,1); t=fmo2.compile_one(qc,"line",0,1,3); m=fmo2.mutate("M12_ancilla_dirty",qc,t,"line",0,1,3); m=m[0] if isinstance(m,tuple) else m
flat=transpile(qc,basis_gates=["u","cx"],optimization_level=0)
off=dict(run_alternating_checker=False,run_construction_checker=False,run_simulation_checker=False,run_zx_checker=False)
N=lambda **k:dict(collections.Counter(str(qcec.verify(flat,m,**k).equivalence).split(".")[-1] for _ in range(20)))
print("cores here",__import__("os").cpu_count())
for th in(1,2,3,4,8):
    c=collections.Counter(); w=collections.Counter()
    for _ in range(200):
        r=qcec.verify(flat,m,nthreads=th); v=str(r.equivalence).split(".")[-1]; c[v]+=1
        d=r.json() if hasattr(r,"json") else {}
        if v!="not_equivalent": w[str([(x["checker"],x["equivalence"]) for x in d.get("checkers",[])])]+=1
    print("nthreads",th,dict(c),dict(w.most_common(3)))
print("config",{k:getattr(qcec.Configuration().execution,k) for k in dir(qcec.Configuration().execution) if not k.startswith("_")})
