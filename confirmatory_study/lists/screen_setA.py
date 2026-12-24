"""Set A, mechanical screen (registered rule: every merged fix whose description or test changes the global phase).
Every first-parent commit of the window that changes source code and for which
  D  subject, message or added release-note/changelog line names a global phase, or
  T  an added or removed line of a test file does,
and F  subject, message or added note contains a word for a repair.  Writes screen.json.   usage: screen_setA.py <folder with the four clones>"""
import subprocess,re,json,sys
from screen_cfg import CFG,P
R=sys.argv[1]; F=re.compile(r"\bfix|\bbug|incorrect|wrong|\bcorrect(s|ed|ly)?\b|regression|\bpreserv|mismatch|missing|drop",re.I)
out=[]; C={}
for k,c in CFG.items():
    g=lambda *a:subprocess.run(["git","-C",f"{R}/{k}",*a],capture_output=True,text=True,errors="replace",check=True).stdout
    rng=[f"{c['start']}..HEAD"] if c["start"] else ["--since=2025-03-31T00:00:00Z","HEAD"]
    ids=g("log","--first-parent","--format=%H",*rng).split(); n=0
    for h in ids:
        meta=g("show","-s","--format=%cs%x00%s%x00%b",h).split("\0"); d=g("diff-tree","-p","-m","--first-parent","-U0","-r",h); f=None; note=[];test=[];src=[]
        for l in d.splitlines():
            if l.startswith("diff --git"): f=l.split(" b/")[-1]; t=bool(re.search(c["test"],f)); q=bool(re.search(c["note"],f)) and c["note"]!="^$"; 
            elif f and l[:1] in "+-" and l[:3] not in("+++","---"):
                if q and l[0]=="+": note.append(l[1:])
                elif t: test.append(l)
                elif re.search(c["src"],f) and not (src and src[-1]==f): src.append(f)
        desc="\n".join([meta[1],meta[2]]+note); D=bool(P.search(desc)); T=[l for l in test if P.search(l)]
        if src and (D or T) and F.search(desc): out.append(dict(tool=k,commit=h,date=meta[0],subject=meta[1],pr=(re.findall(r"#(\d+)\)",meta[1]) or ["?"])[-1],by=("D" if D else "")+("T" if T else ""),body=meta[2][:1500],note=[x.strip() for x in note if x.strip()][:20],src=sorted(set(src)),test_lines=T[:12])); n+=1
    C[k]=dict(head=g("rev-parse","HEAD").strip(),commits=len(ids),hits=n); print(k,C[k],flush=True)
json.dump(dict(counts=C,hits=out),open("screen.json","w"),indent=1)
