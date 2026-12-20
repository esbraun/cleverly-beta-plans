# C · Panel persistence diagnostic

The [first scalar run](../runs/C/postfit-scalar.jsonl#L5) at 44dda5d1136
lost the entire trajectory comparison inside the probe. Preserve that result
and every completed comparison. Original artifacts were ephemeral. Recreate
only the two-visit fixture and its own save/load pair to inspect the missing
fields, once, in a fresh temporary directory. No other refit, scalar exercise
or replacement of a prior measurement. This deterministic comparison has no
sampling verdict. Require separate preflight before release.

Use the [pinned scalar builder](../probes/C/postfit_scalar.py#L76-L97) unchanged,
seed 47610, 900 people, three folds, single job and thread. Use GCP with
the budget launcher, one private 8-vCPU, 32 GiB Debian worker, one hour
including setup and teardown. Supply a clean reviewed audit commit REV
and library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. From the audit
directory run `bash briefs/short.sh postfit-panel "$REV"`. The dispatcher
uses the existing locked Python, thread limits, Agg, 3 GiB memory guard,
isolated group cleanup, GNU timing and the following command.

~~~bash
one postfit-panel runs/C/postfit-panel 360 -I probes/C/postfit_panel.py "$2"
~~~

Budget minutes only. Keep the foreground supervisor and foreground checks
every few minutes until verified cleanup. Back up the environment and
`runs/C/postfit-panel.{jsonl,status,time,stderr}` privately. Coordinator
verifies hashes and contents and pushes both to the audit branch, including
partial records. No raw rows or serialized fits leave the worker. On any
interruption check original receipts and stop before any recovery.
Confirm VM and disk removal.

Read every [comparison](../probes/C/postfit_panel.py), including nested
errors. Require all six comparator controls including detection of changed
numeric cells, types, shape and swapped IDs. Record earlier comparator
outcomes separately on each array. Treat an earlier TypeError as explained
only for a reproduced dtype failure with exact equality under a suitable
comparison. Require matching inventories with 900 unit IDs, three folds,
three assignments, bounded and unbounded cumulative products, all available
per-visit propensities, and each step's initial, targeted, clever,
pseudo-outcome and training fields. Inspect absent or empty arrays.
Compare shape, dtype and values exactly, preserving NaNs in floating
arrays. Require frames to match and both to have all 1,800 rows in unit
order, times 10 then 20 per unit. Always must assign 1 at both visits,
never 0, guided the indicator of x > .1. Each opposite control must differ
in all 1,800 slots. Review discrepancies, warnings or failed prerequisites
before claiming persistence. The comparison tests stored assignments only.
