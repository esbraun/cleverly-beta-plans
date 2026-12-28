**Verdict: amend then implement**

Plan rev 3, reviewed 2026-12-28 at cleverly-tmle `0c2e4d0b`. Blockers 0, majors 5, minors 6, nits 2.

The direction is right on the merits, and R1 can go ahead as designed. R2 cannot be coded as written: its
definition of an informative row lets through fits whose headline depends on the coding, it is placed where
one route cannot run it, and it is missing from pooled and in-sample targeting. All five majors are fixed in
the plan's text and need no redesign. Majors 1 to 3 change the theory and the scope of a refusal, so the
independent challenge should read the amended text.

Numbers come from throwaway scripts, since deleted. Unless stated: 300 rows, 5 folds, additive linear
outcome learner, constant propensity, codings 0/1, 1/0, 37.2/41.9 and -1.1/2.3 in that order. Estimates are
the change to the rare value.

## The direction

No finding against it. Under the span condition a singular fold still solves its score in every
coordinate. With an empty fold the stitched score was at most 1e-13 per column (difference) and 1e-17
(`msm=` identity), against 1e-3 to 1e-5 before targeting. Refusing would throw away a fit that solves the
same equations as any other fold-targeted fit. It is still the coordinator's choice, and the plan says so.

## Verified

- **R1 on `msm=`, an empty fold and no one-arm fold** (2 rare rows an arm in the other four). Free of the coding:

  | link | seed 0, all four codings | seed 1 |
  | --- | --- | --- |
  | identity | 1.26766929, SE 0.73416882 | 0.98570094, SE 0.56064740 |
  | log | 0.18548871, SE 0.13569411 | 0.15582328, SE 0.09955492 |
  | logit, binary outcome | 6.683057 to 6.683090 | 7.655005 to 7.655018 |

  The logit spread is about 5e-6 relative. A logistic learner and separated cells cause it: the same law with full folds
  spreads as much. One arm missing in a fold gives 0.997, 0.988, 1.013, 0.547 (identity, seed 0).
- **Solver.** The minimum-norm step is used only when `np.linalg.solve` raises (`_solve_step`,
  `fluctuation/iterative.py`). A near-singular Hessian gets an arbitrary null-space step. Under the span
  condition that does not reach the predictions: logistic, linear, `iterate="best"` and both declared rules
  under the iterative solver agree across codings to 8 digits on the difference scale and `msm=` identity,
  where each was run.
- **Log ratio.** Not free as shipped: 0.17852384 at 37.2/41.9, against 0.17854530 to 0.17854532 at the others. A
  prototype of the independent-columns fix in section 3 item 3 gives 8 equal digits on 3 seeds. The fix is needed.
- **Influence curve.** It reads no fold projection. The leverage correction does read each targeting fold's
  own score design (`PointLeverage.block`, `_solve`), and handles a direction with no row by rank. Standard
  errors and statuses matched across codings, also with `id=` and `repeats=3` (difference scale).
- **R2 rule, with the correction in finding 1.** 328 random fits (2 and 3 arms, additive and interaction,
  both axes, weights with zeros): no coding-dependent fit passed. 2 coding-free fits were refused, judged
  on the last coefficient alone.
- **R4.** Skipping the fold report left every bootstrap draw bit for bit equal for ATE/ATT and for the difference scale at
  37.2/41.9. At 0/1 it recovered the one lost replicate.
- **Readers.** `CVTargeting` methods, `summary`, `to_frame`, `assess`, the diagnostics and save/load all run with an empty `fold_estimates`.
- **Interval and label.** 128 of 128 singular fits withheld, all `experimental`. Two larger fits (236 rare rows in 60
  folds, 594 in 100) were withheld too. The hedge is right.
- **Quality table.** Rerun in full; every figure matches. The code anchors I opened are right.

## Findings

### 1. Major: "informative row" is defined wrongly, so R2 admits coding-dependent fits

Section 2 defines it as an observed outcome and a positive weight, and says that on complete data with positive
weights the `effect_modification=` condition "always holds". It does not. A row also needs a nonzero clever
covariate, which these rows lack:

| route | rows with a zero covariate | headline at the four codings |
| --- | --- | --- |
| 3 arms, difference | rare rows of one fold all in the third arm | 0.628, 0.613, 0.621, 0.444 |
| 3 arms, log ratio | the same | 0.0894, 0.0873, 0.0895, 0.0986 |
| `intermediate=`, level 1 | rare rows of one fold all at level 0 | 0.891, 0.896, 0.895, 1.183 |
| dose `msm=`, `doses=(-1, 1)` | rare rows with a dose outside the range, one fold keeps 1 | 0.472, -0.460, -0.249 (three codings) |

The first three are free of the coding once every fold has a loaded row. In the random fits, 30 of 86
three-arm projections depended on the coding and the plan's rule passed all 30. By section 2a item 4 this would
end the row.

**Fix:** an informative row has an observed outcome, a positive weight and a nonzero covariate: its arm is in the
contrasted pair, its intermediate is at the level, and its `h` at the received arm or dose is positive
(`observed_weights` for a dose). Correct the "always holds" sentence. Test each row of the table.

### 2. Major: the check cannot see the level of a controlled direct effect

`_preflight_projection_rank(data, folds)` runs last in `_repeat_draws`, which takes no `intermediate_value`.
A two-level fit draws its folds once in `_prepare_shared` (`tmle.py:4063`), and each level then skips
`_repeat_draws` (`_fit_single`, the `shared` branch). So the rule of finding 1 has no level to read there.

**Fix:** pass the levels to the check, all of them from `_prepare_shared` and `planned_fits`, and one from
`_draw_preflight` and the bootstrap. Name the level in the message.

### 3. Major: the open question in section 8. Yes, pooled and in-sample targeting need R2

| fit, no fold targeting | headline at the four codings | SE |
| --- | --- | ---: |
| `msm=` with `a:V`, stacked, no treated rare row | 0.0001, 0.0022, -0.0090, -0.0838 | 0.83 |
| `msm=` with `a:V`, in sample, treated rare rows all miss `Y` | -0.100, -0.601, -1.254, -1.831 | 0.58 |
| 3 arms, difference, stacked, rare rows only in the third arm | -0.015, -0.021, -0.042, 0.482 | 0.13 |

This is the default scheme, it is the same wrong number, and it moves by more than 3 standard errors. R2's own message
also sends the user to `targeting_scheme='pooled'`.

**Fix:** state R2 per block that solves an update: each validation fold under fold targeting, otherwise the
whole sample, and each stratum under `strata=`. Give the whole-sample case its own text (no informative row at that arm; drop
the term or merge the level), without the pooled alternative. Move it from section 8 to section 1, and list the
newly refused default fits in the PR body.

### 4. Major: R2 drops bootstrap replicates, and the plan says a singular fold no longer does

A replicate calls `_repeat_draws` (`tmle.py:11700`), so R2 runs in it. An admitted `msm=` fit with `a:V`, 3 rare rows
an arm in each fold, 40 replicates, 37.2/41.9:

| | failed | percentile interval |
| --- | ---: | --- |
| R4 alone | 0/40 | 0.763, 1.880 |
| R4 and R2 | 15/40 | 0.664, 1.943 |

Finding 1 of the second review is therefore closed for R1 and still open for R2. Dropping them is defensible,
since their draws depend on the coding, but the interval then conditions on resamples that keep both arms in every fold.

**Fix:** say so in R4, the route table, the docs and the PR body. Limit the `n_failed == 0` test to fits without
an interaction, and add an `msm=` test: equal `n_failed` above 0 at two codings. Decide whether a fit that loses a large
share keeps its percentile interval. In a cell-count simulation, admitted fits lost 79% of replicates at 300 rows, a 5% feature and 5 folds, and 16%
at 2,000 rows and 10 folds.

### 5. Major: `one_step` depends on the coding with no singular fold, so its tests fail and item 4 fires

| `one_step`, difference scale | empty fold | full folds |
| --- | --- | --- |
| default rule | 1.286, 1.286, **0.147**, 1.286 | 0.111, 0.111, **-0.002**, 0.111 |
| `stopping="scaled_var"` | 1.096, 0.151, 0.117, 0.884 | 0.137, 0.137, -0.000, 0.132 |

The walk steps along the raw score, so its path follows the units of the columns. At 37.2/41.9 it hits the
20,000-step cap in every fold that holds the feature. Under a declared rule it stops early, reports convergence and gives a different number. `msm=`
does the same. This is shipped behaviour and not caused by a singular fold, but the plan calls these routes "covered".

**Fix:** exempt `one_step` from the coding claim and from section 2a item 4. Test instead that R1 leaves its headline equal
to the shipped one, on a coding where the fit completes today. Propose a separate row for the walk: a converged label on a coding-dependent number is a
finding of its own.

### 6. Minor: predicted rows must leave out weight 0

`T_v` is "one per row and contrasted arm". Read literally, that refused 27 of 116 sound weighted fits in the random
runs, and it refuses a fold with no positive-weight row, which section 2a.2 says keeps its initial fit. **Fix:** `T_v` holds
positive-weight rows with a nonzero `h`. Test a weight-0 rare row.

### 7. Minor: a missing outcome cannot reach fold targeting

Both axes with `delta=` and `targeting_scheme="fold"` already raise `CapabilityError` (X53). So the route row "covered",
the missing-outcome example in section 2 and the test "rare rows all miss `Y`" describe a fit that never runs.
**Fix:** mark it refused, and use that case in sample, for finding 3.

### 8. Minor: the remainder sentence in section 2 is wrong for the fits R1 admits

"Such a fold leaves its initial regression untargeted along the feature" describes a fit that R2 refuses. In an admitted
fit every direction that a prediction reads is targeted (scores above). **Fix:** say that the fold adds no remainder of
its own, and keep the general caveat on small samples.

### 9. Minor: three rows of the first table in 2a do not come from the committed script

| axis, seed 0 | plan | `singular_fold.py invariance` |
| --- | --- | --- |
| difference | 1.11413390, SE 0.75021517 | 1.15020898, SE 0.74249443 |
| `msm=` identity | 0.900, 0.972, 1.012, 0.409 | 0.934, 1.130, 1.027, 0.968 |
| `msm=` log | 0.108, 0.121, 0.128, 0.031 | 0.114, 0.149, 0.130, 0.121 |

The log-ratio row matches, and every conclusion stands. **Fix:** replace the numbers with a run of the committed script.

### 10. Minor: the cost of R2 is not stated

By cell counts over 400 fold draws, R2 refuses an `msm=` with `a:V` in 89% of fits at 300 rows, a 5% feature and 5 folds; 78% at
1,000 rows, 5% and 10 folds; 12% at 2,000 rows, 5% and 10 folds. The refusal is right, because those numbers are arbitrary
today. **Fix:** put the rates in section 2a and the PR body, and offer fewer folds in the message as well.

### 11. Minor: the logit test needs its own tolerance

With a binary outcome, thin cells separate and no finite update exists, so uniqueness fails in the limit and
`rtol` 1e-6 fails too (5e-6 above). "Both `msm=` links" does not say which two. **Fix:** name the links, use a coding-free
learner, and use a law without separated cells for logit.

### 12. Nit: the span test ignores weight

One treated rare row of weight 1e-12 passes the span test, and the estimate still moves from 1.22622 to 1.22653 at
37.2/41.9 (SE 0.66). At 1e-8 it is stable to 1e-7. Accept it, and set the tolerance of the planned tiny-weight test to match.

### 13. Nit: docs left out

`docs/technical-reference/inference.md:961-966` says that an arm missing from one random fold "is missing by chance" and is
counted over the folds together, which R2 now contradicts for `msm=`. Also `user-guide/settings.md:85` and
`technical-reference/point-treatment-tmle.md:2009`.

## Not run

Delete-one-cluster and replicate-weight refits, sensitivity sweeps and plots on an R1 fit; R3 beyond reading it; `strata=`.

## Remediation (rev 4)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted | 2, 4 |
| 2 | adopted | 3 |
| 3 | adopted, moved to the scope | 1, 2a, 3, 4 |
| 4 | adopted; the share question goes to the challenge | 1, 2a, 4, 8 |
| 5 | adopted. `one_step` exempt from the coding claim; X351 opened for the walk | 1, 2a, 4 |
| 6 | adopted | 2, 4 |
| 7 | adopted | 1, 2a.2 |
| 8 | adopted | 2 |
| 9 | adopted; numbers from the committed scripts | 2a |
| 10 | adopted, except "fewer folds" in the message: no count is sure to work, and choosing one by trial is what `_POST_DRAW_REMEDY` rejects (first review, finding 4) | 2a |
| 11 | adopted | 4 |
| 12 | accepted; the tolerance follows it | 2a.3 |
| 13 | adopted | 7 |
