import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kaggle"))
import fmo2, sys, json, hashlib, multiprocessing as mp, collections
def gates(t): return hashlib.sha1(json.dumps(fmo2._instr_tokens(t)).encode()).hexdigest()[:10]
def job(c):
    fam,n,topo,opt,seed=c
    qc=fmo2.build(fam,n,seed); out=[]
    for i in range(3):
        t=fmo2.compile_one(qc,topo,opt,seed,n); L=fmo2.layout_lists(t)
        out.append((gates(t), str(L['initial_f']), str(L['final_f']), str(L['initial']), str(L['final']), round(float(t.global_phase),9)))
    s=lambda k: len({o[k] for o in out})
    if s(3)==1 and s(4)==1 and s(0)==1: cls='stable'
    elif s(0)==1 and s(1)==1 and s(2)==1: cls='ancilla_labels_only'
    elif s(0)>1: cls='gates_differ'
    else: cls='virtual_map_differs'
    return c, cls
if __name__=='__main__':
    grid=[(f,n,t,o,s) for f in fmo2.FAMILIES for n in [3,4,5,6,8] for t in ['line','ring','grid'] for o in [0,1,2,3] for s in [0,1,2,3]]
    with mp.Pool(2) as p: res=p.map(job,grid,chunksize=8)
    C=collections.Counter(c for _,c in res); print(sys.argv[1], dict(C))
    print(' gates_differ by opt/topo', collections.Counter((k[3],k[2]) for k,c in res if c=='gates_differ').most_common(12))
    json.dump([[k,c] for k,c in res],open(f'det_detail_{sys.argv[1]}.json','w'))
