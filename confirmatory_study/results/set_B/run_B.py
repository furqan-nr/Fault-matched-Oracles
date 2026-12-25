"""Set B on one machine.   usage: run_B.py <shard> <of> [hours]
For every mutant of the shard: apply it, build, run the upstream tests of the file up to phase and strictly, and, if the mutant is kept, the arms on the frozen circuits, on the fuzz programs and RetroQ.
Results: out/<id>.json, one per mutant. A second start goes on where the first one stopped."""
import ast,json,os,re,shutil,signal,subprocess,sys,time
H=os.path.dirname(os.path.abspath(__file__)); W=os.environ["WORK"]; Q=W+"/qiskit"; PY=W+"/env/bin/python"; SP=W+"/env/lib/python3.13/site-packages"; TR=W+"/testroot"; O=os.environ.get("OUT",H+"/out"); os.makedirs(O,exist_ok=True)
K,OF=int(sys.argv[1]),int(sys.argv[2]); END=time.time()+3600*float((sys.argv[3:] or [11])[0])
sys.path[:0]=[os.environ["FMO"]+"/confirmatory_study/lists"]; from calls_B import CALLS
ENV=dict(os.environ,OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",RAYON_NUM_THREADS="2",QISKIT_PARALLEL="FALSE",PYTHONHASHSEED="0",CARGO_PROFILE_RELEASE_LTO="off",CARGO_PROFILE_RELEASE_CODEGEN_UNITS="16",CARGO_INCREMENTAL="1",CARGO_TARGET_DIR=W+"/target")
def run(c,t,cwd=Q,env=ENV):
    p=subprocess.Popen(c,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace",start_new_session=True)
    try: o,_=p.communicate(timeout=t); return p.returncode,o
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGKILL); p.communicate(); return "time limit",""
def build():
    r,o=run(["cargo","build","--release","-q","-p","qiskit-pyext","--features","cache_pygates,type_stubs"],3600)
    if r!=0: return False,o[-1500:]
    so=[x for x in os.listdir(W+"/target/release") if re.fullmatch(r"libqiskit_pyext\.so",x)]
    g=SP+"/qiskit/"+[x for x in os.listdir(SP+"/qiskit") if x.startswith("_accelerate") and x.endswith(".so")][0]
    shutil.copy(W+"/target/release/"+so[0],g+".new"); os.replace(g+".new",g); return True,""
def tests(f,mode,limit):
    e=dict(ENV,PHASE=mode,PYTHONPATH=TR+":"+H)
    r,o=run([PY,"-m","pytest","-q","-p","conftest_phase2","-n",str(os.cpu_count()),"--no-header","-W","ignore","-rfE",*CALLS[f][2]],limit,cwd=TR,env=e)
    bad=sorted(set(re.findall(r"^(?:FAILED|ERROR|SUBFAILED\S*(?: .*?\])?) (\S+)",o,re.M))); return dict(code=r,failed=bad,tail=o.strip().split("\n")[-1][:200],why=list(dict.fromkeys(x[4:].strip()[:160] for x in o.split("\n") if x.startswith("E   ") and re.search(r"Error|Exception|Panic",x)))[:12])
P=os.cpu_count()
def arm(f,a,base,n,limit):
    """runs one arm in P processes, input i in process i mod P, and joins the answers"""
    ps=[]; t=time.time()
    for q in range(P):
        o=f"{W}/part_{q}.json"; os.path.exists(o) and os.remove(o)
        ps.append((o,subprocess.Popen([PY,H+"/arm_B.py",f,a,base,o,str(n),str(q),str(P)],cwd=TR,env=ENV,stdout=subprocess.DEVNULL,stderr=open(o+".err","w"),start_new_session=True)))
    R=[]
    for q,(o,p) in enumerate(ps):
        try: r=p.wait(timeout=max(1,limit-(time.time()-t)))
        except subprocess.TimeoutExpired: os.killpg(p.pid,signal.SIGKILL); p.wait(); r="time limit"
        R.append(json.load(open(o)) if r==0 and os.path.exists(o) else dict(crash=str(r),tail=open(o+".err").read()[-300:]))
    if base=="-":
        assert all(isinstance(r,list) for r in R),(f,a,[r for r in R if isinstance(r,dict)]); out=[None]*n
        for q,r in enumerate(R): out[q::P]=r
        return out
    c=[r for r in R if "crash" in r]; g=[r for r in R if "crash" not in r]; m=lambda k:min((r[k] for r in g if r.get(k) is not None),default=None)
    d=dict(n=n,crash=c or None,strict=m("strict"),first_phase=m("first_phase"),usual=m("usual"),variant=m("variant"),whole=m("whole"),different=sum(r["different"] for r in g),errors=sum(r["errors"] for r in g),first_error=m("first_error"),inputs_run=sum(r["inputs_run"] for r in g),t=round(time.time()-t,1))
    b=[r for r in g if r.get("strict") is not None and r["strict"]==d["strict"]]
    if b: d["judge"]=b[0]["judge"]; d["call"]=b[0]["call"]
    return d
SIZE=dict(frozen=500,fuzz=500,retro=100)
def path(m): return (SP if m["tool"]=="cosmic-ray" else Q)+"/"+m["file"]
def mutate(m):
    p=path(m); s=open(p).read()
    if m["tool"]=="cosmic-ray":
        r,o=run([W+"/env/bin/cosmic-ray","apply",p,m["operator"],str(m["occurrence"])],120); assert open(p).read()!=s,o; return s
    a,b=m["span"]["start"],m["span"]["end"]; L=s.split("\n"); pos=lambda q:sum(len(x)+1 for x in L[:q["line"]-1])+q["column"]-1
    t=s[:pos(a)]+m["replacement"]+" "+s[pos(b):]; nrm=lambda x:re.sub(r"\s","",x.replace("/* ~ changed by cargo-mutants ~ */",""))
    new={nrm(l[1:]) for l in m["diff"].split("\n") if l.startswith("+") and not l.startswith("+++")}; assert new-{""}<={nrm(l) for l in t.split("\n")} and t!=s,("the source does not match the diff",m["id"]); open(p,"w").write(t); return s
M=json.load(open(H+"/mutants.json")); files=sorted({m["file"] for m in M}); B=W+"/base"; os.makedirs(B,exist_ok=True)
# whole files go to one part, the largest first, so that each reference is needed only once
load=[0]*OF; part={}; cnt={f:sum(m["file"]==f for m in M) for f in files}
for f in sorted(files,key=lambda f:(-cnt[f],f)): q=load.index(min(load)); part[f]=q; load[q]+=cnt[f]+3
mine=[m for m in M if part[m["file"]]==K]
if os.environ.get("ONLY"): mine=[m for m in M if m["id"] in os.environ["ONLY"].split(",")]
RE=set(os.environ.get("RECHECK","").split(","))-{""}; mine+=[m for m in M if m["id"] in RE]  # only the tests up to phase
if __name__=="__main__":
    subprocess.run(["git","checkout","-q","--","."],cwd=Q,check=True)
    for m in M:
        if m["tool"]=="cosmic-ray": shutil.copy(Q+"/"+m["file"],SP+"/"+m["file"])
    os.path.isdir(TR+"/test") or (shutil.copytree(Q+"/test",TR+"/test"),shutil.copy(Q+"/pyproject.toml",TR+"/pyproject.toml"))
    ok,e=build(); assert ok,e
    for f in sorted({m["file"] for m in mine}):
        g=B+"/"+f.replace("/","_")+".json"
        if os.path.exists(g): continue
        t=time.time(); d=dict(usual=tests(f,"usual",3000),strict=tests(f,"strict",3000)); d["t_tests"]=time.time()-t
        if CALLS[f][1] and not os.environ.get("NOARMS") and any(m["file"]==f and m["id"] not in RE for m in mine):
            for a in("frozen","fuzz","retro"): t=time.time(); json.dump(arm(f,a,"-",SIZE[a],30000),open(g+"."+a,"w")); d["t_"+a]=round(time.time()-t,1)
        json.dump(d,open(g,"w")); print("reference",f,{k:v for k,v in d.items() if k[0]=="t"},d["usual"]["tail"],flush=True)
    for m in mine:
        o=f"{O}/{m['id']}.json"
        if os.path.exists(o): continue
        if time.time()>END: print("time is up, start again to go on"); break
        f=m["file"]; g=B+"/"+f.replace("/","_")+".json"; ref=json.load(open(g)); d=dict(id=m["id"],file=f,only_tests=m["id"] in RE); t=time.time(); old=mutate(m)
        try:
            ok,e=build() if m["tool"]=="cargo-mutants" else (True,""); d["built"]=ok; d["t_build"]=round(time.time()-t,1)
            if not ok: d["build_error"]=e[-500:]
            else:
                lim=max(120,8*ref["t_tests"]); u=tests(f,"usual",lim); d["usual_new"]=sorted(set(u["failed"])-set(ref["usual"]["failed"]))[:20]; d["usual_code"]=u["code"]; d["usual_tail"]=u["tail"]; d["usual_why"]=u["why"]
                d["kept"]=u["code"] in(0,1) and not d["usual_new"] and u["tail"].split(" in ")[0].split(",")[-1:]!=[]
                d["kept"]=bool(d["kept"] and u["code"]==ref["usual"]["code"])
                if d["kept"] and m["id"] not in RE and not os.environ.get("NOARMS"):
                    s=tests(f,"strict",lim); d["strict_new"]=sorted(set(s["failed"])-set(ref["strict"]["failed"]))[:20]; d["strict_code"]=s["code"]; d["strict_tail"]=s["tail"]
                    if CALLS[f][1] and not os.environ.get("NOARMS"):
                        for a in("frozen","fuzz","retro"): d[a]=arm(f,a,g+"."+a,SIZE[a],max(600,10*ref["t_"+a]))
        finally: open(path(m),"w").write(old)
        d["t"]=round(time.time()-t,1); json.dump(d,open(o+".tmp","w"),indent=1); os.replace(o+".tmp",o)
        print(m["id"],f.split("/")[-1],"built" if d["built"] else "NOT BUILT","kept" if d.get("kept") else "","strict "+str(d.get("frozen",{}).get("strict")) if "frozen" in d else "",d["t_build"],d["t"],flush=True)
    print("done",len(os.listdir(O)),"of",len(mine),flush=True)
