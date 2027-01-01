"""E-1 driver. usage: e1.py select list.json | e1.py run list.json fuzz|own out.jsonl"""
import sys,json,time,random,zlib,signal
from programs import *
import numpy as np,qiskit; from qiskit import transpile,QuantumCircuit; from qiskit.transpiler import PassManager
from indep import compare_static,run_static,layouts,wires
os.environ["PROBE_SEED"]="0"
from probe_v3 import probe; from strict_safe import strict
class TO(BaseException): pass
def al(*a): raise TO
signal.signal(signal.SIGALRM,al)
def jobs(mode,name,n,i):
    """the compilations the last line of a program asks for: (label, function circuit->compiled, reference label)"""
    sd=zlib.crc32(f"e1/{i}".encode())%10**6
    if mode=="sim":
        from qiskit_aer import AerSimulator
        s=AerSimulator(seed_simulator=sd,max_parallel_threads=1); return s,[(f"o{l}",lambda c,l=l:transpile(c,s,optimization_level=l,seed_transpiler=sd)) for l in range(4)]
    if mode=="route":
        from qiskit.providers.fake_provider import GenericBackendV2
        u=GenericBackendV2(num_qubits=n,seed=1234,noise_info=False); random.seed(sd); m=h.generate_custom_mapping(n); s=GenericBackendV2(num_qubits=n,seed=1234,coupling_map=m,noise_info=False)
        return s,[("ref",lambda c:transpile(c,backend=u,optimization_level=0,target=u.target,seed_transpiler=sd))]+[(f"r{l}",lambda c,l=l:transpile(c,s,optimization_level=l,seed_transpiler=sd)) for l in range(4)]
    return None,[(name,lambda c:PassManager(h.opt_passes[name]).run(c))]
def sv0(c,m=None):
    x=np.zeros((2**c.num_qubits,1),complex); x[0]=1; return run_static(c,x)[:,0]
def counts(p,rng): return {k:int(v) for k,v in enumerate(rng.multinomial(1024,p/p.sum())) if v}
def one(P,mode,name,i,w):
    n=P.num_qubits; sd=zlib.crc32(f"e1/{i}".encode())%10**6; s,J=jobs(mode,name,n,i); rows=[]; nat={}; Pm=P.copy(); Pm.measure_all() if mode!="passsv" else None
    # tool-native: its own calls on its own measured circuit
    def run(c):
        if mode=="passks": from qiskit_aer import AerSimulator; b=AerSimulator(seed_simulator=sd,max_parallel_threads=1); return h.preprocess_counts(b.run(transpile(c,b,optimization_level=0,seed_transpiler=sd),shots=1024).result().get_counts())
        return h.preprocess_counts(s.run(c,shots=1024,seed_simulator=sd).result().get_counts())
    ref=None; t=time.perf_counter()
    for lab,f in J:
        t=time.perf_counter()
        try:
            signal.alarm(60)
            if mode=="passsv":
                T=f(Pm); d=abs(np.vdot(h.simulate_circuit(Pm).data,h.simulate_circuit(T).data)); nat[lab]=("accept" if np.isclose(1.,d,rtol=0,atol=1e-8) else "reject",float(d))
            else:
                if ref is None: ref=run(J[0][1](Pm)) if mode!="passks" else run(Pm)
                if lab==J[0][0] and mode!="passks": nat[lab]=("reference",None)
                else: p=float(h.ks_test(ref,run(f(Pm)),1024)); nat[lab]=("reject" if p<1e-4 else "accept",p)
            signal.alarm(0)
        except TO: nat[lab]=("timeout",None)
        except Exception as e: signal.alarm(0); nat[lab]=("error",type(e).__name__+": "+str(e)[:100])
        nat[lab]+=(round(time.perf_counter()-t,4),)
    a=sv0(P)
    for lab,f in J:
        d=dict(i=i,w=w,n=n,mode=mode,lab=lab,native=nat[lab])
        try: signal.alarm(60); t=time.perf_counter(); T=f(P); d["t_compile"]=round(time.perf_counter()-t,4); signal.alarm(0)
        except TO: d["error"]="timeout"; rows.append(d); continue
        except Exception as e: signal.alarm(0); d["error"]=type(e).__name__+": "+str(e)[:120]; rows.append(d); continue
        def go(k,g):
            t=time.perf_counter()
            try: signal.alarm(60); d[k]=g(); signal.alarm(0)
            except TO: d[k]="timeout"
            except Exception as e: signal.alarm(0); d[k]="error: "+type(e).__name__+" "+str(e)[:80]
            d["t_"+k]=round(time.perf_counter()-t,5)
        def same():
            fl=layouts(n,T)[1]; b=sv0(T); m=T.num_qubits
            if mode=="passsv": return "accept" if np.isclose(1.,abs(np.vdot(a,b[wires(n,fl)])),rtol=0,atol=1e-8) else "reject"
            r=np.random.default_rng(zlib.crc32(f"{i}/{lab}".encode())); q=np.zeros(2**n); y=np.arange(2**m); np.add.at(q,sum(((y>>fl[j])&1)<<j for j in range(n)),abs(b)**2)
            return "reject" if h.ks_test(counts(abs(a)**2,r),counts(q,r),1024)<1e-4 else "accept"
        go("same",same); go("strict",lambda:list(compare_static(P,T))); v=d["strict"][0] if isinstance(d["strict"],list) else d["strict"]
        go("probe",lambda:probe(P,T,seed=zlib.crc32(f"p/{i}/{lab}".encode()))[0]); go("qcec",lambda:strict(P,T,timeout=20.)); d["v"]=v; d["ops"]=len(T.data); rows.append(d)
    return rows
if __name__=="__main__":
    if sys.argv[1]=="select":
        out=[]; sk={}
        for i in range(1,2401):
            t=text(i)
            if not static(t): sk["control flow or measurement"]=sk.get("control flow or measurement",0)+1; continue
            m,nm=last(t)
            if nm in gone: sk["pass not in 2.x: "+nm]=sk.get("pass not in 2.x: "+nm,0)+1; continue
            try: c=fuzz(i)
            except Exception as e: k="does not build: "+type(e).__name__; sk[k]=sk.get(k,0)+1; continue
            out.append([i,m,nm])
        json.dump(dict(version=qiskit.__version__,ok=out,skipped=sk,gone=gone),open(sys.argv[2],"w")); print(qiskit.__version__,len(out),sk,gone)
    else:
        L=json.load(open(sys.argv[2])); w=sys.argv[3]; F=open(sys.argv[4],"a"); done={json.loads(l)["i"] for l in open(sys.argv[4])}; t0=time.time()
        for k,(i,m,nm) in enumerate(L):
            if i in done: continue
            if w=="fuzz": P=fuzz(i); tag="fuzz"
            else: P,tag=own(k)
            for r in one(P,m,nm,i,tag): F.write(json.dumps(r)+"\n")
            F.flush()
        print(qiskit.__version__,w,"done",round(time.time()-t0),"s")
