# X397 plan: when a thin or weightless fold may show an interval

Rev 1, 2026-12-30

> **Parked on 2026-12-30. Do not build this.** The independent review found a blocker and seven majors, all [confirmed](independent-plan-review-check.md). What is left is documentation ([scope](scope.md#what-is-left)).

Base: cleverly-tmle `2e70534f`. Paths are relative to `src/cleverly`. `PL` is `inference/_projection_leverage.py`. "Projection" means a coefficient of `msm=` or `effect_modification=`.

## 0. Sources

None is needed for a claim. The rule repairs how the library's own leverage correction reads a variance scale, and the derivation is in section 2. The correction itself is in `docs/technical-reference/inference.md`, "Leverage of a projection coefficient".

## 1. Scope

**The answers to the scope's questions**

1. A condition does separate the cases. It is the library's own rule, "one unit alone sets more than 1% of the variance", once its variance scale is read correctly.
2. **Yes, `main` has the same fault without any weightless fold**, and this is the more important half. With one row per arm in each of 20 folds it shows a 95% interval that covers 164 of 200.
3. Yes. The repair of question 2 is needed anyway, and with it the weightless fold's interval comes back by a few lines.

**What ships**

- **A.** `correct` measures the lost share with a scale that the update has not shrunk, and withholds (`few_deciding_units_plugin`) when fewer than 3 residual degrees of freedom are left to read a scale from. This takes away intervals that `main` shows.
- **B.** A fold whose rows all have weight 0 is no block of the projection's equations. This gives intervals back.

A must land before or with B. B alone is the repair that X366 dropped.

**What does not change:** every estimate, standard error, degrees of freedom and interval that is still shown. Labels stay: a fold-targeted projection reads `experimental`, since no registered study covers it (`docs/technical-reference/msm-projections.md`).

**Out of scope**

- The average effect and arm means under `targeting_scheme="fold"`. Their correction (`estimators/_arm_leverage.py`) reads no folds at all, which is another formula and needs a derivation of its own: row [X402](../X402/scope.md).
- `LTMLE(msm=)` and `BlipProjection`. They call `correct` with vector residuals and have no fold-specific update. A keeps their numbers and statuses as they are.

## 2. Theory

**Setting.** The outcome piece has one residual a row, score $U_i r_i$ and pull $D_i$. Each block $f$ solves its own equations with $B_f=\sum_{i\in f}U_iD_i^\top$. With $V_f=\sigma^2\sum_{i\in f} U_iU_i^\top$ the fitted residual has variance $\sigma^2\varphi_i$,

$$\varphi_i = 1-2D_i^\top B_f^{-1}U_i + D_i^\top B_f^{-1}\Big(\sum_{j\in f}U_jU_j^\top\Big)B_f^{-\top}D_i .$$

A row with $\varphi_i=0$ sets a direction alone. Its fitted residual is 0 whatever its outcome is, so no factor can correct it. `correct` adds the working variance of such rows to `own_lost`, and `unestimable_shares` withholds an estimate when that is over 1% of its working variance.

**The fault.** The scale $\sigma^2$ of the outcome piece is `pooled_covariance(r, ...)`, the weighted mean of the **fitted** squared residuals. Its expectation is not $\sigma^2$ but

$$E\,\hat\sigma^2=\sigma^2\,\frac{\sum_i w_i\varphi_i}{\sum_i w_i}.$$

The lost variance is on this scale and the projection piece is not. So the lost share is understated, most where the most is lost. When every row has $\varphi_i=0$ the scale is 0, the lost share reads 0 of a positive total, and the interval is shown.

**Size of the error.** Two arms, $F$ folds, $m=1$ row per arm, $N=2F$ rows, error variance $\sigma^2$, constant effect. The true variance is $2\sigma^2/F$. Only the projection residual is left. It is the fold's own difference, repeated on two rows, so the reported variance is about $\operatorname{Var}_F(D)/N \approx 2\sigma^2/(2F)$: half. The simulated ratios are .41 to .45.

**The repair.** Over the scored rows (score factor $w_i>0$) let

$$\tilde\sigma^2=\hat\sigma^2\frac{\sum w_i}{\sum w_i\varphi_i},\qquad \nu=\frac{(\sum w_i\varphi_i)^2}{\sum w_i^2\varphi_i}.$$

$\tilde\sigma^2$ is unbiased under the working covariance. $\nu$ is the residual degrees of freedom behind it, and equals $N$ less the ranks of the blocks at equal weights.

- **$\nu\ge3$:** the outcome piece enters the lost share with $\tilde\sigma^2$, in the numerator and in the total.
- **$\nu<3$:** no scale can be read. The estimate is withheld when the lost rows hold more than 1% of the **outcome piece's own** variance for that combination. This ratio is free of the scale.

Three is `MINIMUM_T_REFERENCE_CLUSTERS`, the library's floor for reading any variance. At $\nu=3$ a scale under 1% of the truth, which would hide a lost share of one half, has probability .0014. At $\nu=1$ it has probability .08.

**Where it is exact.** Under the working covariance, equal over rows for a continuous outcome. If the rows that are alone have a much larger error variance than the rest, the lost share is still understated (section 2a, question 3).

**Binary outcomes.** On the logistic path the model variance $Q^*(1-Q^*)$ stays, because a saturated fold separates and `separated_score_plugin` withholds first. On `fluctuation="linear"` nothing separates, and a saturated cell has $Q^*\in\{0,1\}$ and so model variance 0. There the lost share is read with equal variances and $\hat\sigma^2=\sum w r^2/\sum w$, which is also the model of that update. The curve's correction keeps its present variances.

**Remainder.** Unchanged. No estimate or curve changes.

## 2a. Early challenge

All draws below are exploratory: they chose the rule. Section 5 fixes a new check. The scripts are in [probes](probes/), with the [trial patch](probes/trial.patch) for `2e70534f` ("trial" below). It is a prototype, not the code to ship.

**1. Can it work at all?** Yes ([cells.py](probes/cells.py)). $m$ rows per arm in $F$ folds with weight, `extra` more pairs in the first fold.

| case | $m$ | $F$ | extra | weightless | `main` | trial |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| saturated | 1 | 5 | 0 | 0 | shows all, covers 170 of 200 | withholds 100 of 100 |
| saturated | 1 | 20 | 0 | 0 | shows all, covers 164 of 200 | withholds 100 of 100 |
| nearly | 1 | 20 | 1 | 0 | shows 19 of 200, 17 cover | withholds 100 of 100 |
| nearly | 1 | 60 | 1 | 0 | shows 53 of 200, 42 cover | withholds 100 of 100 |
| saturated | 1 | 2 | 0 | 3 | withholds | withholds 100 of 100 |
| saturated | 1 | 4 | 0 | 1 | withholds | withholds 100 of 100 |
| sound | 2 | 2 | 0 | 3 | withholds | shows all, covers 94 of 100 |
| sound | 2 | 4 | 0 | 1 | withholds | shows all, covers 116 of 120 |
| sound | 3 | 3 | 0 | 2 | withholds | shows all, covers 113 of 120 |
| sound | 30 | 4 | 0 | 1 | withholds | shows all, covers 115 of 120 |
| sound | 2 | 5 | 0 | 0 | shows all, covers 189 of 200 | shows all, covers 94 of 100 |

The best any rule can do here is to withhold the first six and show the last five. The trial does.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| fold and pooled targeting, four-term `msm=`, `effect_modification=`, weights, clusters, linear update | covered. 28 estimates have the same status and label on both versions, and numbers within 1e-14 (`routes_new.py same`) |
| singleton clusters, one per arm in 20 folds | `main` covers 52 of 60, trial withholds all (`other_routes.py`) |
| clusters of 3, one per arm in a fold | withheld on both: rows inside a cluster still give a scale |
| weightless fold with clusters | refused before the fit, unchanged |
| `strata=` with fold targeting | refused (X61), unchanged |
| replicate weights | the correction runs through the clustered path. Existing tests pass on the trial. The builder adds the saturated case (T6) |
| `replicate_variance="refit"`, `cluster_variance="jackknife"` | keep the first-order curve and read the same record, so A applies |
| repeats | each split has its own record, and the present combination rule applies |
| contrasts, curve points and joint tests of coefficients | read `DecidingDesign` through `combine`, so A applies to the combination itself |
| retargeted and saved results | `DecidingDesign` is stored. The new fields must survive `save` and `load` (T5) |
| binary outcome, logistic update | `separated_score_plugin` or `constant_arm_cell_plugin` in all 300 saturated or two-row fits, unchanged |
| binary outcome, linear update | `main` covers 81 of 100 at $m=1$, $F=20$. Trial withholds all, also with one extra pair at $F=60$ |
| in-sample fit with 4 or 8 outcomes seen | unchanged, covers 58 and 59 of 60 |
| log-ratio `effect_modification=` | goes through the same function. The builder adds it to T4 |

541 existing tests of projections, deciding units, weightless folds and replicate leverage ran on the trial. One failed: `test_weightless_fold.py::test_stacked_oracle[msm]`, which pins the withheld status that B changes.

**3. Which input would break the rule?**

- **Errors that differ between folds.** One fold of 60 rows with error SD $s$ and nine folds of one pair with SD 1. For $s$ = 1 and .3 the trial withholds all 120, for $s=.1$ all but one. At $s=.03$ it shows 119 and covers 108 (`routes_new.py het`). It takes a fold that is both much larger and 30 times less noisy, which only a declared split can give. Reading the scale-free share always would close this too, but it would withhold estimates whose variance comes almost all from differences between people, where the lost part is harmless. Not chosen.
- **Intervals taken away that were sound.** An `effect_modification=` model with as many terms as rows in a fold is saturated, yet its interval covers on `main`: 39 of 40 with 60 rows, 10 folds and 6 terms, and 96 of 100 with 40 rows, 20 folds and 2 terms (`saturated.py`). There the rows of a fold differ in their modifiers, so the update's noise shows up in the projection residual and replaces what is lost. A withholds these. The reasons to accept it: `main` already withholds the same model at 63 rows in 25 of 30 fits, so today 60 rows show an interval and 63 do not; the match rests on noise that happens to replace a lost term, and is only half at two arms; the user has `targeting_scheme="pooled"`, the default, which loses nothing. A rule that credits this noise needs its variance under the working covariance and a new threshold, for fits with no more rows in a fold than terms. Not worth it.

**How often is each half met?**

- A: folds no larger than the number of terms, such as 20 folds of 40 rows. Never at usual sizes.
- B: with random folds and random rows of weight ([reach.py](probes/reach.py)), 100 rows of which 20 have weight, 10 folds: a weightless fold occurs in 69% of splits, but another fold then fails to identify its update and the fit is refused. A two-arm model gets through in .1%, a one-modifier projection in 2.7%. At 40 rows of weight it is 1.0% and 3.5%. In those the trial shows 137 of 300 intercepts and 166 of 300 slopes, which cover 137 and 164 ([emw.py](probes/emw.py)). A declared split by site, with one site given weight 0, always meets it.

**4. What ends the row?** If the check of section 5 fails, ship A alone, keep the weightless fold withheld and give it a true reason. If the review shows that A withholds an estimate at usual sizes (a fold with at least twice as many rows as terms) that `main` shows and that covers, stop and return to the plan.

## 3. Code

1. **`PointLeverage.fluctuation`** (`PL`, class at 1050): build `fold` from `self.block` on the rows with `weights > 0`, renumbered from 0. Rows of weight 0 take code 0, where their score is 0. The weights are at hand here and `subset` has already run, so one place serves every caller. A row with weight and no seen outcome keeps its block. It is not a row of weight 0, and its fold still counts in the estimate.
2. **`ScorePiece`**: a flag that marks the outcome piece of a point fit, and one for equal variances (`linear and binary`). Only `PointLeverage.fluctuation` sets them.
3. **`correct`** (`PL:1559`): for a marked piece compute $\varphi_i$, $\sum w$, $\sum w\varphi$, $\sum w^2\varphi$, the piece's own `own_lost` and `taken_lost`, and its total. Do this on the scale-free shape: the shape must not be the fitted covariance, which is 0 in the case that matters. Rows with $\varphi_i<$ `ZERO_VARIANCE` count as 0. On the clustered path $\varphi_i$ is the row's, and the lost matrices are the cluster's, as today. The curve and the unit variances keep their present scale.
4. **`DecidingDesign`** (`PL:750`): `lost` holds the rescaled forms. Two new fields: the amount the total grows by, $(\tilde\sigma^2-\hat\sigma^2)$ times the piece's unit total, and the pairs (lost, own total) of a piece with $\nu<3$. `unestimable_shares` reads both. `deciding_dfs` reads neither.
5. **Reason text** of `few_deciding_units_plugin` (`_inference_status.py:1668`), short and long form: add that a validation fold may hold too few rows for the terms its update fits, and name the way out, `targeting_scheme="pooled"` or fewer folds.
6. The warning for a weightless fold and the text of `cv-tmle.md` no longer say that the interval is withheld.

## 4. Tests

In `tests/unit/test_projection_leverage.py` and `tests/unit/test_weightless_fold.py`.

| test | what it shows | what must make it fail |
| --- | --- | --- |
| T1 | $m=1$ in 5 and 20 folds, no weightless fold: every coefficient and the contrast withheld | today's scale. `main` fails it |
| T2 | $m=1$, 20 folds and one extra pair, 20 seeds: all withheld | dropping the $\nu<3$ branch |
| T3 | a fold of 20 pairs and 19 of one pair, 20 seeds: the lost share equals a hand-computed $\tilde\sigma^2$ version to 1e-10 | using $\hat\sigma^2$, or rescaling only the numerator |
| T4 | three terms, a log-ratio contrast, unequal weights, $m\ge 2p$: variance, degrees of freedom and status equal to a frozen copy of the present formula to 1e-10 | any change to the curve or the units |
| T5 | weightless folds with $m=2$ and 30: the interval is back, and equals the fit without those rows up to the factor $\frac{n/(n-1)}{k/(k-1)}$, also after `save` and `load`. This replaces the pinned status in `test_stacked_oracle[msm]` | dropping item 1 |
| T6 | $m=1$ with singleton clusters, and with replicate weights: withheld | leaving A out of the clustered path |
| T7 | weightless fold with $m=1$ in the others: withheld | B without A |
| T8 | binary outcome, linear update, $m=1$ with one extra pair in 60 folds: withheld | using the model variance |
| T9 | a fold with weight but no seen outcome keeps its present status | renumbering by score instead of weight |
| T10 | an outcome with no noise and $m=30$: status as on `main` | treating a scale of 0 as saturation |

## 5. Studies

No registered study. The projections concerned stay `experimental`. The registered projection studies use pooled targeting with many rows for each term, where $\sum w/\sum w\varphi$ is within a few percent of 1, so no reason arises to think a passing result false ([when a study reruns](../../guide/studies.md#when-a-study-reruns)). The builder lists every study cell that calls `correct` for a point fit and adds the **Recorded before** rows.

**The check that decides B**, fixed now, before any of its draws. It runs once, on the finished code, through `cells.py`, with seeds 910000 onward (the exploratory ones began at 12, 1000 and 5000).

| law | cells ($m$, $F$, weightless) | fits each | passes when |
| --- | --- | ---: | --- |
| uniform errors, effect 1 | (2, 2, 3), (2, 4, 1), (3, 3, 2), (30, 4, 1) | 2,000 | all shown, and coverage at least .925 |
| the same | (1, 2, 3), (1, 4, 1), (1, 20, 0), and (1, 20, 0) with one extra pair | 500 | none shown |
| exponential errors, reported and not gated | (2, 4, 1), (30, 4, 1) | 2,000 | - |

At a true coverage of .94 a cell passes with probability .998 and all four with .99. At .90 a cell passes with probability below .001. The cost is about 15 CPU-minutes. A failed cell is not redrawn: section 2a, question 4 applies.

## 6. Plots and assessment

No new estimator, option, status or result class. Plots, refutation and sensitivity operations read an estimate's status and already have a path for `few_deciding_units_plugin`, which stays the same code. The support registry does not change.

## 7. Docs

- `inference.md`: the section on projection leverage gets the scale rule and its limit (errors that differ between folds), and the status table row the new cause.
- `msm-projections.md` and `cv-tmle.md` (the two rows on a weightless fold): the interval is shown when the other folds allow it.
- A changelog line that says which intervals disappear and which come back.

## 8. Order of work

A with T1 to T4, T6, T8 and T10; then B with T5, T7 and T9; then the check of section 5; docs; review of the finished change; PR. No dependency on another row. X402 can run in parallel, in another file.

## 9. Open questions

None needs Eric. The choice to withhold the saturated `effect_modification=` intervals (section 2a, question 3) is the one to challenge first.
