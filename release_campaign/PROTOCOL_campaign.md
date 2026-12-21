# Release campaign protocol (frozen before the full run)

Question. If the generic oracles are run on ordinary workloads, with no fault-specific trigger, what do they
report on released Qiskit versions, and what do established checks report on the same compilations?

Versions. Every stable Qiskit 2.x wheel on PyPI at the time of the run: 2.0.0 to 2.6.3 (23 releases).
Interpreter and all other packages are held fixed (one virtual environment).

Workload. Circuits come from campaign_worker.py's own generator (Python random.Random, integer seeds), so every
release compiles the same circuits. No trigger from the fault set is used.
 P (pipeline): 40 circuits (30 random, widths 3 to 5, 12 to 30 gates; 10 structured: GHZ, QFT, swap network),
   x 3 topologies (none, line, ring) x 3 basis sets (cx/rz/sx/x, cz/rz/sx/x, rzz/rx/ry/rz) x levels 0 to 3
   = 1,440 compilations per release, seed_transpiler = 7.
 S (single pass): every public transformation pass that can be built without arguments or from the generic
   arguments coupling_map, basis_gates, target, seed and swap_strategy, run alone on the 30 random circuits.
   Two passes are left out because they do not claim to preserve the operator: SolovayKitaev (approximate) and
   LightCone (keeps only the light cone of final measurements).
 A (ancillas): the 40 circuits on an 8-qubit line and on an 8-qubit generic backend with noise data,
   levels 0 to 3 = 320 compilations per release.
 D (determinism): the 40 circuits on a line (cx basis) and on the generic backend, levels 1 and 3, in 4 fresh
   processes with PYTHONHASHSEED 0, 1, 2, 3 (160 configurations, 640 compilations per release).
Input global phases cycle through 0, 0.3, -2.1, pi/7.

Checks. Output equivalence modulo phase (the baseline), output distribution, phase-sensitive operator equality,
QCEC 3.12.0 (the tool's own criterion), record-free output equivalence (search over output wire relabellings),
contract checker, MR-1, global-phase tracker, determinism fingerprints, and the layout-and-phase probe oracle.
Oracle code is imported unchanged from release v1.2.1.

Scoring. A finding is a distinct (component, oracle) pair with at least one reject on a compilation that the
baseline accepts. A component is the pass for S and the configuration class for P. All findings are triaged by
hand into: fault fixed in a later release; behaviour still present in the newest release; check artefact.
The release list is not trimmed after the fact, and workloads with no finding are reported.

Known bias. The workload generator was written with knowledge of the historical fault list, so recovering one of
those faults is not a blind discovery. Reach and recognition are reported separately for that reason.

Smoke test. Before this file was frozen the worker was run once on release 2.6.3 only, to debug it and to
estimate run time. Its results on that release were therefore seen before the freeze.
