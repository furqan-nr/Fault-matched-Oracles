# Set B: details fixed before the first mutant was built (24 December 2026)

The registration (v1.7.0) and the lists (v1.8.0) hold the rules. This note settles what they leave open.

- Build: Rust mutants with `cargo build --release`, link-time optimization off and 16 codegen units, to save time. The same settings give the reference without a mutant.
- Kept: the mutant builds, and no upstream test of its file fails up to phase that passes without a mutant. A time limit of 8 times the reference (at least 120 s), or a crash of the test run, counts as a failure.
- Reference: every call is run once without a mutant on every input. An input that the comparison rejects there, or that the call refuses there, cannot expose a mutant.
- Order of inputs: 0 to 499, dealt out to parallel processes. The first input that exposes the mutant gives detection for all three budgets. Each process then continues up to 20 inputs further and records whether the independent simulator calls a difference a phase.
- Phase-affecting, by machine: the strict comparison on the frozen circuits or on the fuzz programs meets a difference that the independent simulator calls a phase, or RetroQ or a strict upstream test reports the mutant. For the last two, and for all survivors, the difference is examined by hand.
- RetroQ is unchanged (commit 437ada3). Its third Qiskit variant leaves out the inverse, so it reports most circuits even without a mutant. Each variant therefore counts on its own (`variant`), which favours the tool. The verdict of the whole tool is given beside it (`whole`).
- RetroQ gets the first 100 frozen circuits, the primary budget. One input costs it at least eight runs of the component, so 500 would take several times longer than all other arms together.
- A call that returns a matrix, not a circuit, cannot be given to RetroQ.
- 60 s per input, as registered. A crash of an arm is recorded and counts as not detected.
- An exception that the mutant causes on an input counts as not detected and is listed.

Trial: the driver was tried on mutant B481 on 24 December 2026, with 500 circuits for RetroQ. The limit of 100 was then set because of the running time. RetroQ did not report that mutant with 500.

## Correction of 24 December 2026, made after the first run

The registered rule keeps a mutant if it "builds and passes the component's upstream unit tests under comparison up to phase". The first version of the
test plugin (`conftest_phase.py`, release 1.8.0) did not carry out this rule fully. It still read the phase in five places: a difference of two matrices
followed by a norm or a maximum, `matrix_equal(..., ignore_phase=False)`, `Statevector ==`, a complex trace of A^dagger B, and the phase of blocks inside
control flow. It therefore removed mutants that change only a phase. We found this when we listed the tests that had removed mutants (76 of the 78 mutants of
`euler_one_qubit_decomposer.rs` had been removed). At that time we had seen the counts of the first run, the counts of the arms among them.

- The rule, the candidates, the calls, the inputs, the arms, and the analysis do not change. Only the plugin does (`conftest_phase2.py`).
- All mutants that the first run removed are run again, and those that it did not reach are run for the first time.
- For the mutants that the first run kept, only the tests up to phase are run again, to confirm that they are still kept. Their results in the arms stay.
- All rows of the first run are stored unchanged. The article reports the correction and the counts before and after it.
- On the unchanged source the strict reading passes all tests with the new plugin. Up to phase, one test of the commutation checker (as before) and
  `test_sub_qargs`, which tests the subtraction of operators itself, do not pass and are left out by the comparison with the reference.
