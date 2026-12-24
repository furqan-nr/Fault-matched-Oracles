"""Set B: writes set_B_candidates.csv, one row per mutant candidate, and set_B_calls.csv, one row per mutated file.  Builds and runs no mutant.
usage: build_set_B.py <Qiskit at 5714156> <cargo-mutants --list --json, packages qiskit-transpiler and qiskit-synthesis> <cosmic-ray executable>"""
import json,csv,sys,os,re,subprocess,sqlite3,tempfile,collections
Q,LIST,CR=sys.argv[1:4]; out=[]
# Rust: a removed source line contains "phase"; replaced function bodies (genre FnValue) are left out
for m in json.load(open(LIST)):
    if m["genre"]!="FnValue" and any("phase" in l for l in m["diff"].split("\n") if l[:1]=="-" and l[:3]!="---"):
        out.append(dict(tool="cargo-mutants",crate=m["package"],file=m["file"],line=m["span"]["start"]["line"],column=m["span"]["start"]["column"],function=(m["function"] or {}).get("function_name",""),operator=m["genre"],mutant=m["name"].split(": ",1)[-1],occurrence=0))
# Python: the mutated position covers at most four lines, one of which contains "global_phase"
root=os.path.join(Q,"qiskit/transpiler"); L=collections.defaultdict(set)
for d,_,F in os.walk(root):
    for f in F:
        if f.endswith(".py"):
            for i,l in enumerate(open(os.path.join(d,f)),1):
                if "global_phase" in l: L[os.path.relpath(os.path.join(d,f),Q)].add(i)
with tempfile.TemporaryDirectory() as T:
    for f in sorted(L):
        open(T+"/c.toml","w").write(f'[cosmic-ray]\nmodule-path = "{Q}/{f}"\ntimeout = 10.0\nexcluded-modules = []\ntest-command = "true"\n[cosmic-ray.distributor]\nname = "local"\n')
        db=T+"/s.sqlite"; os.path.exists(db) and os.remove(db); subprocess.run([CR,"init",T+"/c.toml",db],check=True,capture_output=True)
        for o,n,a,ac,b in sqlite3.connect(db).execute("select operator_name,occurrence,start_pos_row,start_pos_col,end_pos_row from mutation_specs"):
            if b-a<=3 and any(a<=i<=b for i in L[f]): out.append(dict(tool="cosmic-ray",crate="",file=f,line=a,column=ac,function="",operator=o,mutant="",occurrence=n))
out.sort(key=lambda r:(r["tool"],r["file"],r["line"],r["column"],r["operator"],r["mutant"],r["occurrence"]))
for i,r in enumerate(out): r["id"]=f"B{i+1:03d}"
def w(n,r,k):
    with open(n,"w",newline="") as f: c=csv.DictWriter(f,k); c.writeheader(); c.writerows(r)
w("set_B_candidates.csv",out,["id"]+[k for k in out[0] if k!="id"])
print(collections.Counter(r["crate"] or "python" for r in out)); C=collections.Counter(r["file"] for r in out); print(len(C),"files")
json.dump(C,open("/tmp/bfiles.json","w"))
