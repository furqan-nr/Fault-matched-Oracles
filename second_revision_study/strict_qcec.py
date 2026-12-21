"""Phase materialisation: e^{i phi} I = P(phi) X P(phi) X on any one wire. Writing the stored phases as gates turns a checker
that distinguishes exact equality from equality up to phase, but skips stored phases, into a phase-strict one.
Phases also sit in the definitions of composite gates. Such gates are expanded, and all phases are collected into one."""
import math
from qiskit import QuantumCircuit
KEEP = {"id", "x", "y", "z", "h", "s", "sdg", "t", "tdg", "sx", "sxdg", "p", "u1", "u2", "u3", "u", "rx", "ry", "rz", "cx", "cz", "cp", "swap", "ecr", "rzz", "rxx", "ryy", "rzx", "measure", "reset", "barrier"}
def expand(c, out, qs):
    """Append the gates of c to out on wires qs; return the sum of all phases met on the way."""
    t = float(c.global_phase); pos = dict(zip(c.qubits, qs))
    for i in c.data:
        op, w = i.operation, [pos[q] for q in i.qubits]
        if op.name == "global_phase": t += float(op.params[0])
        elif op.name in KEEP: out.append(op, w, [out.clbits[c.find_bit(b).index] for b in i.clbits])
        else: t += expand(op.definition, out, w)
    return t
def materialise(c):
    r = QuantumCircuit(c.num_qubits, c.num_clbits); t = expand(c, r, list(range(c.num_qubits))); L = c.layout
    w = L.initial_index_layout(filter_ancillas=True)[0] if L is not None else 0        # a wire that carries a program qubit
    q = c.copy_empty_like(); q.global_phase = 0
    if abs(math.remainder(t, 2*math.pi)) > 1e-12: q.p(t, w); q.x(w); q.p(t, w); q.x(w)
    for i in r.data: q.append(i.operation, [q.qubits[r.find_bit(b).index] for b in i.qubits], [q.clbits[r.find_bit(b).index] for b in i.clbits])
    q._layout = c._layout; return q
def qc(P, T, timeout=60., zx=False):
    from mqt import qcec
    return str(qcec.verify(P, T, run_alternating_checker=True, run_construction_checker=False, run_simulation_checker=False, run_zx_checker=zx, timeout=timeout).equivalence).split(".")[-1]
def strict(P, T, **k):
    v = qc(materialise(P), materialise(T), **k)
    return {"equivalent": "accept", "equivalent_up_to_global_phase": "phase", "not_equivalent": "semantic_or_layout"}.get(v, v)
