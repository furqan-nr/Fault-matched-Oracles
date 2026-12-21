import sys; sys.path.insert(0,'.')
from indep import *; from gen import *; import json,qiskit
d=json.load(open(sys.argv[1])); seen=set()
for b in d['bad']:
    if b[5]=="TimeoutError" or b[3]!="none": continue
    P=make(b[0],b[1]); T=compile_(P,b[2]); n=P.num_qubits; a,f=layouts(n,T); U=of_circuit(P); x=np.zeros((2**T.num_qubits,2**n),complex); x[wires(n,a),np.arange(2**n)]=1; W=run_static(T,x)[wires(n,f)]; t=np.vdot(U,W)/2**n; print(qiskit.__version__,b[0],b[1],"max entry deviation (phase removed)",np.abs(W*np.exp(-1j*np.angle(t))-U).max(),"phase",np.angle(t))
