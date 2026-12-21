import sys, json, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from replay_run import run, VERS
from concurrent.futures import ThreadPoolExecutor
O=os.path.dirname(os.path.abspath(__file__))+'/'
r=run('2.4.2','cost.py',[],timeout=3000); json.dump(r,open(O+'cost_2.4.2.json','w'),indent=0); print('cost',len(r),flush=True)
r=run('2.6.3','mutants.py',[]); json.dump(r,open(O+'mutants_2.6.3.json','w'),indent=0); print('mut',len(r),flush=True)
r=[run(v,'attribute.py',[]) for v in ('2.1.2','2.4.2','2.5.2')]; json.dump(r,open(O+'attribution.json','w'),indent=0); print(r,flush=True)
DET="14603,14919,15024,14956,16201,16215,15943"; ND="16237,14730,15040,14763"
with ThreadPoolExecutor(2) as ex:
    A=list(ex.map(lambda v:run(v,"replay_probe.py",[DET]),VERS)); B=list(ex.map(lambda j:run(*j),[(v,"replay_probe.py",[ND],h) for v in VERS for h in ("0","1","2","7","13")]))
json.dump({"deterministic":A,"repeated":B},open(O+'replay_releases.json','w'),indent=1)
print('replay done',[a for a in A+B if 'fatal' in a][:1])
