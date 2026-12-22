"""usage: suite4.py part1|part2   (run with the interpreter that holds the build)"""
import subprocess,sys,os,json,time,pathlib
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).parent; T=pathlib.Path(os.environ["QK_TESTS"])/"python"/"transpiler"; R=H/"res4"; R.mkdir(exist_ok=True)
prim={r["k"]:r["file"] for r in json.load(open(os.environ["SUMMARY_PRIMARY"]))}
if sys.argv[1]=="part1": jobs=[(k,a,q) for k in prim for a,q in(("A","none"),("A","phase"),("A","gate"),("B","none"),("B","phase"),("C","none"),("C","phase"),("D","none"),("D","phase"))]
else: jobs=[(k,"A",q) for k in prim if k!="SubstitutePi4Rotations" for q in("phase_small","phase_pi","gate_front","gate_x","gate_drop","cond_phase","cond_gate")]
def go(j):
    k,a,q=j; o=R/f"{k}.{a}.{q}.json"
    if o.exists(): return
    e=dict(os.environ,MUT_CLASS=k,MUT_ARM=a,MUT_KIND=q,MUT_OUT=str(o),QISKIT_PARALLEL="FALSE",PYTHONPATH=str(H)); t=time.time()
    try: subprocess.run([sys.executable,"-P","-m","pytest","-q","-p","mutplug4","-p","no:cacheprovider","--import-mode=importlib",str(T/prim[k])],env=e,cwd=str(H),timeout=1500,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: print(*j,"TIMEOUT",flush=True)
    print(*j,round(time.time()-t,1),flush=True)
with ThreadPoolExecutor(int(os.environ.get("JOBS","2"))) as ex: list(ex.map(go,jobs))
