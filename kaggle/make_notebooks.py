"""Builds Account1/2/3 Kaggle notebooks, each self-contained (fmo2.py embedded)."""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
FMO = (HERE / "fmo2.py").read_text()

SHARDS = {
    1: ["2.0.0", "2.0.1", "2.4.0", "2.4.1", "2.4.2", "2.5.0", "2.5.1", "2.5.2"],
    2: ["2.0.2", "2.0.3", "2.1.0", "2.1.1", "2.1.2", "2.2.0", "2.2.1", "2.2.2"],
    3: ["2.2.3", "2.3.0", "2.3.1", "2.6.0", "2.6.1", "2.6.2", "2.6.3"],
}
EXTRAS = {
    1: "E2 phase probe: sampled-tracker counterexamples, angle boundaries, Frobenius vs relative-unitary; "
       "#16201 input-relative phase trace on every release in this shard (2.4.2 -> 2.5.0 is the archived pair).",
    2: "E1 comparison: 14 change classes x 15 checks on Qiskit 2.6.3, including MQT QCEC in its default and "
       "partial-equivalence configurations; #16201 trace on this shard.",
    3: "E4 repeatability (hash seed / Rayon threads, two releases), E5 cost and memory versus width "
       "(timing runs only on this account), PR #14730 from-source builds; #16201 trace on this shard.",
}


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t}


def code(t):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t}


HELPERS = r'''
import subprocess, os, sys, json, time, shutil, platform, pathlib, datetime, glob

W = pathlib.Path('/kaggle/working') if os.path.isdir('/kaggle/working') else pathlib.Path.cwd() / 'kaggle_working'
W.mkdir(parents=True, exist_ok=True)
RES = W / f'account{ACCOUNT}_results'
LOGS = RES / 'logs'
ENVS = pathlib.Path('/tmp/fmo_envs')
CODE = W / 'fmo_code'
for d in (RES, LOGS, ENVS, CODE, RES / 'envs'):
    d.mkdir(parents=True, exist_ok=True)
shutil.copy('fmo2.py', CODE / 'fmo2.py')
shutil.copy('fmo2.py', RES / 'fmo2.py')          # exact code that produced these results
T0 = time.time()

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')

def index(rec):
    with open(RES / 'run_index.jsonl', 'a') as fh:
        fh.write(json.dumps(rec) + '\n')

def sh(cmd, log, timeout=None, env=None):
    with open(LOGS / log, 'a') as fh:
        fh.write(f'\n### {now()} $ {cmd}\n'); fh.flush()
        try:
            return subprocess.run(cmd, shell=True, stdout=fh, stderr=subprocess.STDOUT, timeout=timeout, env=env).returncode
        except subprocess.TimeoutExpired:
            fh.write('### TIMEOUT\n'); return -9

def machine_manifest():
    m = {'utc_start': now(), 'account': ACCOUNT, 'python': sys.version, 'platform': platform.platform(),
         'nproc': os.cpu_count(), 'kaggle_env': {k: v for k, v in os.environ.items() if k.startswith('KAGGLE') and 'TOKEN' not in k},
         'config': {k: v for k, v in CONFIG.items()}}
    for name, cmd in (('lscpu', 'lscpu'), ('meminfo', 'head -5 /proc/meminfo'), ('disk', 'df -h /tmp /kaggle/working'),
                      ('pip_freeze_base', f'{sys.executable} -m pip freeze')):
        try:
            m[name] = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120).stdout
        except Exception as e:
            m[name] = repr(e)
    (RES / 'machine.json').write_text(json.dumps(m, indent=1))
    print(m['lscpu'][:600])

sh(f'{sys.executable} -m pip install -q uv', 'setup.log')

def make_env(name, pkgs, timeout=2400, extra_env=None):
    """Isolated package directory per Qiskit build (pip --target). Returns True if usable."""
    target = ENVS / name
    if (target / '.ok').exists():
        return True
    spec = ' '.join(f'"{p}"' for p in pkgs)
    env = os.environ.copy(); env.update(extra_env or {})
    t = time.time()
    rc = sh(f'uv pip install --python {sys.executable} --target {target} {spec}', f'env_{name}.log', timeout, env)
    if rc != 0:
        rc = sh(f'{sys.executable} -m pip install -q --target {target} {spec}', f'env_{name}.log', timeout, env)
    ok = rc == 0
    dists = sorted(p.name for p in target.glob('*.dist-info')) if target.exists() else []
    (RES / 'envs' / f'{name}.txt').write_text('\n'.join(dists))
    index({'step': 'make_env', 'env': name, 'pkgs': pkgs, 'rc': rc, 'ok': ok, 'secs': round(time.time() - t, 1), 'utc': now()})
    if ok:
        (target / '.ok').write_text(now())
    print(f'env {name}: {"OK" if ok else "FAILED"} ({time.time()-t:.0f}s)')
    return ok

def drop_env(name):
    shutil.rmtree(ENVS / name, ignore_errors=True)

def run_task(env_name, task, out, args=(), extra_env=None, timeout=None, log=None):
    env = os.environ.copy()
    env['PYTHONPATH'] = str(ENVS / env_name)
    env.update({'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1'})
    env.update(extra_env or {})
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    cmd = f'{sys.executable} -s {CODE / "fmo2.py"} {task} --out "{out}" ' + ' '.join(str(a) for a in args)
    t = time.time()
    rc = sh(cmd, log or f'{task}_{env_name}.log', timeout, env)
    rec = {'step': task, 'env': env_name, 'args': list(map(str, args)), 'extra_env': extra_env or {}, 'rc': rc,
           'secs': round(time.time() - t, 1), 'out': str(out.relative_to(RES)), 'utc': now()}
    index(rec)
    print(f'{task:12s} {env_name:16s} rc={rc} {time.time()-t:7.0f}s  total {(time.time()-T0)/3600:.2f} h')
    return rc

def hours_left():
    return CONFIG['session_hours'] - (time.time() - T0) / 3600

machine_manifest()
'''

CAMPAIGN = r'''
# ---- Release campaign: every release in this shard, the same grid, all checks per compilation ----
for rel in RELEASES:
    out = RES / 'campaign' / f'qiskit-{rel}'
    if (out / 'campaign_done.json').exists():
        print('done already', rel); continue
    if hours_left() < CONFIG['reserve_hours']:
        print('stopping campaign: time reserve reached'); break
    if not make_env(f'q{rel}', [f'qiskit=={rel}']):
        continue
    run_task(f'q{rel}', 'campaign', out, CONFIG['campaign_args'] + ['--budget-s', CONFIG['campaign_budget_s']])
    run_task(f'q{rel}', 'trace16201', RES / 'trace16201' / f'qiskit-{rel}')
    if rel not in KEEP_ENVS:
        drop_env(f'q{rel}')
'''

PACK = r'''
# ---- Summary + one zip to download (Output tab -> account{N}_results.zip) ----
import collections
summary = {'account': ACCOUNT, 'utc_end': now(), 'hours': round((time.time() - T0) / 3600, 2), 'files': {}}
for f in sorted(RES.rglob('*.jsonl')):
    n = sum(1 for _ in open(f))
    summary['files'][str(f.relative_to(RES))] = n
for f in sorted(RES.rglob('campaign.jsonl')):
    rows = [json.loads(l) for l in open(f)]
    c = {k: dict(collections.Counter(r.get(k) for r in rows)) for k in ('status', 'C01', 'C03', 'C05', 'C05p', 'C06', 'det_raw')}
    summary.setdefault('campaign', {})[f.parent.name] = c
    print(f.parent.name, len(rows), 'C03 phase flags:', c['C03'].get('flag', 0), ' C06 getter flags:', c['C06'].get('flag', 0),
          ' det flags:', c['det_raw'].get('flag', 0))
(RES / 'SUMMARY.json').write_text(json.dumps(summary, indent=1))
(RES / 'README.txt').write_text(README_TEXT)
zip_path = shutil.make_archive(str(W / f'account{ACCOUNT}_results'), 'zip', root_dir=W, base_dir=RES.name)
print('\nDOWNLOAD THIS FILE:', zip_path, f'({os.path.getsize(zip_path)/2**20:.1f} MB)')
'''


def readme(acc):
    return (f"Paper 1B v2 experiments, Account {acc}.\n"
            f"Releases in the campaign shard: {', '.join(SHARDS[acc])}.\n"
            f"Extra experiments: {EXTRAS[acc]}\n\n"
            "Layout: machine.json (CPU, memory, Kaggle image, config), run_index.jsonl (every step, rc, seconds),\n"
            "envs/*.txt (exact package set per isolated environment), logs/ (full stdout/stderr),\n"
            "fmo2.py (exact code used), campaign/qiskit-X/campaign.jsonl (one row per compilation),\n"
            "trace16201/qiskit-X/trace16201.jsonl, plus the extra experiment folders.\n"
            "Check codes: C01 operator equivalence up to phase (baseline); C02 exact operator equality;\n"
            "C03 input-relative phase via Frobenius inner product; C04 same via relative unitary;\n"
            "C05 independent layout-aware statevector check (MR-1 generalised), C05p its phase-sensitive form;\n"
            "C06 K0 getters; C07 K1 permutations; C08 K2 permissive; C09 K2 strict; C10 raw snapshot vs clean;\n"
            "C11/C12 QCEC default (up-to-phase / strict); C13 commutation-aware snapshot; C14/C15 QCEC partial.\n"
            "det_raw / det_dag / det_comm: repeatability at three fingerprint levels.\n")


def notebook(acc, quick=False):
    rels = SHARDS[acc]
    keep = {1: ["2.5.2"], 2: [], 3: ["2.2.3", "2.6.3"]}[acc]
    cfg = {
        "session_hours": 11.5, "reserve_hours": {1: 1.0, 2: 3.5, 3: 4.5}[acc],
        "campaign_args": ["--widths", 3, 4, 5, 6, 8, "--seeds", 0, 1, 2, 3, "--opts", 0, 1, 2, 3,
                          "--topos", "line", "ring", "grid"],
        "campaign_budget_s": 3000,
    }
    if quick:
        rels = rels[:1]
        cfg["campaign_args"] = ["--widths", 3, "--seeds", 0, 1, "--opts", 1, "--topos", "line"]
        cfg["campaign_budget_s"] = 120
    cells = [
        md(f"# Paper 1B v2 — Kaggle **Account {acc}**\n\n"
           f"**Campaign releases:** {', '.join(rels)}  \n**Extra:** {EXTRAS[acc]}\n\n"
           "**How to run:** Settings → *Internet* **On**, Accelerator **None** (CPU). No dataset is needed. "
           "Then *Save Version → Save & Run All (Commit)*. When it finishes, open the version's **Output** tab and "
           f"download **account{acc}_results.zip**. Everything (raw rows, logs, machine description, package "
           "lists, the code itself) is inside that zip.\n\n"
           "The notebook is resumable: if a run stops, re-running skips finished parts."),
        code(f"ACCOUNT = {acc}\nRELEASES = {json.dumps(rels)}\nKEEP_ENVS = {json.dumps(keep)}\n"
             f"CONFIG = {json.dumps(cfg, indent=1)}\nQUICK = {quick}\n"
             f"README_TEXT = {json.dumps(readme(acc))}"),
        code("%%writefile fmo2.py\n" + FMO),
        code(HELPERS),
        code(CAMPAIGN),
    ]
    if acc == 1:
        n_tr = 200 if quick else 5000
        mx = 6 if quick else 11
        cells.append(code(f'''
# ---- E2: sampled-phase counterexamples, angle boundaries, Frobenius vs relative-unitary ----
if make_env('q2.5.2', ['qiskit==2.5.2']):
    run_task('q2.5.2', 'probe', RES / 'probe', ['--trials', {n_tr}, '--max-n', {mx}])
# #16201 archived pair: pre 2.4.2 / post 2.5.0 rows are in trace16201/qiskit-2.4.2 and qiskit-2.5.0
'''))
    if acc == 2:
        g = ["--widths", 3, "--seeds", 0, "--opts", 1, "--topos", "line"] if quick else \
            ["--widths", 3, 4, 5, 6, "--seeds", 0, 1, 2, 3, "--opts", 0, 1, 2, 3, "--topos", "line", "ring", "grid"]
        cells.append(code(f'''
# ---- E1: 14 change classes x 15 checks on Qiskit 2.6.3 (+ MQT QCEC) ----
if make_env('q2.6.3-qcec', ['qiskit==2.6.3', 'mqt.qcec']):
    run_task('q2.6.3-qcec', 'mutations', RES / 'mutations', {json.dumps(g)} + ['--qcec', '--budget-s', {600 if quick else 4*3600}],
             extra_env={{'FMO_QCEC_TIMEOUT': '60'}})
'''))
    if acc == 3:
        det_runs = 2 if quick else 10
        widths = "[2, 4, 8]" if quick else "[2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20, 22, 26, 30, 40]"
        cells.append(code(f'''
# ---- E4: repeatability. One process per run; vary hash seed and Rayon threads separately ----
for rel in KEEP_ENVS:
    if not make_env(f'q{{rel}}', [f'qiskit=={{rel}}']):
        continue
    out = RES / 'determinism' / f'qiskit-{{rel}}'
    for h in range({det_runs}):                       # hash seed varies, threads pinned
        run_task(f'q{{rel}}', 'determinism', out, ['--run-id', f'hs{{h}}_r1'],
                 {{'PYTHONHASHSEED': str(h), 'RAYON_NUM_THREADS': '1'}}, timeout=3600, log=f'det_{{rel}}.log')
    for k in range({max(2, det_runs // 2)}):          # same hash seed, default threads: scheduling only
        run_task(f'q{{rel}}', 'determinism', out, ['--run-id', f'hs0_rdef_rep{{k}}'],
                 {{'PYTHONHASHSEED': '0'}}, timeout=3600, log=f'det_{{rel}}.log')
    for h in range(1, {max(2, det_runs // 2)}):       # hash seed varies, default threads
        run_task(f'q{{rel}}', 'determinism', out, ['--run-id', f'hs{{h}}_rdef'],
                 {{'PYTHONHASHSEED': str(h)}}, timeout=3600, log=f'det_{{rel}}.log')
'''))
        cells.append(code(f'''
# ---- E5: cost and memory versus width (timings come ONLY from this account; see machine.json) ----
if make_env('q2.6.3-qcec', ['qiskit==2.6.3', 'mqt.qcec']):
    run_task('q2.6.3-qcec', 'scaling', RES / 'scaling',
             ['--widths'] + {widths} + ['--max-exact', 12, '--max-sv', 22, '--max-qcec', 40],
             {{'FMO_QCEC_TIMEOUT': '300'}}, timeout=int(3600 * 2.5))
'''))
        cells.append(code(f'''
# ---- PR #14730 from source (bug 056c6413, fix d33ef533). Needs Rust; ~20-40 min per build ----
RUN_SOURCE_14730 = {not quick}
BUILDS = {{'bug': '056c6413b03a306b170bc18efb8fcf9cc1c8a3a5', 'fix': 'd33ef5335e05523e35a29530dbc389c52c8e7bc7'}}
if RUN_SOURCE_14730 and hours_left() > 1.5:
    sh('curl -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal', 'rust.log', timeout=900)
    rust_env = {{'PATH': os.path.expanduser('~/.cargo/bin') + ':' + os.environ['PATH'], 'CARGO_BUILD_JOBS': str(os.cpu_count())}}
    for tag, sha in BUILDS.items():
        if hours_left() < 1.0:
            print('not enough time for build', tag); break
        name = f'src14730-{{tag}}'
        ok = make_env(name, [f'qiskit @ git+https://github.com/Qiskit/qiskit.git@{{sha}}'], timeout=5400, extra_env=rust_env)
        if ok:
            for h in range(10):
                run_task(name, 'source14730', RES / 'source14730' / tag, ['--run-id', f'hs{{h}}'],
                         {{'PYTHONHASHSEED': str(h)}}, timeout=1800, log=f'src14730_{{tag}}.log')
            drop_env(name)
'''))
    cells.append(code(PACK))
    for i, c in enumerate(cells):
        c["id"] = f"a{acc}c{i:02d}"
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


if __name__ == "__main__":
    quick = "--quick" in sys.argv
    outdir = HERE / ("nb_quick" if quick else "notebooks")
    outdir.mkdir(exist_ok=True)
    for acc in (1, 2, 3):
        p = outdir / f"Account{acc}_Paper1B_v2.ipynb"
        p.write_text(json.dumps(notebook(acc, quick), indent=1))
        print(p)
