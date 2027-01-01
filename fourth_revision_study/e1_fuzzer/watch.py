"""usage: watch.py <python> <release> <arm>: runs e1.py and steps over programs on which the compiler never returns"""
import subprocess,sys,time,os,json
py,v,w=sys.argv[1:]; f=f"rows_{w}_{v}.jsonl"; L=json.load(open("selected.json"))
while True:
    p=subprocess.Popen([py,"e1.py","run","selected.json",w,f]); t=time.time(); s=os.path.getsize(f)
    while p.poll() is None:
        time.sleep(1); n=os.path.getsize(f)
        if n!=s: s,t=n,time.time()
        elif time.time()-t>45: p.kill(); p.wait(); break
    else: sys.exit(p.returncode)
    done={json.loads(l)["i"] for l in open(f)}; i,m,nm=next(x for x in L if x[0] not in done)
    open(f,"a").write(json.dumps(dict(i=i,w=w,mode=m,lab=nm or m,error="hang: stopped after 45 s without progress"))+"\n"); print("hang",v,w,i,nm,flush=True)
