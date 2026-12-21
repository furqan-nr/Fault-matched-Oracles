import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]; src=open('wide.py').read()
import json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,'.')
from gen import *; from strict_qcec import strict, qc, materialise; from indep import *; import qiskit
def build(s):                                    # same construction as wide.py, also returning the tiles
    r=random.Random(f"wide/{s}"); n=64; c=QuantumCircuit(n); w=0; tiles=[]
    while w<n:
        f=r.choice(["ctrl","mixed","diag","runs","clifft","blocks"]); P=make(f,7000+r.randrange(10**6)); k=P.num_qubits
        if k>4 or w+k>n or P.parameters:
            if w+1>=n: break
            continue
        c.compose(P,range(w,w+k),inplace=True); tiles.append((w,k,f)); w+=k
    for q in range(n-1): c.cx(q,q+1)
    return c,tiles
def judge(c,s):
    n=c.num_qubits; D=transpile(c,basis_gates=["u","cx"],optimization_level=0,qubits_initially_zero=False); D._layout=None
    T=transpile(c,basis_gates=["rz","sx","x","cx"],coupling_map=CouplingMap.from_line(n),optimization_level=2,seed_transpiler=s,qubits_initially_zero=False); return strict(D,T,timeout=30.),T
d=json.load(open(f"runs/wide_{qiskit.__version__}.json")); want=sys.argv[1]
for x in d:
    if x['strict']!=want: continue
    c,t=build(x['s']); s=x['s']; v=judge(c,s)[0]
    if v!=want: print(s,'rebuild gives',v); continue
    ch=True; step=max(1,len(c.data)//4)
    while step:
        i=0; hit=False
        while i<len(c.data):
            q=c.copy_empty_like(); [q.append(z) for j,z in enumerate(c.data) if not i<=j<i+step]
            if judge(q,s)[0]==want: c=q; hit=True
            else: i+=step
        step=step//2 if not(step==1 and hit) else 1
        if step==0: break
        if step==1 and not hit: break
    u=sorted({c.find_bit(q).index for z in c.data for q in z.qubits}); m={a:i for i,a in enumerate(u)}; q=QuantumCircuit(max(1,len(u)),global_phase=c.global_phase); [q.append(z.operation,[m[c.find_bit(b).index] for b in z.qubits]) for z in c.data]
    v,T=judge(q,s); r=compare_static(q,T); n=len(u); a,f=layouts(n,T); U=of_circuit(q); W=run_static(T,np.eye(2**T.num_qubits,dtype=complex)[:,wires(n,a)])[wires(n,f)]; z=np.vdot(U,W)/2**n
    print(qiskit.__version__,s,[(g.operation.name,[str(p)[:9] for p in g.operation.params][:3]) for g in q.data],'alone:',v,r,'max entry dev',np.abs(W*np.exp(-1j*np.angle(z))-U).max(),flush=True)
