"""Recomputes the results of the fourth revision study from the stored rows and compares them with the stored summaries.
usage: python check_results.py     (Python 3.11 or later with numpy; about a minute). Nothing is compiled again."""
import os,sys,shutil,subprocess,tempfile,json,hashlib,collections
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); T=tempfile.mkdtemp(); W=os.path.join(T,"f"); shutil.copytree(H,W); bad=0
def say(ok,t):
    global bad; print("same  " if ok else "DIFFER",t); bad+=not ok
for l in open(os.path.join(H,"PROTOCOLS.sha256")):
    if l.startswith("#"): continue
    h,f=l.split(); say(hashlib.sha256(open(os.path.join(H,f),"rb").read().replace(b"\r\n",b"\n")).hexdigest()==h,"protocol "+f)
env=dict(os.environ,FMO_ROOT=R)
for name,d,s,out in(("E-1 fuzzer","e1_fuzzer","analyse.py",["summary.json","rejected.json"]),("E-2 wrong circuits","e2_wrong_at_width","analyse.py",["summary_e2.json"]),("E-2b thresholds","e2_wrong_at_width","analyse_e2b.py",["summary_e2b.json"]),("E-3 tests of the time","e3_old_suite","analyse.py",["summary.json"]),("E-7 inputs and check","e7_inputs_and_check","analyse.py",["summary.json"]),("clustered spread","statistics","cluster.py",None)):
    p=subprocess.run([sys.executable,s],cwd=os.path.join(W,d),env=env,capture_output=True,text=True)
    if p.returncode: say(False,name+" | "+p.stderr.strip().split("\n")[-1]); continue
    say(p.stdout.split()==open(os.path.join(H,d,"cluster.txt")).read().split() if out is None else all(json.load(open(os.path.join(H,d,f)))==json.load(open(os.path.join(W,d,f))) for f in out),name)
D=[json.loads(l) for l in open(os.path.join(H,"e5_audit/cmp.jsonl"))]; c=collections.Counter(d["old"]==d["new"] for d in D); say((c[True],c[False])==(593,7) and all(d["dist"]<1e-4 for d in D if d["old"]!=d["new"]),"E-5 second judge: 593 of 600 agree")
E=[json.loads(l) for l in open(os.path.join(H,"e4_tket_real_faults/e4.jsonl"))]; say(len(E)==14 and [e["output"] for e in E if e["fault"]=="2072"]==["reject","accept"] and not any(e.get("output")=="accept" and e.get("strict")!="accept" for e in E),"E-4 tket: no fault seen by strict equality only")
X=[json.loads(l) for l in open(os.path.join(H,"e1_fuzzer/rows_stopped_rerun.jsonl"))]; say([(d["release"],d["i"],d["lab"]) for d in X if d["v"]=="phase"]==[("2.5.2",1203,"r2"),("2.5.2",1203,"r3")],"E-1 three stopped programs, run again")
shutil.rmtree(T,ignore_errors=True); print("all results reproduced" if not bad else f"{bad} problem(s)"); sys.exit(bool(bad))
