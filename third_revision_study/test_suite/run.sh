ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export QK_TESTS=${QK_BUILDS:?set QK_BUILDS to the folder with source builds}/tests571/test SUMMARY_PRIMARY=$ROOT/second_revision_study/suite/summary_primary.json JOBS=2
cd $ROOT/third_revision_study/test_suite; for p in part1 part2; do ${QK_BUILDS:?set QK_BUILDS to the folder with source builds}/e_suite/bin/python suite4.py $p; done; echo done
