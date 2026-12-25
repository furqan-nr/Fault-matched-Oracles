"""Second version (24 December 2026) of conftest_phase.py of release 1.8.0.
The first version missed four ways in which upstream tests read the phase of a matrix: a difference A - B followed by a norm or maximum,
matrix_equal(..., ignore_phase=False), Statevector ==, and a complex trace of A^dagger B. It also compared the phases of blocks inside control flow. So it removed mutants that change
only a phase, against the registered rule. This version covers them: up to phase, every difference of two square complex matrices in a test module is
taken after aligning their phases and a complex trace is replaced by its modulus (the module is rewritten when it is imported). The strict reading is unchanged.

pytest plugin for the two readings of the upstream unit tests.   PHASE=usual : comparison up to global phase.   PHASE=strict : tests unchanged.
usual: Operator ==, QuantumCircuit ==, DAGCircuit == (also inside assertEqual) and numpy closeness of square complex matrices ignore the global phase,
and tests with an assertion that reads the attribute global_phase itself are left out, because such an assertion is a phase-reading check."""
import importlib,inspect,os,re
import numpy as np
MODE=os.environ.get("PHASE","strict"); _allclose=np.allclose; _assert=np.testing.assert_allclose
def aligned(a,b):
    """a multiplied by the phase that brings it closest to b, for square matrices of one size, otherwise a"""
    try: x,y=np.asarray(a),np.asarray(b)
    except Exception: return a
    if x.shape!=y.shape or x.ndim!=2 or x.shape[0]!=x.shape[1] or x.shape[0]<2 or not (np.issubdtype(x.dtype,np.number) and np.issubdtype(y.dtype,np.number)) or not (np.iscomplexobj(x) or np.iscomplexobj(y)): return a
    t=np.vdot(x,y); return x*(t/abs(t)) if abs(t)>1e-9 else a
def phase_free_sub(a,b):
    """a - b, taken after aligning the phases if both are square complex matrices of one size"""
    from qiskit.quantum_info import Operator
    if isinstance(a,Operator) and isinstance(b,Operator): return Operator(aligned(a.data,b.data)-b.data) if a.dim==b.dim and a.dim[0]==a.dim[1] else a-b
    x=a.data if isinstance(a,Operator) else a; y=b.data if isinstance(b,Operator) else b
    x,y=(np.asarray(v) if isinstance(v,memoryview) else v for v in (x,y))   # .data of an array is a memoryview
    if isinstance(x,np.ndarray) and isinstance(y,np.ndarray):
        z=aligned(x,y)
        if z is not x: return z-y
    return a-b
def rewrite(path):
    import ast
    class T(ast.NodeTransformer):
        def visit_BinOp(self,n):
            self.generic_visit(n)
            return ast.copy_location(ast.Call(ast.Name("__phase_free_sub__",ast.Load()),[n.left,n.right],[]),n) if isinstance(n.op,ast.Sub) else n
        def visit_Call(self,n):
            self.generic_visit(n)
            return ast.copy_location(ast.Call(ast.Name("__phase_free_trace__",ast.Load()),[n],[]),n) if ast.unparse(n.func)=="np.trace" else n
    t=T().visit(ast.parse(open(path).read())); ast.fix_missing_locations(t); return t
def zero(c):
    """copy of a circuit with the phase of the circuit and of all blocks of its control flow set to 0"""
    from qiskit.circuit import ControlFlowOp
    if not any(isinstance(x.operation,ControlFlowOp) for x in c.data): c=c.copy(); c.global_phase=0; return c
    new=c.copy_empty_like(); new.global_phase=0
    for x in c.data:
        o=x.operation
        if isinstance(o,ControlFlowOp): o=o.replace_blocks([zero(b) for b in o.blocks])
        new._append(o,x.qubits,x.clbits)
    return new
def pytest_configure(config):
    if MODE!="usual": return
    import unittest,importlib.abc,importlib.machinery,sys
    from qiskit import QuantumCircuit; from qiskit.quantum_info import Operator,Statevector; from qiskit.dagcircuit import DAGCircuit; from qiskit.converters import dag_to_circuit
    import qiskit.quantum_info.operators.predicates as pr, builtins
    builtins.__phase_free_sub__=phase_free_sub; builtins.__phase_free_trace__=lambda t:abs(t) if np.iscomplexobj(t) else t
    al=unittest.TestCase.assertAlmostEqual
    unittest.TestCase.assertAlmostEqual=lambda self,a,b,*r,**k:al(self,abs(a),abs(b),*r,**k) if isinstance(a,(complex,np.complexfloating)) or isinstance(b,(complex,np.complexfloating)) else al(self,a,b,*r,**k)
    np.allclose=lambda a,b,*r,**k:_allclose(aligned(a,b),b,*r,**k); np.testing.assert_allclose=lambda a,b,*r,**k:_assert(aligned(a,b),b,*r,**k)
    me=pr.matrix_equal
    def matrix_equal(a,b,ignore_phase=False,*r,**k):
        x,y=np.asarray(a),np.asarray(b)
        if x.shape==y.shape and x.size>1 and (np.iscomplexobj(x) or np.iscomplexobj(y)):
            t=np.vdot(x,y); a=x*(t/abs(t)) if abs(t)>1e-9 else x
        return me(a,b,False,*r,**k)
    pr.matrix_equal=matrix_equal; import qiskit.quantum_info as qi
    for m in list(sys.modules.values()):
        if getattr(m,"__name__","").startswith("test") and hasattr(m,"matrix_equal"): m.matrix_equal=matrix_equal
    op=Operator.__eq__; Operator.__eq__=lambda s,o:bool(op(s,o)) or (isinstance(o,Operator) and s.dim==o.dim and s.equiv(o))
    sv=Statevector.__eq__; Statevector.__eq__=lambda s,o:bool(sv(s,o)) or (isinstance(o,Statevector) and s.dim==o.dim and s.equiv(o))
    qe=QuantumCircuit.__eq__; QuantumCircuit.__eq__=lambda s,o:qe(zero(s),zero(o)) if isinstance(o,QuantumCircuit) else qe(s,o)
    ae=unittest.TestCase.assertEqual
    def assertEqual(self,a,b,msg=None):
        if isinstance(a,DAGCircuit) and isinstance(b,DAGCircuit):
            try: a,b=zero(dag_to_circuit(a)),zero(dag_to_circuit(b)); return self.assertTrue(qe(a,b),msg)
            except AssertionError: raise
            except Exception: pass
        return ae(self,a,b,msg)
    unittest.TestCase.assertEqual=assertEqual
    from test.utils import base
    for n in dir(base):
        c=getattr(base,n)
        if isinstance(c,type) and "assertEqual" in vars(c): c.assertEqual=assertEqual
    config.pluginmanager.register(Rewriter(),"phase_rewriter")
class Rewriter:
    """test modules are imported from the rewritten syntax tree"""
    @__import__("pytest").hookimpl(tryfirst=True)
    def pytest_pycollect_makemodule(self,module_path,parent):
        import importlib.util,sys,types
        root=os.getcwd(); name=os.path.relpath(str(module_path),root)[:-3].replace(os.sep,".")
        if name not in sys.modules:
            importlib.import_module(name.rsplit(".",1)[0]); m=types.ModuleType(name); m.__file__=str(module_path); m.__package__=name.rsplit(".",1)[0]
            sys.modules[name]=m; exec(compile(rewrite(str(module_path)),str(module_path),"exec"),m.__dict__)
        return None
def pytest_collection_modifyitems(config,items):
    if MODE!="usual": return
    keep,out=[],[]
    for i in items:
        try: s=inspect.getsource(inspect.unwrap(getattr(i,"function",None) or i.obj))
        except Exception: s=""
        n=getattr(i,"originalname",None) or i.name
        (out if re.search(r"assert\w*\s*\(?[^\n]*global_phase(?!\s*=)",s) else keep).append(i)
    config.hook.pytest_deselected(items=out); items[:]=keep
