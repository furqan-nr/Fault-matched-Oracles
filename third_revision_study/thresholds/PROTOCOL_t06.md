# Task 6/7 protocol: rerun of the family study with raw judge values (written before the run)
Why. The archived rows store a verdict and one number. `semantic` rows store the smaller overlap magnitude even when the row was rejected because the phases of
the two probes differ, so a threshold sweep cannot be computed from the archive. Accepted rows store nothing.
Design. Same gen.py, seeds 0-99, ten static families, six configurations per circuit, releases 2.0.0 2.1.2 2.2.0 2.4.2 2.5.2 2.6.3, 20 s limit; and seeds 100-399 plus
the dyn family for 2.6.3. Stored for every compilation: min |1-|z||, phase difference of the two probes, mean phase, or the exception type.
For every compilation that the frozen criterion rejects: the verdict of the baseline (qiskit Operator.equiv through the recorded layout) on the same release.
Criteria. Frozen: |1-|z|| <= 1e-8, spread and phase <= 1e-6 rad. Amended (post hoc, 18-21 Dec 2026): 1e-6 and 1e-4. Sweep: overlap 1e-9..1e-4, phase 1e-7..1e-3.
Primary: frozen. Unit: circuit with at least one deviating configuration; denominators: circuits with at least one judged configuration, and all circuits.
Machine and Python (3.12, numpy 2.5.5) differ from the archived run; differences from the archived verdicts are reported.
