"""Runs the acceptance rule of Qiskit's own adder test (uniform superposition, output probabilities) and an input-by-input check."""
import qiskit, numpy as np, random, math
from qiskit import QuantumCircuit; from qiskit.quantum_info import Statevector; from qiskit.synthesis import adder_ripple_v95, adder_ripple_c04
def upstream(A, n):
    c = QuantumCircuit(*A.qregs); c.h(range(2*n)); c.compose(A, inplace=True); p = Statevector(c).probabilities(); q = np.zeros_like(p)
    for x in range(2**n):
        for y in range(2**n): q[int("0"*c.num_ancillas + bin((x+y) % 2**n)[2:].zfill(n+1) + bin(x)[2:].zfill(n), 2)] += 1/4**n
    return np.allclose(p, q)
def exact(A, n):
    bad = 0
    for a in range(2**n):
        for b in range(2**n):
            c = QuantumCircuit(A.num_qubits); [c.x(i) for i in range(n) if a >> i & 1]; [c.x(n+i) for i in range(n) if b >> i & 1]; c.compose(A, inplace=True)
            bad += abs(Statevector(c).data[a | ((a+b) % 2**n) << n])**2 < .5
    return bad
print(qiskit.__version__)
for n in (2, 3, 4, 5):
    for nm, A in (("ripple_v95", adder_ripple_v95(n, "fixed")), ("ripple_c04", adder_ripple_c04(n, "fixed"))):
        print(n, nm, "upstream rule passes:", upstream(A, n), "| wrong sums:", exact(A, n), "of", 4**n)
    D = adder_ripple_v95(n, "fixed"); E_ = QuantumCircuit(*D.qregs); print(n, "EMPTY circuit", "upstream rule passes:", upstream(E_, n), "| wrong sums:", exact(E_, n), "of", 4**n)
