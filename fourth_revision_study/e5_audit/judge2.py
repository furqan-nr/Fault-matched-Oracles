"""Second implementation of the judge, written for the audit from equations (1), (2) and (4) of the paper.
W = J_f^dagger V J_a with full matrices; phase-free: |tr(U^dagger W)| = N; strict: W = U. Gate matrices are built here from Pauli exponentials and
projectors. Nothing is imported from the project. Library definitions are used only for composite blocks that carry no closed form."""
import numpy as np
from scipy.linalg import expm, fractional_matrix_power
I2=np.eye(2,dtype=complex); X=np.array([[0,1],[1,0]],complex); Y=np.array([[0,-1j],[1j,0]]); Z=np.diag([1,-1]).astype(complex); P1=np.diag([0,1]).astype(complex)
def turn(A,t): return expm(-0.5j*t*A)
def ph(t): return expm(1j*t*P1)
def two(a,b): return np.kron(b,a)                       # a on the first (low) qubit
def euler(t,p,l): return np.exp(0.5j*(p+l))*turn(Z,p)@turn(Y,t)@turn(Z,l)
H=(X+Z)/np.sqrt(2); SX=np.exp(0.25j*np.pi)*turn(X,np.pi/2); SW=(two(I2,I2)+two(X,X)+two(Y,Y)+two(Z,Z))/2
def ctl(U,k,state):                                    # k controls on the low qubits
    d=2**k; r=np.eye(d*len(U),dtype=complex)
    for i in range(len(U)):
        for j in range(len(U)): r[i*d+state,j*d+state]=U[i,j]
    return r
pi=np.pi
ONE=dict(id=lambda:I2,x=lambda:X,y=lambda:Y,z=lambda:Z,h=lambda:H,s=lambda:ph(pi/2),sdg=lambda:ph(-pi/2),t=lambda:ph(pi/4),tdg=lambda:ph(-pi/4),sx=lambda:SX,sxdg=lambda:SX.conj().T,
 p=ph,u1=ph,rx=lambda t:turn(X,t),ry=lambda t:turn(Y,t),rz=lambda t:turn(Z,t),u=lambda t,p,l,g=0.:np.exp(1j*g)*euler(t,p,l),u3=euler,u2=lambda p,l:euler(pi/2,p,l),
 r=lambda t,p:turn(np.cos(p)*X+np.sin(p)*Y,t),swap=lambda:SW,
 iswap=lambda:expm(0.25j*pi*(two(X,X)+two(Y,Y))),rxx=lambda t:turn(two(X,X),t),ryy=lambda t:turn(two(Y,Y),t),rzz=lambda t:turn(two(Z,Z),t),
 rzx=lambda t:turn(two(Z,X),t),ecr=lambda:two(X,I2)@turn(two(Z,X),pi/2),
 dcx=lambda:(SW@ctl(X,1,1)@SW)@ctl(X,1,1))
def num(p): return [float(x) for x in p]
def mat(op):
    k=type(op).__name__
    if k=="AnnotatedOperation":
        M=mat(op.base_op)
        for m in op.modifiers:
            q=type(m).__name__
            if q=="InverseModifier": M=M.conj().T
            elif q=="PowerModifier":
                if float(m.power).is_integer(): M=np.linalg.matrix_power(M if m.power>=0 else M.conj().T,abs(int(m.power)))
                else: w,v=np.linalg.eig(M); M=v@np.diag(np.exp(1j*np.angle(w)*m.power))@np.linalg.inv(v)
            else: M=ctl(M,m.num_ctrl_qubits,2**m.num_ctrl_qubits-1 if m.ctrl_state is None else m.ctrl_state)
        return M
    if op.name=="unitary" and hasattr(op,"params") and hasattr(op.params[0],"shape"): 
        return np.asarray(op.params[0],complex) if not hasattr(op,"ctrl_state") else ctl(mat(op.base_gate),op.num_ctrl_qubits,op.ctrl_state)
    if type(op).__name__=="CUGate": t,p,l,g=num(op.params); return ctl(np.exp(1j*g)*euler(t,p,l),1,op.ctrl_state)      # added after the gate-table test (first run: missing fourth angle)
    if hasattr(op,"num_ctrl_qubits") and hasattr(op,"base_gate"): return ctl(mat(op.base_gate),op.num_ctrl_qubits,op.ctrl_state)
    if op.name in ONE and op.name!="unitary": return ONE[op.name](*num(op.params))
    if op.name=="global_phase": return np.exp(1j*float(op.params[0]))*np.eye(1)
    if op.name=="permutation":
        p=list(op.params[0]); n=len(p); M=np.zeros((2**n,2**n),complex)
        for x in range(2**n): M[sum(((x>>p[i])&1)<<i for i in range(n)),x]=1
        return M
    if type(op).__name__=="Clifford" : raise NotImplementedError("Clifford object")
    return whole(op.definition)
def apply(M,G,q,m):
    """G on wires q (low first) from the left"""
    N=2**m; k=len(q); rest=[w for w in range(m) if w not in q]; idx=np.array([[sum(((a>>i)&1)<<q[i] for i in range(k))+sum(((b>>i)&1)<<rest[i] for i in range(m-k)) for a in range(2**k)] for b in range(2**(m-k))])
    R=np.empty_like(M)
    for row in idx: R[row]=G@M[row]
    return R
def whole(c,start=None):
    m=c.num_qubits; M=np.eye(2**m,dtype=complex) if start is None else start
    for i in c.data:
        if i.operation.name in("barrier","id","delay"): continue
        G=mat(i.operation); q=[c.find_bit(b).index for b in i.qubits]; M=G[0,0]*M if not q else apply(M,G,q,m)
    return M*np.exp(1j*float(c.global_phase))
def J(p,n,m):
    r=np.zeros((2**m,2**n),complex)
    for x in range(2**n): r[sum(((x>>i)&1)<<p[i] for i in range(n)),x]=1
    return r
def judge(P,T,mag=1e-8,phase=1e-6):
    n,m=P.num_qubits,T.num_qubits; L=T.layout; a=list(L.initial_index_layout(filter_ancillas=True)) if L else list(range(n)); f=list(L.final_index_layout(filter_ancillas=True)) if L else list(range(n))
    if len(set(a))!=n or len(set(f))!=n: return "record",None,None
    U=whole(P); W=J(f,n,m).T@whole(T,J(a,n,m)); t=np.trace(U.conj().T@W)/2**n
    dist=float(np.linalg.norm(W-U*(t/abs(t) if abs(t)>1e-12 else 1),2))          # distance to U times the phase of the trace (not always the nearest multiple)
    return ("semantic" if dist>1e-4 else "phase" if abs(np.angle(t))>phase else "accept"),float(np.angle(t)),dist
