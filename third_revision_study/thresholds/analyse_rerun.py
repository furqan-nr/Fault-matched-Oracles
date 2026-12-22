import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import json,collections,math,csv
def wil(k,n,z=1.959964): p=k/n; d=1+z*z/n; c=(p+z*z/2/n)/d; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return 100*max(0,c-h),100*(c+h)
W=csv.writer(open(ROOT+"/third_revision_study/thresholds/family_rates_frozen_amended_sweep.csv","w",newline="",encoding="utf-8-sig")); W.writerow("release scope kind overlap_tol phase_tol affected_circuits circuits_in_scope judged_circuits all_configs_judged pct wilson_low wilson_high".split())
for v in "2.0.0 2.1.2 2.2.0 2.4.2 2.5.2 2.6.3".split():
    R=[json.loads(l) for l in open(f"fam_{v}.jsonl")]
    def go(tm,tp,df):
        X=[r for r in R if r["df"] or not df]; a=collections.defaultdict(list); [a[(r["f"],r["s"])].append(r) for r in X]; ph=set(); se=set(); jd=0; al=0
        for k,rs in a.items():
            j=[r for r in rs if "mag" in r]; jd+=bool(j); al+=len(j)==len(rs)
            for r in j:
                if r["mag"]>tm or r["spread"]>tp: se.add(k)
                elif abs(r["ph"])>tp: ph.add(k)
        return ph,se,len(a),jd,al
    for nm,tm,tp in(("frozen",1e-8,1e-6),("amended",1e-6,1e-4)):
        for df in(True,False):
            ph,se,N,jd,al=go(tm,tp,df); 
            print(v,nm,"default" if df else "all    ",f"phase {len(ph)}/{N} = {100*len(ph)/N:.2f}% [{wil(len(ph),N)[0]:.2f}, {wil(len(ph),N)[1]:.2f}]  operator {len(se)}  any {len(ph|se)} = {100*len(ph|se)/N:.2f}% [{wil(len(ph|se),N)[0]:.2f}, {wil(len(ph|se),N)[1]:.2f}] judged {jd} all-judged {al}")
    for tm in(1e-9,1e-8,1e-7,1e-6,1e-5,1e-4):
        for tp in(1e-7,1e-6,1e-5,1e-4,1e-3):
            for df in(True,False):
                ph,se,N,jd,al=go(tm,tp,df)
                for kd,s in(("phase",ph),("operator",se),("any",ph|se)): W.writerow([v,"default methods" if df else "all",kd,tm,tp,len(s),N,jd,al,f"{100*len(s)/N:.3f}",*[f"{x:.3f}" for x in wil(len(s),N)]])
    bad=[r for r in R if "mag" in r and (r["mag"]>1e-6 or r["spread"]>1e-4)]; ph=[r for r in R if "mag" in r and r not in bad and abs(r["ph"])>1e-4]
    b=collections.Counter(str(r.get("base")) for r in bad); print("   wrong operator compilations",len(bad),"baseline",dict(b)," | phase compilations",len(ph),"baseline",dict(collections.Counter(str(r.get("base")) for r in ph)),"| errors",sum("err" in r for r in R),"timeouts",sum("Timeout" in r.get("err","") for r in R)); print("   default+all: any deviating 'operator' by family",dict(collections.Counter(r["f"] for r in bad)))
