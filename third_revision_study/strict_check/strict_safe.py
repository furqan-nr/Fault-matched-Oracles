"""Guarded entry point for the strict check: anything outside unitary circuits with numeric parameters is 'unsupported'."""
import os as _os; ROOT=_os.environ.get("FMO_ROOT") or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"../.."))  # repository root
import sys; sys.path.insert(0,ROOT+"/second_revision_study")
import strict_qcec as S
class Unsupported(Exception): pass
def scan(c,depth=0):
    if depth>50: raise Unsupported("definition nested too deeply")
    if c.parameters or getattr(c.global_phase,"parameters",None): raise Unsupported("symbolic parameter or phase")
    for i in c.data:
        op=i.operation
        if op.name=="barrier": continue
        if i.clbits or hasattr(op,"blocks") or op.name in("measure","reset","store","initialize","delay"): raise Unsupported(f"non-unitary, timed or classical instruction: {op.name}")
        if op.name in S.KEEP or op.name=="global_phase": continue
        d=getattr(op,"definition",None)
        if d is None: raise Unsupported(f"no definition: {op.name}")
        scan(d,depth+1)
def strict(P,T,**k):
    try: scan(P); scan(T)
    except Unsupported as e: return f"unsupported: {e}"
    return S.strict(P,T,**k)
