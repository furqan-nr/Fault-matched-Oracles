"""Strict check without random states: normalized trace of V P^dagger against the recorded wire map, on decision diagrams."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys,time,math,cmath,numpy as np
sys.path.insert(0,ROOT+"/second_revision_study")
from dd_strict import _plain,_ops,TooLarge
from strict_qcec import expand
from mqt.core.dd import DDPackage
from qiskit import QuantumCircuit
def flat(c):
    r=QuantumCircuit(c.num_qubits); t=expand(c,r,list(range(c.num_qubits))); r.global_phase=t; return r
def check(P,T,tol=1e-9,phase_tol=1e-7,max_nodes=300000,timeout=60.):
    n,m=P.num_qubits,T.num_qubits; L=T.layout
    a=list(L.initial_index_layout(filter_ancillas=True)) if L is not None else list(range(n)); f=list(L.final_index_layout(filter_ancillas=True)) if L is not None else list(range(n))
    if len(set(a))!=n or len(set(f))!=n: return "record",None,None
    t0=time.perf_counter(); P,T0=flat(P),flat(T); p=DDPackage(m); ph=float(T0.global_phase)-float(P.global_phase)
    qt,gt=_ops(_plain(T0)); qp,gp=_ops(_plain(P,a,m)); E=p.identity(); p.inc_ref_mat(E); i=j=0; nt,np_=len(gt),len(gp)
    def mul(x,y):
        nonlocal E
        r=p.matrix_multiply(x,y); p.inc_ref_mat(r); p.dec_ref_mat(E); E=r; p.garbage_collect()
    while i<nt or j<np_:
        if i<nt and (j>=np_ or i*np_<=j*nt): mul(p.from_operation(gt[i]),E); i+=1
        else: mul(E,p.from_operation(gp[j],invert=True)); j+=1
        if (i+j)%8==0:
            if E.size()>max_nodes: raise TooLarge
            if time.perf_counter()-t0>timeout: raise TimeoutError
    for w in range(m):                                   # clean ancillas at the input
        if w not in a: mul(E,p.single_qubit_gate(np.array([[1,0],[0,0]],dtype=complex),w))
    pi=dict(zip(a,f)); free=[w for w in range(m) if w not in f]
    for w in range(m):
        if w not in pi: pi[w]=free.pop(0)
    cur=list(range(m))                                   # apply Pi^dagger by swaps: content of wire pi[w] back to wire w
    c=QuantumCircuit(m); pos={w:pi[w] for w in range(m)}; inv={v:k for k,v in pos.items()}
    for w in range(m):
        s=pos[w]
        if s!=w: c.swap(s,w); o=inv[w]; pos[o]=s; inv[s]=o; pos[w]=w; inv[w]=w
    qs,gs=_ops(c)
    for g in gs: mul(p.from_operation(g),E)
    t=complex(p.trace(E,m)); t*= (2**(m-n) if NORM else 1/2**n); d=float(cmath.phase(t*cmath.exp(1j*ph))) if t else None
    if abs(abs(t)-1)>tol: return "semantic_or_layout",None,abs(t)
    return ("phase" if abs(d)>phase_tol else "accept"),d,abs(t)
_p=DDPackage(3); NORM=abs(complex(_p.trace(_p.identity(),3))-1)<1e-9
