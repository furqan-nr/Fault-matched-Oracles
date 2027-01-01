"""Compiles the sampled cases of one release again and judges them with judge2.py. usage: compare.py out.jsonl"""
import sys,os,json,math,random,warnings; warnings.filterwarnings("ignore")
ROOT=os.environ.get("FMO_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../.."))
import qiskit; from qiskit import transpile; from judge2 import judge
V=qiskit.__version__; S=[(k,c) for k,c in enumerate(json.load(open("sample.json"))) if c["v"]==V]; D={json.loads(l)["k"] for l in open(sys.argv[1])} if os.path.exists(sys.argv[1]) else set(); S=[(k,c) for k,c in S if k not in D]; F=open(sys.argv[1],"a")
g={}; src=open(ROOT+"/release_campaign/campaign_worker.py").read(); src=src[:src.index("def fp(c)")].replace("from comparators import *",""); exec(src,g)       # circuits and settings of the campaign, no judge
sys.path.insert(0,ROOT+"/second_revision_study"); import gen
for k,c in S:
    try:
        if c["kind"]=="campaign":
            P=dict(g["CIRC"])[c["circ"]]; T=transpile(P,coupling_map=g["cmap"](c["top"],P.num_qubits),basis_gates=g["BASES"][c["basis"]],optimization_level=c["opt"],seed_transpiler=7)
        else:
            r=random.Random(f"cfg/{c['f']}/{c['s']}"); P0=gen.make(c["f"],c["s"]); C=[gen.config(r,P0.num_qubits,False) for _ in range(6)]
            for j in range(c["j"]+1):
                if j<c["j"] and not P0.parameters: continue
                try: T=gen.compile_(P0,C[j])
                except Exception:
                    if j==c["j"]: raise
                    continue
                P=P0
                if P.parameters or T.parameters:
                    v={p.name:r.uniform(-6,6) for p in P.parameters}; P,T=P.assign_parameters({p:v[p.name] for p in P.parameters}),T.assign_parameters({p:v[p.name] for p in T.parameters})
        n,p,d=judge(P,T)
    except Exception as e: n,p,d="error: "+type(e).__name__+" "+str(e)[:100],None,None
    F.write(json.dumps(dict(k=k,new=n,phase=p,dist=d,**c))+"\n"); F.flush()
print(V,len(S))
