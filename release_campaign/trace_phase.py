"""Which pass changes the phase of the reduced circuit? Phase is tracked up to output wire relabelling."""
import sys, itertools, math
from campaign_defs import *
from qiskit.converters import dag_to_circuit
m = QuantumCircuit(3); m.ecr(1, 0); m.sdg(0); m.s(0); m.swap(2, 0); m.crx(math.pi / 2, 2, 1); m.cy(1, 2)
U = Operator(m).data; x = np.arange(8); log = []
def wires(p): return sum(((x >> i) & 1) << p[i] for i in range(3))
def cb(**kw):
    V = Operator(dag_to_circuit(kw["dag"])).data; r = None
    for p in itertools.permutations(range(3)):
        z = np.vdot(U, V[wires(p), :]) / 8
        if abs(abs(z) - 1) < 1e-8: r = (p, round(float(np.angle(z)), 6))
    log.append((type(kw["pass_"]).__name__, r))
T = transpile(m, basis_gates=BASES["cx"], optimization_level=2, seed_transpiler=7, callback=cb)
prev = None
for n, r in log:
    if r != prev: print(n, r); prev = r
print(qiskit.__version__, probe(m, T), c_out(m, T), c_qcec(m, T))
