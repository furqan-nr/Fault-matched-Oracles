"""Driver for the R2 replication on Kaggle: environments, parallel jobs, merging and comparison with the supervisor's results."""
import os, sys, json, glob, time, subprocess, shutil, hashlib, re, collections, concurrent.futures as cf

W = "/kaggle/working"; LAB = f"{W}/lab"; CODE = f"{W}/r2/code"; REF = f"{W}/r2/ref"; OUT = os.environ.get("R2_OUT", f"{W}/r2_out")
PY = f"{LAB}/base/bin/python"
os.makedirs(OUT, exist_ok=True); os.makedirs(f"{OUT}/runs", exist_ok=True); os.makedirs(f"{OUT}/logs", exist_ok=True)


def sh(cmd, log=None, env=None, cwd=None, timeout=None):
    t = time.time()
    p = subprocess.run(cmd, shell=True, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    if log:
        open(f"{OUT}/logs/{log}.log", "a").write(f"$ {cmd}\n{p.stdout}\n{p.stderr}\n[exit {p.returncode}, {time.time()-t:.0f} s]\n")
    return p


def wheel(v):
    return f"{LAB}/wheels_main" if v == "main" else f"{LAB}/wheels/{v}"


def env_for(v, extra=None):
    e = dict(os.environ, OMP_NUM_THREADS="1", RAYON_NUM_THREADS="1", PYTHONPATH=wheel(v), QISKIT_PARALLEL="FALSE")
    e.pop("PYTHONHOME", None)
    if extra: e.update(extra)
    return e


def check_hashes():
    lines = open(f"{CODE}/PROTOCOL_search.sha256").read().split("\n")[1:]
    ok = True
    for l in lines:
        if not l.strip(): continue
        h, f = l.split()
        g = hashlib.sha256(open(f"{CODE}/{f}", "rb").read()).hexdigest()
        print(("OK  " if g == h else "BAD ") + f); ok &= g == h
    return ok


def run_jobs(jobs, workers=4):
    """jobs: list of (name, cmd, version). Runs in parallel, logs each."""
    t0 = time.time()
    def one(j):
        name, cmd, v = j; t = time.time()
        p = sh(cmd, log=name, env=env_for(v), cwd=CODE)
        return name, p.returncode, time.time() - t, (p.stdout.strip().splitlines() or [""])[-1][:160]
    with cf.ThreadPoolExecutor(workers) as ex:
        for name, rc, dt, last in ex.map(one, jobs):
            print(f"{name:34s} exit {rc}  {dt/60:6.1f} min  {last}", flush=True)
    print(f"all done in {(time.time()-t0)/60:.1f} min")


def search_jobs(mode, v, lo, hi, chunks):
    step = (hi - lo + chunks - 1) // chunks; J = []
    for a in range(lo, hi, step):
        b = min(hi, a + step)
        J.append((f"{mode}_{v}_{a}-{b}", f"{PY} search.py {mode} {a} {b} {OUT}/runs/part_{mode}_{v}_{a}_{b}.jsonl 6", v))
    return J


def merge_search(mode, v):
    parts = sorted(glob.glob(f"{OUT}/runs/part_{mode}_{v}_*.jsonl"), key=lambda f: int(f.split("_")[-2]))
    rows = []; cnt = collections.Counter(); sec = 0; ver = None
    for f in parts:
        rows += [l for l in open(f) if l.strip()]
        s = json.load(open(f + ".sum")); cnt.update(s["counts"]); sec += s["seconds"]; ver = s["version"]
    open(f"{OUT}/runs/{mode}_{v}_0.jsonl", "w").writelines(rows)
    json.dump(dict(version=ver, seconds=sec, counts=dict(cnt), parts=len(parts)), open(f"{OUT}/runs/{mode}_{v}_0.jsonl.sum", "w"), indent=0)
    for f in parts: os.remove(f); os.remove(f + ".sum")
    return ver, cnt


# ---------------- comparison with the supervisor's runs ----------------
TIMING = re.compile(r"^(t|t_.*|seconds|time.*|sec|parts)$")
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if not TIMING.match(k)}
    if isinstance(x, list): return [clean(v) for v in x]
    if isinstance(x, float): return round(x, 5)
    return x

REPORT = []
def report(name, ok, detail=""):
    s = f"| {name} | {'MATCH' if ok else 'DIFFERS'} | {detail} |"; REPORT.append(s); print(s, flush=True)

def cmp_counts(name, mine, ref):
    a, b = clean(mine), clean(ref)
    if a == b: report(name, True, f"{sum(v for v in a.values() if isinstance(v, int))} counted"); return
    keys = sorted(set(a) | set(b)); d = [f"{k}: {b.get(k)}->{a.get(k)}" for k in keys if a.get(k) != b.get(k)]
    report(name, False, "; ".join(d[:12]) + (" ..." if len(d) > 12 else ""))

def cmp_sum(fname):
    mine, ref = f"{OUT}/runs/{fname}", f"{REF}/runs/{fname}"
    if not os.path.exists(mine): report(fname, False, "not produced"); return
    cmp_counts(fname, json.load(open(mine))["counts"], json.load(open(ref))["counts"])

def cmp_jsonl(fname, key=("fam", "s", "c", "v")):
    mine, ref = f"{OUT}/runs/{fname}", f"{REF}/runs/{fname}"
    if not os.path.exists(mine): report(fname, False, "not produced"); return
    A = collections.Counter(tuple(str(r.get(k)) for k in key) for r in map(json.loads, open(mine)))
    B = collections.Counter(tuple(str(r.get(k)) for k in key) for r in map(json.loads, open(ref)))
    report(fname + " (records)", A == B, f"{sum(A.values())} vs {sum(B.values())} non-accept records; only here {sum((A-B).values())}, only in supervisor's {sum((B-A).values())}")

def cmp_json(fname, field=None, key=None):
    mine, ref = f"{OUT}/runs/{fname}", f"{REF}/runs/{fname}"
    if not os.path.exists(mine): report(fname, False, "not produced"); return
    a, b = json.load(open(mine)), json.load(open(ref))
    if field: a, b = a[field], b[field]
    if key:
        a = collections.Counter(tuple(str(r.get(k)) for k in key) for r in a); b = collections.Counter(tuple(str(r.get(k)) for k in key) for r in b)
        report(fname, a == b, f"{sum(a.values())} rows; differing {sum((a-b).values())}"); return
    cmp_counts(fname, a, b)

def write_report(title):
    import platform
    hdr = [f"# {title}", "", f"Python {platform.python_version()} (venv), Kaggle, {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}", "",
           "Timing fields are ignored. Counts must be identical to the supervisor's runs.", "", "| Result | Verdict | Detail |", "|---|---|---|"]
    open(f"{OUT}/COMPARISON.md", "w").write("\n".join(hdr + REPORT) + "\n")
    print(open(f"{OUT}/COMPARISON.md").read())


def pack(name):
    shutil.copytree(CODE, f"{OUT}/code_used", dirs_exist_ok=True)
    sh(f"{PY} -m pip freeze > {OUT}/pip_freeze.txt 2>/dev/null || uv pip freeze --python {PY} > {OUT}/pip_freeze.txt")
    z = shutil.make_archive(f"{W}/{name}", "zip", OUT); print("DOWNLOAD THIS FILE:", z, os.path.getsize(z) // 1024, "KB")
