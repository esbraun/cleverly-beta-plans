# P1 implementation review, part (a) (PR-a)

**Verdict: needs another review** (two blockers; the heterogeneity-test fix and the study driver must be re-checked before the declared run).

Counts: blocker 2, major 5, minor 10, nit 5.

Reviewed: `git diff 20e4d4ae...claude/project-thread-r45xys` (5 commits, 50 files) against
`P1-plan.md` rev 2.2 part (a), `P1-progress.md` and the three plan reviews. Excluded as known state:
the unrun and unregistered `conditional-projection` study, its support rows, method-evidence page and
validation-grid row, and the reader persona and accuracy reviews of the user-guide page.

## Verified, no finding

- **Projection TMLE, both scales.** The clever covariate (`EffectModificationSet.coefficients_at`:
  `±phi` on the difference scale, `phi(e-1)`/`phi e` on the log-ratio scale, 0 on a third arm), the
  alternation (`solve_with_projection`) and the IC (`effect_modification_coefficients`: `M^-1[phi(tau* - phi'b) + H Delta (Y-Q*)]`
  and `-J^-1[...]`) match plan 2.3. `test_effect_modification_exact.py` checks each one as an exact
  Gâteaux derivative on the binary, MAR and three-arm laws, both scales, and on a weighted law. It
  also checks double robustness under a wrong `Q`, the Constant/ATE and log-RR checks, and the
  identity-MSM cross-check. All 120 tests in the four new files pass.
- **Weights.** The data are mean-one normalised (`causal_data.py:233`), so `w * contribution` with a
  Gram scaled by `1/sum w` is the weighted-law IC (the `msm_coefficients` convention).
- **Clusters.** `test_the_standard_error_sums_the_curve_within_clusters` covers the coefficient SE.
- **Realistic trace** (scratch `trace.py`, `trace2.py`): three arms with pair (2, 0), a categorical
  plus a continuous modifier, weights, clusters and MAR outcomes, on both scales. The fit,
  `heterogeneity_test`, `coefficients(scale="ratio")`, `effect_curve(grid)` with a band, a save and
  load round trip, `predict` refusing an out-of-domain value and an undeclared level, and the summary
  all ran. In a 40-replicate Monte Carlo of the `mwc` configuration the z-scores had mean -0.05 and
  -0.03, SD 1.04 and 0.95, and coverage 0.90 and 0.95, against the exact BLP truth (0.1, 0.15).
- **`assess_score` IC, both scales.** The code (`effect_curves.py:658-693`) is the rev-2 formula
  `s^2 - 2 s Dtilde - R(s) + 2 ATE (Dtilde - ATE)` and the log-CRR analogue
  `[L+Dlt](s) - [L+Dlt](c)` with `c` held fixed. The calibration curve is the DR-learner projection
  IC. Gâteaux tests cover both scales, and the rev-1 curve and the dropped-constant-block mutation
  both fail.
- **Refusals before learners.** R2, R3, R4, R5 (at fit validation, before nuisances), R6, R7 (data
  and settings), R9 (facade), R11 and R13 (i) to (iii) are each pinned with `NeverFit`.
- **Persistence.** `_check_result` admits `EffectCurveResult`. The round trip holds for a projection
  curve and for a `UserBasis` lambda (a scratch probe). No migration or compatibility code is added.
- **Python 3.11.** Every changed `.py` parses under the 3.11 grammar. No 3.12-only API is used.
- **`python -m tests.prose`:** exit 0, nothing new to judge.
- **Mutation controls I ran** (files backed up and restored, sha256 checked OK): see M3. Both
  mutations survived, which is the finding.

## Decisions in P1-progress.md

| # | judgement |
| --- | --- |
| 1 | agree |
| 2 | agree; the exact Gâteaux tests pin the reuse |
| 3 | agree (no fold-evaluated derivation) |
| 4 | agree; the docstring axis list of `_is_arm_indexed_missing_crossfit` (tmle.py:436) is stale (nit) |
| 5 | agree for bases with an intercept. Wrong for bases without one: see B1 |
| 6 | agree |
| 7 | agree, but the declaration is incomplete: see B2 and M4 |
| 8 | agree (the plan left it open) |
| 9 | agree in substance (one-step with the AIPW pseudo-outcomes is the plan's estimator), but it reads the untruncated mechanisms: see M2 |
| 10 | not acceptable as is: one free function crashes with a raw `KeyError` (m1) |
| 11 | acceptable for PR-a, but R2, R4 and R11 send the user to `method='ep'`, which refuses (m8) |
| 12 | agree |
| 13 | agree, since the study gate has not been met |
| 14 | agree |
| 15 | partly: see m5 |
| 16 | agree |
| 17 | agree |

## Findings

### B1 (blocker): the heterogeneity test is wrong for any basis without an intercept

`src/cleverly/estimators/base.py:1475`, `src/cleverly/effect_curves.py:120`,
`src/cleverly/effect_modification.py:405-412`.

The test drops only the columns named `(intercept)` or equal to 1 at every row. With
`Linear(["W"], intercept=False)` or `Indicators("G", intercept=False)` (both public), it tests every
coefficient at zero, which is a test of no effect, not of no heterogeneity.

Failing input (scratch `het.py`): n = 4,000 with a constant effect of 0.2. It returns
`chi2 = 117.2 on 1 df, p = 2.6e-27` for `Linear(intercept=False)` and `184.6 on 3 df, p = 8.8e-40`
for the no-intercept `Indicators`. The default `Indicators` gives `p = 0.30`. The result is
labelled a test of heterogeneity, and the user guide reads a small p-value as "the effect changes
along the basis".

The same misreading reaches `coefficients(scale="ratio")`, which labels rows "baseline ratio" by
`intercept_columns`.

**Fix.** Refuse `heterogeneity_test()` unless the design has an intercept column, with a refusal
that says why. The general alternative is to test `C beta = 0` with `C` spanning the
non-constant directions, and only when the constant lies in `span(phi)`. Add a witness: a constant
effect with an intercept-free basis must refuse, or must not reject.

### B2 (blocker): the study driver does not implement the declared cells

`tests/studies/conditional_projection.py:585-650`, against plan 5.1.

Run as written, several gates can pass for the wrong reason:

- **`slow_1k`, `slow_4k`, `slow_16k`.** The plan declares "the correct-family logistic GLM (per arm
  for mu), then a logit offset". The driver fits one pooled main-terms logistic on `(A, W1, W2, W3)`
  (the column order is confirmed by a spy, scratch `probe_cols.py`), with no `outcome_by_arm` and
  no `sin(pi W3)` or `A x W` terms. So `mu` is inconsistent, not slow at `n^{-1/3}`. The ladder then
  measures a DR fit with one inconsistent nuisance, not the product remainder of two slow ones that
  2.4 cites as the linear-remainder detecting cell. In my 300 replicates the standardized bias
  stayed inside ±0.25 (0.03 to 0.09 at 4k, 0.05 at 16k), so the gate would pass while measuring
  another regime. `SlowOffset.n` is also the cell's n, not the training-fold size, so the rate is
  off by a constant.
- **`weighted_sl_2k`.** The claim is "weights, ensemble learner" with 5 folds. `learners()` gives it
  the spline GLM and the default folds. A pass would support the ensemble weight path without
  running it.
- **Controls `t_learner`, `ipw_*`, `iid_se`, `no_weight`.** `fit_cell` runs the ordinary estimator
  for every one of them. Nothing builds `beta = 0`, the IPW projection, the iid SE, unit debiasing
  weights, or `noweight_law`'s declared wrong `mu` (logit error `1.5(W1^2-1/3)` in arm 1, `-W1` in
  arm 0). As written, no control can fail as declared.
- **`ep_fixed_obs_4k`** (plan 5.1, the evidence of a 2.6 row) is absent. That is reasonable while
  EP is part (b), but no decision records it (m9).

**Fix.** Implement each declared learner and control in `learners()` and `fit_cell`, or record a
plan amendment. Extend `test_one_cheap_replication_runs` to one replicate of each control and of
the slow cell, asserting the declared learner was used (for example, `outcome_by_arm` and the
offset applied).

### M1 (major): the assessment of a curve (plan 1.2 item 5, section 3.5) is not built

`src/cleverly/assessment.py:317`. There is no `effect_modification` family in `_FAMILY_METHODS`
and no `support`, `calibration`, `risk_comparison`, `stability`, `modifier_stability` or
`score_equations` rows for the curve. R9 is not on that family, and `EffectCurveResult` has no
`assessment_family`, `provenance` or `status_reason` field (plan 3.4).

The roadmap row and the progress file list this as open. But plan 1.6 merges PR-a with part (a),
and roadmap P1's acceptance names out-of-fold calibration.

**Fix.** Build it in PR-a, or get an owner ruling that moves it to a named later PR and amend the
plan and the 1.6 table.

### M2 (major): `assess_score` ignores `g_bounds` and the missingness bound

`src/cleverly/effect_curves.py:591-596`. `nuisance.propensity.values` is the untruncated mechanism
(`_nuisance.py:229` "untruncated"), and `nuisance.missingness` is read unbounded. The TMLE projection
and the shipped one-step code use `bounded_propensity(g_bounds)` and `bounded_missingness`
(`_nuisance.py:858-866`, `sensitivity/marginal.py:867`). A user's `g_bounds=` is silently ignored, and
the score's intervals blow up under weak overlap, unlike the projection fit's.

**Fix.** Pass `fit.config.g_bounds` (and the missingness floor) and read the bounded arrays.

### M3 (major): witnesses the plan lists, or that a vanishing component needs, are missing

I ran two source mutations, restored both files, and verified their hashes. Both mutations
survived the new tests, `test_summary_coverage.py` and `test_serialization.py` (149 passed):

- `effect_curves.py:595`, `pi = 1.0` (drops `1/Pi` from `assess_score`). No test runs
  `assess_score` with missing outcomes, and `Pi = 1` hides the term. Add a Gâteaux test on the MAR
  law.
- `base.py:1513`, `cluster=None` in `heterogeneity_test`. No test of the clustered joint
  covariance exists. The band's `cluster=` (`effect_curves.py:293`) is untested too.

Also absent from plan 4.2: the heterogeneity witness on L-disc with `Linear(V, W2)` (df 2 and the
exact noncentrality). Today's test is df 1, so it checks `z^2` only, and a diagonal-covariance bug
would pass it. Also absent is the ensemble `sample_weight` spy row (each candidate receives the
row weights).

**Fix.** Add the four tests.

### M4 (major): the declaration's design test computes no pass probability or power

`tests/unit/test_conditional_projection_design.py`. Plan 5.0 and the AGENT-BRIEF rules ("Power-cell
sizing", "Calibration cells need R sized for pass probability") require the design test to compute
the following before declaration:

- each calibration cell's pass probability at its R;
- the `power_4k` exact-law power, 0.932, and its pass probability;
- the type-I pass probability;
- each control's failure probability.

`Cell.pass_probability` holds the plan's numbers as strings, and nothing recomputes them. Commit
081dc798 is called a declaration, but it fixes no computed sizing.

**Fix.** Port the `_p1_probes` computations, from `probes.py hetero`, `calib`, `noweight` and
`clus`, into the design test as assertions against the declared floors.

### M5 (major): the user guide presents the intervals as established and calls compositions "supported"

`docs/user-guide/conditional-effects.md:122` says "Weights, clusters and missing outcomes are
supported." The page never says that every fit reads `experimental` and that no study has measured
the intervals. The technical page says so in "Status and evidence", and the README says "with
intervals". In this package, "supported" is a status label, so the claim is unsupported.

**Fix.** Lead with what the fit gives, then state in plain words that these intervals are labelled
experimental until the study measures them. Replace "supported" with "accepted (labelled
experimental)". README line 43: add the same qualifier, or link to it.

### Minor

- **m1.** `omitted_variable_bounds(fit)` on a projection fit raises a raw
  `KeyError: 'effect_modification'` (`sensitivity/omitted_variable.py:418`, `_AXIS_NOUNS` at
  `:258`), where it should raise a refusal. The pattern recurs: the same axis-keyed maps omit the
  new axis at `omitted_variable.py:226`, `:1447` and `:3162`; `_simulated_confounding_common.py:85`;
  `validation/refute.py:3015` and `:3018`; and `tmle.py:497`. The display maps `EQUATION_GROUPS`
  (`_summary/vocabulary.py:1103`) and `_GROUP_WORDS` (`_point_summary.py:634`) omit it too, and the
  fit summary prints the raw `effect_modification_ratio` and "effect_modification-indexed". Fix:
  add the axis, or an explicit refusal, to each map.
- **m2.** R13 (i) remembers curves per `IdentifiedEffect` object (`study.py:4505`), not under the
  study fingerprint (plan 3.5). A second `study.identify(...)` forgets them. The docstring's "this
  effect" is accurate. Either key by fingerprint or record the narrower scope in the plan.
- **m3.** `assess_score(..., scale="log_ratio")` on a difference-scale estimand never runs R5
  (`study.py:4461`), so a continuous outcome whose `q_bounds` do not start at 0 reaches the log
  loss. Fix: call `log_ratio_scale_refusal` before the fit.
- **m4.** `_CONDITIONAL_CONTRAST_ID.dr_condition` (`targets/builtin.py:483`) writes the remainder
  with `g` only, with no `Pi`. Its `references`, and the docstring of `effect_modification.py:14`,
  cite arXiv:2402.01972v2 without "preprint". Add `Pi` and "(preprint)".
- **m5.** The citation year 2024 is paired with the v2 locators, but v2 is dated 2026-03-19. Cite it
  as "(2024; v2 2026)", or use v2's year (decision 15).
- **m6.** The technical reference's refusal table lists `outside='clip'` without a domain as
  `invalid_declaration`, but `Modifiers` raises a plain `DataError` (`bases.py:263`). Raise the R3
  record, or fix the table.
- **m7.** `EffectCurveResult.summary()` does not print the status label in plain words (plan 3.4).
  The trace's summary shows none.
- **m8.** The R2 and R4 alternatives ("or fit method='ep'") and the R11 alternative ("Request
  ConditionalContrast") lead to `EP_NOT_YET_REFUSAL` in PR-a, so they send the user in a circle. Drop
  the `ep` clause until part (b).
- **m9.** `ep_fixed_obs_4k` was dropped without a recorded decision (see B2).
- **m10.** The user-guide brief of plan section 6 asks the page to lead with a trial-subgroup
  question and an uplift question. The page leads with one age example, which the progress file
  acknowledges.

### Nit

- `Additive` takes a tuple, `Additive((a, b))`, where plan 3.1 has `Additive(*bases)`. The
  first-time call `Additive(Linear(...), Indicators(...))` fails with "'Linear' object is not
  iterable".
- `coefficients(scale="ratio")` labels every non-intercept row "ratio per unit", even for cosine or
  spline terms.
- The technical reference says `id=`, but the study API spells it `cluster=`.
- The user guide's "`size` wiggles" would be more accurate as "`size` cosine terms".
- When `q_bounds=None` and the observed minimum is 0, R5 still refuses, and its message says the
  lower end is 0.
