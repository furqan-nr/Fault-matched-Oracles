"""For every transformation pass: run the upstream test files that name it, with no fault, a phase fault and a gate fault."""
import subprocess, sys, os, json, re, pathlib, inspect
T = pathlib.Path("/home/claude/lab/qkmain/test/python/transpiler"); R = pathlib.Path("/home/claude/results/round2/suite/res"); R.mkdir(exist_ok=True)
import qiskit.transpiler.passes as P; from qiskit.transpiler.basepasses import TransformationPass
skip = {"Decompose", "EnlargeWithAncilla", "FilterOpNodes", "MinimumPoint", "TimeUnitConversion", "MergeAdjacentBarriers", "RemoveBarriers", "BarrierBeforeFinalMeasurements", "RemoveFinalMeasurements", "ApplyLayout", "SabreLayout", "LightCone", "LayoutTransformation", "CollectAndCollapse", "SolovayKitaev", "SynthesizeRZRotations"}
big = {"test_preset_passmanagers.py", "test_pass_call.py", "test_mappers.py", "test_sabre_layout.py", "test_generic_pass.py", "test_transpile_layout.py"}
for k, v in sorted(vars(P).items()):
    if not (inspect.isclass(v) and issubclass(v, TransformationPass)) or k in skip: continue
    files = [f for f in sorted(T.glob("test_*.py")) if f.name not in big and re.search(rf"\b{k}\(", f.read_text())]
    if not files: print(k, "no tests", flush=True); continue
    for kind in ("none", "phase", "gate"):
        out = R/f"{k}.{kind}.json"
        if out.exists(): continue
        env = dict(os.environ, MUT_CLASS=k, MUT_KIND=kind, MUT_OUT=str(out), QISKIT_PARALLEL="FALSE")
        try: subprocess.run([sys.executable, "-P", "-m", "pytest", "-q", "-x" if 0 else "-q", "-p", "mutplug", "-p", "no:cacheprovider", "--import-mode=importlib", "--deselect=none", *map(str, files)], env=env, cwd="/home/claude/results/round2/suite", timeout=900, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired: print(k, kind, "timeout", flush=True)
    try:
        d = {q: json.load(open(R/f"{k}.{q}.json")) for q in ("none", "phase", "gate")}; ok = [t for t, (o, h) in d["none"].items() if o == "passed" and h]
        print(k, len(files), "tests", len(d["none"]), "reached", len(ok), "phase", sum(d["phase"].get(t, ["failed"])[0] != "passed" for t in ok), "gate", sum(d["gate"].get(t, ["failed"])[0] != "passed" for t in ok), flush=True)
    except Exception as e: print(k, repr(e)[:100], flush=True)
