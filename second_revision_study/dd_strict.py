"""Phase-strict equivalence check on decision diagrams (MQT Core package).

Let U act on n qubits and let T (operator V) act on m >= n wires with record (a, f). The check builds
    E = V (P placed on the wires a)^dagger
by alternating gates of T with inverted gates of P, so that E stays small when T is a faithful compilation. T meets the
strict contract iff E maps psi on wires a, with zeros elsewhere, to psi on wires f, with zeros elsewhere, for every psi.
This is tested on k Haar-random product states, whose overlap also gives the phase (Proposition 3 of the paper with U = I).
No permutation matrix is built and the stored global phases of both circuits are added to the result."""
import math, time
import numpy as np
from mqt.core import load
from mqt.core.dd import DDPackage
from qiskit import QuantumCircuit

class TooLarge(Exception): pass
def _plain(c, wires=None, m=None):
    r = QuantumCircuit(m or c.num_qubits); pos = wires or list(range(c.num_qubits))
    for i in c.data: r.append(i.operation, [pos[c.find_bit(q).index] for q in i.qubits])
    return r
def _ops(c):
    q = load(c); return q, [o for o in q if o.name.strip() not in ("barr", "barrier")]
def product_dd(p, vecs):
    v = None
    for w, s in enumerate(vecs):                      # wire 0 is the lowest level
        x = p.from_vector(np.asarray(s, dtype=complex))
        v = x if v is None else p.vector_kronecker(x, v, w, True)
    return v
def check(P, T, k=2, seed=0, tol=1e-9, phase_tol=1e-7, max_nodes=200000, timeout=60.0, info=False):
    n, m = P.num_qubits, T.num_qubits; L = T.layout
    a = list(L.initial_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    f = list(L.final_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    if len(a) != n or len(f) != n or len(set(a)) != n or len(set(f)) != n: return ("record", None) if not info else ("record", None, {})
    t0 = time.perf_counter(); p = DDPackage(m)
    qt, gt = _ops(_plain(T)); qp, gp = _ops(_plain(P, a, m))
    phase = float(T.global_phase) - float(P.global_phase)
    E = p.identity(); p.inc_ref_mat(E); peak = 1; i = j = 0; nt, np_ = len(gt), len(gp)
    def mul(x, y):
        nonlocal E, peak
        r = p.matrix_multiply(x, y); p.inc_ref_mat(r); p.dec_ref_mat(E); E = r; p.garbage_collect()
    while i < nt or j < np_:
        if i < nt and (j >= np_ or i * np_ <= j * nt): mul(p.from_operation(gt[i]), E); i += 1
        else: mul(E, p.from_operation(gp[j], invert=True)); j += 1
        if (i + j) % 8 == 0:
            s = E.size(); peak = max(peak, s)
            if s > max_nodes: raise TooLarge(f"{s} nodes")
            if time.perf_counter() - t0 > timeout: raise TimeoutError
    peak = max(peak, E.size()); rng = np.random.default_rng(seed); ph = []; st = {"peak": peak}
    for _ in range(k):
        z = rng.normal(size=(n, 2)) + 1j * rng.normal(size=(n, 2)); z /= np.linalg.norm(z, axis=1, keepdims=True)
        s0 = [np.array([1, 0])] * m; s1 = list(s0)
        for q in range(n): s0[a[q]] = z[q]; s1[f[q]] = z[q]
        x = product_dd(p, s0); y = product_dd(p, s1); o = complex(p.inner_product(y, p.matrix_vector_multiply(E, x)))
        if abs(abs(o) - 1) > tol: st["overlap"] = abs(o); return ("semantic_or_layout", None) if not info else ("semantic_or_layout", None, st)
        ph.append(o)
    d = float(np.angle(np.mean(ph) * np.exp(1j * phase)))
    if abs(np.angle(ph[0] * np.conj(ph[-1]))) > phase_tol: r = ("semantic_or_layout", d)
    else: r = ("phase", d) if abs(d) > phase_tol else ("accept", d)
    st["seconds"] = time.perf_counter() - t0
    return r if not info else (*r, st)
