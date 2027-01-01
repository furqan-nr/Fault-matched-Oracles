"""Post hoc: compares the archived verdicts of E-2b with the acceptance rule that QCEC 3.12.0 documents for trace_threshold.
Rule: accept if min over phi of || U'V - exp(i phi) I ||_F / sqrt(2^n) <= threshold. For an error exp(i t) on one of N = 2^n basis states the exact minimum is
sqrt(2 - 2 |1 - (1 - exp(it))/N|), which is about 2 |sin(t/2)| / sqrt(N). The rival explanation, a trace compared with 1, would use |1 - tr/N| = 2 |sin(t/2)| / N."""
import json,math,os,collections
from decimal import Decimal,getcontext; getcontext().prec=80
H=os.path.dirname(os.path.abspath(__file__)); E=H+"/../../fourth_revision_study/e2_wrong_at_width/"
def frob(n,t):
    N=Decimal(2)**n; c,s=Decimal(math.cos(t)),Decimal(math.sin(t)) if abs(t-math.pi)>1e-12 else Decimal(0); m=((1-(1-c)/N)**2+(s/N)**2).sqrt(); return (2-2*m).sqrt()
approx=lambda n,t:2*abs(math.sin(t/2))/2**(n/2); trace=lambda n,t:Decimal(2*abs(math.sin(t/2)))/Decimal(2)**n
first=lambda g,t,th:next(n for n in range(1,300) if g(n,t)<=Decimal(th) )
say=lambda d,t,th:"accept" if d(t[0],t[1])<=Decimal(th) else "semantic_or_layout"
S={"boundary":{}}
for t,nm in((math.pi,"pi"),(.01,"0.01")):
    for th in("1e-8","1e-12"): S["boundary"][f"{nm}|{th}"]=dict(frobenius=first(frob,t,th),trace=first(trace,t,th),bound=round(2*math.log2(2*abs(math.sin(t/2))/float(th)),2))
G=[json.loads(l) for l in open(E+"e2b_ghz.jsonl")]
S["ghz"]=dict(rows=len(G),frobenius_agrees=sum(say(frob,(d["n"],d["th"]),"1e-8")==d["A"] for d in G),trace_agrees=sum(say(trace,(d["n"],d["th"]),"1e-8")==d["A"] for d in G),first_accept={nm:min(d["n"] for d in G if abs(d["th"]-t)<1e-9 and d["A"]=="accept") for t,nm in((math.pi,"pi"),(.01,"0.01"))},last_reject={nm:max(d["n"] for d in G if abs(d["th"]-t)<1e-9 and d["A"]!="accept") for t,nm in((math.pi,"pi"),(.01,"0.01"))})
D=[d for d in map(json.loads,open(E+"e2b_0.jsonl")) if d["tag"].startswith("one state") and d["th"]>0]; dec=[d for d in D if d["A"] in("accept","semantic_or_layout","phase")]
ang=lambda d:math.pi if d["tag"].endswith("pi") else .01
S["six_types"]=dict(rows=len(D),decided=len(dec),frobenius_agrees=sum(say(frob,(d["n"],ang(d)),repr(d["th"]))==d["A"] for d in dec),trace_agrees=sum(say(trace,(d["n"],ang(d)),repr(d["th"]))==d["A"] for d in dec))
S["approximation"]=max(abs(float(frob(n,t))/approx(n,t)-1) for n in range(8,97) for t in(math.pi,.01))
json.dump(S,open(H+"/summary.json","w"),indent=1); print(json.dumps(S,indent=1))
