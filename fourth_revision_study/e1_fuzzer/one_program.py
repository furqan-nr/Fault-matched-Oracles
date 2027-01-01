"""Runs one program of the own arm step by step with times. Explains programs that watch.py stopped. usage: one_program.py <program number>"""
from e1 import *; import faulthandler; faulthandler.dump_traceback_later(100,exit=True)
L=json.load(open("selected.json")); i=int(sys.argv[1]); k=[x[0] for x in L].index(i); P,t=own(k); m,nm=L[k][1:]; s,J=jobs(m,nm,P.num_qubits,i)
print(qiskit.__version__,i,t,P.num_qubits,"qubits",m,nm,flush=True); Pm=P.copy(); Pm.measure_all(); T0=time.time()
for lab,f in J:
    t=time.time(); T=f(P); a=time.time()-t; print(lab,"compile",round(a,1),"gates",len(T.data),end=" ",flush=True)
    t=time.time(); Tm=f(Pm); 
    if s is not None: s.run(Tm,shots=1024,seed_simulator=1).result()
    print("tool's own run",round(time.time()-t,1),end=" ",flush=True)
    for n,g in(("strict",lambda:compare_static(P,T)[0]),("probe",lambda:probe(P,T,seed=1)[0]),("qcec",lambda:strict(P,T,timeout=20.))):
        t=time.time(); v=g(); print(n,str(v)[:30],round(time.time()-t,1),end=" ",flush=True)
    print(flush=True)
print("all steps",round(time.time()-T0,1),"s")
