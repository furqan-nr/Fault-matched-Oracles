import os,json,hashlib
CLS,KIND,OUT,ARM=os.environ["MUT_CLASS"],os.environ["MUT_KIND"],os.environ["MUT_OUT"],os.environ.get("MUT_ARM","A")
hits=[0]; log={}
def sig(d): return [(n.name,tuple(d.find_bit(q).index for q in n.qargs),[str(p)[:60] for p in n.op.params] if len(n.qargs)<4 else 0) for n in d.topological_op_nodes()]
def pytest_configure(config):
    import math,qiskit.transpiler.passes as P; from qiskit.dagcircuit import DAGCircuit; from qiskit.circuit.library import RXGate,XGate; from qiskit.quantum_info import Operator
    from qiskit.quantum_info.operators.predicates import matrix_equal
    if ARM!="A":
        def equiv(self,other,rtol=None,atol=None):
            if not isinstance(other,Operator):
                try: other=Operator(other)
                except Exception: return False
            if self.dim!=other.dim: return False
            if ARM in "CD": a,r=1e-6,0.
            else: a=self.atol if atol is None else atol; r=self.rtol if rtol is None else rtol
            return bool(matrix_equal(self.data,other.data,ignore_phase=ARM=="C",rtol=r,atol=a))
        Operator.equiv=equiv
    C=getattr(P,CLS); old=C.run
    def run(self,dag,*a,**k):
        try: s=sig(dag)
        except Exception: s=None
        r=old(self,dag,*a,**k); o=r if isinstance(r,DAGCircuit) else dag
        try:
            g=sig(o) if s is not None else None
            if s is not None and g!=s:
                kind=KIND
                if kind.startswith("cond_"):
                    if hashlib.sha1(repr(g).encode()).digest()[0]>=64: return r
                    kind=kind[5:]
                if kind=="none": hits[0]+=1
                elif kind.startswith("phase"): o.global_phase=o.global_phase+{"phase":.3,"phase_small":1e-3,"phase_pi":math.pi}[kind]; hits[0]+=1
                elif o.num_qubits():
                    if kind=="gate": o.apply_operation_back(RXGate(.3),(o.qubits[0],)); hits[0]+=1
                    elif kind=="gate_front": o.apply_operation_front(RXGate(.3),(o.qubits[0],)); hits[0]+=1
                    elif kind=="gate_x": o.apply_operation_back(XGate(),(o.qubits[0],)); hits[0]+=1
                    elif kind=="gate_drop":
                        n=[x for x in o.topological_op_nodes() if not x.is_control_flow() and x.name not in("measure","barrier","delay")]
                        if n: o.remove_op_node(n[-1]); hits[0]+=1
        except Exception: pass
        return r
    C.run=run
import pytest
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    if call.when=="setup": hits[0]=0
    o=yield; r=o.get_result()
    if call.when=="call": log[item.nodeid]=[r.outcome,hits[0]]
def pytest_sessionfinish(session): json.dump(log,open(OUT,"w"))
