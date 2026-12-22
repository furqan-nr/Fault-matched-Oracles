"""Verdict functions compared in the study. The four matched oracles are imported UNCHANGED from
release v1.2.1 (src/cart/oracles); the other functions are established checks used as comparators.
Every verdict is one of: 'accept', 'reject', 'n/a' (with a reason)."""
import os, sys, math, warnings
warnings.filterwarnings("ignore")
import numpy as np
sys.path.insert(0, os.environ["FMO_SRC"])
from qiskit.quantum_info import Operator, Statevector
from cart.oracles.semantic import check_semantic
from cart.oracles.contract_differ import check_contracts
from cart.oracles.metamorphic import check_permutation_consistency
from cart.oracles.global_phase import check_global_phase

def _v(b): return "n/a" if b is None else ("accept" if b else "reject")

def c_out(P, T):          # output equivalence modulo global phase (baseline of the original study)
    return _v(check_semantic(P, T).equivalent)

def c_dist(P, T):         # computational-basis output distribution on |0..0>, read through the recorded final layout
    n = P.num_qubits
    if T.num_qubits != n: return "n/a"
    p = np.abs(Statevector(P).data) ** 2
    q = np.abs(Statevector(T).data) ** 2
    f = T.layout.final_index_layout() if T.layout is not None else list(range(n))
    idx = np.arange(2 ** n); new = np.zeros_like(idx)
    for i in range(n): new |= ((idx >> f[i]) & 1) << i
    r = np.zeros_like(q); r[new] = q
    return _v(0.5 * np.abs(p - r).sum() < 1e-9)

def c_exact(P, T):        # phase-sensitive operator equality
    if T.num_qubits != P.num_qubits: return "n/a"
    return _v(bool(np.allclose(Operator(P).data, Operator.from_circuit(T).data, atol=1e-8)))

def c_qcec(P, T):         # MQT QCEC, decision-diagram alternating checker; returns the tool's own criterion
    from mqt import qcec
    r = qcec.verify(P, T, run_alternating_checker=True, run_construction_checker=False,
                    run_simulation_checker=False, run_zx_checker=False, timeout=60.0)
    return str(r.equivalence).split(".")[-1]

def c_contract(P, T): return _v(len(check_contracts(P, T)) == 0)
def c_mr1(P, T): return _v(check_permutation_consistency(P, T).holds)
def c_phase(P, T):
    r = check_global_phase(P, T); return _v(r.equivalent), r.global_phase_delta

def all_verdicts(P, T, qcec=True):
    out = {}
    for name, f in (("output_equiv", c_out), ("distribution", c_dist), ("exact_operator", c_exact),
                    ("contract", c_contract), ("mr1", c_mr1), ("qcec", c_qcec if qcec else None)):
        if f is None: continue
        try: out[name] = f(P, T)
        except Exception as e: out[name] = f"error:{type(e).__name__}:{str(e)[:80]}"
    try: out["phase_tracker"], out["phase_delta"] = c_phase(P, T)
    except Exception as e: out["phase_tracker"] = f"error:{type(e).__name__}"; out["phase_delta"] = None
    return out

# ------------------------------------------------------------------ added in this study
import itertools, time as _t
from qiskit import QuantumCircuit as _QC

def c_perm(P, T):
    """Record-free output equivalence: equal up to phase AND some relabelling of the output wires.
    The recorded initial layout is used for the inputs, the recorded final layout is not read."""
    n = P.num_qubits
    if T.num_qubits != n or n > 6: return "n/a"
    U = Operator(P).data; V = Operator(T).data
    a = T.layout.initial_index_layout() if T.layout is not None else list(range(n))
    idx = np.arange(2 ** n)
    def wires(p):                       # index map: logical basis state -> state with logical i on wire p[i]
        w = np.zeros_like(idx)
        for i in range(n): w |= ((idx >> i) & 1) << p[i]
        return w
    V = V[:, wires(a)]
    rng = np.random.default_rng(0); x = rng.normal(size=2 ** n) + 1j * rng.normal(size=2 ** n); x /= np.linalg.norm(x)
    u, v = U @ x, V @ x
    for p in itertools.permutations(range(n)):
        w = wires(p)
        if abs(abs(np.vdot(u, v[w])) - 1) < 1e-9 and abs(abs(np.vdot(U, V[w, :])) / 2 ** n - 1) < 1e-9: return "accept"
    return "reject"

def probe(P, T, k=2, seed=0, mag_tol=1e-9, phase_tol=1e-7, return_info=False):
    """Layout-and-phase probe oracle (proposed here). k Haar-random PRODUCT states are sent through P and
    through T, entering at initial_index_layout and leaving at final_index_layout, ancillas in |0>.
    Verdicts: 'semantic_or_layout' if an overlap magnitude differs from 1, 'phase' if only the phase differs."""
    n, m = P.num_qubits, T.num_qubits
    if m > 24: return ("n/a", None)
    L = T.layout
    a = list(L.initial_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    f = list(L.final_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    if len(a) != n or len(f) != n or len(set(a)) != n or len(set(f)) != n: return ("contract", None)
    rng = np.random.default_rng(seed); phis = []
    for _ in range(k):
        q = rng.normal(size=(n, 4)); q /= np.linalg.norm(q, axis=1, keepdims=True)
        s = [np.array([z[0] + 1j * z[1], z[2] + 1j * z[3]]) for z in q]
        psi = np.ones(1, complex)
        for i in range(n): psi = np.kron(s[i], psi)            # little endian
        phys = [np.array([1, 0], complex)] * m
        for i in range(n): phys[a[i]] = s[i]
        chi = np.ones(1, complex)
        for w in range(m): chi = np.kron(phys[w], chi)
        u = Statevector(psi).evolve(P).data; v = Statevector(chi).evolve(T).data
        x = np.arange(2 ** n); w = np.zeros_like(x)
        for i in range(n): w |= ((x >> i) & 1) << f[i]
        ov = np.vdot(u, v[w])                                   # ancilla wires projected on |0>
        if abs(abs(ov) - 1) > mag_tol: return ("semantic_or_layout", float(abs(ov)))
        phis.append(np.angle(ov))
    d = float(np.angle(np.mean(np.exp(1j * np.array(phis)))))
    if max(abs(np.angle(np.exp(1j * (np.array(phis) - phis[0]))))) > phase_tol: return ("semantic_or_layout", d)
    return ("phase", d) if abs(d) > phase_tol else ("accept", d)

def phase_frobenius(P, T, tol=1e-9):
    """Phase from the Frobenius inner product, O(4^n) after the operators are built."""
    U = Operator(P).data; V = Operator.from_circuit(T).data
    z = np.vdot(U, V) / U.shape[0]
    return None if abs(abs(z) - 1) > tol else float(np.angle(z))

def dag_hash(c):
    """Order-independent hash: equal iff the two circuits have the same gates in the same dependency order."""
    import hashlib
    last = {}; ids = []
    for ins in c.data:
        w = [c.find_bit(q).index for q in ins.qubits] + [("c", c.find_bit(q).index) for q in ins.clbits]
        h = hashlib.sha1(repr((ins.operation.name, [repr(p) for p in ins.operation.params], w, [last.get(x) for x in w])).encode()).hexdigest()
        for x in w: last[x] = h
        ids.append(h)
    return hashlib.sha1(repr(sorted(ids)).encode()).hexdigest()[:12]

_base_all = all_verdicts
def all_verdicts(P, T, qcec=True):
    out = _base_all(P, T, qcec)
    for name, f in (("perm_search", c_perm), ("probe", lambda p, t: probe(p, t)[0])):
        try: out[name] = f(P, T)
        except Exception as e: out[name] = f"error:{type(e).__name__}:{str(e)[:80]}"
    return out
__all__ = [k for k in globals() if not k.startswith("__")]

# Revision of 22 Dec 2026: replaces the probe above by the approved default (probe_v3.py)
import probe_v3 as _p3
def probe(P, T, **k): return _p3.probe(P, T)
def c_qcec(*a, **k): return "skipped"
