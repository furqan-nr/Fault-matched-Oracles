# Confirmatory study: registration and frozen remedy

Published before the full list of real faults is compiled and before any run. No result is in this folder.

| File | Content |
|---|---|
| `Registration_v1.pdf`, `Registration_v1.md` | Claim, rules for faults and mutants, arms, outcomes, decision rule, both abstracts, and what was known before |
| `remedy.py`, `circuits.json` | 500 random circuits with an input phase, and the comparison with and without the phase |
| `adapters.py`, `circuits_portable.json` | The same circuits for tket, Cirq and PennyLane |
| `REMEDY.sha256` | Hashes of these four files |
| `selftest.py`, `selftest_2.6.3.txt` | The remedy on Qiskit 2.6.3, where the faults it was derived from are fixed: no false alarm |
| `selftest_adapters.py`, `selftest_adapters.txt` | All circuits agree in the four tools, phase included |

Check the hashes: `sha256sum -c REMEDY.sha256`

The final lists of faults, builds and calls will be added in the next release, before the first run.
