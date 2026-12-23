# Registration: do phase-randomized circuits with a strict comparison expose held-out phase faults?

**Status:** version 1, approved by all three authors on 23 December 2026. It is published as release 1.7.0 of the repository furqan-nr/Fault-matched-Oracles and archived on Zenodo before the full list of set A is compiled. The Zenodo record of that release gives the date and the DOI, and its files cannot be changed. Later additions become a new release with its own date and DOI.

**Authors:** Furqan Nasir, Muhammad Arif Shah, Iftikhar Alam

## 1. Frozen claim

**Primary.** Global-phase faults in released Qiskit versions escaped testing because the prevailing practice lacked both a phase-reading comparison and inputs that trigger the faults. A strict comparison on phase-randomized random circuits exposes such faults at low cost. This study tests the remedy on faults it was not derived from.

**Secondary.**

- S1. A phase-free equivalence checker becomes strict when the stored phase is written as gates. At large width it decides phase, rotation and routing errors, but not errors confined to one basis state.
- S2. Whether a fault is “output-invisible” depends on the check, so a count of such faults must name the check.

**Hypothesis H-C.** The frozen remedy detects phase faults that were not used to derive it.

## 2. Frozen remedy

| Element | Value |
|---|---|
| Inputs | Qiskit `random_circuit`, 2 to 5 qubits, requested depth 10, gates on up to 3 qubits, seeds 90000 to 90499 |
| Input phase | uniform in (0.1, 2π − 0.1) |
| Comparison | `Operator(input) == Operator.from_circuit(output)` with the default tolerances of Qiskit |
| Budgets | the first 20, **100 (primary)** and 500 circuits |
| `remedy.py` | sha256 `5a0dce5b64ecbfb9b6b98a9c80616501b4410516ab73ea35abdc39f6cefc4d05` |
| `circuits.json` | sha256 `4aeb049ceb05b6d22359b24565e730269891545f9637f287a49063710f919738` |
| `adapters.py`, the same circuits in tket, Cirq and PennyLane | sha256 `8a7f9cdd7eb2e938bdc62ac681f239bad29219e9aba1a5ec62c8672488ddb466` |
| `circuits_portable.json` | sha256 `39c48176c2f32da9de96911b17d7a1e154de9fadb05beeed43dc4077160934b2` |

The adapters pass on every gate that a tool has and expand the others exactly. All 500 circuits equal the Qiskit circuits in all three tools, phase included. No compiler pass was run in this check. For these tools the comparison uses the same numerical tolerances.

The parameters are those of our earlier study E-7. Only the seeds are new. The input phase was chosen after seeing the five excluded faults. Nothing was changed after the fixes of Section 9 had been read.

## 3. Set A: real faults

**Rule.** Every merged fix in Qiskit, tket, Cirq or PennyLane whose description or test changes the global phase. Sources: the mining corpus of arXiv 2609.13839, QuSema, Irene, Table S31 of the article and the four issue trackers.

- **Window:** Qiskit from the branch point of 2.0.0 to the day of registration. The other three: merged on or after 31 March 2025, the date of Qiskit 2.0.0.
- **Excluded:** #14956, #17163, #16402, #16362 and #15943, from which the remedy was derived.
- **Included only if** the fix corrects a phase in a circuit, operation or operator that a component returns, and both builds can be made. Every exclusion is listed with its reason.
- **Not a reason to exclude:** that the remedy is not expected to trigger the fault. Such a fault counts as a miss.
- **Faults without a fix** (#17797, #17873) are reported separately and do not count for the decision.

Each fault runs on the build before and after its fix, through the component that holds it, called in its plainest form, with only those passes in front that the tool’s own pipeline requires. A component that takes an operator gets the operator of the circuit. A circuit that the component cannot take counts towards the budget and as not detected.

**Detected** means: at the given budget at least one circuit is rejected on the build before the fix and accepted on the build after it, and the independent simulator calls the difference a phase.

**Check by a person.** One author compares the list with this rule before any run.

**Addendum before the run.** The final list, each exclusion with its reason, each build and each call are published as the next release and archived on Zenodo before the first run. The same holds for the calls of set B.

## 4. Set B: blind mutants

- **Code:** Qiskit at commit 5714156 (17 December 2026).
- **Tools, default operators:** cosmic-ray 8.9.0 for Python, and cargo-mutants for Rust in the crates `transpiler` and `synthesis`. cosmic-ray alone cannot reach the target, because most phase code is written in Rust.
- **Candidates:** Python lines that contain `global_phase` (38 mutants), and Rust lines that contain “phase” (112 and 332 mutants, without replaced function bodies). These are counts only. No mutant has been built or run.
- **Kept:** mutants that build, and that pass the upstream unit tests of the component under a comparison up to phase.
- **Phase-affecting:** at least one arm of Section 5, or a proof by hand, shows an output that differs from the input by a phase and by nothing else. The remedy alone does not define the set.
- **Survivors of all arms** are examined. Those that cannot be shown to be equivalent count as missed. The share without them is also given, but the decision uses the stricter figure.
- **Target:** at least 100. If more than 200 remain, 200 are drawn at random with seed 20261223.

## 5. Arms

| Arm | Inputs | Comparison |
|---|---|---|
| Remedy | frozen circuits | strict |
| 1 | frozen circuits | up to phase |
| 2 | upstream unit tests | strict |
| 3a | retromorphic testing (RetroQ, commit 437ada3), its own Qiskit circuits | its controlled check |
| 3b | retromorphic testing | its check on the frozen circuits |
| 4 | first 500 QuteFuzz programs of the earlier study | strict |

RetroQ supports Qiskit and PennyLane, and QuteFuzz only Qiskit. Arms that do not exist for a tool are marked as not applicable. RetroQ also compares gate counts. Only its semantic verdict is used. Its own Qiskit examples are few, so 3a is reported and 3b is the main comparison.

## 6. Outcomes and analysis

- **Primary:** share of set A and of set B detected with 100 circuits.
- **Secondary:** detection with 20 and 500 circuits, time per circuit, false alarms on builds with the fix.
- **Set A:** one row per fault. **Set B:** Wilson 95% interval. Remedy against 3b on set B: exact McNemar test, two-sided, 5%.
- A crash or a time limit of 60 s counts as not detected and is listed.

## 7. Decision rule

- **Confirmed:** the remedy detects at least 75% of set A, **and** the lower 95% bound for set B is at least 70%.
- **Narrowed:** everything else.
- **Fewer than 8 faults in set A:** set A is reported fault by fault and set B alone decides. The claim then names set B as its basis.
- **Retromorphic testing detects significantly more:** the article says so, and the claim becomes “a phase-reading check plus phase-randomized inputs”, naming both.
- **The study cannot be run as registered:** the narrowed version is submitted with the results per fault. Nothing is redesigned.

## 8. Abstracts written in advance

**If confirmed.** Transpiler tests usually accept a compiled circuit if it implements the input up to global phase. A wrong phase changes results once the circuit is controlled. On 23 stable Qiskit releases, ordinary circuits exposed five phase faults that this check accepts. One reversed the outcome of a controlled computation. The compiler’s own tests lacked the inputs, and a published fuzzer lacked the check. We then froze a simple remedy, random circuits with a random input phase and a strict comparison, and registered its evaluation. With 100 circuits per test it exposed [k] of [N] held-out real faults and [m]% of [M] phase-affecting mutants, [comparison with retromorphic testing and cost].

**If not confirmed.** Transpiler tests usually accept a compiled circuit if it implements the input up to global phase. A wrong phase changes results once the circuit is controlled. On 23 stable Qiskit releases, ordinary circuits exposed five phase faults that this check accepts. One reversed the outcome of a controlled computation. The compiler’s own tests lacked the inputs, and a published fuzzer lacked the check. We then froze a simple remedy, random circuits with a random input phase and a strict comparison, and registered its evaluation. It had exposed the five faults it was derived from, but with 100 circuits it exposed only [k] of [N] held-out real faults and [m]% of [M] mutants. The missed faults needed [inputs]. Phase faults therefore need inputs made for them, and not only a stricter comparison.

## 9. What was known before registration

- The five excluded faults shaped the remedy. On them it exposed all five with 500 circuits, and all five at once in two of five batches of 100.
- #16201 and #16215 are faults of our earlier study.
- On 23 December 2026, before this plan existed, we searched the Qiskit history for release notes that name a global phase. Six fixes outside the five qualified: #14078, #16201, #16215, #16234, #16323, #17432. Their source changes and tests were read.
- From reading we expect the remedy to miss #16201, which needs a loop, and #16234, which needs a symbolic phase.
- A run with the older circuits of E-7 was started on #14078 and stopped. Its rows are kept unread, with hashes, and are not used.
- #17797 was met in earlier runs, and a strict comparison showed it.
- Results are therefore also given without these faults.

## 10. Rules during the study

One cycle only. After registration no study, arm or fault is added. Feedback is acted on only if it shows that a claim or number is wrong, concerns integrity, or is a requirement of the journal. Everything else goes to a list for the response letter.
