ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1; cd $ROOT/third_revision_study/strict_check; PY=${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/2.6.3/bin/python; $PY partE.py > partE.log 2>&1
for f in ghz qft layered toffoli clifft ising; do for n in 8 16 32 64 96; do for m in none plain strict; do $PY mem.py $f $n $m; done; done; done > mem.txt 2>/dev/null; echo finished >> partE.log
