ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd $ROOT/third_revision_study/probe/rc_v3; export PYTHONPATH=$PWD FMO_SRC=$ROOT/src PROBE_SEED=20261224 RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0; mkdir -p out
for v in 2.4.2 2.6.3; do ${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/$v/bin/python mutants.py > out/mut_$v.txt 2>out/mut_$v.err; done; echo mut
for v in $(ls ${QK_ENVS:?set QK_ENVS to a folder with one environment per release} | sort -V); do for s in P A; do ${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/$v/bin/python campaign_worker.py $s > out/${v}_$s.txt 2> out/${v}_$s.err; done; echo $v; done; echo done
