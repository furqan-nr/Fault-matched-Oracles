# E-4: real output-invisible fixes of tket
Written before the run. Units: the seven tket fixes that the companion study labels output-invisible: #2072, #1632, #1441, #945, #861, #285, #146.
Versions: last pytket wheel before the fix and first wheel that contains it, by the tags of the tket repository.
Trigger: the test added by the fix, written with the Python interface. If the changed code cannot be reached from Python or no wheel pair installs, the fault is listed as not replayed, with the reason.
Checks: output equivalence (up to phase, read through the maps of the CompilationUnit or the implicit permutation), strict equality, the probe rule (two states, 1e-9 and 1e-7).
Where the fault concerns data that no operator holds (group names, classical references), this is stated and the plain comparison of that field is shown.
Plain listing, no rate.
