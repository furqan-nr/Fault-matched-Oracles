#!/bin/bash
# Sets up Qiskit at the commit of set B, with its Rust build tree, and the release with the frozen files.   usage: setup_B.sh <work folder>
set -e; export WORK=$1; mkdir -p $WORK; cd $WORK; KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd 2>/dev/null || echo $KIT)
C=5714156acd14b1db5c42fbff9f9a2cd1e2bec07f
command -v cargo >/dev/null || { curl -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal >/dev/null 2>&1; . $HOME/.cargo/env; }
command -v uv >/dev/null || pip install -q uv
[ -d qiskit ] || { git init -q qiskit; cd qiskit; git remote add origin https://github.com/Qiskit/qiskit.git; git fetch -q --depth 1 origin $C; git checkout -q FETCH_HEAD; cd ..; }
[ "$(git -C qiskit rev-parse HEAD)" = $C ]
if command -v rustup >/dev/null; then (cd qiskit && rustup show active-toolchain >/dev/null 2>&1 || rustup toolchain install 1.91 --profile minimal >/dev/null 2>&1); fi
[ -d rel ] || git clone -q --depth 1 -b v1.8.0 https://github.com/furqan-nr/Fault-matched-Oracles rel
[ -d RetroQ ] || { git clone -q https://github.com/QSAR-UBC/RetroQ.git RetroQ; git -C RetroQ checkout -q 437ada3; }
(cd rel/confirmatory_study && sha256sum -c --quiet REMEDY.sha256 && cd lists && sha256sum -c --quiet LISTS.sha256)
if [ ! -x env/bin/pytest ]; then
  uv venv -q --python 3.13 env; export CARGO_PROFILE_RELEASE_LTO=off CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16 CARGO_INCREMENTAL=1
  uv pip install -q --python env/bin/python "maturin>=1.16" pip numpy scipy sympy pytest ddt hypothesis pytest-xdist networkx python-dateutil ipython pennylane cosmic-ray==8.9.0
  (cd qiskit && CARGO_TARGET_DIR=$WORK/target ../env/bin/python -m pip install -q --no-build-isolation .)
fi
echo "setup ready: $(env/bin/python -c 'import qiskit;print(qiskit.__version__)')"
