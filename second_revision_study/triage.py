import json,sys,collections,re
for f in sys.argv[1:]:
    R=[json.loads(l) for l in open(f)]; c=collections.Counter(); ex={}
    for r in R:
        v=r["v"]; d=r.get("d")
        if v=="phase" and abs(d)<1e-4: v="rounding"
        if v=="semantic" and d is not None and abs(d-1)<1e-8: v="rounding"
        if v in("error","gen_error"): 
            s=str(d or r.get("e")); v="error: "+("untranslatable" if "Unable to translate" in s else re.sub(r"[\d.]+|\{.*","#",s)[:75])
        k=(v,r["c"] if isinstance(r.get("c"),str) else "pipe"); c[k]+=1; ex.setdefault(k,(r["fam"],r["s"],d if "error" not in v else ""))
    print("=====",f); [print(n,*k,ex[k]) for k,n in sorted(c.items())]
