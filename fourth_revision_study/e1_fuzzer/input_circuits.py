"""For the programs of the own arm with a wrong operator on 2.0.0: does the circuit that Qiskit builds already differ, before compilation? usage: input_circuits.py 585 675 777 1203"""
from e1 import *; from qiskit.quantum_info import Operator; from indep import of_circuit
L=json.load(open("selected.json"))
for i in map(int,sys.argv[1:]):
    P,t=own([x[0] for x in L].index(i)); A,B=Operator(P).data,of_circuit(P); print(qiskit.__version__,i,t,"overlap of Qiskit's matrix with the independent one:",round(abs(np.vdot(A,B))/len(A),6))
