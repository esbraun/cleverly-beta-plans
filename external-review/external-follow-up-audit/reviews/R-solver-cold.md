# X154-F2 cold solver design review

**Clear the paired design subject to the lease condition and coordinator release.**
Reviewed [the brief](../briefs/R-solver-cold.md) at a47f2267998, both linked
resource briefs, [pilot](../R-res-early-pilots.md), [challenge](R-res-early-challenge.md)
and dispatch at 418d5715d59ff8f35f7aecdbc266e605ee5564fc. No execution.

**Lease condition.** The proposed 300 s setup works. At 3,360 s remaining,
the shell can still start at second 659, leaving 301 s after the 2,400 s
cap for 360 s of transfer and cleanup, before kill grace. Use at least
3,450 s remaining when starting short.sh on each fresh worker to preserve
those allowances and 10 s kill grace even at the shell limit. Retain live
deadline supervision. Never repeat a started case.

- Verify E harness 1ca15c3b195c plus X154 route 763961c0f4e9 and solver spec
  4ff2d2e83881 from 880616fc8e7a. The dispatcher also extracts the wide
  spec without selecting that case. Both commands use one valid large
  manifest task, one cold fit and report, 24 GiB per process, 25 GiB
  available at start and 3 GiB stop. Library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
- The [historical record](https://github.com/esbraun/cleverly-beta-plans/blob/880616fc8e7a/rows/X154/results/atmle-n1000-p20-L0.record.json)
  timed out in fit0 at 2,400.146 s with a 576,000-byte design (72 columns).
  The route adds S using seed 13 and defaults to pooled trial ATE, CV form
  and five folds. The spec supplies binary outcome, 1,000 rows, 20 predictors
  and L0. Only categories target that timeout. Codes change the model and
  differ from the historical numeric-only probe.
- The 600-row [codes](../runs/R-res-early/midcodes.jsonl) and
  [categories](../runs/R-res-early/midcat.jsonl) each had 75 fits and
  60 paths. Solver times were 7.47 and 12.41 s. Applying twice (5/3)^4
  to GNU walls and twice (5/3)^2 to larger RSS and sampled VMS reproduces
  the rounded forecasts, at most 329 s, 1.96 GB RSS and 12.18 GB VMS.
  These scheduling estimates cannot bound active-set iterations.
- Check ten searches, 50 inner grids and ten selected prefixes. Path
  lengths measure supplied penalties only. The report permits checking
  the displayed ATE. Subtract path time only after separating learner
  union and confirming serial disjoint work. Reconcile codes before
  categories. No warm, wide or scaling inference.
