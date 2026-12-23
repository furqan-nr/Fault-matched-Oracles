"""The frozen circuits for tket, Cirq and PennyLane, with the strict and the phase-free comparison.
make : python adapters.py make       (Qiskit 2.6.3) expands gates without a counterpart in one of the three tools by Qiskit's own definitions and writes circuits_portable.json
use  : from adapters import tket,cirq_,penny ;  tket.circuit(i), tket.strict(before,after), tket.usual(before,after)
Gates that a tool has are passed as they are, so the inputs stay as varied as the tool allows. Every circuit keeps its input phase.
u, u3 and u2 become p, ry, p, which is exact. The comparison uses the tolerances of Qiskit's Operator (1e-8 absolute, 1e-5 relative)."""
import json,math,os,sys
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); PI=math.pi
NATIVE="h x y z s sdg t tdg sx sxdg rx ry rz p cx cz cy ch swap ccx ccz cswap cp crx cry crz rxx ryy rzz iswap ecr".split()
SAME={"u1":"p","cu1":"cp"}
def make():
    from qiskit.circuit.library import get_standard_gate_name_mapping as names
    g=names(); D=json.load(open(H+"/circuits.json")); out=[]
    def add(nm,p,q,o):
        nm=SAME.get(nm,nm)
        if nm=="id": return 0.
        if nm in NATIVE: o.append([nm,p,q]); return 0.
        if nm in("u","u3","u2"):
            t,f,l=p if len(p)==3 else (PI/2,*p); o+=[["p",[l],q],["ry",[t],q],["p",[f],q]]; return 0.
        d=g[nm].base_class(*p).definition; ph=float(d.global_phase)
        for x in d.data: ph+=add(x.operation.name,[float(v) for v in x.operation.params],[q[d.find_bit(b).index] for b in x.qubits],o)
        return ph
    for c in D:
        o=[]; ph=c["phase"]
        for nm,p,q in c["gates"]: ph+=add(nm,p,q,o)
        out.append(dict(n=c["n"],phase=ph,gates=o))
    json.dump(out,open(H+"/circuits_portable.json","w"))
_c=None
def _get(i):
    global _c
    if _c is None: _c=json.load(open(H+"/circuits_portable.json"))
    return _c[i]
class _Tool:
    def strict(s,a,b): return bool(np.allclose(s.matrix(a),s.matrix(b),atol=1e-8,rtol=1e-5))
    def usual(s,a,b):
        A,B=s.matrix(a),s.matrix(b); t=np.vdot(A,B); return bool(abs(t)>0 and np.allclose(A*(t/abs(t)),B,atol=1e-8,rtol=1e-5))
def _little(M):                                  # big-endian matrix -> the order of Qiskit
    n=int(round(math.log2(len(M)))); r=[int(format(k,f"0{n}b")[::-1],2) for k in range(2**n)]; return M[np.ix_(r,r)]
class _Tket(_Tool):
    T=dict(h="H",x="X",y="Y",z="Z",s="S",sdg="Sdg",t="T",tdg="Tdg",sx="SX",sxdg="SXdg",rx="Rx",ry="Ry",rz="Rz",p="U1",cx="CX",cz="CZ",cy="CY",ch="CH",swap="SWAP",ccx="CCX",ccz="CnZ",cswap="CSWAP",cp="CU1",crx="CRx",cry="CRy",crz="CRz",rxx="XXPhase",ryy="YYPhase",rzz="ZZPhase",iswap="ISWAPMax",ecr="ECR")
    def circuit(s,i):
        from pytket import Circuit,OpType
        d=_get(i); c=Circuit(d["n"]); c.add_phase(d["phase"]/PI)
        for nm,p,q in d["gates"]: c.add_gate(getattr(OpType,s.T[nm]),[v/PI for v in p],q)
        return c
    def matrix(s,c): return _little(np.asarray(c.get_unitary()))
class _Cirq(_Tool):
    def circuit(s,i):
        import cirq
        d=_get(i); q=cirq.LineQubit.range(d["n"]); P=lambda a:cirq.ZPowGate(exponent=a/PI)
        one=dict(h=cirq.H,x=cirq.X,y=cirq.Y,z=cirq.Z,s=cirq.S,sdg=cirq.S**-1,t=cirq.T,tdg=cirq.T**-1,sx=cirq.X**.5,sxdg=cirq.X**-.5,cx=cirq.CNOT,cz=cirq.CZ,cy=cirq.Y.controlled(),ch=cirq.H.controlled(),swap=cirq.SWAP,ccx=cirq.CCX,ccz=cirq.CCZ,cswap=cirq.CSWAP,iswap=cirq.ISWAP)
        par=dict(rx=cirq.rx,ry=cirq.ry,rz=cirq.rz,p=P,cp=lambda a:cirq.CZPowGate(exponent=a/PI),crx=lambda a:cirq.rx(a).controlled(),cry=lambda a:cirq.ry(a).controlled(),crz=lambda a:cirq.rz(a).controlled(),
                 rxx=lambda a:cirq.XXPowGate(exponent=a/PI,global_shift=-.5),ryy=lambda a:cirq.YYPowGate(exponent=a/PI,global_shift=-.5),rzz=lambda a:cirq.ZZPowGate(exponent=a/PI,global_shift=-.5))
        c=cirq.Circuit(cirq.global_phase_operation(np.exp(1j*d["phase"])),[cirq.I(x) for x in q])
        for nm,p,w in d["gates"]:
            w=[q[k] for k in w]
            if nm=="ecr":                               # Cirq has no ECR gate; Qiskit's definition: rzx(pi/4), x, rzx(-pi/4)
                r=lambda a:[cirq.H(w[1]),cirq.CNOT(*w),cirq.rz(a)(w[1]),cirq.CNOT(*w),cirq.H(w[1])]
                c.append(r(PI/4)+[cirq.X(w[0])]+r(-PI/4)); continue
            c.append((par[nm](*p) if p else one[nm])(*w))
        return c
    def matrix(s,c):
        import cirq
        return _little(cirq.unitary(c))
class _Penny(_Tool):
    def circuit(s,i):
        import pennylane as qml
        d=_get(i); X=qml.adjoint; o=[qml.GlobalPhase(-d["phase"],wires=0)]
        one=dict(h=qml.Hadamard,x=qml.PauliX,y=qml.PauliY,z=qml.PauliZ,s=qml.S,t=qml.T,sx=qml.SX,cx=qml.CNOT,cz=qml.CZ,cy=qml.CY,ch=qml.CH,swap=qml.SWAP,ccx=qml.Toffoli,ccz=qml.CCZ,cswap=qml.CSWAP,iswap=qml.ISWAP,ecr=qml.ECR)
        par=dict(rx=qml.RX,ry=qml.RY,rz=qml.RZ,p=qml.PhaseShift,cp=qml.ControlledPhaseShift,crx=qml.CRX,cry=qml.CRY,crz=qml.CRZ,rxx=qml.IsingXX,ryy=qml.IsingYY,rzz=qml.IsingZZ)
        for nm,p,w in d["gates"]:
            if nm in("sdg","tdg","sxdg"): o.append(X(one[nm[:-2]](wires=w)))
            else: o.append((par[nm](*p,wires=w) if p else one[nm](wires=w)))
        t=qml.tape.QuantumScript(o); t.n_study=d["n"]; return t
    def matrix(s,t):
        import pennylane as qml
        n=getattr(t,"n_study",None) or max(t.wires)+1; return _little(np.asarray(qml.matrix(t,wire_order=range(n))))
tket,cirq_,penny=_Tket(),_Cirq(),_Penny()
if __name__=="__main__" and sys.argv[1:]==["make"]: make()
