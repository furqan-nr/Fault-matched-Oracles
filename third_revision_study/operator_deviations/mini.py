"""Hand-built minimal cases. Expected matrices are written out by hand with numpy only. usage: mini.py"""
import warnings; warnings.filterwarnings("ignore")
import math,numpy as np,qiskit,json,sys
from qiskit import QuantumCircuit,transpile
from qiskit.quantum_info import Operator
from qiskit.circuit import AnnotatedOperation,ControlModifier,InverseModifier,PowerModifier
import qiskit.circuit.library as L
G={"cx":np.array([[1,0,0,0],[0,0,0,1],[0,0,1,0],[0,1,0,0]],complex)}
def u(t,p,l): return np.array([[math.cos(t/2),-np.exp(1j*l)*math.sin(t/2)],[np.exp(1j*p)*math.sin(t/2),np.exp(1j*(p+l))*math.cos(t/2)]])
def mat(T):       # own evaluation of a u,cx circuit; little endian
    n=T.num_qubits; V=np.eye(2**n,dtype=complex)*np.exp(1j*float(T.global_phase))
    for i in T.data:
        q=[T.find_bit(b).index for b in i.qubits]; M=np.zeros_like(V)
        if i.operation.name=="u": g=u(*map(float,i.operation.params))
        elif i.operation.name=="cx": g=G["cx"]
        elif i.operation.name=="barrier": continue
        else: raise ValueError(i.operation.name)
        for x in range(2**n):
            a=sum(((x>>w)&1)<<j for j,w in enumerate(q)); base=x
            for w in q: base&=~(1<<w)
            for b in range(2**len(q)):
                y=base|sum(((b>>j)&1)<<w for j,w in enumerate(q)); M[y,x]=g[b,a]
        V=M@V
    f=T.layout.final_index_layout() if T.layout is not None else list(range(n)); a=T.layout.initial_index_layout() if T.layout is not None else list(range(n))
    ix=lambda p:[sum(((x>>i)&1)<<p[i] for i in range(n)) for x in range(2**n)]
    return V[np.ix_(ix(f),ix(a))]
I=np.eye(2); X=np.array([[0,1],[1,0]]); SW=np.eye(4)[[0,2,1,3]]; H=np.array([[1,1],[1,-1]])/2**.5
C={}
def A():   # controlled gate whose definition holds only X with phase pi/2: expected |0><0|xI + |1><1| x iX
    s=QuantumCircuit(1,global_phase=math.pi/2); s.x(0); c=QuantumCircuit(2); c.append(s.to_gate().control(1),[0,1])
    return c,np.kron(I,np.diag([1,0]))+np.kron(1j*X,np.diag([0,1]))
def B():   # permutation gate followed by cx
    c=QuantumCircuit(2); c.append(L.PermutationGate([1,0]),[0,1]); c.cx(0,1); return c,G["cx"]@SW
def B2():
    c=QuantumCircuit(3); c.append(L.PermutationGate([1,2,0]),[0,1,2]); c.cx(0,1)
    M=np.zeros((8,8)); 
    for x in range(8): b=[(x>>i)&1 for i in range(3)]; o=[b[1],b[2],b[0]]; M[sum(v<<i for i,v in enumerate(o)),x]=1
    return c,np.kron(I,G["cx"])@M
def ann(b,m,exp,q):
    def f(): c=QuantumCircuit(max(q)+1); c.append(AnnotatedOperation(b,m),q); return c,exp
    return f
P0=np.diag([1,0]); P1=np.diag([0,1]); S=np.diag([1,1j])
C=dict(ctrl_inner_phase=A,perm_then_cx=B,perm3_then_cx=B2,
 ctrl0_X=ann(L.XGate(),[ControlModifier(1,0)],np.kron(X,P0)+np.kron(I,P1),[0,1]),
 inv_then_ctrl_S=ann(L.SGate(),[InverseModifier(),ControlModifier(1,1)],np.kron(I,P0)+np.kron(S.conj(),P1),[0,1]),
 power2_ctrl_S=ann(L.SGate(),[PowerModifier(2),ControlModifier(1,1)],np.kron(I,P0)+np.kron(S@S,P1),[0,1]),
 power_m1_S=ann(L.SGate(),[PowerModifier(-1)],S.conj(),[0]))
Sxd=np.array([[1-1j,1+1j],[1+1j,1-1j]])/2; Sx=Sxd.conj().T
def c1(M): return np.kron(I,P0)+np.kron(M,P1)
def circ(n,f,E):
    def g(): c=QuantumCircuit(n); f(c); return c,E
    return g
def sub(f,gp=0,n=1):
    s=QuantumCircuit(n,global_phase=gp); f(s); return s.to_gate()
Z=np.diag([1,-1]); CUg=np.exp(.5j)*I
C.update(two_perms=circ(2,lambda c:(c.append(L.PermutationGate([1,0]),[0,1]),c.append(L.PermutationGate([1,0]),[1,0])),np.eye(4)),
 perm_id_perm=circ(2,lambda c:(c.append(L.PermutationGate([0,1]),[0,1]),c.append(L.PermutationGate([1,0]),[0,1])),SW),
 perm_swap=circ(2,lambda c:(c.append(L.PermutationGate([1,0]),[0,1]),c.append(L.PermutationGate([0,1]),[1,0])),SW),
 swap_swap=circ(2,lambda c:(c.swap(0,1),c.swap(0,1)),np.eye(4)),
 ctrl_SXdg_annot=ann(L.SXdgGate(),[ControlModifier(1,1)],c1(Sxd),[0,1]),
 ctrl_SX_annot=ann(L.SXGate(),[ControlModifier(1,1)],c1(Sx),[0,1]),
 ctrl_SXdg=circ(2,lambda c:c.append(L.SXdgGate().control(1),[0,1]),c1(Sxd)),
 ctrl_sub_SXdg=circ(2,lambda c:c.append(sub(lambda s:s.sxdg(0)).control(1),[0,1]),c1(Sxd)),
 ctrl_sub_SX=circ(2,lambda c:c.append(sub(lambda s:s.sx(0)).control(1),[0,1]),c1(Sx)),
 ctrl_sub_H=circ(2,lambda c:c.append(sub(lambda s:s.h(0)).control(1),[0,1]),c1(H)),
 ctrl_sub_gp_only=circ(2,lambda c:c.append(sub(lambda s:s.global_phase.__class__,.7).control(1),[0,1]),c1(np.exp(.7j)*I)),
 ctrl_CU_annot=ann(L.CUGate(0,0,0,.5),[ControlModifier(1,1)],np.kron(I,np.eye(4))*0+np.diag([1,1,1,np.exp(.5j),1,1,1,np.exp(.5j)]),[0,1,2]),
 ctrl_sub_CU=circ(3,lambda c:c.append(sub(lambda s:s.cu(0,0,0,.5,0,1),0,2).control(1),[0,1,2]),np.diag([1,1,1,np.exp(.5j),1,1,1,np.exp(.5j)])),
)
mp=np.linalg.matrix_power
C.update(annot_inv_ctrl_SX=ann(L.SXGate(),[InverseModifier(),ControlModifier(1,1)],c1(Sxd),[0,1]),
 annot_pow2_ctrl_SX=ann(L.SXGate(),[PowerModifier(2),ControlModifier(1,1)],c1(X),[0,1]),
 annot_seed42=ann(L.SXdgGate(),[InverseModifier(),PowerModifier(3),ControlModifier(1,1)],c1(mp(Sx,3)),[0,1]),
 annot_ctrl_pow2_SX=ann(L.SXGate(),[ControlModifier(1,1),PowerModifier(2)],c1(X),[0,1]),
 annot_inv_ctrl_H=ann(L.HGate(),[InverseModifier(),ControlModifier(1,1)],c1(H),[0,1]),
 annot_inv_ctrl_CU=ann(L.CUGate(0,0,0,.5),[InverseModifier(),ControlModifier(1,1)],np.diag([1,1,1,np.exp(-.5j)]*2),[0,1,2]),
 annot_inv_ctrl_CU2=ann(L.CUGate(1.,.2,.3,.5),[InverseModifier(),ControlModifier(1,1)],np.block([[np.eye(4),np.zeros((4,4))],[np.zeros((4,4)),np.eye(4)]])*0+0,[0,1,2]),
)
del C["annot_inv_ctrl_CU2"]
def cu_full():
    cu=np.exp(.5j)*u(1.,.2,.3); M=np.kron(I,P0)+np.kron(cu,P1)   # control = qubit 0 of the base gate
    E=np.eye(8,dtype=complex); ix=[1+2*x for x in range(4)]; E[np.ix_(ix,ix)]=M.conj().T
    c=QuantumCircuit(3); c.append(AnnotatedOperation(L.CUGate(1.,.2,.3,.5),[InverseModifier(),ControlModifier(1,1)]),[0,1,2]); return c,E
C["annot_inv_ctrl_CU_full"]=cu_full
if __name__=="__main__":
    for k,f in C.items():
        c,E=f(); r=[]
        ov=lambda M:round(abs(np.trace(E.conj().T@M))/len(E),4)
        for lv in range(4):
            for z in(False,True):
                try:
                    T=transpile(c,basis_gates=["u","cx"],optimization_level=lv,seed_transpiler=0,qubits_initially_zero=z); M=mat(T); r.append(f"{ov(M)}{'=' if np.allclose(M,E) else '~' if ov(M)>1-1e-9 else 'X'}|base {'acc' if Operator(c).equiv(Operator.from_circuit(T)) else 'rej'}")
                except Exception as e: r.append(type(e).__name__)
        print(qiskit.__version__,k,"Operator(input) ok:",np.allclose(Operator(c).data,E),r[::2],"z=True same" if r[::2]==r[1::2] else r[1::2])
