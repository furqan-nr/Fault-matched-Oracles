# usage: go.sh <tool> <pr> <label> <arm> [n]
cd /home/claude/runs; export FMO=$PWD/rel FUZZ=/home/claude/v22/Paper1B_v22/5_code_and_results/fourth_revision_study/e1_fuzzer RETROQ=/home/claude/e8work/RetroQ OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
E=/home/claude/e8work/envs
case $1 in
 qiskit) exec $E/$2_$3/bin/python run_A.py "$@";;
 Cirq) PYTHONPATH=src/Cirq_$2_$3/cirq-core exec $E/cq/bin/python run_A.py "$@";;
 pennylane) PYTHONPATH=src/pennylane_$2_$3 exec $E/plold/bin/python run_A.py "$@";;
esac
