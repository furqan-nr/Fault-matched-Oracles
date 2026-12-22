ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd $ROOT/third_revision_study/probe/rc_v3; export PYTHONPATH=$PWD FMO_SRC=$ROOT/src PROBE_SEED=20261224 RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
for v in $(ls ${QK_ENVS:?set QK_ENVS to a folder with one environment per release} | sort -V); do timeout 900 ${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/$v/bin/python replay_probe.py 14603,14919,15024,14956,16201,16215,15943 > out/${v}_replay.txt 2> out/${v}_replay.err; done
${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/2.4.2/bin/python sampled_tier.py > out/sampled_2.4.2.txt 2> out/sampled.err; echo done
