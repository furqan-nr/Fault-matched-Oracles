"""Two operator errors that E-7 met besides the five faults, as two-gate examples. One line per build. usage: extra.py <label>"""
import sys; from e7 import *; from qiskit import QuantumCircuit
a=QuantumCircuit(2); a.swap(1,0); a.crz(0.7,0,1)
b=QuantumCircuit(1); b.rx(0.,0); b.sxdg(0)
def v(f,c):
    try: return compare_static(c,RUN[f](c))[0]
    except Exception as e: return "error "+type(e).__name__+" "+str(e)[:60]
def tr(c,l):
    try: return compare_static(c,transpile(c,basis_gates=CX,optimization_level=l,seed_transpiler=7,qubits_initially_zero=False))[0]
    except Exception as e: return "error"
print(json.dumps(dict(build=sys.argv[1],swap_crz_TemplateOptimization=v("15943",a),swap_crz_CommutativeCancellation=v("16402",a),swap_crz_transpile=[tr(a,l) for l in range(4)],rx0_sxdg_CommutativeCancellation=v("16402",b),rx0_sxdg_transpile=[tr(b,l) for l in range(4)])))
