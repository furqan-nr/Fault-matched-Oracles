import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys; sys.path.insert(0,ROOT+"/second_revision_study")
import re,qiskit,inspect; s=open(ROOT+"/second_revision_study/faults.py").read()
g={}; exec(s.split("if __name__")[0] if "if __name__" in s else s[:s.index("def ",s.index("OptimizeSwapBeforeMeasure()(c)")+10)] ,g)
k=[n for n,f in g.items() if inspect.isfunction(f) and getattr(f,"__module__","")!="qiskit" and "OptimizeSwapBeforeMeasure" in (f.__code__.co_names+f.__code__.co_consts if 0 else f.__code__.co_names)]
for n in k: print(qiskit.__version__,n,"faulty:",g[n]())
