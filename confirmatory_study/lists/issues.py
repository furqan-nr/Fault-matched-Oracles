"""Set A, fourth source: issues of the four trackers whose text has "global phase", updated in the window. Writes issues.json."""
import json,urllib.request,urllib.parse,time
out=[]
for r in ("Qiskit/qiskit","quantinuum/tket","quantumlib/Cirq","PennyLaneAI/pennylane"):
    for q in ('"global phase" type:issue','"wrong phase" type:issue','"incorrect phase" type:issue'):
        for p in range(1,6):
            u="https://api.github.com/search/issues?"+urllib.parse.urlencode(dict(q=f"repo:{r} {q} updated:>=2025-03-18",per_page=100,page=p))
            try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"x","Accept":"application/vnd.github+json"}),timeout=40))
            except Exception as e: print(r,q,p,e, getattr(e,'read',lambda:b'')()[:200]); break
            out+=[dict(repo=r,n=i["number"],title=i["title"],state=i["state"],reason=i.get("state_reason"),created=i["created_at"][:10],closed=(i["closed_at"] or "")[:10]) for i in d["items"]]; time.sleep(7)
            if len(d["items"])<100: break
u={(i["repo"],i["n"]):i for i in out}; json.dump(list(u.values()),open("issues.json","w"),indent=1)
for i in u.values(): print(i["repo"].split("/")[1],i["n"],i["created"],i["state"],i["reason"],i["closed"],i["title"][:95])
