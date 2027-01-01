export OMP_NUM_THREADS=1; for v in 2.5.2 2.0.0; do touch rows_own_$v.jsonl; python3 watch.py $QK_ENVS/$v/bin/python $v own; done
