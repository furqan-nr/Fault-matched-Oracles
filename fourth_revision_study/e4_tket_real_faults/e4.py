"""E-4: triggers of seven tket fixes under one pytket version. usage: e4.py <fault>   (prints one JSON line)
Checks: output = equality up to phase through the qubit maps; strict = equality with phase; probe = two random states (1e-9, 1e-7);
output_ignoring_permutation = the state or unitary with the implicit wire permutation left out."""
import sys,json,warnings; warnings.filterwarnings("ignore")
import numpy as np,pytket
from pytket.circuit import Circuit,Qubit,Bit,OpType
from pytket import passes as P
try: from importlib.metadata import version; V=version("pytket")
except Exception: V="?"
def judge(U,W):
    if U.shape!=W.shape: return dict(output="shape differs",strict="shape differs",probe="shape differs")
    N=len(U); t=np.vdot(U,W)/N; r=np.random.default_rng(1); z=[]
    n=int(np.log2(N)); s=np.ones(1,complex)
    for _ in range(n): q=r.normal(size=2)+1j*r.normal(size=2); s=np.kron(s,q/np.linalg.norm(q))
    g=r.normal(size=N)+1j*r.normal(size=N); g/=np.linalg.norm(g)
    for x in(s,g): z.append(np.vdot(U@x,W@x))
    a=[np.angle(q) for q in z]; ok=all(abs(abs(q)-1)<=1e-9 for q in z) and abs(np.angle(z[0]*np.conj(z[1])))<=1e-7
    return dict(output="accept" if abs(abs(t)-1)<=1e-8 else "reject",strict="accept" if np.linalg.norm(U-W)<=1e-6 else "reject",probe="reject" if not ok else "phase" if abs(a[0])>1e-7 else "accept",overlap=round(float(abs(t)),6))
f=sys.argv[1]; o=dict(fault=f,pytket=V)
def attempt(g):
    try: return g()
    except Exception as e: return "error: "+type(e).__name__+": "+str(e)[:160]
if f=="2072":       # test added by the fix: two swaps kept as an implicit permutation
    c=Circuit(3); c.SWAP(0,1); c.SWAP(1,2); c.replace_SWAPs(); d=c.copy(); P.GreedyPauliSimp().apply(d)
    o.update(judge(c.get_unitary(),d.get_unitary())); o["permutation"]=[str(c.implicit_qubit_permutation()),str(d.implicit_qubit_permutation())]
elif f=="146":      # wire swap when a phase polynomial box is made; the implicit permutation is written through the JSON form, because this Python version has no replace_SWAPs
    def imp(c,p): j=c.to_dict(); j["implicit_permutation"]=[[["q",[a]],["q",[b]]] for a,b in enumerate(p)]; return Circuit.from_dict(j)
    def g2():
        from pytket.circuit import PhasePolyBox
        return PhasePolyBox(Circuit(2))
    def g():             # the only pass of this version that makes such boxes
        from pytket.routing import Architecture; from pytket.predicates import CompilationUnit
        c=Circuit(3); c.CX(0,1); c.Rz(.3,1); c.CX(1,2); c=imp(c,[2,1,0]); u=CompilationUnit(c); P.AASRouting(Architecture([(0,1),(1,2)]),lookahead=1).apply(u); return judge(c.get_unitary(),u.circuit.get_unitary())
    o["box_from_circuit_in_python"]=attempt(g2)[:60] if isinstance(attempt(g2),str) else "yes"; o["aas_routing"]=attempt(g)
elif f=="945":      # tests added by the fix
    def one():
        c=Circuit(); a=c.add_q_register("a",2); b=c.add_q_register("b",1); c.CX(a[0],b[0]).CX(a[1],a[0]); d=c.copy(); P.ComposePhasePolyBoxes().apply(d); P.DecomposeBoxes().apply(d); return judge(c.get_unitary(),d.get_unitary())
    def two():
        from pytket.circuit import PhasePolyBox
        c=Circuit(); a=c.add_q_register("a",2); b=c.add_q_register("b",1); c.CX(a[0],b[0]).CX(a[1],a[0]); x=Circuit(3); x.add_phasepolybox(PhasePolyBox(c),[0,1,2]); P.DecomposeBoxes().apply(x); return judge(c.get_unitary(),x.get_unitary())
    o["compose"]=attempt(one); o["add_and_decompose"]=attempt(two)
elif f=="1632":
    from sympy import Symbol; a=Symbol("a"); c=Circuit(2); c.Rx(a,0,opgroup="g"); c.CX(0,1,opgroup="h"); r=Circuit(2); r.Rx(.2,0,opgroup="g"); r.CX(0,1,opgroup="h"); c.symbol_substitution({a:.2})
    o.update(judge(r.get_unitary(),c.get_unitary())); o["groups"]=[sorted(map(str,r.opgroups)),sorted(map(str,c.opgroups))]
elif f=="1441":
    c=Circuit(3,3); c.add_bit(Bit("d",0)); c.add_bit(Bit("d",1)); c.add_c_register("e",5); c.H(1).H(2); d=c.copy(); P.FlattenRelabelRegistersPass("a").apply(d); r=Circuit(2); r.H(0).H(1)
    x=Circuit(d.n_qubits); [x.add_gate(k.op.type,k.op.params,[d.qubits.index(q) for q in k.qubits]) for k in d.get_commands()]
    o.update(judge(r.get_unitary(),x.get_unitary())); o["classical_bits"]=[c.n_bits,d.n_bits]
elif f=="861":
    def g():
        c=Circuit(3); a=c.add_c_register("a",5); b=c.add_c_register("b",5); r=c.add_c_register("c",5); c.add_classicalexpbox_bit(a[2]&b[3],[r[0]]); P.FlattenRegisters().apply(c); return str(c.get_commands()[0].op.get_exp())
    o["expression_after_flattening"]=attempt(g); o["expected"]="(c[2] & c[8])"; o.update(output="not applicable: no quantum gate",strict="not applicable",probe="not applicable")
elif f=="285":      # the changed code (MappingManager) must exist in the wheel before the fix
    def g(): import pytket.mapping as m; return "MappingManager" in dir(m)
    o["mapping_manager_in_wheel"]=attempt(g)
print(json.dumps(o))
