"""Sign fault found by the campaign: reach on two generic populations, attribution, and effect in controlled use."""
import math
from campaign_defs import *
from qiskit.synthesis import TwoQubitBasisDecomposer
from qiskit.circuit.library import CXGate
def cliff(seed, n, g):
    r = random.Random(seed); c = QuantumCircuit(n)
    for _ in range(g):
        if r.random() < .5: getattr(c, r.choice(["h", "s", "x", "sx"]))(r.randrange(n))
        else: getattr(c, r.choice(["cx", "cz", "cy"]))(*r.sample(range(n), 2))
    return c
res = {"qiskit": qiskit.__version__}
for lab, mk, N in (("2q_clifford", lambda s: cliff(s, 2, 10), 1000), ("4q_clifford", lambda s: cliff(s, 4, 24), 500)):
    for o in (1, 2, 3):
        cnt = {"reject_out": 0, "phase": 0, "pi": 0}; n00 = 0
        for s in range(N):
            c = mk(s); T = transpile(c, basis_gates=BASES["cx"], optimization_level=o, seed_transpiler=7); v, d = probe(c, T)
            if c_out(c, T) != "accept": cnt["reject_out"] += 1
            if v == "phase": cnt["phase"] += 1; cnt["pi"] += abs(abs(d) - math.pi) < 1e-6
        res[f"{lab}_O{o}"] = {**cnt, "N": N}
# attribution: the decomposer alone, on the same Clifford unitaries, split by whether the [0,0] element vanishes
t = {"u00_zero": [0, 0], "u00_nonzero": [0, 0]}
for s in range(1000):
    U = Operator(cliff(s, 2, 10)).data; D = TwoQubitBasisDecomposer(CXGate(), euler_basis="ZSX")(U); z = np.vdot(U, Operator(D).data) / 4
    k = "u00_zero" if abs(U[0, 0]) < 1e-9 else "u00_nonzero"; t[k][1] += 1; t[k][0] += abs(np.angle(z)) > 1e-7
res["decomposer_wrong_phase"] = t
# controlled use: Hadamard test on the reduced 3-qubit circuit composed with its own inverse (must give P(0) = 1)
m = QuantumCircuit(3); m.ecr(1, 0); m.sdg(0); m.s(0); m.swap(2, 0); m.crx(math.pi / 2, 2, 1); m.cy(1, 2)
T = transpile(m, basis_gates=BASES["cx"], optimization_level=2, seed_transpiler=7)
V = Operator.from_circuit(T); ident = Operator(m).adjoint().data @ V.data
from qiskit.circuit.library import UnitaryGate
h = QuantumCircuit(4); h.h(0); h.append(UnitaryGate(ident).control(1), [0, 1, 2, 3]); h.h(0)
res["hadamard_test_P0"] = float(Statevector(h).probabilities([0])[0]); res["delta"] = probe(m, T)[1]; res["output_equiv"] = c_out(m, T); res["qcec"] = c_qcec(m, T)
print("JSON:" + json.dumps(res, default=float))
