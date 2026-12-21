import json,collections,sys,re
R=[json.loads(l) for f in sys.argv[2:] for l in open(f)]
def n(d): d=re.sub(r"[\d.]+|\{.*","#",str(d)); return "untranslatable" if "Unable to translate" in d else "direction" if "if the direction was" in d else d[:int(sys.argv[1])]
K=lambda r:(str(r.get('c')) if isinstance(r.get('c'),str) else 'pipe',r['v'],n(r.get('d',r.get('e'))) if r['v'] in('error','gen_error') else '')
c=collections.Counter(map(K,R)); ex={}
for r in R: ex.setdefault(K(r),(r['fam'],r['s'],r.get('d') if r['v'] not in('error','gen_error') else '',r['c'] if not isinstance(r.get('c'),str) else ''))
for k,m in sorted(c.items(),key=lambda t:(t[0][1],t[0][0])): print(m,*k,*ex[k])
