import sys; sys.path.insert(0,'.')
from indep import *; from passes import *; from passes import p; import random
def t(c,n,k): 
    try: A,B,kw=PASSES[k](c,n,random.Random(1)); return compare_static(A,B,**kw), dict(B.count_ops()), B.global_phase
    except Exception as e: return repr(e)[:150]
c=QuantumCircuit(1); c.h(0); c.x(0); print("O1q", t(c,1,"Optimize1qGates"), [ (i.operation.name,i.operation.params) for i in low(c,BASIS["u1u2u3"]).data], low(c,BASIS["u1u2u3"]).global_phase)
c=QuantumCircuit(2); c.h(0); c.swap(0,1); print("swap", t(c,2,"OptimizeSwapBeforeMeasure"))
c=QuantumCircuit(2); c.x(0); c.x(0); c.cx(0,1); c.x(1); c.cx(0,1); print("dd",t(c,2,"PadDynamicalDecoupling")); print("pd",t(c,2,"PadDelay"))
c=QuantumCircuit(3); c.x(0); c.cx(0,1); print("hoare",t(c,3,"HoareOptimizer")); 
c=QuantumCircuit(2); c.h(0); c.cx(0,1); c.s(0); c.x(0); print("cliff",t(c,2,"CollectCliffords"))
