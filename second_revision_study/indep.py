"""Simulator written for this study. It uses its own gate matrices and does not call qiskit.quantum_info.
Static circuits: random product inputs. Dynamic circuits: one unnormalised vector per measurement and reset history."""
import cmath, math
import numpy as np
from qiskit.circuit import ClassicalRegister, Clbit
I2 = np.eye(2, dtype=complex); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]]) / math.sqrt(2); e = lambda t: cmath.exp(1j * t)
def U(t, p, l, g=0.): return e(g)*np.array([[math.cos(t/2), -e(l)*math.sin(t/2)], [e(p)*math.sin(t/2), e(p+l)*math.cos(t/2)]])
def P(l): return np.diag([1, e(l)])
def rot(A, t): return math.cos(t/2)*np.eye(len(A)) - 1j*math.sin(t/2)*A
SX = np.array([[1+1j, 1-1j], [1-1j, 1+1j]])/2
def ctrl(M, k=1, state=None):                       # controls are the first (lowest) k bits, target bits above them
    d = len(M); N = d << k; s = (1 << k)-1 if state is None else state; R = np.eye(N, dtype=complex)
    ix = [(t << k) | s for t in range(d)]; R[np.ix_(ix, ix)] = M; return R
SWAP = np.eye(4)[[0, 2, 1, 3]].astype(complex); ISW = SWAP.copy(); ISW[1, 2] = ISW[2, 1] = 1j
def _ecr(): return np.array([[0, 1, 0, 1j], [1, 0, -1j, 0], [0, 1j, 0, 1], [-1j, 0, 1, 0]])/math.sqrt(2)
def xxyy(t, b):
    c, s = math.cos(t/2), math.sin(t/2); return np.array([[1, 0, 0, 0], [0, c, -1j*s*e(-b), 0], [0, -1j*s*e(b), c, 0], [0, 0, 0, 1]])
def xxmyy(t, b):
    c, s = math.cos(t/2), math.sin(t/2); return np.array([[c, 0, 0, -1j*s*e(-b)], [0, 1, 0, 0], [0, 0, 1, 0], [-1j*s*e(b), 0, 0, c]])
T0 = {"id": lambda: I2, "x": lambda: X, "y": lambda: Y, "z": lambda: Z, "h": lambda: H, "s": lambda: P(math.pi/2), "sdg": lambda: P(-math.pi/2),
      "t": lambda: P(math.pi/4), "tdg": lambda: P(-math.pi/4), "sx": lambda: SX, "sxdg": lambda: SX.conj().T, "u": U, "u3": U, "p": P, "u1": P,
      "u2": lambda p, l: U(math.pi/2, p, l), "rx": lambda t: rot(X, t), "ry": lambda t: rot(Y, t), "rz": lambda t: rot(Z, t),
      "r": lambda t, p: rot(math.cos(p)*X + math.sin(p)*Y, t), "swap": lambda: SWAP, "iswap": lambda: ISW, "ecr": _ecr,
      "dcx": lambda: np.array([[1, 0, 0, 0], [0, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 0]], complex),
      "rzz": lambda t: rot(np.kron(Z, Z), t), "rxx": lambda t: rot(np.kron(X, X), t), "ryy": lambda t: rot(np.kron(Y, Y), t),
      "rzx": lambda t: rot(np.kron(X, Z), t), "xx_plus_yy": xxyy, "xx_minus_yy": xxmyy}
SKIP = {"barrier", "delay", "snapshot"}
def matrix(op):
    """Matrix of an operation, or None if it has to be expanded through its definition."""
    if getattr(op, "modifiers", None) is not None and hasattr(op, "base_op"):
        M = matrix(op.base_op)
        if M is None: M = of_circuit(op.base_op.definition) if op.base_op.definition is not None else None
        for m in op.modifiers:
            k = type(m).__name__
            if k == "InverseModifier": M = M.conj().T
            elif k == "ControlModifier": M = ctrl(M, m.num_ctrl_qubits, m.ctrl_state)
            else:
                assert float(m.power).is_integer(); M = np.linalg.matrix_power(M, int(m.power))
        return M
    if hasattr(op, "base_gate") and hasattr(op, "ctrl_state"):
        if op.name.split("_o")[0] == "cu": return ctrl(U(*map(float, op.params)), op.num_ctrl_qubits, op.ctrl_state)
        B = matrix(op.base_gate)
        if B is None: B = of_circuit(op.base_gate.definition)
        return ctrl(B, op.num_ctrl_qubits, op.ctrl_state)
    if op.name == "unitary": return np.asarray(op.params[0], complex)
    if op.name == "clifford": return of_circuit(op.to_circuit())
    if op.name == "permutation":
        pat = list(op.params[0]); n = len(pat); M = np.zeros((2**n,)*2, complex)
        for x in range(2**n): M[sum(((x >> pat[i]) & 1) << i for i in range(n)), x] = 1
        return M
    if op.name in T0: return T0[op.name](*[float(p) for p in op.params])
    return None
def apply(psi, M, qs):                               # psi: (2**m, k), qs little endian
    m = int(math.log2(len(psi))); k = psi.shape[1]; q = len(qs); t = psi.reshape((2,)*m + (k,))
    ax = [m-1-w for w in reversed(qs)]; t = np.moveaxis(t, ax, range(q)); s = t.shape
    t = (M @ t.reshape(2**q, -1)).reshape(s); return np.moveaxis(t, range(q), ax).reshape(2**m, k)
def run_static(c, psi, qs=None):
    qs = list(range(c.num_qubits)) if qs is None else qs; psi = psi * e(float(c.global_phase)); pos = {q: w for q, w in zip(c.qubits, qs)}
    for ins in c.data:
        op, w = ins.operation, [pos[q] for q in ins.qubits]
        if op.name in SKIP: continue
        if op.name == "global_phase": psi = psi * e(float(op.params[0])); continue
        M = matrix(op)
        if M is not None: psi = apply(psi, M, w)
        else: psi = run_static(op.definition, psi, w)
    return psi
def of_circuit(c): return run_static(c, np.eye(2**c.num_qubits, dtype=complex))
# ---- dynamic circuits
def val(x, env, cb):
    k = type(x).__name__
    if isinstance(x, Clbit): return bool(cb[env[x]])
    if isinstance(x, ClassicalRegister): return sum(int(cb[env[b]]) << i for i, b in enumerate(x))
    if k == "Var": return val(x.var, env, cb)
    if k == "Value": return x.value
    if k == "Cast": return bool(val(x.operand, env, cb)) if type(x.type).__name__ == "Bool" else int(val(x.operand, env, cb))
    if k == "Unary":
        v = val(x.operand, env, cb)
        return (not v) if x.op.name == "LOGIC_NOT" or isinstance(v, bool) else (~v) & ((1 << x.type.width)-1)
    if k == "Binary":
        l, r = val(x.left, env, cb), val(x.right, env, cb); o = x.op.name
        return {"BIT_AND": lambda: l & r, "BIT_OR": lambda: l | r, "BIT_XOR": lambda: l ^ r, "LOGIC_AND": lambda: bool(l and r), "LOGIC_OR": lambda: bool(l or r),
                "EQUAL": lambda: l == r, "NOT_EQUAL": lambda: l != r, "LESS": lambda: l < r, "LESS_EQUAL": lambda: l <= r, "GREATER": lambda: l > r, "GREATER_EQUAL": lambda: l >= r}[o]()
    raise NotImplementedError(k)
def cond(c, env, cb):
    return val(c[0], env, cb) == c[1] if isinstance(c, tuple) else bool(val(c, env, cb))
def run_dyn(c, branches, qs, env, sig="go"):
    """branches: list of (classical bits tuple, vector, flag); flag None | 'break' | 'continue'."""
    pos = dict(zip(c.qubits, qs)); g = e(float(c.global_phase)); br = [(b, v*g if f is None else v, f) for b, v, f in branches]
    for ins in c.data:
        op = ins.operation; w = [pos[q] for q in ins.qubits]; n = op.name
        if n in SKIP: continue
        new = []
        M = None
        if n not in ("measure", "reset", "if_else", "for_loop", "while_loop", "switch_case", "box", "break_loop", "continue_loop", "global_phase"): M = matrix(op)
        for cb, v, f in br:
            if f is not None: new.append((cb, v, f)); continue
            if n == "global_phase": new.append((cb, v*e(float(op.params[0])), None))
            elif n in ("measure", "reset"):
                bit = (np.arange(len(v)) >> w[0]) & 1
                for o in (0, 1):
                    u = np.where((bit == o)[:, None], v, 0)
                    if np.vdot(u, u).real < 1e-13: continue
                    if n == "reset": new.append((cb, apply(u, X, w) if o else u, None))
                    else:
                        k = env[ins.clbits[0]]; new.append((cb[:k] + (o,) + cb[k+1:], u, None))
            elif n == "break_loop": new.append((cb, v, "break"))
            elif n == "continue_loop": new.append((cb, v, "continue"))
            elif n in ("if_else", "while_loop", "for_loop", "switch_case", "box"):
                def body(B, st):
                    en = {b: env[o] for b, o in zip(B.clbits, ins.clbits)}; return run_dyn(B, st, w, en)
                if n == "box": new += body(op.blocks[0], [(cb, v, None)])
                elif n == "if_else":
                    B = op.blocks[0] if cond(op.condition, env, cb) else (op.blocks[1] if len(op.blocks) > 1 else None)
                    new += body(B, [(cb, v, None)]) if B is not None else [(cb, v, None)]
                elif n == "switch_case":
                    t = val(op.target, env, cb); B = None
                    for vs, b_ in op.cases_specifier():
                        if any(type(q).__name__ == "_DefaultCaseType" or int(q) == int(t) for q in vs): B = b_; break
                    new += body(B, [(cb, v, None)]) if B is not None else [(cb, v, None)]
                elif n == "for_loop":
                    it, par, B = op.params; live = [(cb, v, None)]; done = []
                    for i in it:
                        r = body(B.assign_parameters({par: i}) if par is not None else B, live) if live else []
                        done += [(a, b, None) for a, b, f_ in r if f_ == "break"]; live = [(a, b, None) for a, b, f_ in r if f_ != "break"]
                    new += done + live
                else:
                    live = [(cb, v, None)]; it = 0
                    while live and it < 40:
                        nxt = []
                        for a, b, _ in live:
                            if cond(op.condition, env, a): nxt += body(op.blocks[0], [(a, b, None)])
                            else: new.append((a, b, None))
                        new += [(a, b, None) for a, b, f_ in nxt if f_ == "break"]; live = [(a, b, None) for a, b, f_ in nxt if f_ != "break"]; it += 1
                    new += [(a + ("cut",), b, None) for a, b, _ in live]
            elif M is not None: new.append((cb, apply(v, M, w), None))
            else: new.append((cb, run_static(op.definition, v, w), None))
        br = new
        if len(br) > 4096: raise OverflowError("branches")
    return br
def wires(n, p):
    x = np.arange(2**n); w = np.zeros_like(x)
    for i in range(n): w |= ((x >> i) & 1) << p[i]
    return w
def layouts(n, T):
    L = T.layout
    if L is None: return list(range(n)), list(range(n))
    return list(L.initial_index_layout(filter_ancillas=True)), list(L.final_index_layout(filter_ancillas=True))
def compare_static(A, B, a=None, f=None, seed=0, k=2, mag=1e-8, ph=1e-6, zero=False):
    n, m = A.num_qubits, B.num_qubits
    if a is None: a, f = layouts(n, B)
    if sorted(set(a)) != sorted(a) or len(a) != n or len(set(f)) != n: return "record", None
    r = np.random.default_rng(seed); z = r.normal(size=(k, n, 2)) + 1j*r.normal(size=(k, n, 2)); z /= np.linalg.norm(z, axis=2, keepdims=True)
    if zero: z[:] = [1, 0]
    s = np.ones((1, k), complex)
    for i in range(n): s = np.stack([np.kron(z[j, i], s[:, j]) for j in range(k)], 1)
    x = np.zeros((2**m, k), complex); x[wires(n, a)] = s
    u = run_static(A, s); v = run_static(B, x)[wires(n, f)]; o = (u.conj()*v).sum(0)
    if np.any(abs(abs(o)-1) > mag): return "semantic", float(abs(o).min())
    if abs(cmath.phase(o[0]*o[1].conjugate())) > ph: return "semantic", float(abs(o).min())
    p = cmath.phase(o.mean()); return ("phase", p) if abs(p) > ph else ("accept", p)
def rho(c, n, f, total=None):
    v = np.zeros((2**c.num_qubits, 1), complex); v[0] = 1; D = {}
    for cb, u, _ in run_dyn(c, [((0,)*c.num_clbits, v, None)], list(range(c.num_qubits)), {b: i for i, b in enumerate(c.clbits)}):
        x = u.reshape(-1); w = x[wires(n, f)]; D.setdefault(cb, []).append(w)
    return {k: np.array(q).T @ np.array(q).conj() for k, q in D.items()}
def compare_dyn(A, B, f=None, tol=1e-8):
    """'classical' if the distribution of the classical bits differs, 'quantum' if only the conditional states differ."""
    n = A.num_qubits; f = layouts(n, B)[1] if f is None else f; a, b = rho(A, n, range(n)), rho(B, n, f); K = set(a) | set(b)
    if any("cut" in k for k in K): return "n/a", None
    O = np.zeros((2**n, 2**n)); ta = {k: np.trace(a.get(k, O)).real for k in K}; tb = {k: np.trace(b.get(k, O)).real for k in K}
    d = max(abs(ta[k]-tb[k]) for k in K)
    if d > tol: return "classical", float(d)
    d = max(np.abs(a.get(k, O)-b.get(k, O)).max() for k in K); return ("quantum", float(d)) if d > tol else ("accept", float(d))
