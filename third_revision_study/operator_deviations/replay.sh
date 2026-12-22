ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
for v in $(ls ${QK_ENVS:?set QK_ENVS to a folder with one environment per release} | sort -V); do ${QK_ENVS:?set QK_ENVS to a folder with one environment per release}/$v/bin/python mini.py; done
