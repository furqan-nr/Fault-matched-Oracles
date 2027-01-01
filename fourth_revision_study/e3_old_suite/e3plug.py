"""pytest plug-in of E-3. E3_FAULT names the fault, E3_ARM is A (original comparison) or B (Operator.equiv reads the phase; same code as arm B of the test-suite study)."""
import os,json,itertools,cmath
import numpy as np
FAULT,ARM,OUT=os.environ["E3_FAULT"],os.environ["E3_ARM"],os.environ["E3_OUT"]
dev=[]; log={}; calls=[0]
def note(A,B,perm=False):
    """A, B matrices; records a pure phase difference above 1e-6"""
    if A.shape!=B.shape: return
    N=A.shape[0]; n=int(round(np.log2(N))); P=[None]
    if perm and n<=6: P=itertools.permutations(range(n))
    for p in P:
        W=B if p is None else B[_w(n,p)]
        t=np.vdot(A,W)/N
        if abs(abs(t)-1)<1e-7:
            if abs(cmath.phase(t))>1e-6: dev.append(float(cmath.phase(t)))
            return
def _w(n,p): x=np.arange(2**n); return sum(((x>>i)&1)<<p[i] for i in range(n))
def pytest_configure(config):
    import qiskit.transpiler.passes as QP; from qiskit.dagcircuit import DAGCircuit; from qiskit.converters import dag_to_circuit; from qiskit.quantum_info import Operator
    from qiskit.quantum_info.operators.predicates import matrix_equal
    raw=Operator.__init__
    if ARM=="B":
        def equiv(self,other,rtol=None,atol=None):
            if not isinstance(other,Operator):
                try: other=Operator(other)
                except Exception: return False
            if self.dim!=other.dim: return False
            return bool(matrix_equal(self.data,other.data,ignore_phase=False,rtol=self.rtol if rtol is None else rtol,atol=self.atol if atol is None else atol))
        Operator.equiv=equiv
    def mat(d):
        if d.num_qubits()>8: return None
        try: return Operator(dag_to_circuit(d)).data
        except Exception: return None
    def wrap(C,perm=False):
        old=C.run
        def run(self,dag,*a,**k):
            try: A=mat(dag)
            except Exception: A=None
            r=old(self,dag,*a,**k); calls[0]+=1
            if A is not None and isinstance(r,DAGCircuit):
                B=mat(r)
                if B is not None: note(A,B,perm)
            return r
        C.run=run
    if FAULT=="17163":
        wrap(QP.UnitarySynthesis); import qiskit.synthesis as S; D=S.TwoQubitBasisDecomposer; old=D.__call__
        def call(self,U,*a,**k):
            r=old(self,U,*a,**k); calls[0]+=1
            try:
                A=np.asarray(getattr(U,"data",U) if not hasattr(U,"to_matrix") else U.to_matrix(),complex); B=Operator(r if not isinstance(r,DAGCircuit) else dag_to_circuit(r)).data; note(A,B)
            except Exception: pass
            return r
        D.__call__=call
    else: wrap(getattr(QP,{"14956":"CommutativeCancellation","16402":"CommutativeCancellation","16362":"BasicSwap","15943":"TemplateOptimization"}[FAULT]),FAULT=="16362")
import pytest
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    if call.when=="setup": dev.clear(); calls[0]=0
    o=yield; r=o.get_result()
    if call.when=="call": log[item.nodeid.split("test/python/")[-1]]=[r.outcome,calls[0],len(dev),dev[:3],(str(call.excinfo.value).strip().split("\n")[0][:160] if call.excinfo else "")]
    elif call.when=="setup" and r.outcome!="passed": log[item.nodeid.split("test/python/")[-1]]=["setup "+r.outcome,0,0,[],""]
def pytest_sessionfinish(session): json.dump(log,open(OUT,"w"),indent=0)
