# needs one environment per pytket version under $TKET_ENVS/<version>
for p in "2072 2.10.3 2.11.0" "1632 1.34.0 1.35.0" "1441 1.28.0 1.29.0" "945 1.20.1 1.21.0" "861 1.15.0 1.16.0" "285 0.19.2 1.0.0" "146 0.17.0 0.18.0"; do set -- $p; for v in $2 $3; do $TKET_ENVS/$v/bin/python e4.py $1; done; done
