"""Do the calls of set B work on the code without mutants?  40 circuits that belong to no study (seeds 80000-80039), drawn like the frozen ones."""
import collections,math,random,sys,warnings; warnings.filterwarnings("ignore")
import qiskit; from qiskit.circuit.random import random_circuit; from calls_B import CALLS,verdict
print("Qiskit",qiskit.__version__)
X=[]
for i in range(40):
    n=2+i%4; c=random_circuit(n,10,max_operands=min(n,3),seed=80000+i); c.global_phase=random.Random(f"smoke/{i}").uniform(.1,2*math.pi-.1); X.append(c)
for f,(comp,calls,_) in CALLS.items():
    for k,g in enumerate(calls):
        r=collections.Counter(); e=set()
        for c in X:
            try: r[{(True,True):"equal",(False,True):"phase only",(False,False):"different"}[verdict(c,g(c.copy()))]]+=1
            except BaseException as x: r["refused"]+=1; e.add(f"{type(x).__name__}: {str(x)[:110]}")
        print(f.split("/")[-1],comp,k,dict(r),*sorted(e)[:2],sep=" | ",flush=True)
