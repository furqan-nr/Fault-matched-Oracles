"""Every pipeline finding under qubits_initially_zero True and False; ancilla example for Operator.from_circuit and the probe."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import os,sys,warnings,json,math; warnings.filterwarnings("ignore"); os.environ["FMO_SRC"]=ROOT+"/src"; sys.path.insert(0,ROOT+"/release_campaign")
sys.argv=[sys.argv[0]]
from campaign_defs import *
import qiskit
res={}
for z in(True,False):
    hit=set(); bases=set()
    for nm,c in CIRC:
        for b,bg in BASES.items():
            for o in(2,3):
                try: T=transpile(c,basis_gates=bg,optimization_level=o,seed_transpiler=7,qubits_initially_zero=z)
                except Exception as e: continue
                v=probe(c,T)
                if v[0]=="phase": hit.add((nm,round(abs(v[1]),4)))
                elif v[0]!="accept": hit.add((nm,v[0]))
    res[z]=sorted(hit)
print(qiskit.__version__,"zero=True",res[True],"zero=False",res[False],"same" if res[True]==res[False] else "DIFFERENT")
