"""Recompile every archived semantic/phase(<1e-3)/quantum row and store entry-level deviation. usage: measure.py version"""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,random,warnings; warnings.filterwarnings("ignore"); S=ROOT+"/second_revision_study/"; sys.path.insert(0,S)
from indep import *; from gen import *; import qiskit
v=sys.argv[1]; out=[]
for r in map(json.loads,open(S+f"runs/pipe_{v}_0.jsonl")):
    if r["v"] not in("semantic","quantum") and not(r["v"]=="phase" and abs(r["d"])<1e-3): continue
    if r["v"]=="semantic" and r["d"]<.999: continue
    P=make(r["fam"],r["s"]); T=compile_(P,r["c"]); rr=dict(r,version=v,gates=len(T.data))
    if r["fam"]=="dyn": rr["now"]=compare_dyn(P,T)
    else:
        n,m=P.num_qubits,T.num_qubits; a,f=layouts(n,T); U=of_circuit(P); X_=np.zeros((2**m,2**n),complex); X_[wires(n,a),np.arange(2**n)]=1
        W=run_static(T,X_)[wires(n,f)]; t=np.vdot(U,W)/2**n; D=W-U; Dp=W-U*np.exp(1j*np.angle(t))
        z=np.linalg.eigvals(U.conj().T@W*np.exp(-1j*np.angle(t)))
        rr.update(now=compare_static(P,T),max_entry=float(abs(D).max()),max_entry_upto_phase=float(abs(Dp).max()),opnorm_upto_phase=float(np.linalg.norm(Dp,2)),global_phase=float(np.angle(t)),avg_infidelity=float(1-abs(t)**2),two_q=sum(len(i.qubits)==2 for i in T.data))
        for lv in(0,1):
            try:
                T2=compile_(P,dict(r["c"],level=lv)); a,f=layouts(n,T2); X_=np.zeros((2**T2.num_qubits,2**n),complex); X_[wires(n,a),np.arange(2**n)]=1; rr[f"max_entry_level{lv}"]=float(abs(run_static(T2,X_)[wires(n,f)]-U).max())
            except Exception as e: rr[f"max_entry_level{lv}"]=type(e).__name__
    out.append(rr)
json.dump(out,open(f"measure_{v}.json","w"),indent=0,default=float)
g=lambda x:f"{x:.1e}" if isinstance(x,float) else str(x)
for r in out: print(v,r["fam"],r["s"],r["v"],"L",r["c"]["level"],r["c"].get("basis","target"),"now",r["now"],"| entry",g(r.get("max_entry")),"opnorm~",g(r.get("opnorm_upto_phase")),"phase",g(r.get("global_phase")),"infid",g(r.get("avg_infidelity")),"| L0",g(r.get("max_entry_level0")),"L1",g(r.get("max_entry_level1")))
