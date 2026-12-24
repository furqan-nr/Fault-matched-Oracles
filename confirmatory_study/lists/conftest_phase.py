"""pytest plugin for the two readings of the upstream unit tests.   PHASE=usual : comparison up to global phase.   PHASE=strict : tests unchanged.
usual: Operator ==, QuantumCircuit ==, DAGCircuit == (also inside assertEqual) and numpy closeness of square complex matrices ignore the global phase,
and tests with an assertion that reads the attribute global_phase itself are left out, because such an assertion is a phase-reading check."""
import inspect,os,re
import numpy as np
MODE=os.environ.get("PHASE","strict"); _allclose=np.allclose; _assert=np.testing.assert_allclose
def aligned(a,b):
    """a multiplied by the phase that brings it closest to b, for square matrices of one size, otherwise a"""
    try: x,y=np.asarray(a),np.asarray(b)
    except Exception: return a
    if x.shape!=y.shape or x.ndim!=2 or x.shape[0]!=x.shape[1] or x.shape[0]<2 or not (np.issubdtype(x.dtype,np.number) and np.issubdtype(y.dtype,np.number)) or not (np.iscomplexobj(x) or np.iscomplexobj(y)): return a
    t=np.vdot(x,y); return x*(t/abs(t)) if abs(t)>1e-9 else a
def pytest_configure(config):
    if MODE!="usual": return
    import unittest
    from qiskit import QuantumCircuit; from qiskit.quantum_info import Operator; from qiskit.dagcircuit import DAGCircuit; from qiskit.converters import circuit_to_dag
    np.allclose=lambda a,b,*r,**k:_allclose(aligned(a,b),b,*r,**k); np.testing.assert_allclose=lambda a,b,*r,**k:_assert(aligned(a,b),b,*r,**k)
    op=Operator.__eq__; Operator.__eq__=lambda s,o:bool(op(s,o)) or (isinstance(o,Operator) and s.dim==o.dim and s.equiv(o))
    def zero(d):
        d=__import__("copy").deepcopy(d); d.global_phase=0; return d
    qe=QuantumCircuit.__eq__
    def qeq(s,o):
        if not isinstance(o,QuantumCircuit): return qe(s,o)
        a,b=s.copy(),o.copy(); a.global_phase=0; b.global_phase=0; return qe(a,b)
    QuantumCircuit.__eq__=qeq
    ae=unittest.TestCase.assertEqual
    def assertEqual(self,a,b,msg=None):
        if isinstance(a,DAGCircuit) and isinstance(b,DAGCircuit): a,b=zero(a),zero(b)
        return ae(self,a,b,msg)
    unittest.TestCase.assertEqual=assertEqual
    from test.utils import base
    for n in dir(base):
        c=getattr(base,n)
        if isinstance(c,type) and "assertEqual" in vars(c): c.assertEqual=assertEqual
def pytest_collection_modifyitems(config,items):
    if MODE!="usual": return
    keep,out=[],[]
    for i in items:
        try: s=inspect.getsource(inspect.unwrap(getattr(i,"function",None) or i.obj))
        except Exception: s=""
        n=getattr(i,"originalname",None) or i.name
        (out if re.search(r"assert\w*\s*\(?[^\n]*global_phase(?!\s*=)",s) else keep).append(i)
    config.hook.pytest_deselected(items=out); items[:]=keep
