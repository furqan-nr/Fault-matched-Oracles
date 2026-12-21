import sys; sys.path.insert(0,'.')
from indep import *; from gen import *; from strict_qcec import *
P=make('unitary',5006); r=random.Random('agree/unitary/5006'); P.global_phase=P.global_phase+r.uniform(-3,3)
for _ in range(3):
    c=config(r,P.num_qubits,False); T=compile_(P,c); D=transpile(P,basis_gates=["u","cx"],optimization_level=0,qubits_initially_zero=False); D._layout=None
    a,b=materialise(D),materialise(T); print(c, compare_static(P,T), strict(D,T), qc(D,T), compare_static(a,b,*layouts(P.num_qubits,T)), a.count_ops(), b.count_ops())
    for k in range(3): print([strict(D,T) for _ in range(3)])
    break
