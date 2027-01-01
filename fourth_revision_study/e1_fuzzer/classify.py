"""Added after the run on release 2.6.3 had been seen (see NOTES.md): explains every strict rejection of E-1.
For each rejected compilation: verdict from |0> only; verdict when the compiler is told not to assume |0> (qubits_initially_zero=False);
first pass whose output differs from its input by a phase, or by more than a wire permutation. usage: classify.py <release>"""
import sys,json; sys.argv=[sys.argv[0]]+sys.argv[1:]
from e1 import *
from qiskit.converters import dag_to_circuit; from indep import of_circuit; import cmath,itertools
from qiskit.transpiler import PassManager
V=sys.argv[1]; L=json.load(open("selected.json")); pos={x[0]:(k,x) for k,x in enumerate(L)}; F=open(f"classified_{V}.jsonl","w")
R=[d for d in json.load(open("rejected.json")) if d["v_rel"]==V and d["why"]=="strict rejects"]
import qiskit
for d in R:
    k,(i,mode,name)=pos[d["i"]]; P=fuzz(i) if d["w"]=="fuzz" else own(k)[0]; s,J=jobs(mode,name,P.num_qubits,i); f=dict(J)[d["lab"]]; o=dict(w=d["w"],i=i,lab=d["lab"],mode=mode,v=d["v"])
    T=f(P); o["again"]=compare_static(P,T)[0]; o["zero"]=compare_static(P,T,zero=True)[0]; signal.alarm(0)
    log=[]; st=[of_circuit(P)]
    def cb(**q):
        try: M=of_circuit(dag_to_circuit(q["dag"]))
        except Exception: return
        A=st[0]; st[0]=M
        if A.shape!=M.shape: return
        t=np.vdot(A,M)/len(A); nm=type(q["pass_"]).__name__
        if abs(abs(t)-1)<1e-7:
            if abs(cmath.phase(t))>1e-6: log.append([nm,"phase",round(cmath.phase(t),6)])
        elif np.linalg.norm(A-M*(t/abs(t) if abs(t)>1e-9 else 1),2)>1e-4 and nm not in("ApplyLayout","SetLayout","SabreSwap","SabreLayout","VF2PostLayout","ElidePermutations","StarPreRouting","BasicSwap"): log.append([nm,"operator",0])
    if mode!="passsv" and mode!="passks":
        import qiskit.compiler.transpiler as ct; import e1
        base=transpile
        def with_(**kw):
            e1_t=lambda c,*a,**q: base(c,*a,**{**q,**kw})
            g=globals(); old=g["transpile"]; g["transpile"]=e1_t; e1.transpile=e1_t
            try: s2,J2=e1.jobs(mode,name,P.num_qubits,i); return dict(J2)[d["lab"]](P)
            finally: g["transpile"]=old; e1.transpile=old
        T2=with_(qubits_initially_zero=False); o["not_zero"]=compare_static(P,T2)[0]; with_(callback=cb) if d["v"]=="phase" else None
    else: PassManager(h.opt_passes[name]).run(P,callback=cb)
    o["passes"]=log[:4]; F.write(json.dumps(o)+"\n"); F.flush()
print(V,len(R))
