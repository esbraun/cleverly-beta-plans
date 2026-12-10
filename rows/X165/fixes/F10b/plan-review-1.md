# Review of X165 F10b plan (rev 1)

Reviewer: independent statistical and implementation review.
Inputs: F10b/plan.md rev 1, F10/plan.md rev 6, F10/pilot-gate-review.md, guide/studies.md,
/home/user/tmle-f10 code (structural.py, inference/influence.py, longitudinal/estimator.py,
tests/studies/snmm_cell_floor*.py), pilot data tests/canonical/snmm_cell_floor/pilot/.
Nothing was edited. Scratch scripts are in /tmp/f10brev/ (pairs.py, bias.py, byk.py).

## Verdict

**Revise before study design review.** No blocker found. The numbers the plan quotes reproduce,
and the direction is right: a single 2-fold split under-covers because of split noise, and
eq 3.14 aggregation over repeated splits is the right family of fix. But six majors need work
first. The refusal sits in the wrong place and collides with the internal single-draw refits.
The 5-fold threshold has never been measured with the worst learner. The thin-cell mechanism is
not what the data show at n=500. The plan credits the spread term with a repair that aggregation
alone may deliver. G1 has no code-readable pass rule. The conservative red-cell reading is not
declared before the run.

## Claim check against code and data

| plan claim | check | result |
| --- | --- | --- |
| n=500 glm k2/k10 paired SD .358/.345, SE .332, coverage .942/.951 | reps.csv.gz, both ok, 10-fold k_eff in [5,20), 10,239 pairs | reproduces: SD .358/.345, RMS SE .332/.332, cov .942/.951, discordance .026 |
| excess variance about .0088 (orthogonal split noise) | Var(diff)=.094^2 | .0094. The gap comes from rounding; the noise is roughly orthogonal |
| spline n=500 SD .754/.368 | same filter | reproduces. The plan leaves out that the RMS SE also blows up (.709 vs .345), so the tail is heavy and partly self-flagged |
| glm_k1 vs k10 equivalent | diff SD .027, cov .952/.951 | reproduces |
| n=2000 glm .946/.949, spline .942/.948 | same | reproduces |
| pooled band coverage glm_k2 .933/.935/.942/.942, spline_k2 .931/.934/.938/.940 | cells_extended | reproduces exactly |
| Wald 0.88 to 0.93 | cells_extended | .897 to .925, consistent |
| defect is variance-only | mean of k2 minus k10 | no meaningful bias. Confirmed |
| split noise "bites hardest in thin cells" | Vsplit/SE^2 by k_eff bin | **not supported at n=500**: flat at 0.06 to 0.086 across k_eff 5 to 20, and the gap persists at 12 to 20 (.948 vs .955). At n=2000 it shrinks with k (0.047 to 0.013). See M3 |
| about 6% fold-check refusals at 2 folds near the floor | 2-fold refusal share | about 1.3% over the k_eff 5 to 10 band. "About 40%" holds only at k_eff exactly 5. With S=10, P(any split fails) is about 12% at band level. See m9 |
| cost about 180 CPU-h (about 110 at R=1200) | per-fit seconds: glm_k2 .090, glm_k10 .145, spline_k2 .153, spline_k10 .452 | about 3.0 s plus overhead per draw, so 3.7 s is plausible. 48 cells x 2400 x 1.2 x 3.7 s is about 142 CPU-h. Plausible, but timed on the pilot machine. See m11 |
| mini-check of the median rule | script not found in the repo or /tmp | cannot verify. See m6 |

## Findings

### Majors

**M1. The refusal is placed in `__init__` and checks the requested folds, not the realized ones.
It also collides with the internal single-draw refits.**
`resolve_n_folds` caps folds at n and at the cluster count, so `n_folds=10` with three clusters
silently becomes 3-fold and passes an `__init__` check. `refit(frozen_folds=...)` bypasses
`n_folds` altogether. In the other direction, `check_model._refit` (via `_refit_settings`, which
requires exactly one frozen fold) refits one split at a time on a 2-fold fit, and so do the level
placebo, learner assessment, refuters and planned refits. A blanket single-split refusal at
2 <= folds < 5 would break all of them on a repeated 2-fold fit. That contradicts the plan's
"refit takes exactly R frozen entries".
*Fix:* Check the realized `folds.n_folds` and the repeat count inside `fit`, after `_folds`
resolves. Make internal per-split refits explicit: either pass an internal flag that permits a
single-split nuisance refit, or reroute each path to take R frozen entries. List every caller
(check_model, placebo, assessment, refuters, planned refits) with its chosen protocol. Add a unit
test that runs `check_model` on a repeated 2-fold fit, and one in which `frozen_folds` with
n_folds=2 is refused.

**M2. The 5-fold single-split threshold rests on pilot-only glm arms.**
glm_k3 and glm_k5 exist only in the pilot. Spline, the learner that fails worst at 2 folds, was
never run at 3 or 5 folds, and the F10 floor family gates only the 1-fold and 10-fold arms. So
the minimum that F10b newly allows (a single split with 5 to 9 folds, in thin cells, with a
flexible learner) has no measured coverage.
*Fix:* Add glm_k5 and spline_k5 single-split arms to the gated family, with the same coverage and
SE criteria as K10. Otherwise justify the threshold by a measured k=5 versus k=10 paired
comparison for both learners. If spline_k5 fails, raise the threshold or extend the repeats
requirement.

**M3. The diagnosis ("split noise is large in thin cells") does not match the pilot at n=500.**
At n=500 the split variance relative to SE^2 is flat across k_eff 5 to 20, and the 2-fold
coverage gap persists in the thickest bin. The noise depends on n, not on cell thinness. The
blanket refusal is therefore justified only by thin-cell data, while it also applies to thick
cells and to other cross-fitted estimators (D7).
*Fix:* Restate the mechanism as n-driven split noise, with thin cells as one contributor. Add a
thick-cell check at n=500 (the registered law, or the top k_eff bin, k2 versus k10 paired) so the
blanket refusal has evidence where it applies. Raise D7's priority: record whether LTMLE, AIPW
and the projection estimators at 2 folds and n=500 carry the same excess variance, or say
explicitly that the refusal is SNMM-only and why.

**M4. The plan credits the spread term with the repair, and its two controls cannot fail.**
In theory the median of S split variances is about 1.38 V_split/S at S=10, and
median_r (t_r - t~)^2 is about 0.455 V_split. The mini-check numbers the plan quotes imply that a
median or mean over 10 splits already reaches 10-fold precision (error variance .189 vs .196).
So an arm without the spread term (median s_r^2 only) would probably also pass G2. The repair
then comes from aggregation, and the plan's line "first study showing the spread term repairing
under-coverage" is likely wrong. The no-spread control ("must cover below full") holds by
monotonicity, so it is deterministic. The independent-splits control (SE ratio about 0.32) is
arithmetic. Neither can fail on a statistical defect.
*Fix:* Run the no-spread arm through G2 and report it as a descriptive, not a control. Reword the
claim so it says what the arm shows: if no-spread passes, eq 3.14 gives conservative insurance,
not the repair. Replace the independent-splits control with a deliberate-mutation witness that
can fail, for example the spread computed around the mean instead of the median, or the curve
taken from draw 0. Keep the monotonicity checks as unit tests, not study gates.

**M5. G1 has no code-readable pass condition.**
"Re-read the floor at 2 folds, K2 versus K10" does not say what passes. Is it K2 <= K10, the
same chosen K, or within one grid step? What happens if no K passes at 2 folds, or if F10 picks a
K other than 5 and the bands move? guide/studies.md requires gates that code reads.
*Fix:* Declare G1 as a predicate over the committed table (for example: the selected floor at
repeated 2 folds equals the F10 floor, or is at most one grid step higher, with every gated cell
meeting the F10 coverage and SE criteria). Declare the outcome when it fails: raise the 2-fold
floor, or refuse 2 folds outright.

**M6. The conservative reading is not declared before the run.**
eq 3.14 is conservative by construction (about +0.3 V_split in the variance). Over-coverage cells
and wide SE ratios are therefore expected. guide/studies.md requires the red-cell reading
(finite-sample, conservative) to be declared before the run, not inferred afterwards.
*Fix:* State the expected over-coverage and SE-ratio band in the plan now, set an upper bound
(for example, interval width no more than X% above the 10-fold arm, measured paired), and declare
which red cells read as "conservative, accepted" by a rule the code applies.

### Minors

- **m1. G2 at n=2000 has no failure witness.** The unfixed gap there is about -.003 and would
  pass the -0.005 threshold. *Fix:* Say G2 binds only at n=500, or tighten n=2000 to -0.0025 and
  show the witness failing.
- **m2. R=1200 is risky.** With true coverage .95, the per-cell fail chance is about .008, so a
  96-cell family passes with probability about 0.46 (about 0.96 at .955; about 0.998 at R=2400).
  *Fix:* Drop the R=1200 alternative, or let the arm-pooled predictive rule decide R before the
  run and record it.
- **m3. Per-draw properties.** The plan says it copies the LTMLE layout, but it proposes refusing
  top-level per-draw properties, while LTMLE returns draw 0. *Fix:* Pick one and document it.
  Refusing is safer for `folds` and `fitted_learners`.
- **m4. With S=10 (even), the carried curve, df and acceleration are the mean of two central
  draws' curves.** *Fix:* Use S=11, or state and test the even-S behaviour.
- **m5.** `_satterthwaite_df` is check_model's df, not the coefficient df. *Fix:* Correct the
  reference in the plan.
- **m6. The mini-check script is not committed.** *Fix:* Commit it under tests/studies, or
  attach it to the plan, so the 0.189/0.196 figures can be checked.
- **m7. The test migration count is low.** These also set n_folds=2 or 3 with one split:
  planned_refits, refute_sampled, plotting_result_matrix, plotting_x100, capability_sweep (many
  cases), refuter_draw_replay, keep_learners (n_folds=3), summary fixtures. The class docstring
  and the `snmm()` example also use n_folds=2. *Fix:* grep for `n_folds=2`, `n_folds=3` and
  `n_folds=4` and list every hit.
- **m8. check_model and the result use different summaries.** check_model reports the structural
  estimate as a mean over splits with the mean-rule covariance, while the result uses the median.
  Also, a coordinatewise median makes `ate_regimen` differ from the difference of the median
  levels. *Fix:* Document both. Either compute contrasts from per-draw contrasts (as the median
  already does) and say so, or add a test that pins the discrepancy.
- **m9. Fold-check failures.** "About 6%" overstates the band-level rate (about 1.3%). With S=10,
  about 12% of fits would hit at least one failing split. Redrawing a failing split conditions the
  run on non-clumped splits. *Fix:* Correct the figure, record redraw counts per draw, and report
  coverage conditional on no redraw.
- **m10. Support key.** `structural_key` does not carry n_folds, so a G42 "repeated" row would
  also label 3 or 4 folds with repeats, or 2 to 9 repeats at 5+ folds, as supported though
  unmeasured. *Fix:* Add a few-fold or repeat-count axis to the key, or refuse the unmeasured
  combinations.
- **m11. Cost was timed on the pilot machine.** *Fix:* Run a smoke on the cloud runner to set the
  rate before committing R.
- **m12. Unseeded repeats.** `CrossFitPlan.seeds()` passes random_state through when repeats=1. A
  `None` seed with repeats>1 must draw distinct seeds. *Fix:* Test that unseeded repeated fits
  produce distinct partitions.

### Interactions checked

- check_model and refit: M1.
- Bands: the `has_t_reference` skip must see the median-carried curve and reference_df
  (`minimum_reference_df`). Add a band test on a repeated fit.
- Serialization: `repeats` adds state. Under the no-compatibility policy only a round-trip test
  is needed, with no migration.
- Support rows: m10.

### Validation gaming

None found. The test migrations to cv=5 on both sides of the EconML parity check are fine,
provided the tolerances stay the same. No allow-list or tolerance edits are proposed.

### Better options to weigh on merit

1. **Stratify the outer folds on blip cell x treatment level.** This targets the cell-imbalance
   part of split noise and removes most fold-check failures. Add it as a measured arm
   (stratified single 2-fold) next to repeats. It may make a cheaper default viable.
2. **Refuse below 5 folds, and measure 5-fold properly (M2),** instead of shipping repeated
   2-fold. This is simpler and has fewer interactions (M1). Repeats could then come later as a
   precision option.
3. **Label rather than refuse:** add a few-fold axis to the support key and report 2-fold single
   split as unsupported, without an error. This is weaker than refusing. List it as considered.
