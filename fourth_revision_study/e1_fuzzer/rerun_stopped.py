"""Runs the three programs that watch.py stopped without a compiler hang, with e1.one() unchanged and no 45 s limit. Appends to rows_stopped_rerun.jsonl. usage: rerun_stopped.py <program> ..."""
from e1 import *
L=json.load(open("selected.json")); F=open("rows_stopped_rerun.jsonl","a")
for i in map(int,sys.argv[1:]):
    k=[x[0] for x in L].index(i); P,t=own(k); m,nm=L[k][1:]
    for r in one(P,m,nm,i,t): F.write(json.dumps(dict(release=qiskit.__version__,**r))+"\n")
