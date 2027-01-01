- The driver was tried on seed 77 before the run; those rows are not used.
- The first run stood still for more than four minutes in one call at 64 qubits, because the checker tests its 20 s limit only between steps.
  The driver now runs every call in a child process and stops it after 40 s ("stopped", counted as no verdict). Finished rows were kept. This is the one permitted retry.
- Two workers ran the seeds from both ends (`e2.jsonl`: 0, 1, 2, 3; `e2_seeds43.jsonl`: 4, 3). For cases computed twice the first row was kept.
- The machine had two cores and up to three jobs, so a case near the 20 s limit may be decided on a faster machine.
