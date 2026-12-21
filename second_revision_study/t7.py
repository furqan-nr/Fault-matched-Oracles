import sys,collections,time; sys.path[:0]=['.','../comparative']
from dd_strict import *; from strict_qcec import *
from campaign_defs import *
t=time.time(); c=collections.Counter(); bad=[]
for name,P_ in CIRC:
    P_=P_.copy(); P_.global_phase+=.7
    for top in ("line","line8"):
      for b in ("cx","u3cz") if "u3cz" in BASES else ("cx",):
        T=transpile(P_,coupling_map=CouplingMap.from_line(8 if top=="line8" else P_.num_qubits),basis_gates=BASES[b],optimization_level=3,seed_transpiler=7)
        for tag,M in (("id",T),("ph",T.copy()),("rz",T.copy())):
            if tag=="ph": M.global_phase+=.3
            if tag=="rz": M.rz(.01,T.layout.final_index_layout()[0])
            q=probe(P_,M)[0]
            try: r=strict(P_,M)
            except Exception as e: r=type(e).__name__+str(e)[:60]
            try: r0=qc(P_,M)
            except Exception as e: r0=type(e).__name__
            c[(tag,"probe",q,"strict",r,"plain",r0)]+=1
            if r!=q: bad.append((name,top,tag,q,r))
print(qiskit.__version__,time.time()-t); [print(v,k) for k,v in sorted(c.items())]; print(bad[:6],BASES.keys())
