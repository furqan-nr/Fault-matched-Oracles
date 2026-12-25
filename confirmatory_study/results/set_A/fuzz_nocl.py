"""#15034 only: the fuzz programs carry unused classical bits, which the component refuses. Here those bits are removed, so that the arm is not lost for that reason alone. Reported beside the registered arm.  usage: fuzz_nocl.py <before|after>"""
import sys; L=sys.argv[1]; sys.argv=["x","qiskit","15034",L,"fuzz"]; exec(open("run_A.py").read().split('if __name__')[0])
def strip(c):
    x=QuantumCircuit(c.num_qubits,global_phase=c.global_phase); [x.append(i.operation,[c.find_bit(q).index for q in i.qubits]) for i in c.data]; return x
def flat(c):                       # nested gates have no matrix of their own; the phase of a definition stays in the circuit
    for _ in range(12):
        if all(getattr(i.operation,"_standard_gate",None) is not None for i in c.data): break
        c=c.decompose([n for n in {i.operation.name for i in c.data if getattr(i.operation,"_standard_gate",None) is None}])
    return c
r={}
for i in range(500):
    for k,g in (("bits removed",strip),("bits removed, nested gates expanded",lambda c:flat(strip(c)))):
        try: c=g(fuzz(i)); o=call(c); v=("accept" if strict(c,o) else "reject")+"/"+judge(c,o)+("/input phase" if abs(float(c.global_phase))>1e-9 else "")
        except Exception as x: v="error "+type(x).__name__+str(x)[:50]
        r.setdefault(k,{}); r[k][v]=r[k].get(v,0)+1
json.dump(r,open(f"rows/15034_{L}_fuzz_nocl.json","w"),indent=1); print(L,r)
