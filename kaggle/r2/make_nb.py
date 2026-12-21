import json, base64
code64 = base64.b64encode(open("pay_code.tgz", "rb").read()).decode()
ref64 = base64.b64encode(open("pay_ref.tgz", "rb").read()).decode()
drv = open("r2run.py").read()

def md(s): return dict(cell_type="markdown", metadata={}, source=s)
def py(s): return dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s)

SETUP = [
py(f"""# 1. Unpack the supervisor's R2 scripts and reference results (embedded, nothing to upload)
import base64, io, tarfile, os
os.makedirs('/kaggle/working/r2', exist_ok=True)
for b in ({code64!r}, {ref64!r}):
    tarfile.open(fileobj=io.BytesIO(base64.b64decode(b))).extractall('/kaggle/working/r2')
open('/kaggle/working/r2run.py','w').write({drv!r})
import sys; sys.path.insert(0,'/kaggle/working'); import r2run as R
print('protocol hashes:'); assert R.check_hashes(), 'frozen scripts changed'"""),
py("""%%bash
# 2. Python 3.11 environment with the supervisor's exact package versions (about 3 min)
set -e
cd /kaggle/working && mkdir -p lab && cd lab
pip install -q uv
uv venv -q --python 3.11 base
cat > req.txt <<'E'
contourpy==1.3.3
cycler==0.12.1
dill==0.4.1
fonttools==4.69.1
kiwisolver==1.5.1
matplotlib==3.11.2
mpmath==1.3.0
mqt-core==3.12.0
mqt-qcec==3.12.0
numpy==2.3.5
packaging==26.4
pandas==3.1.2
pillow==13.0.0
pyparsing==3.3.4
python-dateutil==4.0.0
rustworkx==0.18.1
scipy==1.17.1
stevedore==5.10.0
symengine==0.16.0
sympy==1.14.0
typing-extensions==4.16.0
tzdata==2026.6
z3-solver
python-constraint
E
uv pip install -q --python base/bin/python -r req.txt
base/bin/python -c "import sys,numpy,mqt.qcec; print(sys.version.split()[0], numpy.__version__, mqt.qcec.__version__)"
"""),
]

def wheels(vs):
    return py("%%bash\nset -e\ncd /kaggle/working/lab\nfor v in " + " ".join(vs) + "; do uv pip install -q --python base/bin/python --no-deps --target wheels/$v \"qiskit==$v\"; echo installed $v; done")

def nb(cells, path):
    json.dump(dict(cells=cells, metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"),
              language_info=dict(name="python")), nbformat=4, nbformat_minor=4), open(path, "w"), indent=1)

HEAD = lambda n, what, t: md(f"""# R2 replication: Account {n}

{what}

**Settings before you press Run All:** Accelerator = None (CPU), Internet = On, Persistence off. Expected time about {t}.

Nothing to upload. When it finishes, download `account{n}_r2_results.zip` from the Output panel (`/kaggle/working`). The last cell prints `COMPARISON.md`: every count is checked against the supervisor's run.""")

# ---------------- Account 1: released 2.6.3 search + historical reach ----------------
A1 = [HEAD(1, "Frozen bug search on Qiskit 2.6.3 (4400 circuits x 6 pipelines; 1100 circuits x every single pass), the synthesis-plugin check, the four-checks table, and the historical reach on 2.0.0, 2.1.2, 2.2.0, 2.4.2 and 2.5.2.", "2 to 3 hours")] + SETUP + [
wheels(["2.0.0", "2.1.2", "2.2.0", "2.4.2", "2.5.2", "2.6.3"]),
py("""# 3. Run all searches in parallel on the 4 CPUs
import r2run as R
J = R.search_jobs('pipe','2.6.3',0,400,8) + R.search_jobs('single','2.6.3',0,100,8)
for v in ('2.0.0','2.1.2','2.2.0','2.4.2','2.5.2'): J += R.search_jobs('pipe',v,0,100,2)
J += [('plugins_2.6.3', f'{R.PY} plugins.py {R.OUT}/runs/plugins_2.6.3.json', '2.6.3'),
      ('checks4_2.6.3', f'mkdir -p runs && {R.PY} checks4.py && cp runs/checks4.json {R.OUT}/runs/checks4.json', '2.6.3')]
J.sort(key=lambda j: j[0].startswith('pipe_2.6') or j[0].startswith('single'), reverse=True)   # long jobs first
R.run_jobs(J, workers=4)
for m, v in [('pipe','2.6.3'),('single','2.6.3')] + [('pipe',v) for v in ('2.0.0','2.1.2','2.2.0','2.4.2','2.5.2')]:
    print(m, v, R.merge_search(m, v)[0])"""),
py("""# 4. Compare with the supervisor's results and pack
import r2run as R
for f in ['pipe_2.6.3_0.jsonl','single_2.6.3_0.jsonl'] + [f'pipe_{v}_0.jsonl' for v in ('2.0.0','2.1.2','2.2.0','2.4.2','2.5.2')]:
    R.cmp_sum(f + '.sum'); R.cmp_jsonl(f)
R.cmp_json('plugins_2.6.3.json', 'counts'); R.cmp_json('checks4.json')
R.write_report('Account 1: search on 2.6.3, plugins, four checks, historical reach'); R.pack('account1_r2_results')"""),
]

# ---------------- Account 2: strict checks, scaling, wide circuits ----------------
A2 = [HEAD(2, "Agreement of the three strict checks (2.2.0, 2.5.2, 2.6.3), the scaling study up to 96 qubits (2.1.2, 2.5.2, 2.6.3) and the 64-qubit wide circuits on five releases, with reduction of the wide rejections.", "1.5 to 2.5 hours")] + SETUP + [
wheels(["2.1.2", "2.2.0", "2.4.2", "2.5.2", "2.6.3"]),
py("""# 3. Agreement, scaling and wide circuits in parallel
import r2run as R
J = [(f'agree_{v}', f'{R.PY} agree.py 5000 5040 {R.OUT}/runs/agree_{v}.json', v) for v in ('2.6.3','2.5.2','2.2.0')]
J += [(f'scale_{v}', f'{R.PY} scale.py {R.OUT}/runs/scale_{v}.jsonl', v) for v in ('2.6.3','2.5.2','2.1.2')]
J += [(f'wide_{v}', f'mkdir -p runs && timeout 3600 {R.PY} wide.py && cp runs/wide_{v}.json {R.OUT}/runs/', v) for v in ('2.1.2','2.2.0','2.4.2','2.5.2','2.6.3')]
R.run_jobs(J, workers=4)"""),
py("""# 4. Reduce the wide-circuit rejections (as in the paper) and keep the output
import r2run as R, json, os
for v in ('2.1.2','2.2.0','2.4.2','2.5.2','2.6.3'):
    f = f'{R.CODE}/runs/wide_{v}.json'
    if not os.path.exists(f): continue
    for want in sorted({d['strict'] for d in json.load(open(f))} - {'accept'}):
        p = R.sh(f'timeout 1800 {R.PY} wide_red.py {want}', log=f'wide_red_{v}_{want}', env=R.env_for(v), cwd=R.CODE)
        print(v, want, p.stdout[-1500:])"""),
py("""# 5. Compare with the supervisor's results and pack
import r2run as R
for v in ('2.6.3','2.5.2','2.2.0'): R.cmp_json(f'agree_{v}.json', 'counts')
for v in ('2.6.3','2.5.2','2.1.2'): R.cmp_jsonl(f'scale_{v}.jsonl', key=('fam','n','s','plain','strict','plain_ph','strict_ph'))
for v in ('2.1.2','2.2.0','2.4.2','2.5.2','2.6.3'): R.cmp_json(f'wide_{v}.json', key=('s','gates','plain','strict'))
R.write_report('Account 2: strict-check agreement, scaling, wide circuits'); R.pack('account2_r2_results')"""),
]

# ---------------- Account 3: development branch and upstream test suite ----------------
A3 = [HEAD(3, "Builds Qiskit from the development branch at commit 5714156 (17 December 2026), runs the frozen search on it, the plugin check, and the fault injection into Qiskit's own transpiler tests (phase fault, gate fault, and the repair by strict comparison).", "3 to 5 hours (the Rust build alone takes 20 to 30 min)")] + SETUP + [
py("""%%bash
# 3. Rust toolchain and the development-branch build at the paper's commit
set -e
cd /kaggle/working/lab
curl -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal >/dev/null
source $HOME/.cargo/env
mkdir -p qkmain && cd qkmain && git init -q && git remote add origin https://github.com/Qiskit/qiskit.git
git fetch -q --depth 1 origin 5714156acd14b1db5c42fbff9f9a2cd1e2bec07f && git checkout -q FETCH_HEAD && git log -1 --format='%H %cd'
cd .. && export CARGO_BUILD_JOBS=4
time uv pip install -q --python base/bin/python --no-deps --target wheels_main ./qkmain
uv pip install -q --python base/bin/python pytest ddt hypothesis stestr threadpoolctl
# the development branch builds with maturin and no longer ships VERSION.txt: check the import instead
PYTHONPATH=wheels_main base/bin/python -c "import qiskit, qiskit._accelerate; print('built qiskit', qiskit.__version__, qiskit.__file__)"
"""),
py("""# 4. Frozen search and plugin check on the development branch
import r2run as R
J = R.search_jobs('pipe','main',0,400,8) + R.search_jobs('single','main',0,100,8)
J += [('plugins_main', f'{R.PY} plugins.py {R.OUT}/runs/plugins_main.json', 'main')]
R.run_jobs(J, workers=4)
for m in ('pipe','single'): print(m, R.merge_search(m, 'main')[0])"""),
py("""# 5. Fault injection into the upstream transpiler tests (runs pytest per pass: none / phase / gate, then strict repair)
import r2run as R, os
S = f'{R.CODE}/suite'; T = f'{R.LAB}/qkmain/test/python/transpiler'
for f in ('suite.py','suite_strict.py','primary.py','why.py'):
    s = open(f'{S}/{f}').read().replace('/home/claude/lab/qkmain/test/python/transpiler', T).replace('/home/claude/results/round2/suite', S)
    open(f'{S}/{f}','w').write(s)
env = R.env_for('main'); env['PYTHONPATH'] = f'{S}:{R.LAB}/wheels_main:{R.LAB}/qkmain'
for f in ('suite.py', 'suite_strict.py'):
    p = R.sh(f'{R.PY} -P {f}', log=f[:-3], env=env, cwd=S); print(p.stdout[-3000:], p.stderr[-500:])
p = R.sh(f'{R.PY} primary.py', log='primary', env=env, cwd=S); print(p.stdout[-4000:])"""),
py("""# 6. Compare with the supervisor's results and pack
import r2run as R, json, shutil, os
for f in ['pipe_main_0.jsonl','single_main_0.jsonl']: R.cmp_sum(f + '.sum'); R.cmp_jsonl(f)
R.cmp_json('plugins_main.json', 'counts')
S = f'{R.CODE}/suite'
for d in ('res','res_strict'): shutil.copytree(f'{S}/{d}', f'{R.OUT}/suite/{d}', dirs_exist_ok=True)
for f in ('summary_primary.json',):
    if os.path.exists(f'{S}/{f}'):
        shutil.copy(f'{S}/{f}', f'{R.OUT}/suite/{f}')
        a = {x['k']: R.clean(x) for x in json.load(open(f'{S}/{f}'))}; b = {x['k']: R.clean(x) for x in json.load(open(f'{R.REF}/suite/{f}'))}
        diff = [k for k in sorted(set(a)|set(b)) if a.get(k) != b.get(k)]
        R.report('suite/' + f, not diff, f'{len(a)} passes; differing: ' + ', '.join(diff[:15]))
    else: R.report('suite/' + f, False, 'not produced')
R.write_report('Account 3: development branch and upstream test suite'); R.pack('account3_r2_results')"""),
]

nb(A1, "R2_Account1.ipynb"); nb(A2, "R2_Account2.ipynb"); nb(A3, "R2_Account3.ipynb"); print("ok")
