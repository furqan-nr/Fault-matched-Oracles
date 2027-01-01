"""Loads QuteFuzz programs and the comparison programs. No pass or oracle of the tool is changed; passes that Qiskit 2.x removed are dropped from its list."""
import os,re,sys,random,types,warnings,tarfile; warnings.filterwarnings("ignore")
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.environ.get("FMO_ROOT") or os.path.abspath(os.path.join(H,"../.."))
sys.path[:0]=[ROOT+"/second_revision_study",ROOT+"/third_revision_study/probe",ROOT+"/third_revision_study/strict_check"]
import qiskit.transpiler.passes as QP
src=open(H+"/tool/qiskit_helpers_original.py").read()
gone=sorted(n for n in set(re.findall(r'"(\w+)" *: *\1\(',src)) if not hasattr(QP,n))
for n in gone: src=re.sub(rf'"{n}" *: *{n}\([^)]*\),?',"",src)
h=types.ModuleType("qiskit_helpers"); exec(compile(src,"qiskit_helpers","exec"),h.__dict__)
_t=None
def text(i):
    global _t
    if _t is None: tar=tarfile.open(H+"/qutefuzz_programs.tar.gz"); _t={m.name:tar.extractfile(m).read().decode() for m in tar.getmembers() if m.name.endswith(".py")}
    return _t[f"quantum_circuits/circuit{i}.py"]
def last(t):
    l=t.strip().split("\n")[-1]; g=re.findall(r'"([^"]*)"',l)
    return ("sim",None) if l.startswith("run_on_sim") else ("route",None) if l.startswith("run_routing") else ("passks",g[1]) if l.startswith("run_pass") else ("passsv",g[0])
def static(t): return not re.search(r"\.(if_test|switch|while_loop|for_loop|measure|reset|if_else)\(",t)
def fuzz(i):
    t=text(i); b=t[:t.index("print(Path(__file__)")]; b="\n".join(l for l in b.split("\n") if "helpers" not in l); g={}; exec(b,g); c=g["main_circ"]
    return c
from gen import make,FAM
FAMS=[f for f in FAM if f not in("dyn","param")]
def own(k):
    """k-th comparison circuit: families in turn, seeds from 5000 on, first one with two or more qubits"""
    fam=FAMS[k%len(FAMS)]; s=5000+100*k
    while True:
        try: c=make(fam,s)
        except Exception: c=None
        if c is not None and c.num_qubits>1: return c,f"{fam}/{s}"
        s+=1
