cd /home/claude/results/round2; export OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 PYTHONPATH=/home/claude/lab/${V:-wheels/2.6.3}
timeout 3000 /home/claude/lab/base/bin/python search.py $1 $2 $3 $4 4 2>&1 | tail -1 | cut -c1-200; python3 summ.py 90 $4
