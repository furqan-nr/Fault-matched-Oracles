"""Shared settings of the two screens of set A."""
import re
P=re.compile(r"global[ _\-]?phase|globalphase|gphase|\badd_phase\b|\bget_phase\b|global[ _]shift",re.I)
CFG=dict(qiskit=dict(start="e1b43a76f3afa32df317aec696f175236957de80",note=r"^releasenotes/notes/",test=r"(^|/)tests?/|_test\.rs|test_",src=r"^(qiskit|crates)/.*\.(py|rs)$"),
 tket=dict(start=None,note=r"changelog",test=r"(^|/)tests?/|test_",src=r"^(tket|pytket|libs)/.*\.(cpp|hpp|py)$"),
 Cirq=dict(start=None,note=r"^$",test=r"_test\.py$",src=r"^cirq.*\.py$"),
 pennylane=dict(start=None,note=r"changelog",test=r"^tests/|labs/tests/",src=r"^pennylane/.*\.py$"))
