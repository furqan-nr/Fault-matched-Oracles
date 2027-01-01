"""usage: e3.py <folder with builds e_<fault>_<parent|fix>> <folder with test trees <fault>_<parent|fix>/test> [fault ...]"""
import sys,os,subprocess,time,pathlib
H=pathlib.Path(__file__).resolve().parent; B,T=map(pathlib.Path,sys.argv[1:3]); R=H/"res"; R.mkdir(exist_ok=True)
FILES={"17163":["synthesis/test_synthesis.py","transpiler/test_unitary_synthesis.py","transpiler/test_consolidate_blocks.py","compiler/test_transpiler.py"],
 "14956":["transpiler/test_commutative_cancellation.py","compiler/test_transpiler.py"],"16402":["transpiler/test_commutative_cancellation.py","compiler/test_transpiler.py"],
 "16362":["transpiler/test_basic_swap.py","dagcircuit/test_dagcircuit.py"],"15943":["transpiler/test_template_matching.py","converters/test_circuit_to_dagdependency.py"]}
for f in sys.argv[3:] or FILES:
    for build,tests in(("parent","parent"),("fix","parent"),("parent","fix")):
        for arm in "AB":
            for t in FILES[f]:
                if tests=="fix" and t=="compiler/test_transpiler.py": continue        # not changed by any of the fixes
                o=R/f"{f}.{build}.{tests}tests.{arm}.{pathlib.Path(t).stem}.json"
                if o.exists(): continue
                e=dict(os.environ,E3_FAULT=f,E3_ARM=arm,E3_OUT=str(o),QISKIT_PARALLEL="FALSE",PYTHONPATH=f"{H}{os.pathsep}{T}/{f}_{tests}",PYTHONHASHSEED="0"); s=time.time()
                try: p=subprocess.run([str(B/f"e_{f}_{build}/bin/python"),"-m","pytest","-q","-x" if False else "-q","-p","e3plug","-p","no:cacheprovider",str(T/f"{f}_{tests}/test/python"/t)],env=e,cwd="/tmp",timeout=2400,capture_output=True,text=True); m=p.stdout.strip().split("\n")[-1][:160]
                except subprocess.TimeoutExpired: m="TIMEOUT"
                print(f,build,tests,arm,t,round(time.time()-s),"s",m,flush=True)
