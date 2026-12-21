import sys,collections; sys.path[:0]=['.','../comparative']
from dd_strict import *
from campaign_defs import *
t=time.time(); c=collections.Counter(); bad=[]
for name,P_ in CIRC:
    for top in ("line","line8"):
        T=transpile(P_,coupling_map=CouplingMap.from_line(8 if top=="line8" else P_.num_qubits),basis_gates=BASES["cx"],optimization_level=3,seed_transpiler=7)
        r=check(P_,T,info=True); q=probe(P_,T); c[(r[0],q[0])]+=1
        if r[0]!=q[0]: bad.append((name,top,r,q))
        M=T.copy(); M.global_phase+=.3; c[("ph",check(P_,M)[0])]+=1
        M=T.copy(); M.rz(.01,T.layout.final_index_layout()[0]); c[("rz",check(P_,M)[0])]+=1
print(qiskit.__version__,c,bad[:4],time.time()-t)
