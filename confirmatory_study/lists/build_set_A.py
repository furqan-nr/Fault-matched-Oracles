"""Set A of the confirmatory study: applies the decisions below to every commit of the two screens and writes
set_A.csv (included) and set_A_excluded.csv (every other commit, with a reason).  No fault is run here.
usage: build_set_A.py <folder with the four clones>"""
import csv,json,subprocess,sys
R=sys.argv[1]; H=json.load(open("screen.json"))["hits"]+json.load(open("screen_second.json"))
NONE="none: takes no circuit and no operator of one"
# tool, PR, component, wrong phase, call, frozen circuits it can take, difference expected from reading (not a run), reason
INC=[
("qiskit","14078","BasisTranslator","A numeric phase in the target of a translation rule is not added","PassManager([UnrollCustomDefinitions(S,B), BasisTranslator(S,B)]).run(c), with S the session equivalence library and B = cx, rz, sx, x","all","yes",""),
("qiskit","14217","SolovayKitaev","The phase of the approximation is wrong by a factor of -1","PassManager([SolovayKitaev()]).run(c)","all","no","The output is an approximation, so a strict comparison also rejects the build with the fix"),
("qiskit","15034","sim_unitary_circuit (internal)","The matrix of a circuit lacks the phase of the circuit","qiskit._accelerate.unitary_sim.sim_unitary_circuit(c._data), compared with Operator(c)","all","yes",""),
("qiskit","15944","Template library: clifford_6_4, rzx_xz, rzx_zz1, rzx_zz2, rzx_zz3","Five template circuits lack the phase that makes them the identity",NONE,"none","no","The functions take no circuit"),
("qiskit","16201","UnrollForLoops","The phase of a loop body is added once too often","PassManager([UnrollForLoops()]).run(c)","all","no","The frozen circuits have no loop"),
("qiskit","16215","Commuting2qGateRouter","The phase of the input is added again","PassManager([Commuting2qGateRouter(SwapStrategy.from_line(range(n)))]).run(c)","all","yes",""),
("qiskit","16234","QuantumCircuit.to_instruction","A symbolic phase is left unbound","c.to_instruction()","all","no","The frozen circuits have no symbolic phase"),
("qiskit","16323","dagdependency_to_circuit","The phase is lost","dagdependency_to_circuit(circuit_to_dagdependency(c))","all","yes",""),
("qiskit","17432","TwoQubitWeylDecomposition.circuit","The returned circuit has a wrong phase for about half of all unitaries","TwoQubitWeylDecomposition(Operator(c).data).circuit()","2 qubits","yes",""),
("qiskit","17746","Pauli.__setitem__","Overwriting a Y factor leaves a wrong phase on the operator",NONE,"none","no","The method takes Pauli labels"),
("qiskit","17274","CUGate.base_gate","The base gate lacks the factor exp(i gamma)",NONE,"none","no","The property belongs to one fixed gate"),
("Cirq","7118","MatrixGate, decomposition","The decomposition loses the phase of the matrix","cirq.Circuit(cirq.decompose_once(cirq.MatrixGate(cirq.unitary(c), qid_shape=(2,)*n).on(*cirq.LineQubit.range(n))))","2 and 3 qubits","yes",""),
("Cirq","7482","MatrixGate, decomposition","The phase is computed in a wrong qubit order","as #7118","2 and 3 qubits","no","In plain qubit order the earlier code is right. In another order it can return a wrong phase or raise an exception"),
("Cirq","7717","QasmUGate, decomposition","The decomposition lacks the phase (phi + lambda)/2",NONE,"none","no","The gate acts on one qubit, the frozen circuits have two or more"),
("Cirq","8403","TwoQubitGateTabulation.compile_two_qubit_gate","actual_gate does not have the phase of the returned local gates","two_qubit_gate_product_tabulation(cirq.unitary(cirq.FSimGate(pi/4, pi/24)), 0.1, random_state=11).compile_two_qubit_gate(cirq.unitary(c)).actual_gate","2 qubits","no","The result is an approximation, so a strict comparison also rejects the build with the fix"),
("pennylane","7244","QubitUnitary, decomposition for two qubits","The decomposition loses the phase","QubitUnitary(U, wires=[0,1]).decomposition(), with U the matrix of c","2 qubits","yes",""),
("pennylane","7270","two_qubit_decomposition inside a queue","The phase gate is queued twice (introduced by #7244)","with AnnotatedQueue() as q: two_qubit_decomposition(U, wires=[0,1]); then QuantumScript.from_queue(q)","2 qubits","yes",""),
("pennylane","7619","single_qubit_fusion","The phase of the fused gates is lost","single_qubit_fusion(tape)","all","yes",""),
("pennylane","7671","Prod.simplify","Phases from products of Pauli operators are lost","qml.prod(*reversed(tape.operations)).simplify()","all","yes",""),
("pennylane","7793","rs_decomposition","The phase of the decomposition is missing","clifford_t_decomposition(tape, method='gridsynth')","all","no","The output is an approximation, so a strict comparison also rejects the build with the fix"),
("pennylane","9492","BasisState, decomposition with traced input","The phase has the wrong sign",NONE,"none","no","The operation takes a list of bits"),
("pennylane","10399","QROM, decomposition with measurements","Some measurement outcomes leave a phase of -1",NONE,"none","no","The operation takes a table of bit strings"),
("pennylane","10725","PartialUnaryStatePreparation, one index","The phase of the single coefficient is lost (#10695, merged with #10725)",NONE,"none","no","The operation takes coefficients and indices"),
]
OPEN={}
DER="one of the five faults from which the remedy was derived"
X={("qiskit",p):DER for p in("14956","17163","16402","16362","15943")}
X|={("qiskit",p):"exception, no wrong phase returned" for p in("17836","17046","16054","17137")}
X[("qiskit","16592")]="deadlock, no wrong phase returned"
X|={("pennylane",p):"exception, no wrong phase returned" for p in("9041","9247","7722")}
X|={("qiskit","15905"):"the input state is changed in place; the returned state is right, and a state is not a circuit, operation or operator",("qiskit","16082"):"changes which blocks are removed; no wrong phase returned",("qiskit","15494"):"drawing of a state",("qiskit","15357"):"drawing of a circuit",("qiskit","15917"):"drawing of a circuit",
("qiskit","17592"):"comparison of parameter expressions; the value of the phase is unchanged",("qiskit","13945"):"wrong layout record; the test only uses an input phase",("qiskit","16944"):"unitaries stay as they are when no basis is given; no wrong phase reported",("qiskit","16729"):"output wrong also up to phase",("qiskit","16530"):"exception: an empty clause cannot be unpacked into two names, so nothing was returned",("qiskit","13916"):"new plugin; its phase correction was made inside the pull request",("qiskit","16880"):"sign of a measured Pauli product, which changes outcomes; not a global phase",("qiskit","16553"):"documentation",
("qiskit","16191"):"the wrong phase existed only inside the pull request",("qiskit","15285"):"the wrong phase existed only inside the pull request",("qiskit","15459"):"the wrong phase existed only inside the pull request",("qiskit","14225"):"new pipeline; its message repeats that of #14217",("qiskit","14186"):"name and metadata lost; the phase was already kept",("qiskit","14180"):"new definitions of standard gates; no fault",("qiskit","16228"):"port; names #16054 in a footnote",
("tket","2285"):"documentation: the pass is declared not to keep the global phase",("tket","1900"):"documentation: the pass is declared not to keep the global phase",("tket","2263"):"wrong register names; the test only uses an input phase",("tket","2135"):"new pass",("tket","2105"):"angles taken modulo 2 so that Clifford gates are recognized; not a global phase",("tket","1865"):"documentation",
("Cirq","8425"):"S and its inverse exchanged; output wrong also up to phase",("Cirq","8271"):"numerical failure with an exception",("Cirq","7383"):"shorter decomposition; no wrong phase",("Cirq","7283"):"decomposition was refused; no wrong phase",("Cirq","7070"):"equality of gates; no wrong phase returned",("Cirq","7057"):"equality of gates; no wrong phase returned",("Cirq","8639"):"import of gphase was refused; new feature",("Cirq","7822"):"order of measurements and controls",("Cirq","7507"):"exception: a Clifford gate was not recognized (issue #6946)",("Cirq","7390"):"faster decomposition; no fault named",
("pennylane","8965"):"failure while tracing; the value of the phase is unchanged",("pennylane","9544"):"the wrong phase is +i or -i depending on the basis state, so the output is wrong also up to phase",("pennylane","10113"):"dispatch to a new class; no wrong phase",("pennylane","10149"):"compatibility with program capture; no wrong phase",("pennylane","10496"):"drawing",("pennylane","10132"):"drawing",("pennylane","10151"):"drawing",("pennylane","10026"):"resource count",("pennylane","10338"):"condition of a rule; no wrong phase",("pennylane","10035"):"layer missing in a loss function; not a global phase",("pennylane","10331"):"sign convention of a real matrix and nan; not a global phase",("pennylane","9871"):"interface of decomposition rules; no wrong phase"}
def default(d):
    if d.get("source") is not None or "message" in d: return "second screen: rename, port, new feature, documentation or resource count; no wrong phase repaired"
    return "a test or a resource count names the global phase; no wrong phase repaired" if d["by"]=="T" else "new feature, port, documentation or merge; no wrong phase repaired"
def pr(d):
    import re; return d.get("pr") or (re.findall(r"#(\d+)\)",d["subject"]) or ["?"])[-1]
git=lambda t,*a:subprocess.run(["git","-C",f"{R}/{t}",*a],capture_output=True,text=True,check=True).stdout.strip()
log={t:git(t,"log","--first-parent","--format=%H %cs %s").split("\n") for t in("qiskit","tket","Cirq","pennylane")}
inc=[]
for t,p,comp,wrong,call,can,exp,why in INC:
    l=[x for x in log[t] if f"(#{p})" in x]; assert len(l)==1,(t,p,l); h,date,sub=l[0].split(" ",2)
    inc.append(dict(tool=t,pull_request="#"+p,merged=date,component=comp,wrong_phase=wrong,build_before=git(t,"rev-parse",h+"^"),build_after=h,call=call,frozen_circuits_it_can_take=can,difference_expected_from_reading=exp,reason=why))
I={(r[0],r[1]) for r in INC}; done=set(); exc=[]
for d in H:
    k=(d["tool"],pr(d)); 
    if k in I: done.add(k); continue
    exc.append(dict(tool=k[0],pull_request="#"+k[1],merged=d["date"],commit=d["commit"],subject=d["subject"],screen="first" if "body" in d else "second",reason=OPEN.get(k) or X.get(k) or default(d)))
h,date,sub=[x for x in log["qiskit"] if "(#17163)" in x][0].split(" ",2)   # neither screen lists it, because its text and tests do not name a phase
exc.append(dict(tool="qiskit",pull_request="#17163",merged=date,commit=h,subject=sub,screen="none",reason=DER))
assert done==I,I-done; miss=[k for k in list(X)+list(OPEN) if k not in {(e["tool"],e["pull_request"][1:]) for e in exc}]; assert not miss,miss
def w(n,r):
    with open(n,"w",newline="") as f: c=csv.DictWriter(f,r[0]); c.writeheader(); c.writerows(r)
w("set_A.csv",inc); w("set_A_excluded.csv",exc)
named=[e for e in exc if (e["tool"],e["pull_request"][1:]) in X or (e["tool"],e["pull_request"][1:]) in OPEN]; rest=[e for e in exc if e not in named]
print(len(inc),"included;",sum(r["difference_expected_from_reading"]=="yes" for r in inc),"with an expected difference;",len(exc),"not included, of which",len(named),"with their own reason")
import collections; print(collections.Counter(r["tool"] for r in inc))
