# X333 plan: a validation fold that does not identify the projection

Rev 3, 2026-12-28. Code read at cleverly-tmle `0c2e4d0b`. This row is statistical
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
- **R2, refuse.** A fit in which some fold does not identify its *targeting update* at every contrasted
  arm is refused before any learner. Its headline depends on the coding (section 2a).
- **R3, refuse.** An `msm=` fit, at any targeting, whose projection only rows of weight 0 identify is
  refused before any learner. It fails or reports arbitrary coefficients today.
- **R4, refits.** A bootstrap replicate computes no fold report, so a singular fold no longer drops it.

Out of scope: stratifying folds on a feature (it reads a covariate to draw the split);
`cv_evaluation=True` on either axis (refused, X61); strata with fold targeting (refused).

## 2. Theory

**The headline.** Under fold targeting the reported coefficient is the projection of the stitched
targeted regression over all rows (`tmle.py`, `estimates.update(fold_evaluated if self.cv_evaluation
else pooled)`). Its influence curve inverts the whole-sample Gram matrix. Neither reads a fold's
projection, except that the log-ratio covariate reads the fold's fitted `phi' beta`. A fold enters
through its targeted predictions.

**When those predictions are unique.** Fold `v` fits `epsilon_v` on its informative rows (observed
outcome, positive weight) with covariate rows `U_v`, and predicts at covariate rows `T_v`, one per row
and contrasted arm. `epsilon_v` may be non-unique, but `T_v epsilon_v` is unique when the row space of
`T_v` lies in that of `U_v`.

- `effect_modification=`, difference: the row at either arm is a nonzero multiple of `phi(V_i)`, so the
  condition holds whenever each row's `phi(V_i)` is spanned by informative rows. On complete data with
  positive weights it always holds. With missing outcomes it can fail: a fold whose rare rows all miss `Y`.
- log ratio: the same, with `beta` replaced by `phi' beta`, which is unique on the fold.
- `msm=`: the row at arm `a` is a multiple of `phi(a, V_i)`. With an interaction, a fold that holds the
  feature in one arm only does not span the other arm. A fold with no row of the feature does, if both
  arms are present.

R2 is this condition, applied to both axes. It reads the design alone: `U_v` and `T_v` differ from
`phi` by nonzero factors.

**What the interval rests on.** The whole-sample influence curve at the stitched fit, as for every
fold-targeted fit. No fold value enters the variance. Each fold solves its score on the span of its
rows, and a column that is zero on the fold contributes zero there. For a feature of fixed probability
`p` and a fixed number of folds `V`, the chance that some fold misses it is at most about
`V (1-p)^(n/V)`, which vanishes. So the limit theory is the one the fold-targeted fit already had, and
the row adds none. In a finite sample such a fold leaves its initial regression untargeted along the
feature. That is a remainder, and the interval does not account for it.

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
   | difference | 1.11413390 at all four, SE 0.75021517 | free of the coding |
   | log ratio | 0.17759406 at three, 0.17759417 at one | free, to solver tolerance |
   | `msm=` identity, with `a:V` | 0.900, 0.972, 1.012, 0.409 | **not free** |
   | `msm=` log, with `a:V` | 0.108, 0.121, 0.128, 0.031 | **not free** |

   The empty fold does not explain the `msm=` failure.
   [one_arm_fold.py](evidence/one_arm_fold.py) finds fits of the shipped code with no empty fold, but a
   fold that holds the feature in one arm: 0.328, 0.192 and 0.668 by coding, where pooled targeting gives
   1.197 at each. So this wrong number ships today, and R2 refuses it. Whether an `msm=` fit with an empty
   fold and no one-arm fold is free of the coding follows from the span condition but has not been run:
   the first draws all had both. It is the first test to write.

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
   | a controlled direct effect (`intermediate=`), a missing outcome | covered; R2 reads the informative rows |
   | repeats, `split_plan=`, frozen folds | covered: the rules read each draw |
   | bootstrap | R4. Today a replicate with a singular fold is dropped at 0/1 and kept at other codings |
   | delete-one-cluster and replicate-weight refits | R2 and R3 apply on their rows and weights; a refused refit is recorded as failed, as now |
   | clusters | headline variance unchanged; the omitted fold report needs none |
   | weight 0 | R3 on the whole sample and each stratum. A fold with no positive-weight row has nothing to target: it keeps its initial fit and reports nothing. Today the log ratio raises a false `DataError` and the logit `msm=` a `ValueError` |
   | declared stopping rules, `targeting="one_step"` | covered: each gets a test |
   | saved results, plots, `cv_targeting` readers | the names are absent, as for a dropped ATT |
   | `retarget` and sensitivity sweeps | use the stored folds, so R1 applies. The fit passed R2 and R3 |
   | `CTMLE`, `DRTMLE` | refuse fold targeting |
   | `LTMLE(msm=)`, `BlipProjection` | untouched: no fold solves an update or a coefficient vector (`longitudinal/msm.py:59-66`, `645-646`; `blip.py:1546` reads all rows) |

3. **Which input would break the rule?** A badly scaled modifier: the shipped unscaled rule calls a
   well-solved fold singular at a standard deviation of 1e5 (7e-11 against the line 1e-10; plan review,
   finding 3). So R1, R2 and R3 scale each column to unit weighted mean square first. Still to be tried by
   the tests: a feature carried by one row of tiny weight, a feature constant and nonzero in a fold, and a
   one-arm fold in an additive `msm=`, where the span condition holds and the fit must still run.
4. **What ends the row?** If an estimate R1 lets through changes with the coding by more than solver
   tolerance on a design that satisfies R2, reporting is wrong and the row returns to refusing.

## 3. Code

1. `src/cleverly/msm.py`: `projection_identified(gram)`, unit-diagonal scaling and `_MIN_RCOND`, a zero
   diagonal being unidentified; and `update_identified(informative, predicted)`, the span condition, from
   the column-scaled SVD of the informative rows with cut 1e-10 and a residual tolerance of 1e-6. Both work
   from per-node blocks `(design, h)`, so a continuous dose holds one node at a time.
2. `src/cleverly/estimators/tmle.py`:
   - `_preflight_projection_rank(data, folds)`, called last in `_repeat_draws`: the shipped whole-sample
     check first, then R3, then R2 per validation fold under fold targeting. It returns at once without
     either axis.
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
- R3 `DataError`: "the terms ['(intercept)', 'V'] are collinear over the rows of positive weight, so the
  projection they define is not a single coefficient vector." Alternative: "Drop the term, or give weight to
  rows where it varies."

A term is named as not varying when it is 0 on the fold, or constant there while the design has a column
constant over the whole sample, found by value. Otherwise the text names all terms as collinear. Under
repeats the fold is "validation fold 2 of repeat 1".

## 4. Tests (`tests/unit/test_projection_fold_rank.py`)

- R1: both scales and both `msm=` links, an empty fold and no one-arm fold, at codings 0/1, 1/0 and
  37.2/41.9 with a constant propensity: equal headline and standard error across codings (`rtol` 1e-6),
  the warning, and the projection absent from `cv_targeting`. Control: without the change 0/1 raises.
- R1 leaves every other fit alone: a split that spreads the feature gives today's results bit for bit.
- R1 under `one_step`, a declared stopping rule, repeats, clusters, `intermediate=` and a dose `msm=`.
- R2: a one-arm fold with `a:V` is refused, before learners that raise if called. Control: with the check
  patched out the estimate moves by more than 1% across codings. An additive `msm=` on the same split
  fits, free of the coding. A fold whose rare rows all miss `Y` is refused.
- R3: whole sample and stratum, both links, at 0/1 and 37.2/41.9.
- R4: `n_failed` is 0 at both codings on a law whose replicates have singular folds, and the draws agree.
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
fold report holds, `methods-learners.md:1230`, the `targeting_scheme` and `CVTargeting` docstrings, and
whatever `tests.docs_impact` lists. The PR body lists the fits that change: newly reported (R1), newly
refused (R2, R3), and moved bootstrap intervals (R4).

## 8. Open question for the reviewers

Does the condition of R2 also belong on the whole sample under pooled targeting, for an `msm=` whose
interaction has no informative row at one arm anywhere? That is a positivity failure rather than a fold
problem. Recommended: measure it in the implementation, and refuse with the same text if the estimate moves
with the coding, since it is the same wrong number.
