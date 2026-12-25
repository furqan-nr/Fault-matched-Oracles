"""Set A, arms remedy, 1, 3a, 3b and 4 on one build.   usage: run_A.py <tool> <pull request> <before|after> <arm: frozen|fuzz|retro|retro_own> [number of inputs]
Writes rows/<pr>_<label>_<arm>.jsonl, one row per input. The calls are those of lists/set_A.csv, the inputs and comparisons those of release 1.7.0."""
import copy,json,os,sys,time,signal,warnings; warnings.filterwarnings("ignore")
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); R=os.environ["FMO"]; sys.path[:0]=[R+"/confirmatory_study",R+"/second_revision_study"]
tool,pr,lab,arm=sys.argv[1:5]; N=int((sys.argv[5:] or [500])[0])
class TO(BaseException): pass
def _al(*a): raise TO
class Refused(Exception): pass
pi=np.pi
def _apply(psi,M,qs):                 # copy of indep.apply, which cannot be imported without Qiskit
    import math
    m=int(math.log2(len(psi))); k=psi.shape[1]; q=len(qs); t=psi.reshape((2,)*m+(k,)); ax=[m-1-w for w in reversed(qs)]; t=np.moveaxis(t,ax,range(q)); s=t.shape
    t=(M@t.reshape(2**q,-1)).reshape(s); return np.moveaxis(t,range(q),ax).reshape(2**m,k)
if tool=="qiskit":
    import qiskit; from qiskit import QuantumCircuit; from qiskit.quantum_info import Operator; from qiskit.transpiler import PassManager
    import remedy,indep; VER=qiskit.__version__
    circuit=remedy.circuit; B=["cx","rz","sx","x"]
    def two(c):
        if c.num_qubits!=2: raise Refused("takes a two-qubit operator")
        return Operator(c).data
    def p14078(c):
        from qiskit.circuit.equivalence_library import SessionEquivalenceLibrary as S; from qiskit.transpiler.passes import BasisTranslator,UnrollCustomDefinitions
        return PassManager([UnrollCustomDefinitions(S,B),BasisTranslator(S,B)]).run(c)
    def p14217(c):
        from qiskit.transpiler.passes import SolovayKitaev; return PassManager([SolovayKitaev()]).run(c)
    def p15034(c):
        from qiskit._accelerate import unitary_sim; return unitary_sim.sim_unitary_circuit(c._data)
    def p16201(c):
        from qiskit.transpiler.passes import UnrollForLoops; return PassManager([UnrollForLoops()]).run(c)
    def p16215(c):
        from qiskit.transpiler.passes import Commuting2qGateRouter; from qiskit.transpiler.passes.routing.commuting_2q_gate_routing import SwapStrategy
        return PassManager([Commuting2qGateRouter(SwapStrategy.from_line(list(range(c.num_qubits))))]).run(c)
    def p16234(c): return c.to_instruction().definition
    def p16323(c):
        from qiskit.converters import circuit_to_dagdependency as a,dagdependency_to_circuit as b; return b(a(c))
    def p17432(c):
        U=two(c); from qiskit.synthesis import TwoQubitWeylDecomposition; return TwoQubitWeylDecomposition(U).circuit()
    call=globals()["p"+pr]; isc=lambda o:isinstance(o,QuantumCircuit)
    strict=lambda a,b:remedy.strict(a,b) if isc(b) else bool(Operator(a)==Operator(b)); usual=lambda a,b:remedy.usual(a,b) if isc(b) else bool(Operator(a).equiv(Operator(b)))
    first=lambda c:indep.of_circuit(c); second=lambda o:indep.of_circuit(o) if isc(o) else np.asarray(o)
    def fuzz(k):
        import tarfile
        global _T,_S
        if "_T" not in globals():
            t=tarfile.open(os.environ["FUZZ"]+"/qutefuzz_programs.tar.gz"); _T={m.name:t.extractfile(m).read().decode() for m in t.getmembers() if m.name.endswith(".py")}; _S=json.load(open(os.environ["FUZZ"]+"/selected.json"))
        t=_T[f"quantum_circuits/circuit{_S[k][0]}.py"]; b=t[:t.index("print(Path(__file__)")]; g={}; exec("\n".join(l for l in b.split("\n") if "helpers" not in l),g); c=g["main_circ"]
        x=QuantumCircuit(c.num_qubits); x.compose(c,range(c.num_qubits),inplace=True); return x      # one register, as every component can take it
elif tool=="Cirq":
    import cirq; from adapters import cirq_ as T; VER=cirq.__version__
    circuit,strict0,usual0=T.circuit,T.strict,T.usual
    def mg(c):
        q=sorted(c.all_qubits()); n=len(q)
        if n>3: raise Refused("no decomposition above three qubits")
        return cirq.Circuit(cirq.decompose_once(cirq.MatrixGate(cirq.unitary(c),qid_shape=(2,)*n).on(*cirq.LineQubit.range(n))))
    def tab(c):
        global _G
        if len(c.all_qubits())!=2: raise Refused("takes a two-qubit operator")
        if "_G" not in globals(): _G=cirq.two_qubit_gate_product_tabulation(cirq.unitary(cirq.FSimGate(pi/4,pi/24)),0.1,random_state=11)
        return _G.compile_two_qubit_gate(cirq.unitary(c)).actual_gate
    call={"7118":mg,"7482":mg,"8403":tab}[pr]
    def mat(o,c): return o if isinstance(o,np.ndarray) else o.unitary(qubit_order=sorted(c.all_qubits()),qubits_that_should_be_present=c.all_qubits())
    CL=lambda A,B:bool(np.allclose(A,B,atol=1e-8,rtol=1e-5))
    def strict(a,b): return CL(mat(a,a),mat(b,a))
    def usual(a,b):
        A,B_=mat(a,a),mat(b,a); t=np.vdot(A,B_); return bool(abs(t)>0) and CL(A*(t/abs(t)),B_)
    def compose(c,o):
        if isinstance(o,np.ndarray): return o
        q=sorted(c.all_qubits()); n=len(q); V=np.eye(2**n,dtype=complex)
        for op in o.all_operations(): V=_apply(V,cirq.unitary(op),[n-1-q.index(x) for x in reversed(op.qubits)]) if op.qubits else V*cirq.unitary(op).item()
        return V
    first=lambda c:compose(c,c); second=None
else:
    import pennylane as qml; from adapters import penny as T; VER=qml.__version__
    circuit=T.circuit
    def two(t):
        if t.n_study!=2: raise Refused("takes a two-qubit operator")
        return np.asarray(qml.matrix(t,wire_order=[0,1]))
    def ops(o,t): s=qml.tape.QuantumScript(list(o)); s.n_study=t.n_study; return s
    def trans(f,t,**k): (r,),_=f(t,**k); return ops(r.operations,t)
    def p7244(t): return ops(qml.QubitUnitary(two(t),wires=[0,1]).decomposition(),t)
    def p7270(t):
        U=two(t)
        from pennylane.ops.op_math.decompositions import two_qubit_unitary as m
        with qml.queuing.AnnotatedQueue() as q: m.two_qubit_decomposition(U,wires=[0,1])
        return ops(qml.tape.QuantumScript.from_queue(q).operations,t)
    def p7619(t): return trans(qml.transforms.single_qubit_fusion,t)
    def p7671(t): return qml.prod(*reversed(t.operations)).simplify()
    def p7793(t): return trans(qml.clifford_t_decomposition,t,method="gridsynth")
    call=globals()["p"+pr]
    def mat(o,t): return np.asarray(qml.matrix(o,wire_order=range(t.n_study)))
    CL=lambda A,B:bool(np.allclose(A,B,atol=1e-8,rtol=1e-5))
    def strict(a,b): return CL(mat(a,a),mat(b,a))
    def usual(a,b):
        A,B_=mat(a,a),mat(b,a); t=np.vdot(A,B_); return bool(abs(t)>0) and CL(A*(t/abs(t)),B_)
    def compose(t,o):
        n=t.n_study
        def go(op,V):
            nm=type(op).__name__
            if nm=="Prod":
                for x in reversed(op.operands): V=go(x,V)
                return V
            if nm=="SProd": return complex(op.scalar)*go(op.base,V)
            if nm=="GlobalPhase": return V*np.exp(-1j*float(op.data[0]))
            if nm=="Identity": return V
            if nm=="Sum": return sum(go(x,V) for x in op.operands)
            w=list(op.wires); return _apply(V,np.asarray(qml.matrix(op,wire_order=w)),[n-1-x for x in reversed(w)])
        V=np.eye(2**n,dtype=complex)
        for op in (o.operations if hasattr(o,"operations") else [o]): V=go(op,V)
        return V
    first=lambda t:compose(t,t); second=None
def judge(c,o):
    """equal | phase | different, from a simulator that does not use the comparison of the tool"""
    A=first(c); B_=second(o) if second else compose(c,o); t=np.vdot(A,B_)/len(A)
    return "different" if abs(abs(t)-1)>1e-7 or not np.allclose(A*t,B_,atol=1e-6) else ("equal" if abs(t-1)<1e-7 else "phase")
def retro(c):
    """semantic verdict of RetroQ, unchanged code: variants whose expectation value differs from its baseline"""
    sys.path.insert(0,os.environ["RETROQ"])
    import types; from core.expectation import Expectation
    if tool=="qiskit":
        from qiskit.transpiler.basepasses import TransformationPass; from qiskit.converters import circuit_to_dag,dag_to_circuit; import qiskit_files.qiskit_helpers as h
        class Z(TransformationPass):
            def run(self,dag): return circuit_to_dag(call(dag_to_circuit(dag)))
        r=h.run_qiskit_retroq(lambda:c.copy(),Z,Expectation("unchanged"))
    else:
        import pennylane_files.pennylane_helpers as h
        def target():
            for o in c.operations: qml.apply(copy.copy(o))      # a copy, because an adjoint removes the same object from the queue
        def comp(f,**k):
            def g(*a,**kw):
                with qml.queuing.QueuingManager.stop_recording():
                    s=qml.tape.make_qscript(f)(*a,**kw); s=ops(s.operations,c); o=call(s)
                for x in (o.operations if hasattr(o,"operations") else [o]): qml.apply(x)
            return g
        r=h.run_pennylane_retroq(target,comp,{},Expectation("unchanged"))
    return [d["detail"] for s in ("stage_1_differences","stage_2_differences") for d in r[s] if not d["differences"]["expectation_value"]["ok"]]
def own(k):
    if tool=="qiskit":
        c=QuantumCircuit(2)
        if k==0: c.swap(0,1); c.crz(3.2,0,1); c.swap(0,1)
        else: c.ry(0.,0)                                     # its symbolic angle d*0
        return c
    U=1/np.sqrt(2)*np.array([[1,1],[1,-1]]); t=[[qml.QubitUnitary(U,0),qml.adjoint(qml.QubitUnitary(U,0))],[qml.Hadamard(0),qml.RZ(.1,0)],[qml.Hadamard(0),qml.PauliZ(0),qml.Hadamard(0),qml.RZ(.1,0)],[qml.Hadamard(0),qml.Hadamard(0)]][k]
    s=qml.tape.QuantumScript(t); s.n_study=1; return s
if __name__=="__main__":
    signal.signal(signal.SIGALRM,_al); os.makedirs(H+"/rows",exist_ok=True); fn=f"{H}/rows/{pr}_{lab}_{arm}.jsonl"
    done={json.loads(l)["i"] for l in open(fn)} if os.path.exists(fn) else set(); F=open(fn,"a")
    if arm=="retro_own": N=2 if tool=="qiskit" else 4
    get=dict(frozen=circuit,retro=circuit,fuzz=globals().get("fuzz"),retro_own=own)[arm]
    for i in range(N):
        if i in done: continue
        d=dict(i=i)
        try:
            signal.alarm(60); c=get(i); t=time.perf_counter()
            if arm.startswith("retro"): d["flagged"]=retro(c)
            else: o=call(c.copy() if tool!="pennylane" else c); d["t_call"]=round(time.perf_counter()-t,5); t=time.perf_counter(); d["strict"]=strict(c,o); d["usual"]=usual(c,o); d["t_cmp"]=round(time.perf_counter()-t,5); d["judge"]=judge(c,o)
            signal.alarm(0)
        except TO: d["error"]="time limit"
        except Refused as x: signal.alarm(0); d["refused"]=str(x)
        except Exception as x: signal.alarm(0); d["error"]=type(x).__name__+": "+str(x)[:200]
        d["t"]=round(time.perf_counter()-t,4); F.write(json.dumps(d)+"\n"); F.flush()
    print(tool,VER,pr,lab,arm,"done",flush=True)
