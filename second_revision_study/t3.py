import sys; sys.path[:0]=['.','../comparative']
from dd_strict import *
from campaign_defs import *
def qft(n):
    c=QuantumCircuit(n)
    for j in range(n-1,-1,-1):
        c.h(j)
        for m in range(j): c.cp(math.pi/2**(j-m),m,j)
    return c
for n in (13,14,15,16,17):
    P_=qft(n); T=transpile(P_,coupling_map=CouplingMap.from_line(n),basis_gates=BASES["cx"],optimization_level=2,seed_transpiler=7)
    T1=transpile(P_,coupling_map=CouplingMap.from_line(n),basis_gates=BASES["cx"],optimization_level=1,seed_transpiler=7)
    for tag,t_ in (("O2",T),("O1",T1),("self",P_)):
        print(n,tag,"probe",probe(P_,t_),"dd",check(P_,t_,info=True),flush=True)
