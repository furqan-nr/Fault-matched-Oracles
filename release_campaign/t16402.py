"""Reduced form of the campaign circuit rand11 in CommutativeCancellation."""
from campaign_defs import *
c = dict(CIRC)["rand11"]; run1 = lambda q: PassManager([passes.CommutativeCancellation()]).run(q)
def bad(q): 
    T = run1(q); return c_out(q, T) == "accept" and probe(q, T)[0] == "phase"
g = list(c.data)
def mk(g):
    R = c.copy_empty_like()
    for i in g: R.append(i.operation, i.qubits, i.clbits)
    return R
if bad(c):
    ch = True
    while ch:
        ch = False
        for k in range(len(g)):
            h = g[:k] + g[k + 1:]
            if bad(mk(h)): g = h; ch = True; break
    print(qiskit.__version__, [(i.operation.name, [float(p) for p in i.operation.params], [c.find_bit(q).index for q in i.qubits]) for i in g])
else: print(qiskit.__version__, "accept")
q = QuantumCircuit(1); q.p(math.pi, 0); q.p(math.pi, 0); T = run1(q); print("  p(pi)p(pi):", probe(q, T), dict(T.count_ops()))
