# Clustered spread of the test-suite result (issue B-1)
The 44 passes are resampled as whole clusters with replacement (100,000 draws, numpy seed 20261223). Reported: phase share, gate share, gap, 2.5% and 97.5% points,
the same without Optimize1qGatesDecomposition, leave-one-pass-out range. The counts remain a census of one commit; the spread shows dependence on the choice of passes.
