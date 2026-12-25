# Confirmatory study: registration and frozen remedy

The registration was published in release 1.7.0, before the full list of real faults was compiled. The lists were added in release 1.8.0, before any run. The results were added in release 1.9.0.

| File | Content |
|---|---|
| `Registration_v1.pdf`, `Registration_v1.md` | Claim, rules for faults and mutants, arms, outcomes, decision rule, both abstracts, and what was known before |
| `remedy.py`, `circuits.json` | 500 random circuits with an input phase, and the comparison with and without the phase |
| `adapters.py`, `circuits_portable.json` | The same circuits for tket, Cirq and PennyLane |
| `REMEDY.sha256` | Hashes of these four files |
| `selftest.py`, `selftest_2.6.3.txt` | The remedy on Qiskit 2.6.3, where the faults it was derived from are fixed: no false alarm |
| `selftest_adapters.py`, `selftest_adapters.txt` | All circuits agree in the four tools, phase included |

Check the hashes: `sha256sum -c REMEDY.sha256`

The folder `lists` holds the final lists of faults, builds and calls. Start with `lists/LISTS.md`. The folder `results` holds all rows and the outcome. Start with `results/RESULTS.md`.
