# X422 — Ready for independent review

**Document the dependence.** Neither error threshold was crossed. Centring was worse at solving the score, including an ordinary case where further rounds made no change. The original shell was gone, so I rebuilt the pinned environment and recovered the earlier files. No library changes, commit or push.

## Rule

Keep the targeted Q/g tilt and the existing solver settings. Explain the effect of changing the outcome origin immediately after the algorithm in `adaptive-iptw.md`. Replace X415’s translation failure with the mathematical reason and retain its passing 4Y control.

## Evidence and user impact

Adding 7 moved a declared ATE from 1.1533 to 1.1434 and its 95% interval from [0.8333, 1.4718] to [0.8170, 1.4663]. Both fits solved. Users keep every number and interval. Severity stays S3.

The screen used 32 pairs per design across 24 designs. It describes performance and cannot establish calibration. Centring newly missed tolerance in 2/767 BASE solves and 8/255 on fresh follow-up restricted to the affected designs. Initial targeting CPU rose from 16.12 to 21.13 seconds. The hardest cases were a stationary natural-course fit, a public fit that warned only after centring, and a weak-overlap draw whose squared error rose from 0.589 to 1.912.

**Would more rounds fix this?** No for the stationary fit. Its last 20 updates were zero. Changing inner accuracy helped diagnostically but would change the solver beyond this comparison.

Four registered studies, zero rows moved, zero rerun hours. Both paired blocks together took 0.0221 CPU-hours. The screen used common linear reduced fits on the study laws. It did not reproduce every registered learner or split. Lean replicate files, the external papers and implementation, and X396’s former plan were unavailable.

## Commands and last results

- `date -u` began Fri Jan 1 20:37:22 UTC 2027.
- Both filtered clones, sparse checkouts and detached checkouts reached f53face3e and 525e00eea. `git fetch origin codex/x422-plan` returned FETCH_HEAD.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended with wcwidth==0.9.4. The import resolved to the checkout.
- `screen.py` and `screen.py cn 200-2-d` produced 1,536 and 512 data rows. `read.py first.csv more.csv` found no exceptions. `stall.py` ended at 5 rounds with diagnostic inner tolerance. `public.py` ended at 1,000 with ConvergenceWarning. `routes.py` ended with a mapped scale gap of −1.11e-15. `count.py` ended with zero repeated-study agreement rows.
- Network requests were limited to the two repositories on github.com and Python package installation through uv.
- `date -u` ended Fri Jan  1 20:44:53 UTC 2027.

