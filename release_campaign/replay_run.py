import subprocess, os, json, sys
HERE=os.path.dirname(os.path.abspath(__file__))
# LAB: folder made by environment/install.sh (env/base + env/wheels/<release>); SRC: this repository's src/
LAB=os.environ.get("FMO_LAB", os.path.join(HERE, "env")); SRC=os.environ.get("FMO_SRC", os.path.join(HERE, "..", "src"))
VERS=sorted(os.listdir(LAB+"/wheels"))
def run(v, script, args, hs="0", timeout=900):
    env=dict(os.environ, PYTHONPATH=f"{LAB}/wheels/{v}:{HERE}", FMO_SRC=SRC, PYTHONHASHSEED=hs, RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1")
    p=subprocess.run([LAB+"/base/bin/python", os.path.join(HERE, script)]+args, env=env, capture_output=True, text=True, timeout=timeout, cwd=HERE)
    for l in p.stdout.splitlines():
        if l.startswith("JSON:"): return json.loads(l[5:])
    return {"qiskit":v,"fatal":p.stderr[-600:]}
