import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import gzip,json,collections,csv
rows=[json.loads(l) for l in gzip.open(ROOT+"/results/v2/account2/mutations/mutations.jsonl.gz","rt")]
C=collections.defaultdict(collections.Counter); circ=set(); CH=["C01","C02","C05","C06","C07","C08","C10","C13"]
for r in rows:
    m=r["mutation"]
    if r["status"]!="ok": C[(m,"status")][r["status"]+":"+r.get("note","")[:40]]+=1; continue
    for k in CH: C[(m,k)][r[k]]+=1
    C[(m,"QCEC")][r["qcec_eq"]]+=1; C[(m,"QCEC_partial")][r["qcec_eq_partial"]]+=1
    if m.startswith("M12") and r["qcec_eq"]!="not_equivalent": circ.add((r["family"],r["n"],r["seed"]))
print("M12 accepted circuits",len(circ))
w=csv.writer(open("table_S5_full_outcomes.csv","w")); w.writerow(["class","check","outcome","count"])
for k in sorted(C):
    for o,n in sorted(C[k].items(),key=str): w.writerow([*k,o,n])
for m in sorted({k[0] for k in C}): print(m,{k:dict(C[(m,k)]) for k in("status","C01","C02","C05","QCEC","QCEC_partial") if (m,k) in C})
