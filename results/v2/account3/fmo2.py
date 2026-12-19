"""fmo2 -- shared harness for the Paper 1B v2 Kaggle experiments.

Runs inside an isolated per-release package directory (see the notebook), so it must
only use APIs that exist in every Qiskit 2.x release (2.0.0 .. 2.6.3).

Tasks (python fmo2.py <task> --out DIR [...]):
  campaign     clean compilations of a benchmark grid on ONE release; every check per compilation
  mutations    14 change classes x 13 checks on the newest release (+ QCEC if installed)
  trace16201   input-relative phase trace of the #16201 trigger on one release
  probe        sampled-phase counterexamples, angle boundaries, Frobenius vs relative-unitary
  determinism  repeated compilation in one process (called many times with varied env)
  scaling      cost of each check versus width
  source14730  determinism trigger for PR #14730 on a from-source build
Every task writes JSONL rows plus a <task>_done.json marker with counts and timings.
"""
from __future__ import annotations

import argparse, cmath, dataclasses, hashlib, json, math, os, platform, sys, time, traceback
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

TOL_SCALAR = 1e-8      # Frobenius deviation from a pure scalar (per sqrt(dim))
TOL_ANGLE = 1e-7       # radians, phase alarm threshold
TOL_FID = 1e-8         # statevector fidelity tolerance
BASIS = ["cx", "rz", "sx", "x"]
DIAG = {"rz", "z", "s", "sdg", "t", "tdg", "p", "u1", "cz", "cp", "crz", "rzz", "ccz", "id", "cu1", "mcp"}


# ----------------------------------------------------------------------------- utils
def sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:16]


def wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def jdump(fh, row):
    fh.write(json.dumps(row, default=_jdefault) + "\n")
    fh.flush()


def _jdefault(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def timed(fn, *a, **k):
    t0 = time.process_time(); w0 = time.perf_counter()
    try:
        r = fn(*a, **k); err = None
    except Exception as e:  # every failure is data, never a crash
        r = None; err = f"{type(e).__name__}: {str(e)[:300]}"
    return r, err, time.process_time() - t0, time.perf_counter() - w0


def env_info() -> dict:
    import qiskit
    info = {"qiskit": qiskit.__version__, "python": sys.version.split()[0], "numpy": np.__version__,
            "platform": platform.platform(), "machine": platform.machine(), "nproc": os.cpu_count(),
            "pythonhashseed": os.environ.get("PYTHONHASHSEED"), "rayon": os.environ.get("RAYON_NUM_THREADS")}
    try:
        from mqt import qcec  # noqa
        import importlib.metadata as md
        info["mqt.qcec"] = md.version("mqt.qcec")
    except Exception:
        info["mqt.qcec"] = None
    return info


# ----------------------------------------------------------------------------- circuits
FAMILIES = ["ghz", "qft", "random", "qaoa", "grover", "clifford", "phasepoly", "ctrl", "perm"]


def build(family: str, n: int, seed: int):
    from qiskit import QuantumCircuit
    rng = np.random.default_rng(10_000 * seed + 97 * n + FAMILIES.index(family))
    qc = QuantumCircuit(n, name=f"{family}{n}")
    if family == "ghz":
        qc.h(0)
        for i in range(n - 1):
            qc.cx(i, i + 1)
    elif family == "qft":
        for j in range(n):
            qc.h(j)
            for k in range(j + 1, n):
                qc.cp(math.pi / 2 ** (k - j), k, j)
        for j in range(n // 2):
            qc.swap(j, n - 1 - j)
    elif family == "random":
        from qiskit.circuit.random import random_circuit
        qc = random_circuit(n, depth=max(4, n), max_operands=2, seed=int(rng.integers(1 << 30)))
        qc.name = f"random{n}"
    elif family == "qaoa":
        for i in range(n):
            qc.h(i)
        for _ in range(2):
            g, b = rng.uniform(0, math.pi, 2)
            for i in range(n):
                j = (i + 1) % n
                if j != i:
                    qc.rzz(float(g), i, j)
            for i in range(n):
                qc.rx(float(2 * b), i)
    elif family == "grover":
        from qiskit.circuit.library import MCXGate
        for i in range(n):
            qc.h(i)
        for _ in range(1):
            qc.h(n - 1); qc.append(MCXGate(n - 1), list(range(n))); qc.h(n - 1)
            for i in range(n):
                qc.h(i); qc.x(i)
            qc.h(n - 1); qc.append(MCXGate(n - 1), list(range(n))); qc.h(n - 1)
            for i in range(n):
                qc.x(i); qc.h(i)
    elif family == "clifford":
        from qiskit.quantum_info import random_clifford
        qc = random_clifford(n, seed=int(rng.integers(1 << 30))).to_circuit()
        qc.name = f"clifford{n}"
    elif family == "phasepoly":
        for i in range(n):
            qc.h(i)
        for _ in range(3 * n):
            a, b = rng.choice(n, 2, replace=False)
            kind = rng.integers(3)
            th = float(rng.uniform(-math.pi, math.pi))
            if kind == 0:
                qc.cp(th, int(a), int(b))
            elif kind == 1:
                qc.crz(th, int(a), int(b))
            else:
                qc.rz(th, int(a))
    elif family == "ctrl":
        from qiskit import QuantumCircuit as QC
        sub = QC(n - 1)
        for i in range(n - 1):
            sub.ry(float(rng.uniform(0, math.pi)), i)
        for i in range(n - 2):
            sub.cx(i, i + 1)
        sub.global_phase = float(rng.uniform(-math.pi, math.pi))  # becomes physical once controlled
        qc.h(0)
        qc.append(sub.to_gate().control(1), list(range(n)))
    elif family == "perm":
        from qiskit.circuit.library import PermutationGate
        for i in range(n):
            qc.rx(float(rng.uniform(0, math.pi)), i)
        qc.append(PermutationGate([int(x) for x in rng.permutation(n)]), list(range(n)))
        qc.cx(0, n - 1)
    else:
        raise ValueError(family)
    # half of the inputs carry a non-zero input phase, so stored != implemented phase is exercised
    if seed % 2 == 1:
        qc.global_phase = float(rng.uniform(-math.pi, math.pi))
    return qc


def coupling(topo: str, n: int):
    from qiskit.transpiler import CouplingMap
    N = n + 2
    if topo == "line":
        return CouplingMap.from_line(N)
    if topo == "ring":
        return CouplingMap.from_ring(N)
    if topo == "grid":
        cols = math.ceil(N / 2)
        return CouplingMap.from_grid(2, cols)
    raise ValueError(topo)


def compile_one(qc, topo, opt, seed, n):
    from qiskit import transpile
    return transpile(qc, coupling_map=coupling(topo, n), basis_gates=BASIS,
                     optimization_level=opt, seed_transpiler=seed)


# ----------------------------------------------------------------------------- fingerprints
def _instr_tokens(tqc):
    out = []
    for ci in tqc.data:
        op = ci.operation
        ps = []
        for p in op.params:
            try:
                ps.append(round(float(p), 9))
            except Exception:
                ps.append(str(p))
        out.append((op.name, tuple(ps), tuple(tqc.find_bit(q).index for q in ci.qubits)))
    return out


def layout_lists(tqc):
    L = getattr(tqc, "layout", None)
    if L is None:
        return None
    d = {}
    for k, fn in (("initial", lambda: L.initial_index_layout(filter_ancillas=False)),
                  ("final", lambda: L.final_index_layout(filter_ancillas=False)),
                  ("routing", lambda: L.routing_permutation()),
                  ("initial_f", lambda: L.initial_index_layout(filter_ancillas=True)),
                  ("final_f", lambda: L.final_index_layout(filter_ancillas=True))):
        try:
            d[k] = [int(x) for x in fn()]
        except Exception as e:
            d[k] = f"ERR {type(e).__name__}: {str(e)[:120]}"
    return d


def fp_raw(tqc):
    return sha({"i": _instr_tokens(tqc), "gp": round(float(tqc.global_phase), 9), "lay": layout_lists(tqc)})


def fp_dag(tqc):
    """Invariant to reordering gates on disjoint wires (per-wire sequences)."""
    wires = {}
    for t in _instr_tokens(tqc):
        for q in t[2]:
            wires.setdefault(q, []).append(t)
    return sha({"w": sorted((k, v) for k, v in wires.items()), "gp": round(float(tqc.global_phase), 9),
                "lay": layout_lists(tqc)})


def fp_comm(tqc):
    """Also invariant to reordering runs of gates that are Z-diagonal on a wire (diagonal gates and CX controls)."""
    wires = {}
    for t in _instr_tokens(tqc):
        for q in t[2]:
            wires.setdefault(q, []).append(t)
    canon = {}
    for q, seq in wires.items():
        out, run = [], []
        for t in seq:
            if t[0] in DIAG or (t[0] == "cx" and t[2][0] == q):   # Z-diagonal on this wire
                run.append(t)
            else:
                if run:
                    out.append(("DIAGRUN", tuple(sorted(run)))); run = []
                out.append(t)
        if run:
            out.append(("DIAGRUN", tuple(sorted(run))))
        canon[q] = out
    return sha({"w": sorted(canon.items()), "gp": round(float(tqc.global_phase), 9), "lay": layout_lists(tqc)})


# ----------------------------------------------------------------------------- checks
def ops(qc, tqc):
    from qiskit.quantum_info import Operator
    U = Operator(qc).data
    V = Operator.from_circuit(tqc).data
    extra = V.shape[0] // U.shape[0] if U.shape[0] else 0
    if V.shape[0] != U.shape[0] and extra * U.shape[0] == V.shape[0]:
        # from_circuit returns virtual order with ancillas on the high indices: expected = I_anc (x) U
        U = np.kron(np.eye(extra), U)
    return U, V


def phase_frobenius(U, V):
    """Direct Frobenius inner product <U,V>/d; no relative unitary is formed."""
    d = U.shape[0]
    inner = np.vdot(U, V) / d                       # tr(U^H V)/d
    th = cmath.phase(inner) if abs(inner) > 1e-12 else float("nan")
    dev = float(np.linalg.norm(V - cmath.exp(1j * th) * U) / math.sqrt(d)) if th == th else float("inf")
    return th, dev, abs(inner)


def phase_relunitary(U, V):
    d = U.shape[0]
    M = U.conj().T @ V
    tr = np.trace(M) / d
    th = cmath.phase(tr) if abs(tr) > 1e-12 else float("nan")
    dev = float(np.linalg.norm(M - cmath.exp(1j * th) * np.eye(d)) / math.sqrt(d)) if th == th else float("inf")
    return th, dev


def _to_axes(vec, n):
    return vec.reshape([2] * n).transpose(list(reversed(range(n))))


def _from_axes(arr):
    n = arr.ndim
    return arr.transpose(list(reversed(range(n)))).reshape(-1)


def embed(psi, positions, N):
    """Logical state psi (qiskit little-endian) -> physical state with logical k on wire positions[k], ancillas |0>."""
    n = len(positions)
    A = _to_axes(np.asarray(psi), n)
    anc = [p for p in range(N) if p not in positions]
    zero = np.zeros([2] * (N - n), dtype=complex)
    if N - n:
        zero[(0,) * (N - n)] = 1.0
        F = np.multiply.outer(A, zero)
    else:
        F = A
    F = np.moveaxis(F, list(range(N)), list(positions) + anc)
    return _from_axes(F)


def _nophase(c):
    c2 = c.copy(); c2.global_phase = 0.0
    return c2


def sv_layout_check(qc, tqc, n_states=3, seed=7):
    """Independent layout-aware check (MR-1 generalised): any initial layout, ancillas allowed.
    Uses the layout getters but not Operator.from_circuit. Returns min fidelity and max |phase|."""
    from qiskit.quantum_info import Statevector, random_statevector
    L = tqc.layout
    if L is None:
        return {"v": "abstain", "why": "no_layout"}
    ini = [int(x) for x in L.initial_index_layout(filter_ancillas=True)]
    fin = [int(x) for x in L.final_index_layout(filter_ancillas=True)]
    n, N = qc.num_qubits, tqc.num_qubits
    if len(ini) != n or len(fin) != n:
        return {"v": "abstain", "why": "layout_len"}
    if len(set(ini)) != n or len(set(fin)) != n:
        return {"v": "flag", "why": "layout_not_injective", "fid": None}
    fids, phs = [], []
    sim_gp_diff = None
    for s in range(n_states):
        psi = random_statevector(2 ** n, seed=seed + s).data
        # global phases are applied explicitly so the result does not depend on how a release's
        # Statevector.evolve treats circuit.global_phase
        exp_log = Statevector(psi).evolve(_nophase(qc)).data * cmath.exp(1j * float(qc.global_phase))
        phys_in = embed(psi, ini, N)
        act = Statevector(phys_in).evolve(_nophase(tqc)).data * cmath.exp(1j * float(tqc.global_phase))
        if s == 0:   # diagnostic: does this release's Statevector.evolve honour circuit.global_phase?
            raw = Statevector(phys_in).evolve(tqc).data
            sim_gp_diff = abs(wrap(cmath.phase(np.vdot(act, raw)))) if abs(np.vdot(act, raw)) > 1e-9 else None
        expv = embed(exp_log, fin, N)
        ov = np.vdot(expv, act)
        fids.append(abs(ov)); phs.append(cmath.phase(ov) if abs(ov) > 1e-9 else float("nan"))
    fmin = float(min(fids))
    pmax = float(max(abs(p) for p in phs)) if all(p == p for p in phs) else float("nan")
    v = "flag" if fmin < 1 - TOL_FID else "pass"
    vp = "flag" if (v == "flag" or not (pmax <= TOL_ANGLE)) else "pass"
    return {"v": v, "v_phase": vp, "fid_min": fmin, "phase_max": pmax, "sim_gp_diff": sim_gp_diff}


def k_checks(tqc):
    """K0 getter access, K1 permutations, K2 composition (permissive: either convention; strict: final == r[a])."""
    out = {}
    L = getattr(tqc, "layout", None)
    if L is None:
        return {"K0": "flag", "K1": "abstain", "K2p": "abstain", "K2s": "abstain", "why": "layout_none"}
    ll = layout_lists(tqc)
    bad = [k for k in ("initial", "final", "routing", "initial_f", "final_f") if isinstance(ll.get(k), str)]
    out["K0"] = "flag" if bad else "pass"
    if bad:
        out.update(K1="abstain", K2p="abstain", K2s="abstain", getter_errors=bad)
        return out
    N = tqc.num_qubits
    perm = lambda x: sorted(x) == list(range(len(x))) and len(x) == N
    out["K1"] = "pass" if all(perm(ll[k]) for k in ("initial", "final", "routing")) else "flag"
    if out["K1"] == "flag":
        out.update(K2p="abstain", K2s="abstain"); return out
    a, r, f = ll["initial"], ll["routing"], ll["final"]
    ra = [r[a[i]] for i in range(N)]
    ar = [a[r[i]] for i in range(N)]
    out["K2s"] = "pass" if f == ra else "flag"
    out["K2p"] = "pass" if (f == ra or f == ar) else "flag"
    out["K2_discriminates"] = ra != ar
    out["routing_is_involution"] = all(r[r[i]] == i for i in range(N))
    out["routing_identity"] = r == list(range(N))
    return out


def qcec_check(qc, tqc):
    try:
        from mqt import qcec
    except Exception:
        return {"v": "abstain", "why": "qcec_not_installed"}
    from qiskit import transpile
    flat = transpile(qc, basis_gates=["u", "cx"], optimization_level=0)   # QCEC cannot read e.g. PermutationGate
    flat.global_phase = qc.global_phase
    out = {}
    for tag, kw in (("default", {}), ("partial", {"check_partial_equivalence": True})):
        try:
            tmo = float(os.environ.get("FMO_QCEC_TIMEOUT", "0") or 0)
            if tmo > 0:
                kw = dict(kw, timeout=tmo)
            try:
                res = qcec.verify(flat, tqc, **kw)
            except TypeError:
                kw.pop("timeout", None); res = qcec.verify(flat, tqc, **kw)
            out[tag] = str(res.equivalence).split(".")[-1].lower()
        except Exception as e:
            out[tag] = f"error {type(e).__name__}: {str(e)[:100]}"
    return {"eq": out["default"], "eq_partial": out["partial"]}


def all_checks(qc, tqc, ref=None, with_qcec=False):
    """Run every check on one (input, compiled) pair. ref = clean compile for reference-based checks."""
    row = {}
    r, e, ct, wt = timed(ops, qc, tqc)
    row["t_ops"] = ct
    if e:
        row.update(C01="error", C02="error", C03="error", C04="error", ops_err=e)
    else:
        U, V = r
        if U.shape != V.shape:
            row.update(C01="abstain", C02="abstain", C03="abstain", C04="abstain", ops_err="dim_mismatch")
        else:
            from qiskit.quantum_info import Operator
            (eq, e1, ct1, _) = timed(lambda: Operator(V).equiv(Operator(U)))
            row["C01"] = "error" if e1 else ("pass" if eq else "flag"); row["t_C01"] = ct1
            (al, e2, ct2, _) = timed(lambda: bool(np.allclose(V, U, atol=1e-8)))
            row["C02"] = "error" if e2 else ("pass" if al else "flag"); row["t_C02"] = ct2
            (fr, e3, ct3, _) = timed(phase_frobenius, U, V)
            th, dev, mag = fr
            row.update(theta_frob=th, dev_frob=dev, t_C03=ct3)
            if dev > TOL_SCALAR:
                row["C03"] = "nonscalar"
            else:
                row["C03"] = "flag" if abs(wrap(th)) > TOL_ANGLE else "pass"
            (ru, e4, ct4, _) = timed(phase_relunitary, U, V)
            th2, dev2 = ru
            row.update(theta_rel=th2, dev_rel=dev2, t_C04=ct4)
            row["C04"] = "nonscalar" if dev2 > TOL_SCALAR else ("flag" if abs(wrap(th2)) > TOL_ANGLE else "pass")
    sv, e5, ct5, _ = timed(sv_layout_check, qc, tqc)
    if e5:
        row.update(C05="error", sv_err=e5)
    else:
        row["C05"] = sv["v"]; row["C05p"] = sv.get("v_phase"); row["sv"] = sv
    row["t_C05"] = ct5
    kc, e6, ct6, _ = timed(k_checks, tqc)
    if e6:
        row.update(C06="error", C07="error", C08="error", C09="error", k_err=e6)
    else:
        row.update(C06=kc["K0"], C07=kc["K1"], C08=kc["K2p"], C09=kc["K2s"], kinfo=kc)
    row["t_K"] = ct6
    row["stored_gp_in"] = float(qc.global_phase); row["stored_gp_out"] = float(tqc.global_phase)
    row["fp_raw"] = fp_raw(tqc); row["fp_dag"] = fp_dag(tqc); row["fp_comm"] = fp_comm(tqc)
    if ref is not None:
        row["C10"] = "pass" if row["fp_raw"] == fp_raw(ref) else "flag"      # raw snapshot vs clean
        row["C13"] = "pass" if row["fp_comm"] == fp_comm(ref) else "flag"    # commutation-aware snapshot
    if with_qcec:
        q, e7, ct7, wt7 = timed(qcec_check, qc, tqc)
        row["t_qcec"] = ct7; row["tw_qcec"] = wt7
        if e7:
            row.update(C11="error", C12="error", qcec_err=e7)
        elif "eq" not in q:
            row.update(C11="abstain", C12="abstain")
        else:
            row["qcec_eq"] = q["eq"]; row["qcec_eq_partial"] = q["eq_partial"]
            for (cm, cs), eqs in ((("C11", "C12"), q["eq"]), (("C14", "C15"), q["eq_partial"])):
                if eqs == "equivalent":
                    row.update({cm: "pass", cs: "pass"})
                elif "global_phase" in eqs or eqs == "equivalent_up_to_phase":
                    row.update({cm: "pass", cs: "flag"})
                elif eqs == "not_equivalent":
                    row.update({cm: "flag", cs: "flag"})
                elif eqs.startswith("error"):
                    row.update({cm: "error", cs: "error"})
                else:
                    row.update({cm: "abstain", cs: "abstain"})
    row["ops"] = dict(tqc.count_ops()); row["depth"] = tqc.depth(); row["N"] = tqc.num_qubits
    row["layout"] = layout_lists(tqc)
    return row


# ----------------------------------------------------------------------------- task: campaign
def _campaign_job(args):
    fam, n, topo, opt, seed = args
    key = dict(family=fam, n=n, topo=topo, opt=opt, seed=seed)
    try:
        qc = build(fam, n, seed)
    except Exception as e:
        return {**key, "status": "build_error", "err": f"{type(e).__name__}: {e}"[:300]}
    tq, err, ct, wt = timed(compile_one, qc, topo, opt, seed, n)
    if err:
        return {**key, "status": "transpile_error", "err": err, "t_transpile": ct}
    row = {**key, "status": "ok", "t_transpile": ct, "tw_transpile": wt}
    row.update(all_checks(qc, tq))
    tq2, err2, _, _ = timed(compile_one, qc, topo, opt, seed, n)     # in-process repeat
    if not err2:
        row["det_raw"] = "pass" if fp_raw(tq2) == row["fp_raw"] else "flag"
        row["det_dag"] = "pass" if fp_dag(tq2) == row["fp_dag"] else "flag"
        row["det_comm"] = "pass" if fp_comm(tq2) == row["fp_comm"] else "flag"
    return row


def task_campaign(a):
    import multiprocessing as mp
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    grid = [(f, n, t, o, s) for f in FAMILIES for n in a.widths for t in a.topos for o in a.opts for s in a.seeds]
    path = out / "campaign.jsonl"
    done = set()
    if path.exists():
        for line in path.open():
            try:
                r = json.loads(line); done.add((r["family"], r["n"], r["topo"], r["opt"], r["seed"]))
            except Exception:
                pass
    todo = [g for g in grid if g not in done]
    t0 = time.time(); skipped = 0; n_ok = 0
    with path.open("a") as fh, mp.Pool(a.procs) as pool:
        for row in pool.imap_unordered(_campaign_job, todo, chunksize=2):
            row["qiskit"] = ENV["qiskit"]
            jdump(fh, row); n_ok += 1
            if time.time() - t0 > a.budget_s:
                skipped = len(todo) - n_ok
                pool.terminate(); break
    (out / "campaign_done.json").write_text(json.dumps({"env": ENV, "grid": len(grid), "resumed": len(done),
        "written": n_ok, "skipped_budget": skipped, "wall_s": time.time() - t0}, indent=1))


# ----------------------------------------------------------------------------- task: mutations
MUTATIONS = ["clean", "M01_phase_offset", "M02_phase_sign", "M03_phase_pi", "M04_local_rz", "M05_x_flip",
             "M06_swap_final_layout", "M07_swap_initial_layout", "M08_drop_layout", "M09_wire_swap",
             "M10_benign_disjoint_reorder", "M11_benign_commute_diag", "M12_ancilla_dirty", "M13_reseed_variant"]
# ground truth: which contract the change violates
TRUTH = {"clean": "none", "M01_phase_offset": "phase", "M02_phase_sign": "phase", "M03_phase_pi": "phase",
         "M04_local_rz": "semantic", "M05_x_flip": "semantic", "M06_swap_final_layout": "layout",
         "M07_swap_initial_layout": "layout", "M08_drop_layout": "metadata_missing", "M09_wire_swap": "semantic",
         "M10_benign_disjoint_reorder": "none", "M11_benign_commute_diag": "none",
         "M12_ancilla_dirty": "semantic_ancilla", "M13_reseed_variant": "repeatability"}


def _rebuild(tq, data):
    t = tq.copy_empty_like()
    for ci in data:
        t.append(ci)
    t._layout = tq.layout
    return t


def _replace_layout(tq, **kw):
    t = tq.copy()
    t._layout = dataclasses.replace(tq.layout, **kw)
    return t


def mutate(name, qc, tq, topo, opt, seed, n):
    """Return (mutated_circuit or None, note). None = not constructible for this circuit."""
    from qiskit.circuit.library import RZGate, XGate, SwapGate
    L = tq.layout
    if name == "clean":
        return tq, ""
    if name in ("M01_phase_offset", "M02_phase_sign", "M03_phase_pi"):
        t = tq.copy()
        if name == "M01_phase_offset":
            t.global_phase = float(t.global_phase) + 0.3
        elif name == "M02_phase_sign":
            g = float(t.global_phase)
            if abs(math.sin(g)) < 1e-6:
                return None, "phase_is_0_or_pi"
            t.global_phase = -g
        else:
            t.global_phase = float(t.global_phase) + math.pi
        return t, ""
    if L is None:
        return None, "no_layout"
    fin = [int(x) for x in L.final_index_layout(filter_ancillas=True)]
    ini = [int(x) for x in L.initial_index_layout(filter_ancillas=True)]
    if name == "M04_local_rz":
        t = tq.copy(); t.append(RZGate(0.3), [t.qubits[fin[0]]]); return t, ""
    if name == "M05_x_flip":
        t = tq.copy(); t.append(XGate(), [t.qubits[fin[0]]]); return t, ""
    if name == "M09_wire_swap":
        t = tq.copy(); t.append(SwapGate(), [t.qubits[fin[0]], t.qubits[fin[1]]]); return t, ""
    if name == "M06_swap_final_layout":
        if L.final_layout is None:
            return None, "no_final_layout"
        F = L.final_layout.copy(); F.swap(fin[0], fin[1])
        return _replace_layout(tq, final_layout=F), ""
    if name == "M07_swap_initial_layout":
        I = L.initial_layout.copy(); I.swap(ini[0], ini[1])
        return _replace_layout(tq, initial_layout=I), ""
    if name == "M08_drop_layout":
        t = tq.copy(); t._layout = None; return t, ""
    if name == "M12_ancilla_dirty":
        anc = [p for p in range(tq.num_qubits) if p not in fin]
        if not anc:
            return None, "no_ancilla"
        t = tq.copy(); t.append(XGate(), [t.qubits[anc[0]]]); return t, ""
    if name == "M10_benign_disjoint_reorder":
        data = list(tq.data)
        idx = lambda ci: {tq.find_bit(q).index for q in ci.qubits}
        for i in range(len(data) - 1):
            a, b = data[i], data[i + 1]
            if not (idx(a) & idx(b)) and "barrier" not in (a.operation.name, b.operation.name):
                return _rebuild(tq, data[:i] + [b, a] + data[i + 2:]), f"swapped_{i}"
        return None, "no_eligible_pair"
    if name == "M11_benign_commute_diag":
        # move a diagonal 1q gate (rz) on wire q forward past the next gate on q when that gate is
        # diagonal on q or a CX whose CONTROL is q (both commute with Z rotations)
        data = list(tq.data)
        qs = [[tq.find_bit(q).index for q in ci.qubits] for ci in data]
        for i, ci in enumerate(data):
            if ci.operation.name not in DIAG or len(qs[i]) != 1:
                continue
            q = qs[i][0]
            j = next((k for k in range(i + 1, len(data)) if q in qs[k]), None)
            if j is None:
                continue
            nm = data[j].operation.name
            if (nm in DIAG and nm != ci.operation.name) or (nm == "cx" and qs[j][0] == q):
                new = data[:i] + data[i + 1:j + 1] + [ci] + data[j + 1:]
                return _rebuild(tq, new), f"moved_{i}_past_{j}_{nm}"
        return None, "no_eligible_pair"
    if name == "M13_reseed_variant":
        t = compile_one(qc, topo, opt, seed + 101, n)
        return t, "seed+101"
    raise ValueError(name)


def _mutation_job(args):
    fam, n, topo, opt, seed, with_qcec = args
    key = dict(family=fam, n=n, topo=topo, opt=opt, seed=seed)
    rows = []
    try:
        qc = build(fam, n, seed)
        tq = compile_one(qc, topo, opt, seed, n)
    except Exception as e:
        return [{**key, "mutation": "ALL", "status": "base_error", "err": f"{type(e).__name__}: {e}"[:300]}]
    for m in MUTATIONS:
        r = {**key, "mutation": m, "truth": TRUTH[m]}
        mt, err, ct, _ = timed(mutate, m, qc, tq, topo, opt, seed, n)
        if err:
            r.update(status="mutate_error", err=err); rows.append(r); continue
        t, note = mt
        if t is None:
            r.update(status="not_constructible", note=note); rows.append(r); continue
        r.update(status="ok", note=note)
        r.update(all_checks(qc, t, ref=tq, with_qcec=with_qcec))
        if m == "M13_reseed_variant" or m == "clean":
            # repeatability checks: compare this run against the reference run
            r["det_raw"] = "pass" if fp_raw(t) == fp_raw(tq) else "flag"
            r["det_dag"] = "pass" if fp_dag(t) == fp_dag(tq) else "flag"
            r["det_comm"] = "pass" if fp_comm(t) == fp_comm(tq) else "flag"
        rows.append(r)
    return rows


def task_mutations(a):
    import multiprocessing as mp
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    grid = [(f, n, t, o, s, a.qcec) for f in FAMILIES for n in a.widths for t in a.topos for o in a.opts for s in a.seeds]
    path = out / "mutations.jsonl"
    done = set()
    if path.exists():
        for line in path.open():
            try:
                r = json.loads(line); done.add((r["family"], r["n"], r["topo"], r["opt"], r["seed"]))
            except Exception:
                pass
    todo = [g for g in grid if g[:5] not in done]
    t0 = time.time(); k = 0; skipped = 0
    with path.open("a") as fh, mp.Pool(a.procs) as pool:
        for rows in pool.imap_unordered(_mutation_job, todo, chunksize=1):
            for r in rows:
                r["qiskit"] = ENV["qiskit"]; jdump(fh, r)
            k += 1
            if time.time() - t0 > a.budget_s:
                skipped = len(todo) - k; pool.terminate(); break
    (out / "mutations_done.json").write_text(json.dumps({"env": ENV, "base_configs": len(grid), "resumed": len(done),
        "written_configs": k, "skipped_budget": skipped, "mutations": MUTATIONS, "truth": TRUTH,
        "wall_s": time.time() - t0}, indent=1))


# ----------------------------------------------------------------------------- task: trace16201
def task_trace16201(a):
    """Trigger as archived in v1.2.1 results/retro_detect/.../pr16201: qft n=6, opt 3, no coupling map,
    basis cx/rz/sx/x, seed 1234. Logs the INPUT-RELATIVE phase (not only the stored attribute)."""
    from qiskit import transpile
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for fam in ("qft", "ghz", "random", "phasepoly"):
        for n in (4, 5, 6, 7, 8):
            for opt in (0, 1, 2, 3):
                for seed in (1234, 0, 1, 2):
                    qc = build(fam, n, seed if fam != "qft" else 0)
                    tq, err, ct, _ = timed(transpile, qc, basis_gates=BASIS, optimization_level=opt, seed_transpiler=seed)
                    r = dict(family=fam, n=n, opt=opt, seed=seed, qiskit=ENV["qiskit"],
                             archived_trigger=(fam == "qft" and n == 6 and opt == 3 and seed == 1234))
                    if err:
                        r.update(status="transpile_error", err=err); rows.append(r); continue
                    from qiskit.quantum_info import Operator
                    U = Operator(qc).data; V = Operator.from_circuit(tq).data
                    th, dev, mag = phase_frobenius(U, V); th2, dev2 = phase_relunitary(U, V)
                    r.update(status="ok", stored_gp_in=float(qc.global_phase), stored_gp_out=float(tq.global_phase),
                             theta_frob=th, dev_frob=dev, theta_rel=th2, dev_rel=dev2,
                             equiv_mod_phase=bool(Operator(V).equiv(Operator(U))),
                             phase_alarm=(dev <= TOL_SCALAR and abs(wrap(th)) > TOL_ANGLE),
                             fp_raw=fp_raw(tq), layout=layout_lists(tq), ops=dict(tq.count_ops()))
                    rows.append(r)
    with (out / "trace16201.jsonl").open("w") as fh:
        for r in rows:
            jdump(fh, r)
    (out / "trace16201_done.json").write_text(json.dumps({"env": ENV, "rows": len(rows)}, indent=1))


# ----------------------------------------------------------------------------- task: probe (pure numpy)
def sampled_rule(diag, n, probes, tol_mag=1e-6, tol_ph=1e-6):
    """Paper S2.4 sampled tracker on a diagonal V relative to U = I: overlaps are diagonal entries."""
    ov = np.array([diag(int(b)) for b in probes])
    if np.any(np.abs(np.abs(ov) - 1) > tol_mag):
        return "nonunitary_overlap", None
    ph = np.angle(ov)
    if np.max(np.abs(np.angle(np.exp(1j * (ph - ph[0]))))) > tol_ph:
        return "inconsistent_phase", None
    mean = float(np.angle(np.mean(np.exp(1j * ph))))
    return ("flag" if abs(mean) > TOL_ANGLE else "pass"), mean


def task_probe(a):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026)
    rows = []
    # (A) the two counterexamples from the review, at several widths, many random j and probe draws
    for n in (13, 14, 16, 18, 20, 22):
        D = 2 ** n
        for trial in range(a.trials):
            j = int(rng.integers(1, D))
            probes = [0] + [int(x) for x in rng.integers(0, D, 4)]
            # CE1: common offset 0.3 everywhere except index j (non-scalar V)
            d1 = lambda b, j=j: 1.0 + 0j if b == j else cmath.exp(0.3j)
            v1, m1 = sampled_rule(d1, n, probes)
            # CE2: deviation only at j (V != U but sampled overlaps all 1)
            d2 = lambda b, j=j: cmath.exp(0.3j) if b == j else 1.0 + 0j
            v2, m2 = sampled_rule(d2, n, probes)
            rows.append(dict(part="A", n=n, trial=trial, j=j, j_probed=(j in probes),
                             ce1_sampled=v1, ce1_exact="nonscalar", ce2_sampled=v2, ce2_exact="nonscalar"))
    with (out / "probe_counterexamples.jsonl").open("w") as fh:
        for r in rows:
            jdump(fh, r)
    summ = {}
    for n in (13, 14, 16, 18, 20, 22):
        rs = [r for r in rows if r["n"] == n]
        summ[n] = {"trials": len(rs),
                   "ce1_misclassified_as_global_phase": sum(r["ce1_sampled"] == "flag" for r in rs),
                   "ce2_missed": sum(r["ce2_sampled"] == "pass" for r in rs),
                   "analytic_miss_prob_4_random_probes": (1 - 1 / 2 ** n) ** 4}
    # (B) angle boundary behaviour (wrapping across +-pi and the 1e-7 threshold)
    bnd = []
    for th in [0, 5e-8, 1e-7 - 1e-12, 1e-7 + 1e-10, 2e-7, math.pi - 1e-9, math.pi, -math.pi + 1e-9,
               2 * math.pi - 5e-8, 2 * math.pi + 5e-8, -2 * math.pi + 3e-8]:
        for d in (2, 4, 16, 64):
            U = np.eye(d, dtype=complex); V = cmath.exp(1j * th) * U
            t1, dv1, _ = phase_frobenius(U, V); t2, dv2 = phase_relunitary(U, V)
            bnd.append(dict(theta_in=th, dim=d, theta_frob=t1, theta_rel=t2, wrapped=wrap(th),
                            alarm=abs(wrap(t1)) > TOL_ANGLE, expected_alarm=abs(wrap(th)) > TOL_ANGLE))
    # (C) Frobenius vs relative-unitary: agreement and cost on real compiled circuits
    from qiskit import transpile
    from qiskit.quantum_info import Operator
    comp = []
    for n in range(2, a.max_n + 1):
        for fam in ("random", "qft", "ghz"):
            for s in range(3):
                qc = build(fam, n, s)
                tq = transpile(qc, basis_gates=BASIS, optimization_level=2, seed_transpiler=s)
                U = Operator(qc).data; V = Operator.from_circuit(tq).data
                for inj in (0.0, 0.3):
                    Vj = V * cmath.exp(1j * inj)
                    reps = 5
                    t0 = time.process_time()
                    for _ in range(reps):
                        fr = phase_frobenius(U, Vj)
                    tf = (time.process_time() - t0) / reps
                    t0 = time.process_time()
                    for _ in range(reps):
                        ru = phase_relunitary(U, Vj)
                    trl = (time.process_time() - t0) / reps
                    comp.append(dict(n=n, family=fam, seed=s, injected=inj, theta_frob=fr[0], theta_rel=ru[0],
                                     abs_diff=abs(wrap(fr[0] - ru[0])), dev_frob=fr[1], dev_rel=ru[1],
                                     cpu_ms_frob=1e3 * tf, cpu_ms_rel=1e3 * trl))
    with (out / "probe_boundaries.jsonl").open("w") as fh:
        for r in bnd:
            jdump(fh, r)
    with (out / "probe_frob_vs_rel.jsonl").open("w") as fh:
        for r in comp:
            jdump(fh, r)
    (out / "probe_done.json").write_text(json.dumps({"env": ENV, "counterexample_summary": summ,
        "boundary_rows": len(bnd), "boundary_mismatches": sum(r["alarm"] != r["expected_alarm"] for r in bnd),
        "frob_rel_max_abs_diff": max(r["abs_diff"] for r in comp)}, indent=1, default=_jdefault))


# ----------------------------------------------------------------------------- task: determinism
def task_determinism(a):
    """One process = one 'run'. The notebook calls this many times with varied PYTHONHASHSEED / RAYON threads."""
    from qiskit import transpile
    from qiskit.providers.fake_provider import GenericBackendV2
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    backends = {"generic12_noisy": GenericBackendV2(num_qubits=12, seed=42),
                "generic20_noisy": GenericBackendV2(num_qubits=20, seed=42)}
    rows = []
    for bname, be in backends.items():
        for fam in FAMILIES + ["oneq"]:
            for n in (4, 6, 8):
                for opt in (0, 1, 2, 3):
                    if fam == "oneq":           # PR #14730 shape: only single-qubit gates
                        from qiskit import QuantumCircuit
                        qc = QuantumCircuit(n)
                        for i in range(n):
                            qc.h(i); qc.rz(0.1 * (i + 1), i)
                    else:
                        qc = build(fam, n, 0)
                    tq, err, ct, wt = timed(transpile, qc, backend=be, optimization_level=opt, seed_transpiler=11)
                    r = dict(run=a.run_id, backend=bname, family=fam, n=n, opt=opt, qiskit=ENV["qiskit"],
                             hashseed=os.environ.get("PYTHONHASHSEED"), rayon=os.environ.get("RAYON_NUM_THREADS"))
                    if err:
                        r.update(status="error", err=err)
                    else:
                        r.update(status="ok", fp_raw=fp_raw(tq), fp_dag=fp_dag(tq), fp_comm=fp_comm(tq),
                                 layout=layout_lists(tq), t_transpile=ct, ops=dict(tq.count_ops()))
                        if tq.num_qubits <= 12:
                            sv, e5, _, _ = timed(sv_layout_check, qc, tq, 2, 3)
                            r["functional"] = None if e5 else sv
                    rows.append(r)
                    print(bname, fam, n, opt, r.get("status"), round(r.get("t_transpile", 0), 2), flush=True)
    with (out / f"det_run_{a.run_id}.jsonl").open("w") as fh:
        for r in rows:
            jdump(fh, r)


# ----------------------------------------------------------------------------- task: scaling
def task_scaling(a):
    import tracemalloc
    from qiskit import transpile
    from qiskit.quantum_info import Operator, Statevector
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    fh_inc = (out / "scaling.jsonl").open("a")

    def meas(fn, reps):
        ts, res = [], None
        for _ in range(reps):
            t0 = time.process_time(); res = fn(); ts.append(time.process_time() - t0)
        peak = None
        if float(np.median(ts)) < 30:          # memory in one separate traced run (tracemalloc slows timing)
            tracemalloc.start(); fn(); peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
        return res, ts, peak

    for fam in ("ghz", "qft", "random"):
        for n in a.widths:
            qc = build(fam, n, 0)
            tq = transpile(qc, coupling_map=coupling("line", n), basis_gates=BASIS, optimization_level=2, seed_transpiler=0)
            base = dict(family=fam, n=n, N=tq.num_qubits, gates=sum(tq.count_ops().values()), qiskit=ENV["qiskit"])
            reps = 5 if tq.num_qubits <= 10 else 2
            plan = [("K_checks", lambda: k_checks(tq), 50)]
            plan.append(("fp_comm", lambda: fp_comm(tq), 20))
            if tq.num_qubits <= a.max_exact:
                plan += [("operator_equiv", lambda: Operator.from_circuit(tq).equiv(Operator(qc)), reps),
                         ("phase_frobenius", lambda: phase_frobenius(*ops(qc, tq)), reps)]
            if tq.num_qubits <= a.max_sv:
                plan.append(("sv_layout_check", lambda: sv_layout_check(qc, tq, 3), reps))
            try:
                from mqt import qcec  # noqa
                if n <= a.max_qcec:
                    plan.append(("qcec_verify", lambda: qcec_check(qc, tq), reps))
            except Exception:
                pass
            for name, fn, r_ in plan:
                res, ts, peak = None, [], None
                try:
                    res, ts, peak = meas(fn, r_)
                    st = "ok"
                except MemoryError:
                    st = "memory_error"
                except Exception as e:
                    st = f"error {type(e).__name__}: {str(e)[:120]}"
                rows.append({**base, "check": name, "status": st, "reps": len(ts),
                             "cpu_ms_median": 1e3 * float(np.median(ts)) if ts else None,
                             "cpu_ms_all": [1e3 * x for x in ts], "peak_traced_mb": (peak or 0) / 2 ** 20})
                jdump(fh_inc, rows[-1])
                print(name, n, fam, st, rows[-1]["cpu_ms_median"], flush=True)
    fh_inc.close()
    (out / "scaling_done.json").write_text(json.dumps({"env": ENV, "rows": len(rows)}, indent=1))


# ----------------------------------------------------------------------------- task: source14730
def task_source14730(a):
    """PR #14730 (VF2Layout non-determinism with only 1q gates) needs a noisy Target; run this
    in each from-source build with different PYTHONHASHSEED values (one process per call)."""
    task_determinism(a)


ENV: dict = {}


def main():
    global ENV
    p = argparse.ArgumentParser()
    p.add_argument("task")
    p.add_argument("--out", required=True)
    p.add_argument("--widths", type=int, nargs="+", default=[3, 4, 5, 6, 8])
    p.add_argument("--topos", nargs="+", default=["line", "ring", "grid"])
    p.add_argument("--opts", type=int, nargs="+", default=[0, 1, 2, 3])
    p.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    p.add_argument("--procs", type=int, default=max(1, os.cpu_count() or 1))
    p.add_argument("--budget-s", type=float, default=3 * 3600)
    p.add_argument("--qcec", action="store_true")
    p.add_argument("--trials", type=int, default=2000)
    p.add_argument("--max-n", type=int, default=10)
    p.add_argument("--max-exact", type=int, default=12)
    p.add_argument("--max-sv", type=int, default=24)
    p.add_argument("--max-qcec", type=int, default=40)
    p.add_argument("--run-id", default="0")
    a = p.parse_args()
    ENV = env_info()
    {"campaign": task_campaign, "mutations": task_mutations, "trace16201": task_trace16201, "probe": task_probe,
     "determinism": task_determinism, "scaling": task_scaling, "source14730": task_source14730}[a.task](a)


if __name__ == "__main__":
    main()
