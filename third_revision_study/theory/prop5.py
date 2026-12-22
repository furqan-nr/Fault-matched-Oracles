import inspect,itertools,hashlib,qiskit,random
from qiskit import QuantumCircuit,QuantumRegister
from qiskit.transpiler.layout import Layout,TranspileLayout
S=TranspileLayout; h=[hashlib.sha1(inspect.getsource(getattr(S,m)).encode()).hexdigest()[:8] for m in("initial_index_layout","final_index_layout","routing_permutation")]
bad=n=0
for k in(2,3,4):
    q=QuantumRegister(k,"q")
    for a in itertools.permutations(range(k)):
        for r in itertools.permutations(range(k)):
            I=Layout({q[i]:a[i] for i in range(k)}); out=[QuantumRegister(k,"q")[i] for i in range(k)]
            F=Layout({out[i]:r[i] for i in range(k)})
            L=S(initial_layout=I,input_qubit_mapping={q[i]:i for i in range(k)},final_layout=F,_input_qubit_count=k,_output_qubit_list=out)
            x,f,p=L.initial_index_layout(),L.final_index_layout(),L.routing_permutation(); n+=1
            bad+=not(list(x)==list(a) and list(p)==list(r) and list(f)==[p[x[i]] for i in range(k)])
print(qiskit.__version__,h,"cases",n,"violations of f = r o a:",bad)
