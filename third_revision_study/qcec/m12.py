import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,gzip,json,collections,warnings,logging; warnings.filterwarnings("ignore"); sys.path.insert(0,ROOT+"/results/v2/account2")
import fmo2; from mqt.core import load
rows=[r for r in map(json.loads,gzip.open(ROOT+"/results/v2/account2/mutations/mutations.jsonl.gz","rt")) if r["mutation"].startswith("M12")]
acc=[r for r in rows if r["qcec_eq"]!="not_equivalent"]; acc.sort(key=lambda r:(r["n"],sum(r["ops"].values())))
T=collections.Counter(); G=collections.Counter(); 
for r in rows:
    qc=fmo2.build(r["family"],r["n"],r["seed"]); t=fmo2.compile_one(qc,r["topo"],r["opt"],r["seed"],r["n"]); m=fmo2.mutate(r["mutation"],qc,t,r["topo"],r["opt"],r["seed"],r["n"]); m=m[0] if isinstance(m,tuple) else m
    q=load(m); a=set(range(m.num_qubits)); fin=set(m.layout.final_index_layout(filter_ancillas=True)); ini=set(m.layout.initial_index_layout(filter_ancillas=True))
    w=[m.find_bit(b).index for b in m.data[-1].qubits][0]
    used=any(w in [t.find_bit(b).index for b in i.qubits] for i in t.data)
    G[(r["qcec_eq"]!="not_equivalent","garbage flag on some wire" if any(q.garbage) else "no garbage flag","wire of X garbage" if q.garbage[w] else "wire of X not garbage","used" if used else "idle")]+=1
    if r is acc[0]: print("minimal:",{k:r[k] for k in("family","n","topo","opt","seed","qcec_eq")}); print(m.draw(fold=-1)); print("X on",w,"garbage",q.garbage,"ancilla",q.ancillary,"initial",ini,"final",fin)
for k,v in sorted(G.items(),key=str): print(v,k)
