import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,json,gzip,glob,hashlib,collections,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/kaggle")
import fmo2,qiskit
from qiskit import transpile
v=qiskit.__version__; R=ROOT+"/results/v2/"
f=glob.glob(R+f"account*/campaign/qiskit-{v}/campaign.jsonl*")[0]; X=[json.loads(l) for l in (gzip.open(f,"rt") if f.endswith("gz") else open(f))]
F=[x for x in X if x.get("det_raw")=="flag"]; out=[]
import inspect; src=inspect.getsource(fmo2.compile_one)
def run(qc,x):
    tr=[]
    def cb(**k):
        d=k["dag"]; g=hashlib.sha1(repr([(n.name,tuple(d.find_bit(q).index for q in n.qargs),[str(p)[:40] for p in n.op.params] if len(n.qargs)<3 else 0) for n in d.topological_op_nodes()]).encode()).hexdigest()[:10]
        L=k["property_set"]["layout"]; l=None
        if L is not None:
            try: l=str(sorted((qc.find_bit(q).index if q in qc.qubits else 99,p) for q,p in L.get_virtual_bits().items() if q in qc.qubits))+str(len(L))
            except Exception: l="?"
        tr.append((type(k["pass_"]).__name__,g,l))
    old=qiskit.transpile; qiskit.transpile=lambda *a,**k:old(*a,**{**k,"callback":cb})
    try: t=fmo2.compile_one(qc,x["topo"],x["opt"],x["seed"],x["n"])
    finally: qiskit.transpile=old
    L=fmo2.layout_lists(t); return (hashlib.sha1(json.dumps(fmo2._instr_tokens(t)).encode()).hexdigest()[:10],str(L["initial_f"]),str(L["final_f"]),str(L["initial"]),str(L["final"])),tr
for x in F:
    qc=fmo2.build(x["family"],x["n"],x["seed"]); O=[run(qc,x) for _ in range(6)]; o=[a for a,_ in O]; s=lambda k:len({a[k] for a in o})
    c="stable" if len(set(o))==1 else "gates_differ" if s(0)>1 else "ancilla_labels_only" if s(1)==1 and s(2)==1 else "virtual_map_differs"; fp=None
    if c!="stable":
        T0=O[0][1]
        for _,T in O[1:]:
            d=[a[0] for a,b in zip(T0,T) if a!=b]
            if d: fp=d[0]; break
        else: fp="none seen by the callback"
    out.append([x["family"],x["n"],x["topo"],x["opt"],x["seed"],c,fp])
json.dump(out,open(ROOT+f"/third_revision_study/repeatability/A_{v}.json","w")); C=collections.Counter(o[5] for o in out)
print(v,len(F),dict(C),"first pass",dict(collections.Counter(o[6] for o in out if o[6])),"circuits with gate differences",len({(o[0],o[1],o[4]) for o in out if o[5]=="gates_differ"}),flush=True)
