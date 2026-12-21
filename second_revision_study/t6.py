import sys; sys.path.insert(0,'.')
from passes import *; import random, traceback
c=QuantumCircuit(2); c.x(0); c.cx(0,1)
try: PASSES["PadDynamicalDecoupling"](c,2,random.Random(1))
except Exception: traceback.print_exc()
