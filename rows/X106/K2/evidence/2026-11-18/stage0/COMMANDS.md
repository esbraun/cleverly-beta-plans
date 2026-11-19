# Stage-0 commands

All runs: cloud 4-core container, Python 3.13, `uv sync --locked --extra all --extra dev`, thread
variables (OMP, OPENBLAS, MKL, VECLIB, NUMEXPR) at 1, cleverly-tmle main `70ccd44` unless "cand".

- `prof.py N STRATEGY 1` (explicit penalties `[0.1, 0.01]` for lasso and derivative):
  `prof100k.txt` (greedy), `prof100k-{lasso,derivative,ordered,discrete,learners,oat}.txt`.
  Three ran concurrently per batch; profiled times are for shares only.
- `prof_dflt.py 100000 lasso 1` (default 101-penalty grid): `prof100k-lassodef.txt`.
- Prototype (working tree with `Propensity.columns_for`): `prof100k-cand.txt` (greedy),
  `prof100k-lassodef-cand.txt`.
- Unprofiled lasso default grid, one run per arm, run concurrently:
  `../child.py <arm> lasso_default 100000`: `unprof-lasso-base.jsonl` (149.5 s),
  `unprof-lasso-cand.jsonl` (120.5 s); digests equal.
