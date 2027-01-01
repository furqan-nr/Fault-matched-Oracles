"""Explains rejections that remain on a fix build. usage: triage.py <fault> <label>   (Python of that build)"""
import sys; from e7 import *; import numpy as np
f,lab=sys.argv[1:3]
for d in [json.loads(l) for l in open(f"res/{f}_{lab}.jsonl")]:
    if d.get("equal") is not False: continue
    P=get(d["arm"],d["i"]); r=dict(fault=f,build=lab,arm=d["arm"],i=d["i"],judge=d["judge"],equiv=d["equiv"])
    if f=="17163":
        T=transpile(P,basis_gates=CX,optimization_level=2,seed_transpiler=7,qubits_initially_zero=False); r["without_zero_assumption"]=compare_static(P,T)[0]; r["equal_without"]=bool(Operator(P)==Operator.from_circuit(T))
    A,B=Operator(P).data,Operator.from_circuit(RUN[f](P)).data; t=np.vdot(A,B)/len(A); r["distance"]=float(np.linalg.norm(A-B,2)); r["phase"]=float(np.angle(t)); r["overlap_gap"]=float(1-abs(t)); print(json.dumps(r))
