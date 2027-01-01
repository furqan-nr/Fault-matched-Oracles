"""Replays the phase rejections of E-1 on source builds of the parent and the fix commit of a fault. usage: attribute.py <release whose rows are used> <label of this build>"""
from e1 import *
V,lab=sys.argv[1:3]; pos={x[0]:(k,x) for k,x in enumerate(json.load(open("selected.json")))}; F=open(f"attributed_{V}_{lab}.jsonl","w"); n=b=0
for d in json.load(open("rejected.json")):
    if d["v_rel"]!=V or d["mode"]!="route" or d["v"]!="phase" or d["why"]!="strict rejects": continue
    k,(i,mode,name)=pos[d["i"]]; P=fuzz(i) if d["w"]=="fuzz" else own(k)[0]
    try: v=compare_static(P,dict(jobs(mode,name,P.num_qubits,i)[1])[d["lab"]](P))[0]
    except Exception as e: v="error "+type(e).__name__
    n+=1; b+=v=="phase"; F.write(json.dumps(dict(w=d["w"],i=i,lab=d["lab"],v=v))+"\n")
print(V,lab,"cases",n,"wrong phase",b)
