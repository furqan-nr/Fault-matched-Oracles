import sys; sys.argv=["x"]; exec(open("origin.py").read().split("for k,f in T_.items()")[0])
from qiskit.converters import dag_to_circuit
for k in("M2_annotated_block","M2_seed42","M3_annotated","M2_block_control"):
    c,E=T_[k](); log=[]; last=["exact" if np.allclose(Operator(c).data,E) else "WRONG"]; print(k,"input object",last[0])
    def cb(**kw):
        d=dag_to_circuit(kw["dag"]); s=j(tr(lambda:indep.of_circuit(d)),E); log.append((type(kw["pass_"]).__name__,s,[i.operation.name for i in d.data][:3]))
    transpile(c,basis_gates=["u","cx"],optimization_level=0,callback=cb); p=None
    for x in log:
        if x[1]!=p or x[0] in("HighLevelSynthesis","BasisTranslator","UnrollCustomDefinitions"): print("    ",x)
        p=x[1]
