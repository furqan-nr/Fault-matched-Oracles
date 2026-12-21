import sys,json,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,'.')
from reduce2 import *; import reduce2
want=sys.argv[2]
for l in open(sys.argv[1]):
    r=json.loads(l)
    if r["v"]!="error" or want not in str(r["d"]): continue
    P=make(r["fam"],r["s"]); dyn=r["fam"]=="dyn"
    ok=lambda Q: (lambda w: w[0]=="error" and want in w[1])(verdict(Q,r["c"],dyn,r["s"]))
    if not ok(P): print("not reproduced",r["fam"],r["s"]); continue
    ch=True
    while ch:
        ch=False
        for i in reversed(range(len(P.data))):
            Q=drop(P,i)
            if ok(Q): P=Q; ch=True
    print(r["fam"],r["s"],r["c"],show(P)); 
    if dyn: print(P.draw(fold=120))
    import traceback
    try: compile_(P,r["c"]) if not isinstance(r["c"],str) else PASSES[r["c"]](P,P.num_qubits,random.Random(0))
    except Exception: traceback.print_exc(limit=-4)
    sys.argv[3:]=[str(int((sys.argv+["1"])[3])-1)]
    if int(sys.argv[3])<=0: break
