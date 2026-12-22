"""Circuit generator of the frozen campaign worker only (no oracle imports)."""
import pathlib, math, random
from qiskit import QuantumCircuit
_s = pathlib.Path(__file__).with_name("campaign_worker.py").read_text()
_b = _s[_s.index("PH = ["):_s.index("def cmap")]
exec(compile(_b, "campaign_worker.py", "exec"))
