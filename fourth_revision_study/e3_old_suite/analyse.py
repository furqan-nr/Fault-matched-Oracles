"""Tables of E-3 from res/."""
import json,glob,collections
L=lambda f,b,t,a:{k:v for p in sorted(glob.glob(f"res/{f}.{b}.{t}tests.{a}.*.json")) for k,v in json.load(open(p)).items()}
out={}
for f in("17163","14956","16402","16362","15943"):
    pA,pB,fA,fB,nA,nB=L(f,"parent","parent","A"),L(f,"parent","parent","B"),L(f,"fix","parent","A"),L(f,"fix","parent","B"),L(f,"parent","fix","A"),L(f,"parent","fix","B")
    if not nB: continue
    P=lambda d,k:d.get(k,["?"])[0]
    call=[k for k,v in pA.items() if v[1]>0]; reach=[k for k,v in pA.items() if v[2]>0 and v[2]>fA.get(k,[0,0,0])[2]]; other=[k for k,v in pA.items() if v[2]>0 and k not in reach]; ok=[k for k in pA if P(pA,k)=="passed"]
    strict=[k for k in ok if P(pB,k)=="failed" and P(fB,k)=="passed"]; clean=[k for k in ok if P(pB,k)=="failed" and P(fB,k)=="failed"]
    new=[k for k in nA if k not in pA]; chg=[k for k in nA if k in pA and P(pA,k)=="passed" and P(nA,k)=="failed"]
    o=dict(old_tests=len(pA),call_component=len(call),reach=len(reach),phase_deviation_also_after_fix=other,reach_passed_orig=sum(P(pA,k)=="passed" for k in reach),old_failing_orig=[k for k in pA if P(pA,k)=="failed"],strict_exposes=len(strict),strict_exposes_tests=strict[:12],strict_exposes_reached=len(set(strict)&set(reach)),clean_failures=len(clean),clean_tests=clean[:12],
      new_tests=len(new),new_fail_orig=[k for k in new if P(nA,k)=="failed"],changed_fail_orig=chg,new_fail_strict=sum(P(nB,k)=="failed" for k in new),fix_old_fail_orig=[k for k in fA if P(fA,k)=="failed"],reached_tests=reach[:15],phases=sorted({round(x,4) for k in reach for x in pA[k][3]})[:8])
    out[f]=o; print(f,json.dumps(o,indent=0)[:2600]); print()
json.dump(out,open("summary.json","w"),indent=1)
