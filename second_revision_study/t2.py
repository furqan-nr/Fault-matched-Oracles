import sys; sys.path[:0]=['.','../comparative']
from dd_strict import *
from campaign_defs import *
def ghz(n):
    c=QuantumCircuit(n); c.h(0)
    for q in range(n-1): c.cx(q,q+1)
    return c
def qft(n,ap=99):
    c=QuantumCircuit(n)
    for j in range(n-1,-1,-1):
        c.h(j)
        for m in range(max(0,j-ap),j): c.cp(math.pi/2**(j-m),m,j)
    return c
def rnd(n,L=4):
    r=random.Random(n); c=QuantumCircuit(n)
    for _ in range(L):
        for q in range(n): c.u(r.uniform(0,3),r.uniform(0,3),r.uniform(0,3),q)
        for q in range(r.randint(0,1),n-1,2): c.cx(q,q+1)
    return c
def adder(n):
    c=QuantumCircuit(n)
    for q in range(0,n-2): c.ccx(q,q+1,q+2); c.cx(q,q+1)
    return c
for nm,g in (("ghz",ghz),("qft",qft),("rnd",rnd),("adder",adder)):
    for n in (8,12,16,24,32,48,64):
        P_=g(n); P_.global_phase=.3
        T=transpile(P_,coupling_map=CouplingMap.from_line(n),basis_gates=BASES["cx"],optimization_level=2,seed_transpiler=7)
        try: r=check(P_,T,info=True,timeout=30); s=(r[0],r[1],r[2]['peak'],round(r[2]['seconds'],3))
        except Exception as e: s=(type(e).__name__,str(e)[:40])
        t=time.time(); 
        from mqt import qcec
        try: q=str(qcec.verify(P_,T,run_alternating_checker=True,run_construction_checker=False,run_simulation_checker=False,run_zx_checker=False,timeout=30.0).equivalence).split('.')[-1]
        except Exception as e: q=type(e).__name__
        print(nm,n,len(T.data),s,q,round(time.time()-t,3),flush=True)
        if len(s)==2: break
