"""Layout-and-phase probe, default approved on 22 Dec 2026 (decision D3): one Haar-random PRODUCT state and one unrestricted Haar-random state,
fresh seed unless given (the seed is returned), |1-|z|| <= 1e-9, phases <= 1e-7 rad, at most 20 wires, index range of the record checked.
Verdicts: accept, phase, semantic_or_layout, contract (record not usable), n/a (too wide)."""
import math,secrets,os
import numpy as np
from qiskit.quantum_info import Statevector
MAXW=20
def _q1(n,eps):
    t=math.log(2/eps); return math.exp(-t)*sum(t**j/math.factorial(j) for j in range(n))
def resolution(n,eps=1e-9): return _q1(n,eps)*(1-math.exp(-2**n*eps/2))     # chance to miss an inversion of one fixed basis state
def probe(P,T,seed=None,mag_tol=1e-9,phase_tol=1e-7,k=None,return_info=False):
    n,m=P.num_qubits,T.num_qubits
    if seed is None: seed=int(os.environ["PROBE_SEED"]) if "PROBE_SEED" in os.environ else secrets.randbits(63)
    out=lambda v,d:(v,d,dict(seed=seed,miss_one_state_inversion=resolution(n,mag_tol))) if return_info else (v,d)
    if m>MAXW: return out("n/a",None)
    L=T.layout
    a=list(L.initial_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    f=list(L.final_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    if any(len(q)!=n or len(set(q))!=n or min(q)<0 or max(q)>=m for q in(a,f)): return out("contract",None)
    r=np.random.default_rng(seed); x=np.arange(2**n); w=lambda p:sum(((x>>i)&1)<<p[i] for i in range(n)); wa,wf=w(a),w(f); phis=[]
    for kind in("product","unrestricted"):
        if kind=="product":
            psi=np.ones(1,complex)
            for _ in range(n): q=r.normal(size=2)+1j*r.normal(size=2); psi=np.kron(q/np.linalg.norm(q),psi)
        else: psi=r.normal(size=2**n)+1j*r.normal(size=2**n); psi/=np.linalg.norm(psi)
        chi=np.zeros(2**m,complex); chi[wa]=psi
        z=np.vdot(Statevector(psi).evolve(P).data,Statevector(chi).evolve(T).data[wf])
        if abs(abs(z)-1)>mag_tol: return out("semantic_or_layout",float(abs(z)))
        phis.append(np.angle(z))
    d=float(np.angle(np.mean(np.exp(1j*np.array(phis)))))
    if abs(np.angle(np.exp(1j*(phis[1]-phis[0]))))>phase_tol: return out("semantic_or_layout",d)
    return out("phase" if abs(d)>phase_tol else "accept",d)
