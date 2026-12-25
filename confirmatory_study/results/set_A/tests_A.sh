# arm 2: upstream tests of the commit before the fix, unchanged, on both builds.   usage: tests_A.sh <pr> <before commit> <test files...>
cd /home/claude/runs; p=$1; c=$2; shift 2; D=tests/$p; mkdir -p $D; git -C /home/claude/e8work/full/qiskit archive $c test pyproject.toml | tar x -C $D
for l in before after; do E=/home/claude/e8work/envs/${p}_$l; [ -x $E/bin/python ] || continue; uv pip install -q --python $E/bin/python pytest ddt hypothesis pytest-xdist networkx python-dateutil ipython 2>/dev/null
(cd $D && $E/bin/python -m pytest -q -W ignore -rfE --no-header "$@" 2>&1 | grep -E "^(FAILED|ERROR|SUBFAILED)|passed|failed" ) > rows/${p}_${l}_tests.txt; echo "$p $l $(tail -1 rows/${p}_${l}_tests.txt)"; done
