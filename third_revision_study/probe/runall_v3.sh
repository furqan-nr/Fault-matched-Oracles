ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd $ROOT/third_revision_study/probe; bash runB.sh > runB.log 2>&1 &
cd $ROOT/third_revision_study/probe; RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1 ${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/2.6.3/bin/python partD.py > partD.log 2>&1
wait
