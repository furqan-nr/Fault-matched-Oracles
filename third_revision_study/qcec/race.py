"""QCEC 3.12.0 default configuration, repeated calls on the same pair. Sample: every 12th M12 row (144 pairs), 10 calls each, 2 threads; and the alternating checker alone."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,gzip,json,collections,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/results/v2/account2")
import fmo2; from mqt import qcec; from qiskit import transpile
rows=[r for r in map(json.loads,gzip.open(ROOT+"/results/v2/account2/mutations/mutations.jsonl.gz","rt")) if r["mutation"].startswith("M12")][::12]
F=open("race.jsonl","w"); C=collections.Counter(); D=collections.Counter()
for r in rows:
    qc=fmo2.build(r["family"],r["n"],r["seed"]); t=fmo2.compile_one(qc,r["topo"],r["opt"],r["seed"],r["n"]); m=fmo2.mutate(r["mutation"],qc,t,r["topo"],r["opt"],r["seed"],r["n"]); m=m[0] if isinstance(m,tuple) else m
    flat=transpile(qc,basis_gates=["u","cx"],optimization_level=0); flat.global_phase=qc.global_phase
    c=collections.Counter(); z=collections.Counter()
    for _ in range(10):
        x=qcec.verify(flat,m,nthreads=2,timeout=30.); c[str(x.equivalence).split(".")[-1]]+=1; d=x.json()
        for q in d["checkers"]: z[q["checker"]+":"+q["equivalence"]]+=1
    a=str(qcec.verify(flat,m,run_construction_checker=False,run_simulation_checker=False,run_zx_checker=False,timeout=30.).equivalence).split(".")[-1]
    rej=c["not_equivalent"]; C["always rejects" if rej==10 else "never rejects" if rej==0 else "verdict changes between calls"]+=1; D["alternating alone: "+a]+=1
    F.write(json.dumps(dict(family=r["family"],n=r["n"],topo=r["topo"],opt=r["opt"],seed=r["seed"],archived=r["qcec_eq"],calls=c,checkers=z,alternating=a))+"\n")
print(len(rows),dict(C),dict(D))
