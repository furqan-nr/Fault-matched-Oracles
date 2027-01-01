"""Recomputes the main results of this folder from the stored rows and compares them with the stored results.
usage: python check_results.py      (Python 3.11 or later with numpy, scipy and qiskit 2.6.3; a few minutes)
Nothing is compiled again. The analyses run in a temporary copy, so the stored files stay as they are."""
import os,sys,shutil,subprocess,tarfile,tempfile
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); T=tempfile.mkdtemp(); W=os.path.join(T,"third_revision_study")
shutil.copytree(H,W); [os.symlink(os.path.join(R,d),os.path.join(T,d)) if hasattr(os,"symlink") and os.name!="nt" else shutil.copytree(os.path.join(R,d),os.path.join(T,d)) for d in("src","release_campaign","second_revision_study","results","kaggle")]
for a in("test_suite/res4.tar.gz","probe/rc_v3_out.tar.gz"): tarfile.open(os.path.join(W,a)).extractall(os.path.dirname(os.path.join(W,a)),filter="data")
rel="2.0.0 2.0.1 2.0.2 2.0.3 2.1.0 2.1.1 2.1.2 2.2.0 2.2.1 2.2.2 2.2.3 2.3.0 2.3.1 2.4.0 2.4.1 2.4.2 2.5.0 2.5.1 2.5.2 2.6.0 2.6.1 2.6.2 2.6.3".split()
E=os.path.join(T,"names"); [os.makedirs(os.path.join(E,v)) for v in rel]          # compare_v3.py only lists the release names
env=dict(os.environ,FMO_ROOT=T,QK_ENVS=E,PYTHONHASHSEED="0")
J=[("test-suite injection","test_suite","analyse4.py","analysis.txt",["task11_per_pass.csv"]),
   ("family rates","thresholds","analyse_rerun.py",None,["family_rates_frozen_amended_sweep.csv"]),
   ("family rates from the archived rows","thresholds","recompute.py",None,["family_rates.json"]),
   ("probe against the earlier probe","probe","compare_v3.py",None,["probe_v3_changed_verdicts.csv"]),
   ("cost of the strict check","strict_check","analyseE.py","analysisE.txt",["task10_cost.csv"]),
   ("QCEC outcomes","qcec","recount.py",None,["table_S5_full_outcomes.csv"])]
norm=lambda b:b.replace(b"\r",b"").strip(); bad=0
for name,d,s,out,files in J:
    p=subprocess.run([sys.executable,s],cwd=os.path.join(W,d),env=env,capture_output=True)
    if p.returncode: print("ERROR ",name,"|",p.stderr.decode(errors="replace").strip().split("\n")[-1]); bad+=1; continue
    ok=[norm(open(os.path.join(H,d,f),"rb").read())==norm(open(os.path.join(W,d,f),"rb").read()) for f in files]
    if out: ok.append(norm(p.stdout)==norm(open(os.path.join(H,d,out),"rb").read()))
    print("same  " if all(ok) else "DIFFER",name); bad+=not all(ok)
import json,csv,collections          # counts of Fig. 2, rebuilt from the rows of the injected changes
N=collections.Counter((r["kind"],k,str(v)) for r in json.load(open(os.path.join(R,"release_campaign/mutants_2.6.3.json"))) for k,v in r.items() if k not in("circ","kind","phase_delta"))
O={(r["class"],r["check"],r["outcome"]):int(r["count"]) for r in csv.DictReader(open(os.path.join(H,"qcec/table_Fig2_full_outcomes.csv")))}
ok=bool(O) and dict(N)==O; print("same  " if ok else "DIFFER","counts of Fig. 2"); bad+=not ok
shutil.rmtree(T,ignore_errors=True); print("all results reproduced" if not bad else f"{bad} problem(s)"); sys.exit(bool(bad))
