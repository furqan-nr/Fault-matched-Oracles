import sys,time,json,math,random; sys.argv=["partBC.py","none"]; exec(open("partBC.py").read().split('if sys.argv[1]=="fixed"')[0].replace("partBC.jsonl","partD.jsonl"))
from probe_v3 import probe as p3
g=np.random.default_rng(20261224)
for n,S in((8,100),(10,100),(13,100),(16,100),(18,20),(20,10)):
    P=QuantumCircuit(n); r=random.Random(1000+n)
    for kind in("mcz","mcx","mcp0.3","mcp0.01","rz1e-3","rz1e-4","rz1e-5"):
        t=time.time(); lab={}
        for _ in range(S):
            b=r.randrange(2**n)
            if kind=="mcx": T=bx(n,b>>1)
            elif kind[:2]=="rz": T=QuantumCircuit(n); T.rz(float(kind[2:]),r.randrange(n))
            else: T=bz(n,b,math.pi if kind=="mcz" else float(kind[3:]))
            v=p3(P,T,seed=int(g.integers(2**63)))[0]; lab[v]=lab.get(v,0)+1
        print(n,kind,S,lab,"sec",round(time.time()-t),flush=True); rec(part="D",n=n,kind=kind,S=S,labels=lab)
T=bz(20,int("00100001010011101100",2)); l=[p3(QuantumCircuit(20),T,seed=int(g.integers(2**63)))[0] for _ in range(10)]; print("fixed string",l); rec(part="Dfixed",v=l)
