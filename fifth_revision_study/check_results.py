"""Recomputes both analyses from the archived rows and compares them with the stored summaries. usage: python check_results.py (standard library only)"""
import json,os,sys,shutil,subprocess,tempfile
H=os.path.dirname(os.path.abspath(__file__)); bad=0
for d in("joint_batches","qcec_threshold"):
    old=json.load(open(os.path.join(H,d,"summary.json"))); T=tempfile.mkdtemp(); W=os.path.join(T,"fifth_revision_study",d); shutil.copytree(os.path.join(H,d),W)
    s=open(os.path.join(W,"analyse.py"),encoding="utf-8").read(); r=os.path.dirname(H).replace(os.sep,"/")
    s=s.replace('R=H+"/../.."',f'R="{r}"').replace('E=H+"/../../fourth',f'E="{r}/fourth'); open(os.path.join(W,"analyse.py"),"w",encoding="utf-8").write(s)
    p=subprocess.run([sys.executable,"analyse.py"],cwd=W,capture_output=True,text=True); ok=p.returncode==0 and json.load(open(os.path.join(W,"summary.json")))==old
    print("same  " if ok else "DIFFER",d,p.stderr.strip()[-300:]); bad+=not ok; shutil.rmtree(T,ignore_errors=True)
print("all results reproduced" if not bad else f"{bad} problem(s)"); sys.exit(bool(bad))
