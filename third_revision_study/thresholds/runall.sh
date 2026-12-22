ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd $ROOT/third_revision_study/thresholds; export RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1
for v in 2.0.0 2.1.2 2.2.0 2.4.2 2.5.2 2.6.3; do ${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/$v/bin/python rerun.py 0 100 fam_$v.jsonl >> runall.log 2>&1; done
${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/2.6.3/bin/python rerun.py 100 400 rest_2.6.3.jsonl dyn >> runall.log 2>&1; ${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/2.6.3/bin/python rerun.py 0 100 dynall_2.6.3.jsonl dyn >> runall.log 2>&1; echo done >> runall.log
