"""What do the upstream tests check that notice a gate fault but not a phase fault, even with strict operator comparison?"""
import json, ast, re, collections, pathlib
R='/home/claude/results/round2/suite/'; T=pathlib.Path('/home/claude/lab/qkmain/test/python/transpiler')
src={}
for f in T.glob('test_*.py'):
    s=f.read_text()
    for n in ast.walk(ast.parse(s)):
        if isinstance(n,ast.FunctionDef) and n.name.startswith('test'): src[(f.name,n.name)]=ast.get_source_segment(s,n)
L=lambda d,k,q: json.load(open(f'{R}{d}/{k}.{q}.json')); F=lambda d,t:d.get(t,['failed'])[0]!='passed'
tot=collections.Counter(); ex={}
for k in('ConsolidateBlocks','UnitarySynthesis','Optimize1qGatesDecomposition'):
    a=L('res',k,'none'); p=L('res',k,'phase'); g=L('res',k,'gate'); ap=L('res_strict',k,'phase'); c=collections.Counter()
    for t in a:
        if a[t][0]!='passed' or not a[t][1] or F(p,t) or not F(g,t): continue
        fn=t.split('::')[0].split('/')[-1]; nm=t.split('::')[-1].split('[')[0]
        s=src.get((fn,nm)) or next((v for (a_,b_),v in src.items() if a_==fn and nm.startswith(b_)),'')
        if F(ap,t): q='operator comparison up to phase'
        elif re.search(r'Operator\(|to_matrix|equiv|Statevector',s): q='operator or matrix of part of the output'
        elif re.search(r'count_ops|\.size\(|depth\(|len\(|op_names|\.name|assertIn|_gates',s): q='gate counts or names only'
        else: q='other'
        c[q]+=1; ex.setdefault((k,q),[]).append((fn,nm))
    print(k,dict(c)); tot.update(c)
print(dict(tot)); json.dump({'|'.join(k):v for k,v in ex.items()},open(R+'why.json','w'),indent=0)
import random; random.seed(1)
for k,v in ex.items():
    if 'part' in k[1] or k[1]=='other':
        for f,n in random.sample(sorted(set(v)),min(2,len(set(v)))):
            s=src.get((f,n)) or next((x for (a_,b_),x in src.items() if a_==f and n.startswith(b_)),''); print('=====',k,f,n); print('\n'.join(l for l in s.split('\n') if re.search('assert|Operator|equiv|matrix|result|dag',l))[:700])
