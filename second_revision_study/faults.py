"""Smallest example of every fault found in the current release. Prints one JSON line: fault -> 'fault' | 'ok' | 'n/a'. Judged with hand-written expectations."""
import json, math, sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
import numpy as np, qiskit
from qiskit import QuantumCircuit, transpile; from qiskit.circuit import Parameter; from qiskit.transpiler import PassManager, CouplingMap; from qiskit.transpiler.passes import *
from qiskit.circuit.library import XGate, U2Gate, UnitaryGate
from indep import run_static, run_dyn
def amp(c): v = np.zeros((2**c.num_qubits, 1), complex); v[0] = 1; return run_static(c, v)[:, 0]
def adder():
    from qiskit.synthesis import adder_ripple_v95
    A = adder_ripple_v95(2, "fixed"); c = QuantumCircuit(A.num_qubits); c.x(0); c.x(2); c.compose(A, inplace=True); return abs(amp(c)[0b01001])**2 < .5   # 1 + 1 = 2
def adder_plugin():
    from qiskit.circuit.library import ModularAdderGate
    c = QuantumCircuit(5); c.x(0); c.x(2); c.append(ModularAdderGate(2), range(4)); T = PassManager([HighLevelSynthesis(HLSConfig(ModularAdder=["ripple_v95"]))]).run(c); return abs(amp(T)[0b01001])**2 < .5
def hoare_phase():
    c = QuantumCircuit(2); c.h(0); c.append(UnitaryGate([[0, 1], [1, 0]]).control(1), [0, 1]); c.append(UnitaryGate([[0, 1j], [1j, 0]]).control(1), [0, 1]); c.h(0); return abs(amp(HoareOptimizer()(c))[0])**2 > .9     # exact: 1/2
def hoare_open():
    c = QuantumCircuit(2); c.append(XGate().control(1, ctrl_state=0), [0, 1]); return abs(amp(HoareOptimizer()(c))[0b10])**2 < .5      # exact: target flipped
def o1q():
    c = QuantumCircuit(1); c.append(U2Gate(0, 0), [0]); c.append(U2Gate(0, 0), [0]); T = Optimize1qGates(["u1", "u2", "u3"])(c); return abs(amp(T)[1] - amp(c)[1]) > 1e-6
def swap_if():
    c = QuantumCircuit(2, 2); c.x(0); c.measure(0, 0)
    with c.if_test((c.clbits[0], 1)): c.swap(0, 1)
    c.measure(1, 1); T = OptimizeSwapBeforeMeasure()(c); v = np.zeros((4, 1), complex); v[0] = 1; return run_dyn(T, [((0, 0), v, None)], [0, 1], {b: i for i, b in enumerate(T.clbits)})[0][0] != (1, 1)
def crash(f):
    try: f(); return False
    except (ImportError, NameError): raise
    except BaseException as e:
        if "import" in repr(e): raise
        return True
def intcomp():
    from qiskit.circuit.library import IntegerComparatorGate
    c = QuantumCircuit(3); c.append(IntegerComparatorGate(2, 1), range(3)); return crash(lambda: PassManager([HighLevelSynthesis(HLSConfig(IntComp=["twos"]))]).run(c))
def dense():
    c = QuantumCircuit(1); c.x(0); return crash(lambda: transpile(c, coupling_map=CouplingMap.from_line(1), layout_method="dense", optimization_level=0))
def forloop():
    c = QuantumCircuit(1, 1)
    with c.for_loop(range(2)):
        with c.if_test((c.clbits[0], 1)): c.x(0)
    return crash(lambda: UnrollForLoops()(c))
def param():
    t = Parameter("t"); c = QuantumCircuit(2); c.cu(math.pi/2-t, t, -t, -math.pi/2, 0, 1); return crash(lambda: transpile(c, basis_gates=["rx", "ry", "cx"], optimization_level=3, seed_transpiler=1))
def clifford_annotated():
    from qiskit.circuit import AnnotatedOperation, InverseModifier; from qiskit.circuit.library import SXGate
    c = QuantumCircuit(1); c.append(AnnotatedOperation(SXGate(), InverseModifier()), [0]); c.h(0); return crash(lambda: CollectCliffords(matrix_based=True)(c))
out = {}
for f in (adder, adder_plugin, hoare_phase, hoare_open, o1q, swap_if, intcomp, dense, forloop, param, clifford_annotated):
    try: out[f.__name__] = "fault" if f() else "ok"
    except BaseException as e: out[f.__name__] = "n/a " + repr(e)[:60]
print(json.dumps(dict(version=qiskit.__version__, **out)))
