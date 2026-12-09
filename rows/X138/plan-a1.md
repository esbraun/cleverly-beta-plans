# X138 part A1: time the default library on the user's covariates (remediation of the p04 miss)

Status: draft for plan review (2026-12-09). Eric's card (12-09 ~09:20Z) offers: measure on the
user's data (recommended), recalibrate only, or ship with the miss stated. This plan is the
recommended option; it is replaced if Eric picks another.

## What failed

p04 (plans branch claude/x138-witnesses 86c92a2, 4 cores, pin d29ebad) fit three default-library
witnesses once each and compared measured CPU with the stated point (pass: within 1.5x):

| witness | stated point core-s | measured CPU s | point/CPU | CPU pass |
| --- | --- | --- | --- | --- |
| ATE 20k x 30 | 1998 | 2222 | 0.90 | yes |
| LTMLE 10k x 20, 3 nodes, threads_per_fit=4 | 2673 | 11820 | 0.23 | no |
| discrete survival 10k x 20, 5 intervals, n_jobs=4 | 2391 | 5957 | 0.40 | no |

## Why (p08 ledger, micro test)

p08 (`probes/p08_fit_ledger.py`) reran LTMLE at 3k rows serially with every member fit logged:

- the fit makes exactly the 2,160 member fits the plan counts, and member fits are 2,595 of the
  2,624 CPU seconds (overhead 1%): the counts and the plan step are right;
- the per-fit prices are low: boosting classification 900 s measured vs 110 s modelled at
  1,752 x 44 (8.2x), boosting regression 11.9x, forest 2.7x, lasso classification 1.8x.

A micro test (default library members, random covariates half binary, `/tmp`, numbers in
`probes/p08-results.md`) separates two causes:

1. **Sample weights.** sklearn's boosting bins weighted data with `_weighted_percentile` per
   feature: a weighted boosting fit costs 2.2x to 3.6x the unweighted one at 1.7k to 20k rows;
   lasso 1.2x to 1.5x; forest about 1x. The calibration (p02) fitted unweighted members only, and
   LTMLE and survival targets fit weighted nuisances.
2. **The data.** Forest cost follows tree size, which follows the covariates' distinct values and
   signal: on the micro design the forest costs 1.7x to 2.7x its model at 1.7k to 20k rows,
   while on the ATE witness's design it matched. Boosting at small rows also sits above the
   model (1.8x unweighted at 1.7k rows).

No per-fit model fitted on one family of designs can carry the second cause to a user's data.

## Design

Keep the model as a cheap screen and measure when the fit is long enough to matter.

1. **Screen.** `check()` prices the plan as now. If the point's best-case wall is under
   `SCREEN_HOURS = LINE_HOURS / 10` (6 minutes), stop: no fit that the model prices under
   6 minutes has been seen above 1 hour (worst observed miss 4.4x; margin 10x).
2. **Pilot.** Otherwise group the priced fits by `(member, task, weighted)`. For each group whose
   point is at least 5% of the total, fit the member once on a pilot design at the group's
   fit-weighted median `(rows, width)`, rows capped at 20,000 (above the cap the model's own
   exponents carry the pilot to the size). Measure single-thread CPU (`time.process_time`, under
   `threadpool_limits(1)`). The group's ratio = measured / modelled at the pilot size; every
   priced fit in the group is rescaled by it. Groups under 5% keep ratio 1. Pilot CPU is at most
   about a minute (forest at 20k rows: ~17 s), only for fits priced over 6 minutes.
3. **Pilot design.** The engine's own covariate matrix (the baseline covariates every engine
   reads), as floats: rows resampled to the pilot rows, columns resampled to the pilot width.
   The outcome is drawn from a logistic (classification) or linear-plus-noise (regression)
   index of a random combination of the columns, so trees meet a real signal. Weights, for a
   weighted group, are uniform on [0.5, 3]. A private generator seeded from a fixed constant;
   no global RNG state is read or moved, so a fit's results are bit-identical with and without
   the pilot.
4. **Plumbing.** `PlanBuilder.build(..., design=W)` keeps a reference to the covariate matrix
   on the record (private field, not compared, not pickled); every engine's `_planned_fits`
   passes it. `PlanBuilder.add` gains `weighted: bool` from the call site that knows whether the
   role's learner receives `sample_weight` (engines already compute `sample_weight_attempts`).
   An engine whose plan gives no design keeps the model-only statement and says so in the
   warning ("priced from the cost model; not timed on your data").
5. **Statement.** The warning and the docs say the cost is timed on the user's covariates when
   it was, and give the same range rule as now (CPU point/3 to point x 3 around the rescaled
   point; wall from the rescaled low end spread per member to the high end on one thread). The
   spread does not change.
6. **Model refit (small).** Refit `COSTS` on p02's records plus weighted fits at the same grid
   and small rows (1k to 5k), so the screen and the model-only statement improve too. Run p02b
   on a runner (brief from the p02 brief, weighted arm and small rows added).

## Checks

- p04 re-run of all three witnesses on the new head: CPU within 1.5x of the rescaled point
  (declared factor unchanged), wall inside the stated range.
- Two fresh witnesses not used in design: IPSI at 10k x 20 and an ATE at 5k x 60 with a
  continuous outcome; same pass rule.
- Unit tests: the screen skips the pilot below 6 minutes; the pilot rescales only its group; the
  weighted flag reaches the pilot; the pilot leaves `np.random` and the fit's results unchanged
  (bit-identical estimates); an engine with no design gets the model-only wording; a fake clock
  drives the ratios.
- p08 rerun at 3k on the new head: modelled-after-pilot within 1.5x of measured per group.

## Not done

- No change to the line, the factor 1.5, or the CPU spread. Widening to pass is not allowed.
- Survival continuous-time engines stay unchecked (their defaults are not the default library).
