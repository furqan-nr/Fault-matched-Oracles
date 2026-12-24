"""Set B: how each mutated file is reached. CALLS[file] = (component, list of calls, upstream test files).
A call takes a circuit and returns a circuit or a matrix. A circuit exposes a mutant when at least one call of its file gives a strict difference.
An empty list means that the component takes neither a circuit nor the operator of one, so no frozen circuit can reach it.
A call that cannot take a circuit raises, which counts as not detected."""
import math
T="test/python/transpiler/";Y="test/python/synthesis/";C="test/python/circuit/";QI="test/python/quantum_info/operators/"
IBM=["cx","rz","sx","x"]; CLIFF=["h","s","sdg","x","y","z","sx","sxdg","cx","cz"]
def pm(*p):
    from qiskit.transpiler import PassManager
    return PassManager(list(p)).run
def to(basis):   # translation in front of a pass that needs a given gate set
    from qiskit.circuit.equivalence_library import SessionEquivalenceLibrary as S; from qiskit.transpiler.passes import BasisTranslator,UnrollCustomDefinitions
    return UnrollCustomDefinitions(S,basis),BasisTranslator(S,basis)
def P(name,*a,front=None,blocks=False,**k):
    def f(c):
        import qiskit.transpiler.passes as p
        F=list(to(front)) if front else []
        if blocks: F+=[p.Collect2qBlocks(),p.ConsolidateBlocks(force_consolidate=True)]
        return pm(*F,getattr(p,name)(*a,**k))(c)
    return f
def U(c):
    from qiskit.quantum_info import Operator
    return Operator(c).data
def two(c):
    if c.num_qubits!=2: raise ValueError("takes a two-qubit operator")
    return U(c)
def weyl(c):
    from qiskit.synthesis import TwoQubitWeylDecomposition; return TwoQubitWeylDecomposition(two(c)).circuit()
def kak(**k):
    def f(c):
        from qiskit.synthesis import TwoQubitBasisDecomposer; from qiskit.circuit.library import CXGate; return TwoQubitBasisDecomposer(CXGate(),**k)(two(c))
    return f
def rxx(c):
    from qiskit.synthesis import TwoQubitControlledUDecomposer; from qiskit.circuit.library import RXXGate; return TwoQubitControlledUDecomposer(RXXGate)(two(c))
def shannon(c):
    from qiskit.synthesis import qs_decomposition; return qs_decomposition(U(c))
def sim(c):
    from qiskit._accelerate import unitary_sim; return unitary_sim.sim_unitary_circuit(c._data)
def router(c):
    from qiskit.transpiler.passes import Commuting2qGateRouter; from qiskit.transpiler.passes.routing.commuting_2q_gate_routing import SwapStrategy
    return pm(Commuting2qGateRouter(SwapStrategy.from_line(list(range(c.num_qubits)))))(c)
def direction(c):
    from qiskit.transpiler import CouplingMap; from qiskit.transpiler.passes import BasicSwap,GateDirection
    m=CouplingMap([[i,i+1] for i in range(c.num_qubits-1)]); b=["ecr","rz","sx","x"]
    from qiskit.transpiler.passes import Unroll3qOrMore
    s=CouplingMap([[i,i+1] for i in range(c.num_qubits-1)]+[[i+1,i] for i in range(c.num_qubits-1)])
    return pm(Unroll3qOrMore(basis_gates=b),BasicSwap(s),*to(b),GateDirection(m))(c)
def dd(c):
    from qiskit.circuit.library import XGate; from qiskit.transpiler import InstructionDurations; from qiskit.transpiler.passes import ALAPScheduleAnalysis,PadDynamicalDecoupling
    d=InstructionDurations([("cx",None,300),("rz",None,0),("sx",None,50),("x",None,50)],dt=1)
    return pm(*to(IBM),ALAPScheduleAnalysis(d),PadDynamicalDecoupling(d,[XGate(),XGate()]))(c)
EULER=[["u3"],["u1","u2","u3"],["u"],["p","sx"],["u1","rx"],["r"],["rz","ry"],["rz","rx"],["rx","rz"],["rx","ry"],["rz","sx","x"],["rz","sx"]]
hls=[P("HighLevelSynthesis",basis_gates=["cx","u"])]
S,R="crates/synthesis/src/","crates/transpiler/src/"; O="qiskit/transpiler/passes/"
CALLS={
S+"clifford/bm_synthesis.rs":("synth_clifford_bm",[],[Y+"test_clifford_sythesis.py"]),
S+"clifford/random_clifford.rs":("random_clifford",[],[QI+"symplectic/test_clifford.py"]),
S+"clifford/utils.rs":("synth_clifford_greedy",[],[Y+"test_clifford_sythesis.py"]),
S+"cnotdihedral/dihedral.rs":("CNOTDihedral",[],[QI+"test_dihedral.py"]),
S+"diagonal.rs":("DiagonalGate",[],[C+"library/test_diagonal.py",C+"test_diagonal_gate.py"]),
S+"uc_gate.rs":("UCGate",[],[C+"test_uc.py"]),
S+"discrete_basis/basic_approximations.rs":("SolovayKitaev",[P("SolovayKitaev")],[T+"test_solovay_kitaev.py"]),
S+"discrete_basis/math.rs":("SolovayKitaev",[P("SolovayKitaev")],[T+"test_solovay_kitaev.py"]),
S+"euler_one_qubit_decomposer.rs":("Optimize1qGatesDecomposition",[P("Optimize1qGatesDecomposition",b,front=IBM if b==["rz","ry"] else b+["cx"]) for b in EULER],[T+"test_optimize_1q_decomposition.py",Y+"test_synthesis.py"]),
S+"evolution/mcts.rs":("PauliEvolutionGate",[],[C+"library/test_evolution_gate.py"]),
S+"evolution/pauli_network.rs":("PauliEvolutionGate",[],[C+"library/test_evolution_gate.py"]),
S+"pauli_evolution.rs":("PauliEvolutionGate",[],[C+"library/test_evolution_gate.py"]),
S+"linear_phase/cx_cz_depth_lnn.rs":("synth_cx_cz_depth_line_my",[],[Y+"test_cx_cz_synthesis.py"]),
S+"matrix/sim.rs":("sim_unitary_circuit",[sim],[QI+"test_operator.py"]),
S+"matrix/two_qubit.rs":("ConsolidateBlocks",[P("ConsolidateBlocks",force_consolidate=True)],[T+"test_consolidate_blocks.py"]),
S+"multi_controlled/mcx.rs":("HighLevelSynthesis",hls,[Y+"test_multi_controlled_synthesis.py"]),
S+"qft/qft_decompose_lnn.rs":("synth_qft_line",[],[Y+"test_qft_synthesis.py"]),
S+"ross_selinger.rs":("SynthesizeRZRotations",[P("SynthesizeRZRotations",front=IBM)],[T+"test_synthesize_rz_rotations.py",T+"test_ross_selinger.py"]),
S+"two_qubit_decompose/basis_decomposer.rs":("TwoQubitBasisDecomposer",[kak(),kak(euler_basis="ZSX",pulse_optimize=True),shannon],[Y+"test_synthesis.py",Y+"test_qsd_synthesis.py"]),
S+"two_qubit_decompose/controlled_u_decomposer.rs":("TwoQubitControlledUDecomposer",[rxx],[Y+"test_synthesis.py"]),
S+"two_qubit_decompose/weyl_decomposition.rs":("TwoQubitWeylDecomposition",[weyl],[Y+"test_synthesis.py",Y+"test_weyl.py"]),
R+"commutation_checker.rs":("CommutativeInverseCancellation",[P("CommutativeInverseCancellation")],[C+"test_commutation_checker.py",T+"test_commutative_inverse_cancellation.py"]),
R+"passes/commutation_cancellation.rs":("CommutativeCancellation",[P("CommutativeCancellation")],[T+"test_commutative_cancellation.py"]),
R+"passes/consolidate_blocks.rs":("ConsolidateBlocks",[P("ConsolidateBlocks",basis_gates=IBM)],[T+"test_consolidate_blocks.py"]),
R+"passes/convert_to_pauli_rotations.rs":("ConvertToPauliRotations",[P("ConvertToPauliRotations")],[T+"test_convert_to_pauli_rotations.py"]),
R+"passes/gate_direction.rs":("GateDirection",[direction],[T+"test_gate_direction.py"]),
R+"passes/high_level_synthesis.rs":("HighLevelSynthesis",hls,[T+"test_high_level_synthesis.py"]),
R+"passes/litinski_transformation.rs":("LitinskiTransformation",[P("LitinskiTransformation",front=CLIFF+["rz"])],[T+"test_litinski_transformation.py"]),
R+"passes/optimize_clifford_t.rs":("OptimizeCliffordT",[P("OptimizeCliffordT",front=CLIFF+["t","tdg","rz"])],[T+"test_optimize_clifford_t.py"]),
R+"passes/split_2q_unitaries.rs":("Split2QUnitaries",[P("Split2QUnitaries",blocks=True)],[T+"test_split_2q_unitaries.py"]),
R+"passes/substitute_pi4_rotations.rs":("SubstitutePi4Rotations",[P("SubstitutePi4Rotations",front=CLIFF+["rz"])],[T+"test_substitute_pi4_rotations.py"]),
R+"passes/unitary_synthesis/mod.rs":("UnitarySynthesis",[P("UnitarySynthesis",basis_gates=IBM,blocks=True)],[T+"test_unitary_synthesis.py"]),
O+"basis/decompose.py":("Decompose",[P("Decompose")],[T+"test_decompose.py"]),
O+"optimization/optimize_1q_gates.py":("Optimize1qGates",[P("Optimize1qGates",front=["u1","u2","u3","cx"])],[T+"test_optimize_1q_gates.py"]),
O+"optimization/optimize_annotated.py":("OptimizeAnnotated",[P("OptimizeAnnotated",basis_gates=["cx","u","id"])],[T+"test_optimize_annotated.py"]),
O+"routing/commuting_2q_gate_routing/commuting_2q_gate_router.py":("Commuting2qGateRouter",[router],[T+"test_swap_strategy_router.py"]),
O+"scheduling/padding/dynamical_decoupling.py":("PadDynamicalDecoupling",[dd],[T+"test_dynamical_decoupling.py"]),
O+"synthesis/hls_plugins.py":("HighLevelSynthesis",hls,[T+"test_high_level_synthesis.py"]),
O+"utils/unroll_forloops.py":("UnrollForLoops",[P("UnrollForLoops")],[T+"test_unroll_forloops.py"]),
}
def verdict(c,out):
    """strict and up-to-phase verdict of one output, with the frozen comparison"""
    from qiskit.quantum_info import Operator
    a=Operator(c); b=Operator.from_circuit(out) if hasattr(out,"global_phase") else Operator(out); return bool(a==b),bool(a.equiv(b))
