# Task 4 protocol: finite-precision reliability of the layout-and-phase probe (written before the run)
Question. How often does the probe accept a circuit that is not equivalent, as a function of width n, probes k, input type and tolerance eps?
Bound to test. For W = D(b,phi) U with D changing one basis state b by e^{i phi}: |z|^2 = 1 - 2p(1-p)(1-cos phi), p = |<b|U psi>|^2.
For phi = pi and Haar product states -ln p ~ Gamma(n,1); miss if 2p <= eps (or p >= 1-eps/2, negligible).
Overlap is computed analytically from p in the sampling study (no floating-point error), and by state vector in the end-to-end study.
Part A (sampling). n = 8,10,13,16,18,20,22,24; k = 1,2,4,8,16,32; 200000 draws per n and input type; phi = 0.01, 0.3, pi; support 1,2,4,8,...,2^(n-1)
for n <= 18 with 2000 draws, support = the first s basis states relative to a random offset; eps = 1e-7,1e-9,1e-11,1e-13. Input types: product Haar; random stabilizer
(p = 2^-r on an affine subspace of dimension r, or 0); unrestricted Haar (p ~ Exp(1)/2^n).
k-probe misses are q^k (independent probes); checked by direct draws for k = 2.
Part B (end to end). The released probe (comparators.probe) on Qiskit 2.6.3, P = identity-like circuits, T = P followed by an error. Errors: multi-controlled Z on a
random basis string, multi-controlled X (controls random), Rz(1e-5..1e-3). n = 8,10,13,16 with 100 seeds, n = 18 with 20 seeds, n = 20 with 5 seeds, plus the fixed string of the review.
Part C (noise floor). Correct compilations (level 2, line, basis rz sx x cx), n = 4..20: 1-|z| and phase, 30 circuits per n up to 16, 5 above.
Adversarial. For the released default (k=2, seed=0) the basis state that minimises max p over the two probes, per n.
Seeds. numpy default_rng(20261222) for the study; probe seeds 0..99 in part B. Decision on k and eps is made after part C and labelled as chosen from these data.
Both the released default and any new default are reported.
Amendment 1 (after Parts A and C and the fixed case, before Part B). Part B compares the released probe (k=2, eps=1e-9, seeds 0..S-1) with probe_v2.py
(unrestricted Haar inputs, k=2, eps=1e-9, same seeds). k = 1 and 4 are dropped from Part B because Part A covers them. No threshold is changed.
