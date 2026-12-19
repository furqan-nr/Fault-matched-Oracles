import json,glob,collections,math
from pathlib import Path
rows=[]
for f in sorted(glob.glob('results/v2/account*/campaign/*/campaign.jsonl')):
    for l in open(f): rows.append(json.loads(l))
def vk(v): return tuple(int(x) for x in v.split('.'))
rels=sorted({r['qiskit'] for r in rows},key=vk)
print('rows',len(rows),'releases',len(rels))
print(f"{'rel':7s} ok  C01 C02 C03 C04 C05 C05p C06 C07 C09 det dcomm  phaseθ-set")
for v in rels:
    rs=[r for r in rows if r['qiskit']==v]
    ok=[r for r in rs if r['status']=='ok']
    c=lambda k:sum(r.get(k)=='flag' for r in ok)
    ths=collections.Counter(round(abs(r['theta_frob']),3) for r in ok if r.get('C03')=='flag')
    print(f"{v:7s} {len(ok):4d} {c('C01'):3d} {c('C02'):3d} {c('C03'):3d} {c('C04'):3d} {c('C05'):3d} {c('C05p'):4d} {c('C06'):3d} {c('C07'):3d} {c('C09'):3d} {c('det_raw'):3d} {c('det_comm'):3d}  {dict(ths)} st={dict(collections.Counter(r['status'] for r in rs if r['status']!='ok'))}")
json.dump(rows[:0],open('/dev/null','w'))
