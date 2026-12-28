# X333 plan: a validation fold that does not identify the projection

Rev 4, 2026-12-28. Code read at cleverly-tmle `0c2e4d0b`. This row is statistical
([early challenge](../../guide/early-challenge.md)): it reports estimates that fail today, and moves the
bootstrap interval of some fits.

**Direction, not approved by Eric.** The row was opened to refuse these fits. This plan reports the
estimate and leaves out the fold's own values instead. The row's thread recommended that and the
coordinator chose it on 2026-12-28. Eric was asked and has not answered. He can still choose the refusal
until the code merges.

## 1. Scope

With `targeting_scheme="fold"` and a working-model axis (`effect_modification=` or `msm=`), a fold can
hold no row of a rare feature. Its own projection then has no unique solution. Today the fit ends in a
bare `LinAlgError`, a misleading `DataError`, or completes with noise in that fold's values, by axis and
by how the feature is coded. Four rules replace that:

- **R1, leave out.** A fold whose rows do not identify the projection reports no coefficients. The
  headline estimate stays. The fold-evaluated report omits the projection and a warning says why. This is
  what a fold that cannot evaluate an ATT already does (`tmle.py:10044-10055`, `12337-12340`).
- **R2, refuse.** A fit is refused before any learner when some targeting update is not identified at every
  row and arm it predicts. The headline then depends on the coding of the feature (section 2a). The rule
  is applied to each block of rows that solves one update: each validation fold under fold targeting,
  otherwise the whole sample, and each stratum under `strata=`. So it also refuses some fits of the
  default pooled scheme and in-sample fits.
- **R3, refuse.** An `msm=` fit, at any targeting, whose projection only rows of weight 0 identify is
  refused before any learner. It fails or reports arbitrary coefficients today.
- **R4, refits.** A bootstrap replicate computes no fold report, so a singular fold no longer drops it. R2
  and R3 do run in a replicate, and drop and count it when it fails them. That makes some intervals
  conditional on the resamples that pass; section 2a gives rates.

Out of scope: stratifying folds on a feature (it reads a covariate to draw the split);
`cv_evaluation=True` on either axis (refused, X61); strata with fold targeting
(refused); a missing outcome with fold targeting (refused, X53); `targeting="one_step"`, whose walk depends
on the units of the basis even with full folds ([X351](../X351/scope.md)).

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
the convex loss agree on `U`, so they agree on `T`. This assumes a finite minimizer exists; with separated
cells of a binary outcome none does, and the capped solve is only nearly free of the coding.

- `effect_modification=`, both scales: the row at either contrasted arm is a nonzero multiple of `phi(V_i)`.
  With two arms, complete data and positive weights the condition always holds. It can fail with a third arm
  (all rare rows of a fold in the third arm), at a level of `intermediate=` (all at the other level), and in
  sample with missing outcomes. On the log ratio `beta` may be non-unique on a singular fold while
  `phi' beta` is unique.
- `msm=`: the row at arm `a` is a multiple of `phi(a, V_i)`. With an interaction, a block that holds the
  feature in one arm only does not span the other arm. A block with no row of the feature does, if both arms
  are present. A dose outside `doses=` is not informative.

R2 is this condition. It reads the design alone: `U` and `T` differ from `phi` by nonzero factors.

**What the interval rests on.** The whole-sample influence curve at the stitched fit, as for every
fold-targeted fit. No fold value enters the variance. Each fold solves its score on the span of its
rows, and a column that is zero on the fold contributes zero there. For a feature of fixed probability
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
   | repeats, `split_plan=`, frozen folds | covered: the rules read each draw |
   | bootstrap | R4 for a singular fold; R2 and R3 drop and count a replicate. Today a replicate with a singular fold is dropped at 0/1 and kept at other codings |
   | delete-one-cluster and replicate-weight refits | R2 and R3 apply on their rows and weights; a refused refit is recorded as failed, as now |
   | clusters | headline variance unchanged; the omitted fold report needs none |
   | weight 0 | R3 on the whole sample and each stratum. A fold with no positive-weight row has nothing to target: it keeps its initial fit and reports nothing. Today the log ratio raises a false `DataError` and the logit `msm=` a `ValueError` |
   | declared stopping rules with the iterative solver | covered, tested |
   | `targeting="one_step"` | R1 to R4 apply. Its headline depends on the coding with full folds as well, so no coding claim is made for it (X351) |
   | saved results, plots, `cv_targeting` readers | the names are absent, as for a dropped ATT |
   | `retarget` and sensitivity sweeps | use the stored folds, so R1 applies. The fit passed R2 and R3 |
   | a third arm, a dose outside `doses=` | covered by the definition of an informative row |
   | `CTMLE`, `DRTMLE` | refuse fold targeting |
   | `LTMLE(msm=)`, `BlipProjection` | untouched: no fold solves an update or a coefficient vector (`longitudinal/msm.py:59-66`, `645-646`; `blip.py:1546` reads all rows) |

3. **Which input would break the rule?** A badly scaled modifier: the shipped unscaled rule calls a
   well-solved fold singular at a standard deviation of 1e5 (7e-11 against the line 1e-10; plan review,
   finding 3). So R1, R2 and R3 scale each column to unit weighted mean square first. Still to be tried by
   the tests: a feature carried by one row of tiny weight, a feature constant and nonzero in a fold, and a
   one-arm fold in an additive `msm=`, where the span condition holds and the fit must still run.
4. **What ends the row?** If an estimate R1 lets through changes with the coding by more than solver
   tolerance on a design that satisfies R2, under the iterative solver and without separated cells, reporting is wrong and the row returns to refusing.

## 3. Code

1. `src/cleverly/msm.py`: `projection_identified(gram)`, unit-diagonal scaling and `_MIN_RCOND`, a zero
   diagonal being unidentified; and `update_identified(informative, predicted)`, the span condition, from
   the column-scaled SVD of the informative rows with cut 1e-10 and a residual tolerance of 1e-6. Both work
   from per-node blocks `(design, h)`, so a continuous dose holds one node at a time.
2. `src/cleverly/estimators/tmle.py`:
   - `_preflight_projection_rank(data, folds, levels)`, called last in `_repeat_draws`, which gains the
     intermediate levels: all of them from `_prepare_shared` (`tmle.py:4063`, whose folds every level
     reuses) and `planned_fits`, one from the single fit and the bootstrap. Order: the shipped whole-sample
     check, R3, then R2 per block. It returns at once without either axis.
   - `_fold_estimates`: returns no projection coefficient for a fold that fails `projection_identified` or
     has no positive weight (R1). `MSMSet.subset` runs its unscaled rank rule in its constructor
     (`msm.py:1319`), so the fold is judged before it is sliced, and a fold that fails only the unscaled
     rule is reported. The omission warning of `_average_over_folds` names the fold and the term here in
     place of its ATT wording.
   - `_retarget_detailed`: the bootstrap replicate asks for no fold report (R4), except under
     `cv_evaluation=True`, where the report is the headline.
3. `src/cleverly/estimators/targeting.py`, `solve_with_projection`: in a singular fold the log-ratio
   projection is solved on a maximal independent set of columns, so its convergence test does not read
   an arbitrary `beta`. The span, and so the covariate, is the same. A fold with no positive weight keeps its
   initial fit.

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
- R1 under `one_step`: the headline equals the shipped one at a coding where the fit completes today.
- R1 under a declared stopping rule, repeats, clusters, `intermediate=` and a dose `msm=`.
- R2: a one-arm fold with `a:V` is refused, before learners that raise if called. Control: with the check
  patched out the estimate moves by more than 1% across codings. An additive `msm=` on the same split
  fits, free of the coding.
- R2 by definition of an informative row: rare rows of a fold all in a third arm (both scales), at the other
  level of `intermediate=` (a two-level fit too), and outside the dose range. Pooled with no treated rare row,
  in sample with treated rare rows that all miss `Y`, and one stratum. A predicted row of weight 0 does not
  refuse.
- R3: whole sample and stratum, both links, at 0/1 and 37.2/41.9.
- R4: without an interaction, `n_failed` is 0 at both codings on a law whose replicates have singular folds,
  and the draws agree. With `a:V`, `n_failed` is equal and above 0 at both.
- The income-scale modifier: a fold below 1e-10 unscaled, asserted, that still reports its fold values.
- Weight-0 folds on all four axes. A whole-sample collinear model keeps the shipped text.

## 5. Studies

None. The row claims no support label, interval or rate. The coding tests are exact and the table in 2a is
a diagnostic. No registered study fits a fold-targeted projection, so none reruns.

## 6. Plots and assessment

No result class, estimand, option or support key is added. A plot or assessment that reads
`cv_targeting.fold_estimates` meets a missing projection, as it does for a dropped ATT; the
implementation runs each on an R1 fit and records it in the tests.

## 7. Docs

`scope-and-refusals.md` (R2, R3), `conditional-effects.md` (Refusals, and the bootstrap paragraph),
`msm-projections.md:359`, `cv-tmle.md` (fold-targeting rows), `inference.md` where it states what the
fold report holds and at `:961-966` (an arm missing from one fold), `methods-learners.md:1230`,
`settings.md:85`, `point-treatment-tmle.md:2009`, the `targeting_scheme` and `CVTargeting` docstrings, and
whatever `tests.docs_impact` lists. The PR body lists the fits that change: newly reported (R1), newly
refused (R2, R3), with the default-scheme fits named and the rates of 2a, and moved bootstrap intervals.

## 8. Open question for the challenge

An admitted `msm=` fit can lose most of its bootstrap replicates to R2. The plan keeps the shipped rule: the
percentile interval is reported with `n_failed`. Should such an interval be withheld above some share of
failures? Recommended: no new rule here, because it would bind every bootstrap in the library, not this row.
