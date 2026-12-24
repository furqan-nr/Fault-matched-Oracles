"""Set A, second look: commits of the window that screen_setA.py does not list, that repair something and
  N  whose message speaks of a phase without the word 'global', or
  S  whose source (not test) lines change a statement about a global phase.  usage: screen_setA_second.py <clones> """
import subprocess,re,json,sys
from screen_cfg import CFG,P
R=sys.argv[1]; seen={d["commit"] for d in json.load(open("screen.json"))["hits"]}; out=[]
F=re.compile(r"\bfix|\bbug|incorrect|wrong|unwanted|spurious|\bcorrect(ness|s|ed|ly)?\b",re.I)
for k,c in CFG.items():
    g=lambda *a:subprocess.run(["git","-C",f"{R}/{k}",*a],capture_output=True,text=True,errors="replace",check=True).stdout
    rng=[f"{c['start']}..HEAD"] if c["start"] else ["--since=2025-03-31T00:00:00Z","HEAD"]
    for h in g("log","--first-parent","--format=%H",*rng).split():
        if h in seen: continue
        m=g("show","-s","--format=%s%n%b",h)
        if not F.search(m.replace("If you've fixed a bug or added code","")): continue
        N=[l for l in m.split("\n") if re.search(r"\bphases?\b",l,re.I)]; f="";S=[]
        for l in g("diff-tree","-p","-m","--first-parent","-U0","-r",h).splitlines():
            if l.startswith("diff --git"): f=l.split(" b/")[-1]
            elif l[:1] in "+-" and l[:3] not in("+++","---") and re.search(c["src"],f) and not re.search(c["test"],f) and P.search(l) and not re.search(r"^[+-]\s*(//|#|\*)",l): S.append(f.split("/")[-1]+": "+l.strip())
        if N or S: out.append(dict(tool=k,commit=h,date=g("show","-s","--format=%cs",h).strip(),subject=m.split("\n")[0],by=("N" if N else "")+("S" if S else ""),message=N[:6],source=S[:12]))
json.dump(out,open("screen_second.json","w"),indent=1)
for d in out: print(d["tool"][:6],d["date"],d["by"],d["subject"][:90],"||"," | ".join(x[:110] for x in (d["message"][:2]+d["source"][:2])))
