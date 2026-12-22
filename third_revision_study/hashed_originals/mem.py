import sys,resource,random,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"/home/claude/repo/second_revision_study"); fam,n,mode=sys.argv[1],int(sys.argv[2]),sys.argv[3]
exec(open("/home/claude/repo/second_revision_study/scale.py").read().split("out = []; F")[0].replace('sys.path.insert(0, ".")','0'))
from mqt import qcec
P=globals()[fam](n,random.Random(f"{fam}{n}0")); T=transpile(P,coupling_map=CouplingMap.from_line(n),basis_gates=["rz","sx","x","cx"],optimization_level=2,seed_transpiler=0)
r=None if mode=="none" else (qc if mode=="plain" else strict)(P,T,timeout=20.)
print(fam,n,mode,r,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
