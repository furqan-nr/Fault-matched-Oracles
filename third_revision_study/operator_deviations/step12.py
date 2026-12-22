import sys,json,random,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,sys.argv[1]); out=sys.argv[2]
from indep import *; from gen import *; import qiskit, signal
from qiskit.quantum_info import Operator
CASES=[("blocks",s) for s in(7,9,18,38,44,61)]+[("annot",s) for s in(29,42,45)]
def desc(c,d=0):
    r=[]
    for i in c.data:
        o=i.operation; r.append((o.name,[c.find_bit(q).index for q in i.qubits],[str(p)[:12] for p in o.params if not hasattr(p,"shape")],repr(getattr(o,"ctrl_state",None)), str(getattr(o,"modifiers","")) ))
    return r
R=[]
for fam,s in CASES:
    P=make(fam,s); n=P.num_qubits; U=of_circuit(P); r=random.Random(f"cfg/{fam}/{s}")
    rec=dict(fam=fam,s=s,n=n,version=qiskit.__version__,ops=desc(P),gp=float(P.global_phase)); 
    try: O=Operator(P).data; rec["indep_vs_operator_ov"]=float(abs(np.vdot(U,O))/2**n); rec["indep_vs_operator_max"]=float(abs(U-O).max())
    except Exception as e: rec["operator_err"]=repr(e)[:200]
    np.save(f"{out}/U_{fam}_{s}_{qiskit.__version__}.npy",U); rec["cfg"]=[]
    for _ in range(6):
        c=config(r,n,False); d=dict(c=c)
        try:
            T=compile_(P,c); d["indep"]=compare_static(P,T)
            if T.num_qubits==n: V=Operator.from_circuit(T).data; d["ov_operator_vs_indepU"]=float(abs(np.vdot(U,V))/2**n)
        except Exception as e: d["err"]=type(e).__name__+": "+str(e)[:120]
        rec["cfg"].append(d)
    R.append(rec)
json.dump(R,open(f"{out}/step12_{qiskit.__version__}.json","w"),indent=1,default=str)
for x in R:
    print(x["fam"],x["s"],"n",x["n"],"op-vs-indep",x.get("indep_vs_operator_ov"),x.get("indep_vs_operator_max"),x.get("operator_err"))
    if qiskit.__version__=="2.0.0": print("   ",x["ops"])
    for c in x["cfg"]: print("     ",c["c"].get("level"),c["c"].get("basis"),c.get("indep"),c.get("ov_operator_vs_indepU"),c.get("err"))
