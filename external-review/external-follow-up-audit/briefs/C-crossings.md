# C data, folds and caller state replay

Run the two fixed public probes once from `external-review/external-follow-up-audit` at
the reviewed and pushed clean plans revision `$REV`. The library pin is
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Use the [study VM guide](../../../guide/study-vm.md)
and [short dispatcher](short.sh) on an unused private GCP worker.

```bash
bash briefs/short.sh crossings "$REV"
```

Use one eight-vCPU, 32 GiB worker with a one-hour lifetime including setup and recovery.
The locked Python 3.13 dev environment, Agg, one native thread per fit and a 3 GiB
free-memory stop apply. The scripts run sequentially in isolated processes with 300 seconds
each. Maximum `n_jobs=2`. Two local contexts deliberately change pool limits to two for
the restoration and detector checks. Estimate one to three minutes of probe time based on
the small inputs and learners. No pilot or local trial. These are fixed comparisons of
public data, fit and reporting behavior. They estimate no population performance rates.

## Data replay

[The first script](../probes/C/crossings_data.py) uses seed 47503. Expect 46 observations,
a revision line, a frame comparison control and an end count. Review every outcome,
including the stage and class of each exception and which user columns it names. Treat
an invalidating gap as a named `CleverlyError` at ingestion. A generic role or incidental
substring match needs manual inspection. Assess an invalid case only if its corresponding
clean input succeeded. Check exact input frames on both success and refusal. The
deliberately changed frame should fail that comparison.

- On 1,200 rows, introduce one gap at a time in treatment, outcome, adjustment, weight,
  cluster, stratum, intermediate and both known probability columns. For recordedness
  indicators, start with 150 missing outcomes and 134 missing treatments as declared,
  with some overlap. Fit that design, then break each indicator and each recorded role
  separately. For a two-phase design, allow phase-two-only values to be absent off
  sample, then gap the flag, probability, baseline and sampled adjustment on a selected
  row. Check `docs/user-guide/data-design.md`
  lines 24–45, 65–136, 302–350 and 433–464 in the pinned checkout.
- Compare the in-sample point ATE with identical GLM specifications after adding an
  exact copy, a constant or an exact linear combination. Inspect names retained and
  dropped, warning class and message, estimates, plugin spreads, intervals, inference
  and support, and maximum absolute influence change. The redundant terms add no new
  predictor span. A distinct predictor entering the outcome law must survive ingestion
  and move the influence values. If it does not, leave the comparison inconclusive.
- On 720 people in 72 sites with visits 10 and 20, check 1,440 rows against the
  independently ordered expected panel, allowing the documented mean-one weights.
  Compare the original, both axes shuffled, outcome on final visit only and a site plus
  local ID made globally unique. Expect identical sorted trajectories, folds, estimates,
  influence values and uncertainty. A nonlinear change to the second symptom must
  distinguish both the returned column and fitted influence values. Check a gap in each
  panel role, including an outcome absent on both rows of an observed unit and an event
  missing at an observed visit. The clean event control leaves the event missing where
  observation ends in censoring. One site change within person must fail. Reuse of ten
  local IDs across sites creates duplicate person/visit pairs and must also fail. See
  pinned `docs/user-guide/longitudinal.md:75–115,214–249`.

## Fit and process replay

[The second script](../probes/C/crossings_state.py) uses seed 47504 and grouped draw 527.
Expect 19 observations including both detector checks, plus revision, caller-limits and
end records. A failed anchor blocks dependent comparisons. Review the JSON fields, as
the `inspect` lists flag unexpected exceptions, acceptance, input mutation or nonfinite
output and do not grade numerical differences, warning quality or state changes.

- On 1,200 rows with weights and 80 clinics, regenerate four public grouped folds with
  `random_partition` and `SplitPlan.from_folds` on each input. The sorted unique clinic
  codes are stable. Compare requested and realized validation labels and check no
  clinic spans folds. Reorder those labels and influence values by the original unit
  key, which the fits ignore. Require exact label agreement. The shuffled positional
  influence comparison must move to establish that alignment matters. Compare repeated
  fits, replay of the bound plan, physical column order, adjustment order, shuffled
  rows, two workers, learner retention, their combination and a caller BLAS limit of
  two. Check learner retention actually switches. Read all ATE, plugin and reported SE,
  p-value, interval, influence and support/inference fields. Require the same published
  quantities up to floating point variation. Inspect any absolute difference over
  1e-10 for identical ordering or 1e-7 after permutation, retaining smaller differences
  too. These are review flags for numerical optimization, with no statistical test.
- Draw 528 must move keyed folds and influence values. Complementing the outcome must
  reverse the sign and move influence values at unchanged folds. Reverse rows within
  each clinic without changing the grouped assignment. Reusing the old result's bound
  plan must then refuse at estimation. See pinned `docs/user-guide/methods-learners.md:
  1178–1217` and `src/cleverly/learners/crossfit.py:1280–1367`.
- Inspect the caller after fitting, printing a summary, drawing a forest and closing
  its returned figure, and receiving early and late plot refusals. Require preservation
  of both global RNGs including NumPy's cursor, warning filters and display hook, rc
  parameters, existing open figures and existing native pool sizes. A new library load
  is recorded separately from a changed limit. A returned figure belongs to the caller.
  A failed call should leave none behind. Snapshots bracket the operation inside the
  warning recorder, before its automatic reset or cleanup of stray figures. The no-op
  must be clean. The final detector must see both RNGs, filters, rc, an extra figure
  and changed native limits during the deliberate mutations and no residual change.
  A missing responsive pool makes the pool comparison inconclusive. Check stderr too
  for worker warnings. Inspect repeated and misleading messages individually.

## Earlier evidence and limits

[Backend checks](../runs/C/backends.txt) already include in-sample reversal and
[the CV replay](../runs/C/continuation_cv.txt) includes retention and worker changes.
This comparison adds keyed influence and grouped fold replay. Preserve C-101 and
the [independent score evidence](../F-core-results.md). Compare any analogous failure
with X147-F1/F3/F6/F13 on ingestion, X161-F5 on reordered rule replay, X163-F7 on
longitudinal learners, X180-F2/F3 on figures and X146-F4/F7 and X148-F6 on native
limits and global RNG. Distinguish old paths from a new cause before assigning an ID.
These probes sample common public roles and seeded fits. They do not clear every
special design, unseeded learner, third-party import, child process or live worker
thread count. F separately owns constrained fits, chunking and memory refusals.

Monitor in the foreground every few minutes through termination. Keep
`runs/wave-crossings.txt` and `runs/C/crossings-{data,state}.{jsonl,status,stderr,time}`.
Check both statuses, stderr, records, end counts and the clean library. The dispatcher
captures each part independently. Verify each private snapshot checksum and contents,
transfer and push each checkpoint on the audit branch via the coordinator and confirm
VM and disk removal. Preserve partials and errors. On interruption inspect snapshots
first, resume only unstarted work through the coordinator and never rerun to improve
an outcome. Keep raw rows, images, learner objects and credentials out of the artifacts.
