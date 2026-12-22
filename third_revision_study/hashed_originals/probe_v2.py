"""Layout-and-phase probe, revised (Task 4). Changes against comparators.probe of release 1.4.0:
unrestricted Haar-random inputs on the n logical qubits instead of product states; a fresh seed unless one is given (it is returned);
index range of the record is checked; the detectable error is returned with the verdict.
A phase inversion on ONE basis state is missed by one probe with probability about 2^n * eps/2 (k probes: to the power k)."""
import math,secrets
import numpy as np
from qiskit.quantum_info import Statevector
def probe_v2(P,T,k=2,seed=None,mag_tol=1e-9,phase_tol=1e-7,max_wires=24):
    n,m=P.num_qubits,T.num_qubits; seed=secrets.randbits(63) if seed is None else seed
    info=dict(seed=seed,k=k,miss_one_state_inversion=float((1-math.exp(-2**n*mag_tol/2))**k))
    if m>max_wires: return "unsupported",None,info
    L=T.layout
    a=list(L.initial_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    f=list(L.final_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    if any(len(q)!=n or len(set(q))!=n or min(q)<0 or max(q)>=m for q in (a,f)): return "record",None,info
    rng=np.random.default_rng(seed); x=np.arange(2**n); w=lambda p:sum(((x>>i)&1)<<p[i] for i in range(n)); z=[]
    for _ in range(k):
        psi=rng.normal(size=2**n)+1j*rng.normal(size=2**n); psi/=np.linalg.norm(psi)
        chi=np.zeros(2**m,complex); chi[w(a)]=psi
        o=np.vdot(Statevector(psi).evolve(P).data,Statevector(chi).evolve(T).data[w(f)]); z.append(o)
        if abs(abs(o)-1)>mag_tol: return "semantic_or_layout",float(abs(o)),info
    d=float(np.angle(np.mean(z)))
    if max(abs(np.angle(q*np.conj(z[0]))) for q in z)>phase_tol: return "semantic_or_layout",d,info
    return ("phase" if abs(d)>phase_tol else "accept"),d,info
