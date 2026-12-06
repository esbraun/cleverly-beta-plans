# X168 progress

## Current state (2026-12-06 22:30Z)

- Audit thread "Audit discrete-time survival and competing risks" started 21:48Z. Pinned
  cleverly-tmle `main` 7fec4e78. Venv: `python -m venv venv && pip install -e "cleverly-tmle[dev]"`.
- Probes p01 to p04 written (`probes/`): point survival basics, C3 edge cases, positivity at A = W1.
- Candidate findings under check: (1) a complete baseline positivity violation (A = W1) reads
  `supported`, no warning, `diagnostics.support()` shows nothing (point TMLE warns 100%);
  (2) a string covariate raises a raw `ValueError` on `TimeToEvent`.
- Next: promises.md, competing risks and `eliminate=`, hazard routes, isotonic, drift, path
  agreement (save/load, n_jobs, max_memory_bytes), replicates. Scale cells wait for X145.
