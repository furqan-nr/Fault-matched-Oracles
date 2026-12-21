"""Summary restricted to the test file dedicated to each pass: the file that constructs the pass most often."""
import json, glob, os, re, pathlib, collections
R='/home/claude/results/round2/suite/'; T=pathlib.Path('/home/claude/lab/qkmain/test/python/transpiler'); txt={f.name:f.read_text() for f in T.glob('test_*.py')}
L=lambda d,k,q: json.load(open(f'{R}{d}/{k}.{q}.json')); F=lambda d,t:d.get(t,['failed'])[0]!='passed'; rows=[]
for f in sorted(glob.glob(R+'res/*.none.json')):
    k=os.path.basename(f)[:-10]; a=L('res',k,'none'); files={t.split('::')[0].split('/')[-1] for t in a}
    if not files: continue
    pf=max(sorted(files),key=lambda n:len(re.findall(rf'\b{k}\(',txt[n]))); p=L('res',k,'phase'); g=L('res',k,'gate'); an=L('res_strict',k,'none'); ap=L('res_strict',k,'phase')
    ok=[t for t,(o,h) in a.items() if o=='passed' and h and t.split('::')[0].endswith('/'+pf)]
    fn=lambda t:t.split('::')[-1]
    rows.append(dict(k=k,file=pf,n=len(ok),phase=sum(F(p,t) for t in ok),gate=sum(F(g,t) for t in ok),gate_only=sum(F(g,t) and not F(p,t) for t in ok),phase_only=sum(F(p,t) and not F(g,t) for t in ok),neither=sum(not F(p,t) and not F(g,t) for t in ok),strict=sum(F(ap,t) and not F(an,t) for t in ok),broken=sum(F(an,t) for t in ok),go_fixed=sum(F(g,t) and not F(p,t) and F(ap,t) and not F(an,t) for t in ok)))
json.dump(rows,open(R+'summary_primary.json','w'),indent=0); S=[x for x in rows if x['k']!='SubstitutePi4Rotations' and x['n']]
tot=lambda s:{q:sum(x[q] for x in s) for q in('n','phase','gate','gate_only','phase_only','neither','strict','broken','go_fixed')}
print(len(rows),len(S),tot(S)); big=[x for x in S if x['n']>=10]; print(len(big),'passes >=10; below half phase:',[x['k'] for x in big if x['phase']<x['n']/2])
for x in sorted(big,key=lambda x:-x['gate_only']): print(x['k'],x['file'],x['n'],'phase',x['phase'],'gate',x['gate'],'go',x['gate_only'],'fixed by strict',x['go_fixed'],'neither',x['neither'],'broken',x['broken'])
print('small',[(x['k'],x['n'],x['phase'],x['gate']) for x in S if x['n']<10]); print([x['k'] for x in rows if x['n'] and x['phase']==0],[x['k'] for x in rows if x['n']==0])
