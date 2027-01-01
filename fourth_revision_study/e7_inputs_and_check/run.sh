# BUILDS holds the environments e_<fault>_<parent|fix>
export OMP_NUM_THREADS=1 QISKIT_PARALLEL=FALSE PYTHONHASHSEED=0
for f in $1; do for s in parent fix; do $BUILDS/e_${f}_$s/bin/python e7.py $f $s; done; done
