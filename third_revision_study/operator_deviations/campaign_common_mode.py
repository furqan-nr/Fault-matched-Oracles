"""Are the inputs of both campaigns affected by the wrong library definitions? Compare qiskit Operator with indep.py on every input circuit."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import os,sys,warnings; warnings.filterwarnings("ignore"); os.environ["FMO_SRC"]=ROOT+"/src"; sys.argv=sys.argv[:1]
sys.path[:0]=[ROOT+"/second_revision_study",ROOT+"/release_campaign"]
import numpy as np, qiskit
from campaign_defs import CIRC; from indep import of_circuit; from qiskit.quantum_info import Operator
m=max(float(abs(of_circuit(c)-Operator(c).data).max()) for _,c in CIRC); print(qiskit.__version__,"campaign",len(CIRC),"max entry difference",m)
