# X333 plan: a validation fold that does not identify the projection

Rev 6, 2026-12-28. Code read at cleverly-tmle `0c2e4d0b`. This row is statistical
([early challenge](../../guide/early-challenge.md)): it reports estimates that fail today, and moves the
bootstrap interval of some fits.

**Direction, chosen by Eric on 2026-12-28.** The row was opened to refuse these fits. Asked on a card, he
chose "Report, leave out that fold's values": the fit reports the estimate and leaves out the fold's own
values (R1, R4). R2, R3, R5 and R6 do not depend on that choice.

## 1. Scope

With `targeting_scheme="fold"` and a working-model axis (`effect_modification=` or `msm=`), a fold can
hold no row of a rare feature. Its own projection then has no unique solution. Today the fit ends in a
bare `LinAlgError`, a misleading `DataError`, or completes with noise in that fold's values, by axis and
by how the feature is coded. Four rules replace that:

- **R1, leave out.** A fold whose rows do not identify the projection reports no coefficients. The
  headline estimate stays. The fold-evaluated report omits the projection and a warning says why. This is
  what a fold that cannot evaluate an ATT already does (`tmle.py:10044-10055`, `12337-12340`).
- **R2, refuse.** A fit is refused before any learner when some targeting update is not identified at every
  row and arm it predicts. The headline can then depend on the coding of the feature (section 2a). The rule reads
  the design, not the outcome, so it also refuses a fit that happens not to move. The rule
  is applied to each block of rows that solves one update: each validation fold under fold targeting,
  otherwise the whole sample, and each stratum under `strata=`. So it also refuses some fits of the
  default pooled scheme and in-sample fits, of `TMLE`, `CTMLE` and `DRTMLE`.
- **R3, refuse.** An `msm=` fit, at any targeting, whose projection only rows of weight 0 identify is
  refused before any learner. It fails or reports arbitrary coefficients today.
- **R4, refits.** A bootstrap replicate computes no fold report, so a singular fold no longer drops it. R2
  and R3 do run in a replicate, and drop it when it fails them.
- **R5, bootstrap interval.** When the rank rules (R2, R3 and the shipped check of the whole sample)
  drop more than half of the requested replicates, the bootstrap interval and standard error of every coefficient of the fit are withheld, with the reason. The estimate, the
  draws and the counts stay, as long as some replicate is left. These drops are counted apart from other failures. Half is a reporting policy, not
  a calibrated limit. The rule holds for this route only.
- **R6, the log-ratio stopping rule.** The alternation stops on the shift of the linear predictor
  `phi' beta` over rows of positive weight, not on the shift of `beta`, which reads the units of the basis.
  This moves log-ratio estimates by at most 2e-4 standard errors in the trials, and by nothing in 12 digits at
  a 0/1 coding.

Out of scope: stratifying folds on a feature (it reads a covariate to draw the split);
`cv_evaluation=True` on either axis (refused, X61); strata with fold targeting
(refused); a missing outcome with fold targeting (refused, X53); `targeting="one_step"`, whose walk depends
on the units of the basis even with full folds ([X351](../../archive/closed/2026-12-28-X351.md)).

## 2. Theory

**The headline.** Under fold targeting the reported coefficient is the projection of the stitched
targeted regression over all rows (`tmle.py`, `estimates.update(fold_evaluated if self.cv_evaluation
else pooled)`). Its influence curve inverts the whole-sample Gram matrix. Neither reads a fold's
projection, except that the log-ratio covariate reads the fold's fitted `phi' beta`. A fold enters
through its targeted predictions.

**When those predictions are unique.** Take one block that solves an update. Its *informative rows* have an
observed outcome, a positive weight and a nonzero clever covariate: the received arm is in the contrasted
pair, the intermediate is at the level of a controlled direct effect, and the projection weight `h` at the
received arm or dose is positive. Call their covariate rows `U`. The block predicts at covariate rows `T`,
one per row of positive weight and contrasted arm or dose node with `h > 0`. The coefficient may be
non-unique, but the prediction is unique when the row space of `T` lies in that of `U`: any two minimizers of
the convex loss agree on `U`, so they agree on `T`. This is a statement about each update. The log-ratio
alternation between updates has no proof of convergence, as today. This assumes a finite minimizer exists; with separated
cells of a binary outcome none does, and the capped solve is only nearly free of the coding.

- `effect_modification=`, both scales: the row at either contrasted arm is a nonzero multiple of `phi(V_i)`.
  With two arms, complete data and positive weights the condition always holds. It can fail with a third arm
  (all rare rows of a fold in the third arm), at a level of `intermediate=` (all at the other level), and in
  sample with missing outcomes. On the log ratio `beta` may be non-unique on a singular fold while
  `phi' beta` is unique.
- `msm=`: the row at arm `a` is a multiple of `phi(a, V_i)`. With an interaction, a block that holds the
  feature in one arm only does not span the other arm. A block with no row of the feature does, if both arms
  are present. A dose outside `doses=` is not informative.

**Repeats.** Each split's headline is free of the coding. The reported median is taken coefficient by
coefficient, so it keeps this only for a coefficient that the recoding merely rescales. An intercept that a
shift of `V` mixes with a slope can move (up to 0.067 standard errors in the check's trials). That is the documented rule of
`repeats=`, holds with full folds and pooled targeting, and is not changed here.

R2 is the span condition. It reads the design alone: `U` and `T` differ from `phi` by nonzero factors.

**What the interval rests on.** The whole-sample influence curve at the stitched fit, as for every
fold-targeted fit. No fold value enters the variance. Each fold solves its score on the span of its
rows, and a column that is zero on the fold contributes zero there. Take independent units (clusters when
`id=` is given), a fixed number of folds, and a number of units with the feature that grows with `n`. For a feature of fixed probability
`p` and a fixed number of folds `V`, the chance that some fold misses it is at most about
`V (1-p)^(n/V)`, which vanishes. So the limit theory is the one the fold-targeted fit already had, and
the row adds none. A fold that passes R2 is targeted in every
direction that a prediction reads, so R1 adds no remainder of its own. The usual small-sample caveat stays.

**The support label.** `experimental` before and after, on every route here: no registered study covers a
fold-targeted projection. The label therefore still holds, and the row claims no more. The existing
rules on few deciding units still apply to the headline. In the 128 trial fits with a singular fold
(300 rows and 5 folds; 2,000 rows and 20 folds; [interval_status.py](evidence/interval_status.py)) they
withheld the interval every time (`few_deciding_units_plugin`). That is not a guarantee: a fit with many
rare rows and many folds could keep its interval, and it would then rest on the paragraph above.

## 2a. Early challenge

1. **Can it work at all?** The check that could end it: does the headline depend on the coding of the
   feature once the fold values are left out? [singular_fold.py](evidence/singular_fold.py), 300 rows, 6
   with the feature, 5 folds, a constant propensity, codings 0/1, 1/0, 37.2/41.9 and -1.1/2.3:

   | axis | change to the rare value at the four codings, seed 0 | |
   | --- | --- | --- |
   | difference | 1.150208(98 to 99) at all four, SE 0.74249443 | free of the coding |
   | log ratio | 0.17759406 at three, 0.17759417 at one | free, to solver tolerance |
   | `msm=` identity, with `a:V` | 0.934, 1.130, 1.027, 0.968 | **not free** |
   | `msm=` log, with `a:V` | 0.114, 0.149, 0.130, 0.121 | **not free** |

   The empty fold does not explain the `msm=` failure.
   [one_arm_fold.py](evidence/one_arm_fold.py) finds fits of the shipped code with no empty fold, but a
   fold that holds the feature in one arm: 0.328, 0.192 and 0.668 by coding, where pooled targeting gives
   1.197 at each. So this wrong number ships today, and R2 refuses it. With an empty fold and both arms in
   every other fold ([empty_fold_both_arms.py](evidence/empty_fold_both_arms.py)) all four axes are free of
   the coding: identity 1.21788619 and log 0.16332661 at all four codings, difference 1.18234345, log ratio
   0.14853040. One log-ratio fit of eight differs in the sixth digit (0.11290938 against 0.11291032 to
   0.11291034), which the independent-columns step of section 3 is there to remove.

   R2 beyond fold targeting (plan review of rev 3, finding 3): stacked and in-sample fits of the default scheme
   move with the coding too, in one in-sample `msm=` from -0.10 to -1.83 at a standard error of 0.58.

   **What R2 costs.** By cell counts over 400 fold draws it refuses an `msm=` with `a:V` under fold targeting
   in 89% of fits at 300 rows, a 5% feature and 5 folds; 78% at 1,000 rows and 10 folds; 12% at 2,000 rows
   and 10 folds. An admitted fit loses 79% of its bootstrap replicates to R2 at 300 rows and 5 folds, and 16%
   at 2,000 rows and 10 folds. Those estimates and draws are arbitrary today.

   **Why R5.** Coverage of the percentile interval of `a:V`, truth 1, 300 rows, 5 folds, 200 replicates
   ([m3.py](evidence-review/m3.py)): with a 5% feature R2 dropped 80% of replicates and coverage was 0.825 (Monte
   Carlo error 0.028), against 0.937 with all kept and 0.894 pooled. With a 10% feature it dropped 38% and
   coverage was 0.920 (0.017), against 0.943 and 0.924. The interval of `a`, which the existing status rules
   show, covered 0.868 in the first case.

   Quality on the difference scale, truth 1, feature probability 0.05, 300 rows, 5 folds, 3,000 draws, of
   which 2,970 had at least 2 rare rows in each arm. The plug-in standard error is used here as a
   diagnostic:

   | draws | scheme | bias | SD | mean SE | coverage |
   | --- | --- | ---: | ---: | ---: | ---: |
   | 613 with a singular fold | fold | -0.084 | 0.686 | 0.851 | 0.948 |
   | the same | pooled | -0.122 | 0.641 | 0.807 | 0.953 |
   | 2,357 without | fold | 0.012 | 0.595 | 0.711 | 0.956 |
   | the same | pooled | -0.028 | 0.552 | 0.660 | 0.947 |

   Fold targeting has the larger spread in both groups, 7% with a singular fold and 8% without. So a
   singular fold does not visibly add to a cost that fold targeting already has. This is one law with a
   correct outcome regression; it says nothing about a wrong one.

2. **Which routes reach the code?**

   | route | answer |
   | --- | --- |
   | difference, log ratio, `msm=` under every link, arms or a dose | covered |
   | a controlled direct effect (`intermediate=`), a missing outcome | covered: the check receives the levels, and the message names one. `delta=` with fold targeting is refused already (X53), so it reaches R2 only pooled or in sample |
   | repeats, `split_plan=`, frozen folds | covered: the rules read each draw. The median keeps the coding claim only for a coefficient that is rescaled (section 2) |
   | bootstrap | R4 for a singular fold; R2 and R3 drop and count a replicate. Today a replicate with a singular fold is dropped at 0/1 and kept at other codings |
   | delete-one-cluster and replicate-weight refits | R2 and R3 apply on their rows and weights; a refused refit is recorded as failed, as now |
   | clusters | headline variance unchanged; the omitted fold report needs none |
   | weight 0 | R3 on the whole sample and each stratum. A fold with no positive-weight row has nothing to target: it keeps its initial fit and reports nothing. Today the log ratio raises a false `DataError` and the logit `msm=` a `ValueError` |
   | declared stopping rules with the iterative solver | covered, tested |
   | `targeting="one_step"` | R1 to R4 apply. Its headline depends on the coding with full folds as well, so no coding claim is made for it (X351) |
   | saved results, plots, `cv_targeting` readers | the names are absent, as for a dropped ATT |
   | `retarget` and sensitivity sweeps | use the stored folds, so R1 applies. The fit passed R2 and R3. A direct `retarget` at another intermediate level than the fit's runs the check for that level |
   | a third arm, a dose outside `doses=` | covered by the definition of an informative row |
   | `CTMLE` (`oat`, per arm), `DRTMLE` | refuse fold targeting, so R1 and R4 do not apply. R2 does, on the whole sample. With rare rows only in a third arm, codings give -0.18, -0.50, -0.31 and 33.89 for `DRTMLE` and up to 0.635 against -0.000 for `CTMLE`; with rare rows in every arm both are free of the coding ([m4_ok.py](evidence-review/m4_ok.py)) |
   | `LTMLE(msm=)`, `BlipProjection` | untouched: no fold solves an update or a coefficient vector (`longitudinal/msm.py:59-66`, `645-646`; `blip.py:1546` reads all rows) |

3. **Which input would break the rule?** A badly scaled modifier: the shipped unscaled rule calls a
   well-solved fold singular at a standard deviation of 1e5 (7e-11 against the line 1e-10; plan review,
   finding 3). So R1, R2 and R3 scale each column to unit weighted mean square first. Still to be tried by
   the tests: a feature carried by one row of tiny weight, a feature constant and nonzero in a fold, and a
   one-arm fold in an additive `msm=`, where the span condition holds and the fit must still run.
4. **What ends the row?** If an estimate R1 lets through changes with the coding by more than solver
   tolerance on a design that satisfies R2, in one split, under the iterative solver and without separated cells, reporting
   is wrong and the row returns to refusing. The independent challenge tested this; the drift it found was the
   stopping rule R6 repairs, and is on main without a singular fold.

## 3. Code

1. `src/cleverly/msm.py`: `projection_identified(gram)`, unit-diagonal scaling and `_MIN_RCOND`, a zero
   diagonal being unidentified; and `update_identified(informative, predicted)`, the span condition, from
   the column-scaled SVD of the informative rows with cut 1e-10 and a residual tolerance of 1e-6 for each predicted row scaled to unit norm in the scaled columns. Both work
   from per-node blocks `(design, h)`, so a continuous dose holds one node at a time.
2. `src/cleverly/estimators/tmle.py`:
   - `_preflight_projection_rank(data, folds, levels)`, called last in `_repeat_draws`, which gains the
     intermediate levels: all of them from `_prepare_shared` (`tmle.py:4063`, whose folds every level
     reuses) and `planned_fits`, one from the single fit and the bootstrap.
     `CTMLE._repeat_draws` (`ctmle.py:3110`) takes and passes on the same argument. Order: the shipped whole-sample
     check, R3, then R2 per block. It returns at once without either axis.
   - `_fold_estimates`: returns no projection coefficient for a fold that fails `projection_identified` or
     has no positive weight (R1). `MSMSet.subset` runs its unscaled rank rule in its constructor
     (`msm.py:1319`), so the fold is judged before it is sliced. A fold that passes the scaled rule and fails the
     unscaled one is left out too, with the warning; no way round the constructor is built. The omission warning of `_average_over_folds` names the fold and the term here in
     place of its ATT wording.
   - `_retarget_detailed`: the bootstrap replicate asks for no fold report (R4), except under
     `cv_evaluation=True`, where the report is the headline.
3. `src/cleverly/estimators/targeting.py`, `solve_with_projection`: in a singular fold the log-ratio
   projection is solved on a maximal independent set of columns, so its convergence test does not read
   an arbitrary `beta`. The span, and so the covariate, is the same. The shift is read
   as in R6, by stratum block under `strata=`. The same rule goes into `effect_curves.py:2188-2196`.
   `ProjectionFluctuation.folds` stores NaN coefficients for a fold that R1 leaves out.
4. `tmle.py`, `_solve_by_fold`: a fold with no positive weight is skipped here, the path every axis and link
   shares. It keeps its initial fit, and its record has a zero update and one trace row.
5. `src/cleverly/inference/bootstrap.py`: R2 and R3 raise a private subclass of `DataError`.
   The existing check of the whole sample (`msm.py:226`) raises the same private subclass, with its text
   unchanged, so a resample that lost the feature counts too. A replicate counts once. Failures of a learner, of
   convergence or of positivity stay apart. `_run_draws` counts it in a new field `BootstrapResult.n_unidentified`, part of `n_failed`. Above half of
   `n_requested`, `interval()` returns NaN limits and standard error with the reason, as it returns NaN for
   fewer than two draws today, and a band built from the draws refuses. The dropped-replicate warning names
   the count. `derived_bootstrap` (`results.py:2284`) passes `n_unidentified` on, and a derived summary keeps the
   withheld state and the reason. When every replicate is lost, `_run_draws` raises as it does today; if the rank
   rules caused any of the losses, the error says so ("no resample identified the terms" when they caused all).

Texts:

- R1 warning: "'cate_projection' is omitted from the fold-evaluated report: ['V'] does not vary in
  validation fold 2, so the projection has no unique solution there. The reported estimate reads every row
  and does not use that fold's coefficients."
- R2 `DataError`: "`targeting_scheme='fold'` updates the outcome regression inside every validation fold,
  and validation fold 2 cannot update it at arm 1: its rows with an observed outcome do not identify the
  terms ['a:V'] there." Alternative: "Use one pooled fluctuation (`targeting_scheme='pooled'`), merge the
  rare level of the modifier into another, or drop the term."
- R2 on the whole sample or a stratum: "the outcome regression cannot be updated at arm 1: no row that
  received it, with an observed outcome and positive weight, identifies the terms ['a:V']." Alternative: "Merge
  the rare level of the modifier into another, or drop the term." It does not offer pooled targeting.
- R3 `DataError`: "the terms ['(intercept)', 'V'] are collinear over the rows of positive weight, so the
  projection they define is not a single coefficient vector." Alternative: "Drop the term, or give weight to
  rows where it varies."

A term is named as not varying when it is 0 on the fold, or constant there while the design has a column
constant over the whole sample, found by value. Otherwise the text names all terms as collinear. Under
repeats the fold is "validation fold 2 of repeat 1".

## 4. Tests (`tests/unit/test_projection_fold_rank.py`)

- R1: both scales, and `msm=` with the identity and log links, an empty fold and no one-arm fold, at codings 0/1, 1/0 and
  37.2/41.9 with a constant propensity: equal headline and standard error across codings (`rtol` 1e-6),
  the warning, and the projection absent from `cv_targeting`. Control: without the change 0/1 raises. The
  logit link on a binary law without separated cells, at its own tolerance.
- R1 leaves every other fit alone: a split that spreads the feature gives today's results bit for bit.
- Repeats: the slope is equal across codings; the intercept is not asserted.
- R1 under `one_step`: the headline equals the one with R1 patched out on the same solver, at a coding where
  that fit completes.
- R1 under a declared stopping rule, clusters, `intermediate=` and a dose `msm=`.
- R2: a one-arm fold with `a:V` is refused, before learners that raise if called. Control: with the check
  patched out the estimate moves by more than 1% across codings. An additive `msm=` on the same split
  fits, free of the coding.
- R2 by definition of an informative row: rare rows of a fold all in a third arm (both scales), at the other
  level of `intermediate=` (a two-level fit too), and outside the dose range. Pooled with no treated rare row,
  in sample with treated rare rows that all miss `Y`, and one stratum. A predicted row of weight 0 does not
  refuse.
- R3: whole sample and stratum, the identity, log and logit links, at 0/1 and 37.2/41.9.
- R2 for `DRTMLE` and per-arm `CTMLE`: refused with rare rows only in a third arm, free of the coding with
  rare rows in every arm. A plain `CTMLE` fit without either axis still runs.
- R4: without an interaction, no replicate is lost at either coding on a law whose replicates have singular
  folds, and the draws agree. With `a:V`, the *sets* of surviving replicates are equal across codings.
- R5: one fit just below half and one above. Below, the interval is reported; above, it is NaN with the
  reason, for every coefficient, while the estimate, draws and counts stay. Other failures do not count.
  At the line: 100 of 200 is reported, 101 of 200 is withheld. One rare row in each arm of 300: resamples lost to
  the whole-sample check and to R2 are each below half and together above, and the interval is withheld.
  `contrast()` of one coefficient, above half, is NaN with the reason. Every replicate lost: the error names the
  cause.
- R6: codings 0/1, 0/50,000 and 0/250,000 agree to 1e-9 relative, pooled, by fold with an empty fold, and stratified.
  Control: with the shift read on `beta` they differ. The loop in `effect_curves.py` has its own test, on a fixed
  score, that fails when the shift is read on the coefficients.
- The logit link on a fold with no positive weight.
- Weight-0 folds on all four axes. A fold that fails only the unscaled rank rule is left out with the warning. A whole-sample collinear model keeps the shipped text.

## 4a. Overlap with X351

[X351](../../archive/closed/2026-12-28-X351.md) changes the `one_step` walk. It planned the same change as R6 (its D4); its thread agreed on
2026-12-28 that this row keeps R6, `effect_curves.py` included, and X351 cites it. If X351 lands first it takes
the R6 text and patch, and this row drops them. X351 keeps a warning for a log-ratio alternation that does not
settle. Its `stall.py` (the closed row's archive page names the commit that holds it; [stopping_rule.py](evidence-build/stopping_rule.py) runs the same 240 fits) compares the shipped and repaired loop at
four codings, 60 seeds each at 150 and 300 rows, pooled and by fold: use it to test R6. The row
that lands second reuses the first one's column-scaled SVD helper and adds the `one_step` coding test on an
empty fold.

## 5. Studies

None runs, and none reruns. The row claims no support label, interval or rate. No registered study fits a
fold-targeted projection. R2 also binds pooled and in-sample fits, so the check redrew the ten thin study
cells with an interaction from their registered seeds
([m2_sweep.py](evidence-review/m2_sweep.py), 234,000 draws): none has an empty arm-by-feature cell, so R2
refuses none. The dense cells give the feature to half of the rows and were not redrawn. R6 can only move
log-ratio study numbers within the solver's tolerance; the implementation states the largest move on one
registered cell and adds a row to `recorded-before.md` if a number changes.

## 6. Plots and assessment

No result class, estimand, option or support key is added. `BootstrapResult` gains one field, shown in its
summary. A plot or assessment that reads
`cv_targeting.fold_estimates` meets a missing projection, as it does for a dropped ATT; the
implementation runs each on an R1 fit and records it in the tests.

## 7. Docs

`scope-and-refusals.md` (R2, R3), `conditional-effects.md` (Refusals, the bootstrap paragraph, and one sentence
on repeats),
`msm-projections.md:359`, `cv-tmle.md` (fold-targeting rows), `inference.md` where it states what the
fold report holds and at `:961-966` (an arm missing from one fold), `methods-learners.md:1230`,
`settings.md:85`, `point-treatment-tmle.md:2009`, the `targeting_scheme` and `CVTargeting` docstrings, and
whatever `tests.docs_impact` lists. The PR body lists the fits that change: newly reported (R1), newly
refused (R2, R3), with the default-scheme fits named and the rates of 2a, moved and withheld bootstrap
intervals (R4, R5), and moved log-ratio estimates (R6). `inference.md`'s bootstrap section and
`supported-estimands.md` of DR-TMLE and `collaborative-tmle.md` take R5 and R2.
