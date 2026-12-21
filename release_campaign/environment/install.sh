#!/usr/bin/env bash
# Builds one base environment and unpacks the 23 Qiskit wheels side by side. Needs uv and Python 3.11.
set -e; cd "$(dirname "$0")/.."   # = release_campaign/
mkdir -p env/wheels
uv venv --python 3.11 env/base; uv pip install --python env/base/bin/python -r environment/requirements_base.txt
while read v; do uv pip install --python env/base/bin/python --no-deps --target "env/wheels/$v" "qiskit==$v"; done < environment/qiskit_releases.txt
