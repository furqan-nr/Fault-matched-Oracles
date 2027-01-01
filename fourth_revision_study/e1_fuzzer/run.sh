export OMP_NUM_THREADS=1; for v in 2.6.3 2.4.2 2.2.0 2.5.2 2.0.0; do for w in fuzz own; do touch rows_${w}_$v.jsonl; $QK_ENVS/$v/bin/python e1.py run selected.json $w rows_${w}_$v.jsonl; done; done
