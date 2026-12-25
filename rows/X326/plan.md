# X326 plan: which levels the plain omitted-variable limits may claim

Rev 7, 2026-12-24 (rev 6 added the tangent of section 2; rev 7 replaces the root of section 2, after the independent review)

"Plain" means a bound that `bound_features` gives no feature, such as the complete-data ATE. Code is cited at cleverly-tmle
`856bc1a3`, the reviewed head of X321's branch `claude/project-thread-h6frex`, because this row is implemented after X321 merges.
Short names: `interp` is `src/cleverly/validation/_interpretation.py`, `ovb` is `src/cleverly/sensitivity/omitted_variable.py`.

**In short.** The pilot for this row found a defect: the limits of a binary arm mean read the logit scale at the *moved* end of the
bound, and there they can cover far too little: .87 where .95 is stated on a common outcome, and less on a rare one. Part A repairs that rule. Part B gives the plain bound
registry rows, licensed by a new registered study at the default level and at .975. A plain fit outside the rows prints that its
limits are descriptive, as every other kind of fit does. The plain E-value gets no row.

## 0. What was checked, and sources

| # | finding | evidence |
| --- | --- | --- |
| 1 | The plain limits ask the registry nothing, unless the outcome model is past its width limit | `ovb:1796`, `interp:4333` |
| 2 | **Defect.** `bound_limits` applies the estimate's interval rule at the moved end. For a range-logit estimate (a binary `ey1`, `ey0`, and the regime, shift, stratum and learned-rule values that share `_clamped_limit`), the half-width then shrinks like m(1 - m) as the end m nears 0 or 1, while the sampling error of the end does not shrink. When m leaves (0, 1) the rule switches to the identity scale, so the limit jumps | `sensitivity/_limits.py:25`, `ovb:3932`. [evidence/repro.py](evidence/repro.py), one fit, `ey1` = .573: at cf_y = cf_d = .45 the upper end is .987 and the shipped margin is .44 of the normal one; at .50 the end is 1.055 and the ratio is 1.00 |
| 3 | The defect costs coverage | [evidence/pilot.csv](evidence/pilot.csv): the lower limit of `ey1` at multiplier .707, n = 2,000, 5 covariates, 10 folds covers .874 at .95 and .911 at .975 (752 draws, error .012). A normal limit at the *same* standard error covers .939 and .968, and a MOVER limit .940 and .972, so the scale is at fault and not the standard error. The upper limit at .463 covers .916 against .944. For rare outcomes the loss starts at weak confounders: at multiplier .105 (cf_y = cf_d = .10) the lower limit covers .901 with a mean of .026 and .848 with .039 ([evidence/variants.csv](evidence/variants.csv)) |
| 4 | `ate`, `att`, `atc` and every continuous-outcome limit is unaffected. An `ate` of a binary outcome carries its own MOVER multiples to the end (`inference/influence.py`, `transported`), which are close to normal | pilot.csv, columns `shipped` and `normal` |
| 5 | With cross-fitting, the ends are biased toward the estimate by an amount that grows with the strength and with p/sqrt(n), p the adjustment columns | pilot.csv; section 2 explains it |
| 6 | An in-sample fit of a continuous outcome is always `experimental`, because no support row covers it (nearest `T01.binary`) | every in-sample continuous fit of the pilot, with `q_bounds` declared |
| 7 | Adaptive nuisances (splines with a cross-validated penalty, 10 folds) add bias that follows their own error. At n = 2,000 and multiplier .274 the largest bias of a first learner is .35 SE with 10 covariates, .19 with 5 and .27 with 3. The steadier learner that the study declares has .17 with 3 | pilot.csv, `law` = `adaptive, first learner` and `adaptive`, with the nuisance errors in `error_alpha`, `error_q` and `product` where they were stored |
| 8 | At n = 1,000, 17% to 21% of the in-sample binary fits read `experimental` for a sparse arm, and no cross-fitted one. At 2,000 the share is 1.5% | pilot.csv, column `supported` |
| 9 | The plug-in bound (`nu2_estimator="plugin"`) has limits on a plain fit only (`ovb:2122`), and no scope axis or rule names the estimator, so a plain row must not cover it by accident | reading, and a run on O1 to O5 |

The two studies that the scope names read each end at plus or minus 1.96 SE, one-sided .975. Their stored draws, re-read one-sided
with normal limits (10,000 a cell, refused draws left out): the doubly robust study covers .947 to .953 at .95 and .973 to .976 at .975. The 48 bound
cells of the plug-in study cover .931 to .955 and .961 to .979, and the 12 cells of its two 5-fold logistic scenarios .952 to .955 and .975 to .978.

| source | locator, and who read it | what it gives |
| --- | --- | --- |
| Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), *Long Story Short*, doi:10.1162/REST.a.1705 | arXiv v6, Lemma 3 and Theorem 4 (section 4). Not re-read here: read first-hand for `rows/X11/plan-n2.md` section 0, which records that the published text could not be opened | Theorem 4: pointwise one-sided limits of each bound at a fixed strength. Lemma 3: the doubly robust score of nu^2 has mean nu^2 - \|\|alpha_hat - alpha\|\|^2 |
| Tang (2021), arXiv:2110.12636 | section 2.1, display (1), as `docs/references.md` "Asymmetric intervals" records it. Not re-read here | MOVER for two independent estimates, each with its own, possibly asymmetric, interval. The package already adds the correlation of two estimates of one fit |

The repaired limit rests on the short argument of section 2, not on a citation.

## 1. Scope

**Part A, the repair.** The limits of a moved end of a range-logit estimate follow the rule of section 2. No point estimate, bound,
standard error or influence curve changes. The marginal sensitivity limits (`marginal.py:1637`) keep the logit at the end: their end is
itself a mean in [0, 1], and its own registered study measured them.

**Part B, the rows.** Three rows for the plain doubly robust bound and one for the plug-in bound:

| rule | outcome | folds | n | covariates p | strength up to | levels |
| --- | --- | --- | --- | --- | --- | --- |
| `plain` | continuous | 5, 10 | >= 2,000 | p^2/n <= .05 | .274 | .95, .975 |
| `plain` | binary | 5, 10 | >= 2,000 | the same | .274 | .95, .975 |
| `plain` | binary | off | >= 2,000 | the same | .707 | .95, .975 |
| `plugin` | continuous | 5 | >= 1,000 | those of its cells | .707 | .975 |

Common to the `plain` rows: `TMLE`, two arms, estimands `ate`, `att`, `atc`, `ey1`, `ey0`, unweighted, unclustered, every outcome and treatment
recorded, unknown mechanism, default settings, pooled targeting, influence-curve inference, in-sample learners in the Donsker classes. A binary row also has a floor on
`min_event_count`: the largest multiple of 25 that is at most the 5th percentile, and at least the minimum, of the smallest arm event count over the primary draws of its cells at n = 2,000, the rule of the existing `ovb_limit` rows
(if no multiple lies between them, the 5th percentile rounded down). The pilot puts it near 275. It is the axis that keeps rare outcomes out, because their estimates often read `supported`. The cap allows 10 covariates at n = 2,000, 15 at 5,000 and 22 at 10,000.

**Strength.** The cross-fitted rows stop at .274, the cap of every other `ovb_limit` row. At .707 the parametric fits with 10 covariates are biased by .22 to .25 SE and the worst end of each covers .916 to .919. The in-sample cells pass at .707.
The strength cap and the covariate cap come from the correctly specified arm alone. A cross-fitted row also matches a fit whose learners err more, and finding 7 shows what that costs. The nuisance standard forbids a gate or a key built on a learner's
behavior, so the row's sentence states the rate condition, and the docs give the nuisance errors measured here and point to the tools that let users validate their learners.

Answers to the four questions of the scope:

1. **Rows: yes,** as above.
2. **A plain fit outside them prints the note that every other unstudied configuration prints** (`limits_descriptive`), with the level, the
   strength, the width or an experimental estimate named when one of those is the only cause. Silence would now mean two things: "measured" and
   "never asked". The marginal bound already prints such a note on the user guide's own example. The note is one line, and it does not change a number.
3. **New cells at .95: yes** (section 5). The stored draws cannot license it, for the reason X321's plan section 1 gives, and because they
   cover neither a binary outcome, nor an arm mean, nor a cross-fitted doubly robust bound.
4. **The plain E-value: no row** (below).

**The estimate caps the plain limits.** At zero strength a plain limit *is* the estimate's own one-sided limit, so a licensed limit beside an
`experimental` estimate would print an interval that the label denies. This is the stated reason of `_CAPPED_FEATURES` (`interp:4088`) for learned
rules, and it holds here without exception, because the support rows of a plain fit are rows for that same estimate. So an in-sample fit of a
continuous outcome cannot be licensed (finding 6), and the study has no cell for it.

**Why no E-value row.** The limit of a plain E-value is a fixed monotone transformation of one end of the estimate's own two-sided interval. Its
coverage is that interval's coverage, which the support label printed beside the estimate already describes. The standardized and the
fixed-baseline conversions also treat a standard deviation or a baseline risk as known, and the docs say so. A row would repeat the label or
claim more than was measured. The reading of the width stays.

**Out of scope.** Other levels, more than two arms, clusters, weights, a known mechanism, declared `g_bounds`, `repeats`, fold-evaluated estimates
(X325 changes them) and other fold counts: all descriptive, and named so. Bias correction of cross-fitted nu^2 is a new method; finding 5 is the
known second-order remainder, not an error. A fit with `treatment_covariates=` matches a row on every axis and stays descriptive through its estimate's label, which a test pins.

## 2. Theory

**Estimand.** For a fixed multiplier S = |rho| sqrt(cf_y cf_d / (1 - cf_d)) the ends are theta(s) = psi + s sigma nu, s = -S or S. Theorem 4 gives each end's
curve, phi_s = phi_psi + s phi_b with phi_b the curve of sigma nu, and pointwise limits theta_hat(s) -/+ z se(phi_s). Nothing here changes that theory.

**The repaired limit (rev 7).** Write the end as psi_hat -/+ b_hat, with b_hat = S sigma_hat nu_hat > 0 the bias term. Let z be the one-sided quantile of the estimate's reference (t when it has degrees of freedom).
Move logit(psi_hat) by x standard errors and log(b_hat) by y standard errors. Let rho be the correlation of the two moves in the direction of the limit,

    rho = (se(phi_s)^2 - se(phi_psi)^2 - S^2 se(phi_b)^2) / (2 se(phi_psi) S se(phi_b)),   cut to [-1, 1].

The half-width is the larger of two distances, plus the stopping margin m, which is an allowance for bias and is added outside:

1. *Ellipse.* The farthest that the end moves toward the limit over x^2 - 2 rho x y + y^2 <= z^2 (1 - rho^2) with |x| <= z. Each part moves on its own scale. Where z se(b)/b passes 1, the exponential of the bias term continues along its tangent.
   A part that moves against the end offsets it by at most its shorter side, because a skewed scale would offset too much on its longer side.
2. *Carried distance.* d se(phi_s) / se(phi_psi), with d the distance from psi_hat to the estimate's own one-sided limit on that side.

With several splits the errors come from the median rule, which obeys no triangle inequality. rho is then cut, and where se(phi_s) exceeds the sum of the two parts' errors the ellipse distance grows by that ratio.
The rule gives the half-width, and the caller adds it to the reported end. The two harnesses that read the inner side of an end use the same rule with the side swapped.

- *It is asymptotically Theorem 4's limit,* for a fixed mean inside its range and an end whose variance does not vanish, on one split, or on several whose errors agree to first order. Where rho is cut at -1 the limit is longer. On each scale the move is linear to first order, so distance 1 is z se(phi_s) (1 + O(1/sqrt(n))), and so is distance 2. This holds at every fixed s, whether or not theta(s) lies in (0, 1).
- *At s = 0 both distances are d,* so a bound at no confounding agrees with the estimate's `ci`.
- *It is nested in the level, without a stopping margin.* What the margin adds shrinks as the level rises, so with a margin near one standard error the order can break by a few percent. Without one, the region grows with z, each part's move is monotone, so its maximum lies on the edge and grows; d / se(phi_psi) grows too.
- *The robustness value is one root.* On one split and the outer side, the distance from psi_hat to the limit is convex and strictly rising in s. The ellipse part is a maximum of functions linear in s, each rising. The carried part starts at the same value and is convex, so where it exceeds the ellipse part it is above its own start and rises from there on.
- *It is continuous in s.* The old rule jumps where the end crosses 0 or 1.

**Why not the root of rev 6.** Rev 6 joined d with a log-scale distance q of the bias term by the correlated MOVER root, sqrt(d^2 + q^2 - 2 r d q). [independent-review.md](independent-review.md), finding 1, found that a higher level can give a shorter limit.
[The check](independent-review-check.md) found the cause: with nearly all outcomes in one arm, r is near 1 and d and q nearly cancel, and the limit covers as little as .70. Both are repaired here.

**The choice among rules (rev 7).** [evidence/rules/](evidence/rules/) stores the parts of each end, then reads every candidate on the same draws: 4,000 draws of 10 laws with covariates (`sim.py`), and 1,200 to 2,500 of 5 laws with unequal arms and none (`sim_lopsided.py`).
Lowest one-sided .95 coverage over both ends and all strengths of the arm named (error about .004 to .008):

| law, arm (outcomes in it, in the other) | old | normal | root, rev 6 | root with the floor of the check | carried alone | **shipped** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,000: `ey1` (420, 375) | .922 | .946 | .947 | .947 | .947 | **.947** |
| 2,000: `ey0` (37, 80) | .855 | .929 | .943 | .943 | .916 | **.945** |
| 1,000: `ey1` (17, 6) | .901 | .912 | .902 | .905 | .859 | **.913** |
| 1,000, high risks: `ey1` | .881 | .884 | .927 | .927 | .863 | **.937** |
| 1,000, no covariate effect: `ey1` (10, 0) | .811 | .913 | .700 | .946 | .879 | **.946** |
| the same, `ey1` (10, 1) | .574 | .680 | .786 | .885 | .650 | **.874** |
| the same, `ey0` (1, 10) | .815 | .900 | .824 | .834 | .735 | **.861** |
| 2,000, no covariate effect: `ey1` (19, 2) | .666 | .839 | .804 | .899 | .828 | **.897** |
| the same, `ey0` (2, 19) | .936 | .936 | .898 | .898 | .803 | **.919** |
| 5,000, no covariate effect: `ey1` (50, 0) | .813 | .948 | .770 | .938 | .938 | **.938** |
| the same, `ey1` (100, 5) | .849 | .849 | .871 | .897 | .827 | **.877** |
| the same, `ey0` (5, 100) | .912 | .892 | .934 | .934 | .857 | **.941** |

The full tables are `cmp-a.csv` and `cmp-b.csv`. The shipped rule is `P3` there. The largest of the root, the ellipse and the carried distance (`M2`) covers up to .02 more in the worst cells, but it keeps the root, whose level order can break, and so does the root with the floor (`nest.py`: rarely, at r above .9997).
A nested limit is the better property, because a limit that shortens as the level rises has no reading. In an arm with about 1 outcome the shipped rule covers about .86, as the estimate's own interval does. The normal limit reaches .90 there, but it falls to .68 in the other arm, and it does not return the estimate's own limit at zero strength.
The earlier comparison ([evidence/variants.py](evidence/variants.py), five rules on four laws with comparable arms) chose the root; it had no law with unequal arms.

**Finite-sample bias (finding 5).** By Lemma 3 the cross-fitted nu^2 is low by ||alpha_hat - alpha||^2 on average, and the residual variance of an
out-of-fold regression is high by ||Q_hat - Q||^2. With parametric nuisances both are of order p/n, so the end is off by s times a multiple of p/n, and in standard
errors by a multiple of s p/sqrt(n). In sample the first-order optimism of the fit offsets most of it. Hence the cap on p^2/n: a cap on p/n
alone would let p/sqrt(n) grow with n. At a fixed cap on p^2/n and n >= n_min, both p/n and p/sqrt(n) are largest at the cell with n = n_min.

**Linear remainder.** The form does not arise. No reduced regression is fitted on an estimated index, and the remainder of each end is the
usual product of nuisance errors plus the two squared errors above, which vanish under the rate condition already stated for the bound. No interval changes status.

**What a level says.** Coverage at one level settles no other, so `levels` stays an axis, as X321 set it. The strengths between two measured ones rest on Theorem 4.

## 3. Code

**Part A**

1. `sensitivity/_limits.py`: a new `moved_mean_half_width(estimate, *, level, bias, bias_std_error, end_std_error, end, side, margin)` computes the half-width of section 2 for one end and one side of it, so the inner sides are there too. It reads d from
   `interval_reference(estimate, level=level, sided="one", std_error=<own>)`, m from a second read with the margin, and z from the same reference (t when it has degrees of freedom).
2. `ovb:_clamped_limit` (`:3896`) calls it for the outer side when `estimate.interval_scale == "range_logit"`, adds the result to the end it already has, and `bound_limits` otherwise. The own, bias and end standard errors all come from the
   one operator `_bound_std_error` with the same leverage factor (`:3907`), so r is a correlation. With several splits b_hat and its error are combined by
   `_median_rule`, as the end's are. The median rule obeys no triangle inequality, so c can then fall below its bound: the correlation is cut and the distance scaled, as section 2 says. An estimate whose status withholds its interval keeps `bound_limits`'s diagnostic path.
   The clamp at the point end (`:3943`) stays after it.
3. `bound_limits` keeps its fallback for a mean on or past the edge, now for `marginal.py` only, and its docstring says so. The docstrings of `_limit` (`:3862-3888`) and
   `omitted_variable_bounds` state the new rule.
4. The harnesses that rebuild a limit follow the package: `ovb_limit_coverage.end_standard_errors` (`:325-376`), which raises otherwise on O1 `ey1`, O3 `coin` and O5 `plus1`; `ovb_limit_default_level._regime_end`; `_learned_rule_ovb_limits_law.py:1027`;
   `tests/diagnostics/x26_crossfit_bias/run.py:179`, whose `ate`, `att` and `atc` ends do not move; and `evidence/asymmetric_refit.py:298`, which must log the new function. The learned-rule study (`:1021-1057`) and study D's primary phase (`read_parameter`) store a two-sided interval about each end: they
   read both sides from `moved_mean_half_width`. Their inflated-error control multiplies both half-widths by its factor.

**Part B**

5. `interp`: `CalibrationScope.covariates_squared_per_row_max` (p^2/n, computed as `covariates_per_row**2 * n`, so `FitConfiguration` gains nothing). It joins
   `mismatches`, the plain-word mismatches, `describe`, `plain_scope`, `_design_mismatches` where the present cap is read, and `check_scope_containment`, which refuses a cap
   above its cells' largest value on a row that has size and power cells. Coverage rows have neither, so their containment is a test of its own (section 4). Rows that leave it `None` are unchanged.
6. `interp`: `_plain_rows()` builds the table of section 1 from one constant per row. `_OVB_LEVELS` gains one key per row, since the rule `plain` now has three. They differ on outcome or folds, so at most one covers a fit.
7. `ovb:_limit_reading` (`:1769`) takes the resolved `nu2_estimator`. The rule is the features joined, or `plain`, or `plugin`. All three callers pass it. `read_plain_limits` stays for
   the E-value alone, renamed `read_width`, and loses its mention of the bound.
8. `interp:limit_causes` (`:4196`) already returns the one row that covers the fit apart from level and strength. Its docstring says "one row per rule"; it now says that the rows of one rule are disjoint on
   a categorical axis, which the registry test holds for all of them.
9. `_CAPPED_FEATURES` gains `plain` and `plugin`, and its comment the reason of section 1.
10. Every reader already handles a descriptive reading: `SensitivityBounds`, `robustness_value()`, both summaries, `_robustness_item`, `to_dict()` and the figures (X321's
    table). For a plain bound `to_dict()` gains `limit_rung`, `limit_licensed` and `limit_sentence`, and still no `features`.

**Row sentences** give the law, learners, n, covariates and strengths measured, and the lowest one-sided coverage at each level, as X321's do. The cross-fitted sentences say that one adaptive
fit was measured and that another rests on the rate condition. All say that another law is not covered.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| repaired limit | hand-made curves with known variances and correlation, ends at .5, .95, 1.05 and -.02, the outer and the inner side of both, against numbers worked by hand | replace r by 0; flip its sign; read the logit at the end; swap the sides of a part; a symmetric bias term; no tangent; no offset cap; no carried distance |
| s = 0 | both limits equal `ci` at the matching level, with and without a stopping margin and an arm-leverage factor; no warning and no NaN from 0/0. The same with a bias curve that is zero at a positive strength | drop the factor from one of the three standard errors |
| margin | the limit with a margin lies further out by m exactly, at every strength | put it inside the maximum |
| monotone | the limits widen with the level, and move outward with the strength, over random inputs that hold the independent review's, with r near 1 | |
| continuity | the limit over a grid of strengths that takes the end through 1 has no step above the grid's slope; the robustness value solves its equation | put the fallback back |
| asymptotic equality | (limit - normal limit) x sqrt(n) falls as n grows from 500 to 50,000 on resampled curves | the shipped rule at an end of .98 fails |
| several splits | on five-split curves that break the triangle inequality, the half-width to first order is at least the median rule's; end minus limit is the half-width, from the median end | drop the ratio past the triangle; start from psi_hat - b_hat |
| unchanged limits | `ate`, `att`, `atc`, a continuous outcome and every marginal limit equal main's | |
| harness equality | each harness rebuilds the shipped limit | the old rule raises `HarnessMismatch` |
| rows | each row licensed on a fresh draw of each of its cells; descriptive on one step past every axis: a third arm, weights, clusters, a missing outcome, a known mechanism, `g_bounds`, 3 folds, `repeats`, n = 1,999, the covariate cap, strength, level .90 and .99 | drop the axis |
| containment | each coverage row, `plugin` included, against the recorded configurations of its cells: every categorical axis, the covariate cap, `n_min`, the event floor, the strength and the levels, in the manner of `_wider_than_its_cell` (`test_sensitivity_limit_coverage_registry.py:326`) | widen each axis one step |
| event floor | recomputed from the declared seeds; a fit one event below it is descriptive | drop the axis |
| p^2/n | n = 20,000 with 60 covariates: p/n passes (.003), p^2/n (.18) does not | drop the cap |
| estimator | a plug-in bound never reads a `plain` row, nor the reverse | pass no estimator |
| disjoint rows | no configuration in the grid of all row corners is covered by two rows of one rule, and `resolve` and `limit_causes` agree on each | overlap two rows |
| cap by the estimate | a sparse-arm fit, and one with `treatment_covariates=`, inside a row on every axis, are descriptive with the estimate named | remove `plain` from `_CAPPED_FEATURES` |
| what prints | in both summaries, the report, `to_dict()` and the figure notes: silent when licensed, the generic note outside, one note for the limit and the robustness value together | return `None` for a plain fit |
| levels | a row's levels equal those its cells ran and passed | add .90 |

Tests whose claim changes: `test_omitted_variable_part_g.py::test_the_shipped_bound_prints_no_sentence`; in `test_sensitivity_limit_causes.py`, `test_each_rule_of_a_limit_has_one_row`
(now: rows of one rule are disjoint on a categorical axis), `test_a_wide_outcome_model_is_named_where_no_row_is_asked` and
`test_a_narrow_plain_fit_has_no_reading`, which keep their E-value halves, and `:340-348`, which pins the levels of every `ovb_limit` row ({.95, .975} after PR 1307). `test_verdict_setting_homes.py` gains a home for each setting of the new rows. Tests that rebuild a range-logit limit read the new
rule: `test_learned_rule_bound_limits.py`, `test_interval_reference.py:381`, `test_omitted_variable_standard_error.py:206` where the estimate is a binary mean, and the design tests that call `end_standard_errors`.

## 5. Studies

### New study: `ovb-limit-plain`

**Question.** Does each one-sided limit that `omitted_variable_bounds` reports on a plain fit cover its end, at .95 and .975, up to the strength its row names?

It reuses X321's study D (`tests/studies/ovb_limit_default_level*.py`): its harness, its property families with their rules, its in-scope and refusal gates, and its merge of shards.

**Law.** W ~ N(0, I_p). logit g = -.4 + .4 W1 - .3 W2 + .2 W3. The outcome index is .5 W1 - .4 W2 + .3 W4. Continuous: Y = 1 + A + index + N(0, 1), with `q_bounds = (-40, 45)`.
Binary: logit Q = -.5 + .8 A + index. W4 enters the outcome only, and the other covariates are noise that the nuisances still fit. Truths by quadrature (`evidence/pilot.py`, `truth`).
**Adaptive law.** W ~ N(0, I_3). logit g = -.4 + .5 sin(1.5 W1) - .3 W2, index .6 cos(1.5 W1) + .4 W2.

| fit | outcome | learners | folds | n | p | strengths | licenses |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cross-fitted | both | linear and logistic, no penalty | 5; 10 | 2,000 | 10 | .0305, .274 | the two cross-fitted rows |
| in sample | binary | the same | off | 2,000 | 10 | .0305, .274, .707 | the in-sample row |
| large | both | the same | 10 | 8,000 | 20 | .0305, .274 | the cap on p^2/n (.05) at a larger n |
| large, in sample | binary | the same | off | 8,000 | 20 | .0305, .707 | the same, for the in-sample row |
| adaptive | both | splines (5 quantile knots) with a 5-fold cross-validated ridge or logistic penalty | 10 | 2,000 | 3 | .0305, .274 | shows the estimator in the rate regime |

Each fit reads both ends of the five estimands. A targeted limit is the package's own `ci_lower` or `ci_upper`. The target of an end is the raw psi -/+ S sigma nu, which can lie outside [0, 1].
That is 210 cells a level. Strengths are (.03, .03), (.3, .2) and (.5, .5) with rho 1. The robustness value is read at its own multiplier, so a value above .24 is past the cross-fitted cap and
says so (the point-treatment tutorial prints .445, a multiplier of .60).

**The adaptive arm** reports ||alpha_hat - alpha||, ||Q_hat - Q|| and sqrt(n) times their product, at n = 2,000 in the study and at 2,000 and 8,000 in the pre-declaration pilot, so a learner miss can be told from an estimator defect. The learner was chosen for its nuisance errors: with a first one (six uniform knots on standardized columns) the root mean squared error of the inverse propensity of `ate` averaged .67 and reached 90.7 in one of 391 draws, and with this one it averages .22 and reached 1.05 in one of 520. In this row's pilot the product falls from 1.05
to .64 (continuous) and from .42 to .28 (binary), against .76 and .36 for the parametric fits at 2,000 with 10 covariates and .70 and .32 at 8,000 with 20 (for the inverse propensity of `ate`; 520, 64, 296 and 128 draws, `law` = `glm, errors stored`).

| family | role | what must hold (99% exact interval of one-sided coverage) |
| --- | --- | --- |
| `default_level_coverage`, 210 cells | positive | at .95, inside [.92, .98] |
| `upper_level_coverage`, 210 cells | positive | at .975, lower end at least .955 |
| `level_control`, 100 cells at each fit's middle strength (.274, or .707 for the large in-sample fit) | control | the limit at `level=.85`: upper end under .92 |
| `wide_level_control`, 100 cells at the same strengths | control | the limit at `level=.995`: lower end over .98 |
| `moved_logit_control`, 2 cells | control | the *old* rule on the lower end of `ey1` at .707, on the two binary cross-fitted fits (.890 and .887 in the pilot): upper end under .92. It shows that the study sees the defect of Part A. The repaired limit at the same place is published as a diagnostic, since no row covers it |

Also as in study D: the coverage at .975 exceeds that at .95 in every cell, paired by draw; at least .90 of each cell's draws lie inside the row and read `supported`; refusals stay under .015.
A primary phase of 4,000 draws reads each end at the default strength under the shared performance tests. No comparator: no maintained implementation computes these limits.

**Size.** Fresh seeds. [evidence/size.py](evidence/size.py) predicts each cell's coverage from the pilot's bias and SE ratio, pooled as section 2 allows:

| fit | draws | cells a level | worst predicted coverage, .95 and .975 | chance that a cell misses its band |
| --- | ---: | ---: | --- | ---: |
| cross-fitted, 5 folds, binary | 24,000 | 20 | .929, .962 | .012 |
| cross-fitted, 5 folds, continuous | 24,000 | 20 | .934, .965 | under .001 |
| cross-fitted, 10 folds, each outcome | 24,000 | 20 | .932, .964 | under .001 |
| large, each outcome | 20,000 | 20 | .932, .964 | under .001 |
| in sample, 2,000 and 8,000 | 20,000 | 30, 20 | .933, .964 | under .001 |
| adaptive, each outcome | 24,000 | 20 | .935, .965 | under .001 |

All 210 cells a level pass together with probability at least .987.

These predictions rest on 450 to 750 draws a fit. Before the declaration a pilot of 4,000 draws a fit, on seeds of its own, replaces them, and the design test computes the joint probability of every gate from it. It must be at least .90, without the adaptive cells whose shortfall the design review approved (below). Such a cell gets no extra draws for it. **Draws come first:** each fit has its own size, and a
fit that holds the joint probability down gets more, up to 100,000. A claim is cut only when the pilot puts the *true* coverage of a parametric cell outside the band, by a 99% interval of the predicted coverage that lies wholly below .925 at .95 or below .958 at .975. If neither 100,000 draws nor that
interval settles a cell, the pilot is extended first. What a cut does, cells and caps together:

- a cross-fitted fit at n = 2,000: the covariates of the two cross-fitted rows are halved to 5 at 2,000 and 10 at 8,000 (cap .0125), and if that is not enough their strength cap is lowered to a strength that was piloted;
- the in-sample fit at 2,000: the same for its row;
- a "large" fit: 14 covariates at 8,000 and 7 at 2,000, and the cap of its row is .0245, the largest value of its cells.

Every fit that a cut changes gets its own 4,000-draw pilot, and the design test computes the joint probability again. If two cuts apply to one row, the smaller cap and its covariates hold.

An adaptive cell cuts nothing. If the pilot predicts a shortfall there, by the same 99% interval below .925 or .958, another learner is chosen before the declaration, on its nuisance errors alone. If the shortfall remains, the diagnosis below runs on the pilot's draws and reads the same interval, not the study's band.
A shortfall there too is an estimator defect and stops the study. Otherwise the cell stays gated, as `guide/studies.md` "Sizing" asks: the design review approves its diagnosis and its owner, and the declaration gives the joint probability with and without such cells. The one without must be at least .90.
The pilot shares no draw with the study, so this choice does not bias a gate. Never widen a band.

**Red cells, declared now.** Diagnose each red cell first, by its bias in standard errors, its SE ratio and, on the adaptive arm, the nuisance errors. A red `default_level_coverage` cell of a parametric fit removes .95, and a red `upper_level_coverage` cell removes .975, from
the row the fit licenses. Rows are not split by estimand after the draws are seen. A red cell of a "large" fit removes its level from that outcome's and scheme's row. A lower cap on p^2/n may be tried only in a fresh declaration.
A red adaptive cell is a defect suspect, and its diagnosis is declared now: every draw of that fit is refitted with the correctly specified parametric nuisances of the adaptive law (sin(1.5 W1), cos(1.5 W1) and W2 as columns, no penalty), under the same folds and gates. If the cell is red there too,
the estimator is at fault and that outcome's cross-fitted row loses the level. If it is green, the learner missed: the cell is published red with a row in the roadmap's Red-cell owners table, the row of the registry stays, and its sentence and `limits` give the measured shortfall beside the nuisance errors. No learner is swapped after the draws are seen. A red control or paired check is a
harness defect. No reading of a red restores a license.

**Cost.** A draw costs about .5 s for a parametric fit at n = 2,000, 1.3 s at 8,000 and 3.7 s for an adaptive fit: about 90 CPU-hours, plus 15 each for the pilot and the primary phase, or 10 hours of wall time. Three 4-core cloud runners, split by fit. Each smokes its rate first.

### The plug-in row

It cites the committed cells of `omitted-variable-bound-plugin-se` for its two 5-fold logistic scenarios (`binary_logistic_crossfit`, `binary_logistic_ridge_crossfit`), at .975 only. No new cells: the estimator is opt-in, and
its limits refuse on many fits at the default bounds (at n = 500 between 48% and all of them in the first pilot). The sentence says that the study read each end plus or minus 1.96 SE and gives the lowest one-sided coverage, .975 on
the committed rows. If the cells' recorded configurations do not cover the row, by the containment test of section 4, the row shrinks to them.

### Registered studies that Part A moves

`learned-rule-ovb-limits` and X321's `ovb-limit-default-level` read range-logit limits through the shipped rule, on common outcomes with hundreds of events in each arm. In the parametric fits of the pilot the shipped and the repaired limit differ in coverage by at most .015 at multiplier .274, the largest strength at which either study gates a coverage. By default both stand, each with a `recorded-before.md` row. A paired probe
decides: refit 1,000 committed draws of each range-logit cell, read both rules, and add the paired change in coverage to the committed coverage. The coverage is the one that the study gates: two-sided for the learned-rule study and for study D's primary phase, one-sided for study D's families. The 99% interval of the sum uses both variances, that of the committed coverage at its size and that of the paired change at the probe's. The covariance of the two is never positive, so leaving it out widens the interval. The change is the share of draws gained less the share lost. Each share has its exact 99% interval, so that few or no changes do not read as certainty, and MOVER combines the three parts.
If it lies inside the study's band for every cell, the study stands. If it crosses an edge, the probe takes more committed draws, up to all of them. With all of them, the repaired coverage is read by the study's own gate. A cell whose interval still leaves the band has its fit rerun under a fresh declaration in this row.

`ovb-limit-coverage` stands with no probe: its gated statistic, the end plus or minus 1.96 SE, does not move. Its harness changes (section 3, item 4), and a replay of 20 draws a cell must return the committed rows.

Study D is done: in cleverly-tmle PR 1307 every one of its gated cells passes, so all 13 `ovb_limit` rows cover .95 and .975. No range-logit end of it is red, and only the probe above can call a rerun.

## 6. Plots and assessment

No new estimator, engine, target, estimand, result class, support key, note code or sweep kind. New values: the rules `plain` and `plugin`, and one scope axis.

| reader | after |
| --- | --- |
| omitted-confounding contour, benchmark, `sensitivity_elements` | unchanged: they draw or hold no limit |
| the confounding figure of a bound, its notes | supported: the note of a descriptive plain limit, from the summary |
| `robustness_value()` and the combined report | supported: read at the value's own multiplier |
| marginal bound, tilt, E-value, tipping point, positivity, refutation, validation | unchanged: none reads an omitted-variable limit |

`tests/unit/test_plotting_result_matrix.py` and the capability sweep gain no entry. The plain summary snapshots change, and each new line is one of X321's notes.

## 7. Docs

- `docs/technical-reference/inference.md`, "Small-sample scale": the paragraph on the limits of a sensitivity bound states the repaired rule for a mean and why the marginal bound keeps the logit.
- `docs/technical-reference/validation-methods.md`: the omitted-variable limits section gains the rows, the covariate cap and that it implies p/n <= .005, the cap by the estimate and the plug-in row, and loses "A bound with no feature ... has no row", "Every `ovb_limit` row covers one-sided 97.5% limits only" (`:2055`) and "The plug-in estimator reports no confidence limits" (`:2086`), which is already false. The sentences at `:3607` and `:5615` are checked against the new rows. It states the
  coverage of the repaired limit on rare outcomes. The E-value
  section says why its limit has no row.
- `docs/user-guide/sensitivity.md`: "The example's limits need no note" becomes false (an in-sample fit of a continuous outcome). Re-run the example and explain its note in one sentence. The lines that say the studies checked 97.5% only (`:441-445`) change too.
- `docs/technical-reference/method-evidence/`: a page for the study, a line on each moved study's page, the index, the validation grid. `evidence.md`, `docs/api/sensitivity-validation.md`, and the docstrings of `level=`, `limit_reading` and `robustness_value`.
- `tests/canonical/recorded-before.md`, `tests/tiers.py`, `tests/docs_map.py`, `tests/ci-budget.json`.
- Tutorials: sixteen call `robustness_value()` or print a bound. Re-execute those whose output changes, found by the tutorial semantics tests. Their prose explains a note once, where the reader first meets it.
- The roadmap has no X326 section, so nothing leaves it.

## 8. Order and dependencies

1. X321 merges first. It adds the level axis, the causes and study D.
2. **Part A, its own PR,** as soon as X321 is on main: a wrong limit is worse than a missing reading. With it the harness updates, the probes, the `recorded-before.md` rows and the docs of the rule.
3. Study module, design test, 4,000-draw pilot, declaration, design review. The study runs at the merged Part A.
4. Part B's code, with the rows' levels empty until the study registers: then the rows land with the study in one PR. Not before, or every plain fit would read descriptive for a while and then change back.
5. Docs review, PR.

**Overlaps.** X325 (`codex/x325-folds`) changes the variance operator of fold-evaluated ends in the same function, `_clamped_limit`, and the same two pages. Whichever lands second merges main and uses X325's
operator for all three standard errors of the repair. X237 Part B is merged. Study D describes the old rule, so Part A must not land before PR 1307, which registers it. The line numbers of this plan are those of `856bc1a3`; that PR has moved some of them.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| Should the many plain fits outside the rows print a note? | Yes. It is one line, it is true, and silence is now ambiguous |
| License an in-sample continuous fit, the user guide's example? | No, while the estimate's own interval reads experimental. A support row for that estimate would be the first step, and is not this row's |
| Extend the rows to a declared known mechanism, or other fold counts? | Not now. Each needs its own cells, and neither is a default |
| Cap other registry rows on p^2/n? | Their caps on p/n are small (.001 to .0015), so p/sqrt(n) reaches only .045 to .067 at n = 2,000 but grows with n. Recorded as [X328](../X328/scope.md) |
