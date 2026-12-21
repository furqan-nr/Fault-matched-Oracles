import json, os
from concurrent.futures import ThreadPoolExecutor
from replay_run import run, VERS
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"campaign"); os.makedirs(OUT, exist_ok=True)
def job(j):
    v,s,h=j; f=f"{OUT}/{v}_{s}_{h}.json"
    if os.path.exists(f): return
    r=run(v,"campaign_worker.py",[s],h,timeout=3000); json.dump(r,open(f,"w")); print(v,s,h,r.get("seconds"),r.get("fatal","")[-200:],flush=True)
jobs=[(v,s,h) for v in VERS for s,h in (("S","0"),("A","0"),("P","0"),("D","0"),("D","1"),("D","2"),("D","3"))]
def main():
    with ThreadPoolExecutor(2) as ex: list(ex.map(job,jobs))
if __name__=="__main__": main()
