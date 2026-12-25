import numpy as np
from qiskit.quantum_info import random_unitary,Operator
from qiskit._accelerate import two_qubit_decompose as t, euler_one_qubit_decomposer as e
from qiskit.synthesis import TwoQubitWeylDecomposition as W, TwoQubitBasisDecomposer
from qiskit.circuit.library import *
rng=np.random.default_rng(20261223); mx=0; fx=0; dk=0
special=[Operator(g).data for g in (CXGate(),SwapGate(),iSwapGate(),CZGate(),DCXGate(),ECRGate())]+[np.eye(4)]+[Operator(RXXGate(x)).data for x in(.3,np.pi/2,np.pi)]
for k in range(20000):
    u=random_unitary(4,seed=int(rng.integers(2**31))).data if k%3 else np.kron(random_unitary(2,seed=k).data,random_unitary(2,seed=k+7).data)@special[k%len(special)]@np.kron(random_unitary(2,seed=k+1).data,random_unitary(2,seed=k+2).data)
    w=W(u,fidelity=1-1e-9)
    for K in(w.K1l,w.K1r,w.K2l,w.K2r):
        dk=max(dk,abs(np.linalg.det(K)-1)); mx=max(mx,abs(e.params_zxz(K)[3]),abs(e.params_zyz(K)[3]),abs(e.params_xzx(K)[3])); p=e.params_xyx(K)[3]/np.pi; fx=max(fx,abs(p-round(p)))
print("largest |det K - 1|",dk,"| largest phase of ZXZ, ZYZ, XZX for det 1",mx,"| largest distance of the XYX phase from a multiple of pi, in units of pi",fx)
# phase of the product decomposition for the public function
A=random_unitary(2,seed=1).data;B=random_unitary(2,seed=2).data;A/=np.sqrt(np.linalg.det(A));B/=np.sqrt(np.linalg.det(B))
print("public product function, i A x B:",t.decompose_two_qubit_product_gate(1j*np.kron(A,B))[2])
s=1/np.sqrt(2); C=dict(K12R=[[1j*s,s],[-s,-1j*s]],K12L=[[.5+.5j,.5+.5j],[-.5+.5j,.5-.5j]],K22L=[[s,-s],[s,s]],K22R=[[0,1],[-1,0]],K12R_DG=[[-1j*s,-s],[s,1j*s]],K12L_DG=[[.5-.5j,-.5-.5j],[.5-.5j,.5+.5j]],IPZ=[[1j,0],[0,-1j]])
print({k:np.round(np.linalg.det(np.array(v)),12) for k,v in C.items()})
