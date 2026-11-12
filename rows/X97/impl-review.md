# X97 stage 1: implementation review

**Verdict: merge after fixes.** No finding needs another review; each fix is a test or a
refusal that the implementer can check alone.

Counts: 0 blockers, 0 majors, 4 minors, 3 nits.

Scope: `git diff 3d16b52...claude/project-thread-guuuq5` in cleverly-tmle (commits `0dcce18`,
`351e083`, `3f586f8`). Criteria: plan rev 2.1 (`rows/X97/plan.md`) section 7 steps 0 to 3,
`plan-review.md`, `plan-review-2.md` and `progress.md`. I made no edits. I mutated source
files only after copying them, with their sha256, to scratch. I restored each file and checked
its hash (`sha256sum -c`: OK), and `git status` was clean afterwards.

## Verified, no finding

- **Plan conformance (check 1).** Every stage-1 item is built: `_pooled_targeting.py`
  (`span_basis`, `arm_span_basis`, `clever_propensity`, `solve_pooled`, `PooledFit`), the
  `targeting_curves._target` refactor, the TMLE `score_assessment(fit, data, scores, *, scale,
  pair, alpha)`, `_alternate_log_ratio` with its `DataError`, `_one_step_estimates`,
  `compare=`/`compare_computed_from=`, every refusal in the section 1 table (raised before any
  learner), both defect fixes, the support tables, the new `ScoreAssessment` fields documented
  under `Parameters`, the summary, the module docstring, and T1 to T17. `_pseudo_outcomes` is
  byte-identical to `3d16b52` (I diffed the function body). No file under `docs/` or
  `tests/studies/` changed, and nothing outside the plan changed.
- **Correctness (check 2).** I traced each path against plan 2.1 to 2.4.
  - Difference scale: the numerators are `(B, -B)` over `{1, s1[, s2]}`. The risk is
    `P_n w(s^2 - 2 s tau*)`, and the single-score curve adds `+2 ATE (D~* - ATE)`. The
    calibration curve is `M^-1 w phi (D~* - phi'beta)`. The paired curve is
    `w[(aug1 - aug2) - psi]`, where the ATE terms cancel.
  - Log-ratio scale: the numerators are `(1,0)`, `(0,1)`, `(l_t(s), l_r(s))` and
    `(phi(e-1), phi e)`. The constant's curve term is `aug(c) - R(c)`, and `c` is the minimiser
    over constants (I checked the envelope argument). The calibration curve is
    `-J^-1 w phi{(D*_t + D*_r)e - D*_t}`. `augmented_loss` equals the shipped corrected `loss`
    algebraically.
  - Weights are normalised to mean 1 in every estimate, and the solver's mass is the raw weight
    (proportional).
  - Missing outcomes: `Pi` enters `weight_t` and `weight_r` by arm.
  - Clusters: T12 passes at 20 clusters (`influence_curve`, df 18, half-width
    `t_{0.975,18} SE`), 5 (`few_cluster_plugin`, df 3) and 2 (`no_cluster_variance_plugin`, no
    `ci`, no `cluster_reference_df` call).
  - Status: the paired row's codes are a superset of the single rows' codes, so
    `primary.status` is the worst label, as documented.
- **Tests run.** `test_score_assessment_tmle.py` and `test_conditional_contrast.py` gave 124
  passed and 7 skipped (the T14 `score-assessment` skips, known state). `test_targeting_curves`
  and `test_summary_contract`/`test_estimator_contract` (`-k targeting or score`) gave 304
  passed. The doctests of `effect_curves` and `_pooled_targeting` gave 3 passed.
- **Mutation controls (check 3).** I ran these source mutations myself:
  - 1/Pi dropped from `PooledFit` weights: T10 fails on both scales.
  - The constant's term dropped from the log-ratio single curve: T1 (log ratio) fails.
  - `reference_df` forced to `None`: T12 fails at 20 and 5 clusters and passes at 2, as it
    should.

  The implementer's paired-sign and tau-for-D~ mutations, and the witness numbers in
  `progress.md`, agree with what the tests assert. Exceptions: (c), finding 2; and the fit-path
  flags, finding 3.
- **T15 (check 7): result-neutral, re-run.** The implementer's record covers the single-score
  `_misspecified()` fixture and one cell-H replicate. It does not cover the paired path,
  weights, clusters or missing outcomes. I wrote an independent capture
  (`scratchpad/x97ireview/t15.py`, deleted after this review). It spies on `tc._target`'s
  `tau`, `targeted`, `one_step` and `span`, and also stores every numeric column of
  `curve.estimates` (band ends included, from 200 half-sample draws), `critical_value` and the
  ATE. It covers six configurations: single score; paired; paired with integer weights; paired
  with 20 clusters; paired with MAR missing outcomes; binary paired with `cross_fit=False`. The
  base was `git archive 3d16b52 src`, and the branch head was `3f586f8`. Result: "compared 102
  not bit-equal: [] key mismatch: []" (`np.array_equal`, `equal_nan=True`). The refactor is a
  pure code move: the same calls happen in the same order, and only the error text takes
  `what`.
- **Docstring claims (check 4).** Every claim in the new docstrings is backed by the code or
  tested, apart from the nits below. The `assess_score` example runs in the fast tier with
  explicit learners and checks deterministic output only.
- **Project rules (check 5).**
  - No compatibility code: `ScoreAssessment` gains required fields with no shim, and
    `_span_basis` and `_clever_propensity` are renamed with their callers and tests updated.
  - Numpydoc uses `name : type` throughout.
  - No float or `.hex()` pins against values from one machine: the tolerances compare in-run
    values or exact-law truths.
  - The code runs on Python 3.11 to 3.13 (`zip(strict=)`, PEP 604 under
    `from __future__ import annotations`).
  - No study module and no gated hash changed.
- **Log-ratio alternation (check 9).**
  - The criterion, cap and stall rule copy `solve_with_projection` (`targeting.py:819-847`):
    relative shift `<= spec.tol` (default 1e-10), `DEFAULT_MAX_OUTER = 50`, stall at 0.95. The
    `DataError` fires above `_UNSOLVED = 1e-6`, and T17 (cap 1, shift about 0.88) reaches it.
  - The reported beta is the one the last covariate used. The fluctuation's score equations
    therefore hold exactly at the reported beta, and T9's gradient check (`< 1e-8`) confirms the
    projection equation at default tol.
  - The reported beta can miss the projection of the final `Q*` by at most the last shift:
    1e-10 at a tolerance exit, up to 1e-6 at a stall or cap exit. So it never reports a beta
    off its equations by more than `_UNSOLVED`. See nit 2 for the edge cases.
- **Defect pattern, `repeats` (check 6).** `targeting_curve` (`study.py:5488`) and the
  projection already refuse `repeats > 1`. `_curve_assessment._pieces` reads `fit.nuisance` of
  a projection fit, which refuses repeats. `study.py:6391-6398` reads metadata, not a reported
  number. No other instance.

## Decisions 1 to 5 of `progress.md` (check 8)

1. **Mutation (c) as `DEFAULT_MAX_OUTER = 0`: disagree.** See finding 2. The plan's sentence
   "reports the beta the last covariate used" does not force the cruder mutation. The faithful
   (c) freezes the columns at beta^0 and reports the projection of the frozen `Q*`. I computed
   it through the code: it misses by 0.0760 (paired) and 0.0870 (single), the reviewer's
   numbers. The implemented variant reports beta^0 itself, the projection of the wrong `Q^0`.
   Its 2.115 miss is the untargeted plug-in's, so it shows that the loop runs, not that the
   alternation is needed.
2. **T2, T3 and T4 computed rather than monkeypatched: agree.** T2's separate-fit quantity is
   produced by the code itself, through two single-score calls. T3's and T4's mutated values are
   exactly what the wrong builder would return. T1 and the witnesses make each check fail if the
   claim is false.
3. **Summary wording: agree.** `INTERNAL_TERMS` bans "fluctuation" and "pooled". The new
   METHOD line and the "Model update" title say the same thing in allowed words.
4. **No separate `status` column in `to_frame()`: agree.** `support` and `support_reason` are
   filled on every row and carry the status. A duplicate column would drift.
5. **`SCORE_PAIRED_MEASURED` as a mapping: agree.** A supported paired row can then name its
   evidence, and the T14 registry test can read its groups. The plan's frozenset could do
   neither.

## Findings

### 1. minor: open question 5 is in the PR's scope and is not built

`src/cleverly/study.py:5494` (`targeting_curve`) runs only `check_targeting_spec`, which
refuses `target_weights` and declared stopping rules. A call with `targeting_scheme="fold"`,
`cv_evaluation=True` or `n_bootstrap > 0` fits the ATE fit with those settings. `targeting_fit`
then reads only `fit.nuisance` and the pooled fluctuation, so the settings are silently dropped.

Scope. Plan rev 2.1, section 8 question 5 (`plan.md:810-814`), recommends "yes, in this PR,
with the same text", and `plan-review.md` (open questions, item 5) agrees. No decision reverses
it. The question is not placed in section 1's refusal table, in T13 or in a step of section 7,
so it is not a stage-1 conformance failure. It is part of the row's acceptance, though, and
`progress.md` lists it as open.

Smallest fix. In `targeting_curve`, before `estimator.fit`, raise `SCORE_SCHEME_REFUSAL`'s
condition in its own `TARGETING_SCHEME_REFUSAL` (worded for the curve). Add a `NeverFit` test
for `targeting_scheme="fold"` and for `cv_evaluation=True`. `n_bootstrap > 0` is the same
silent drop and costs one more line. No estimate moves, so no study regenerates.

### 2. minor: T7 mutation (c) does not test the alternation

`tests/unit/test_score_assessment_tmle.py:543-549` sets `DEFAULT_MAX_OUTER` to 0, so
`_alternate_log_ratio` returns beta^0 as the reported calibration. The miss (2.115) is the
initial projection's error, which T7's own untargeted-plug-in witness already shows. The plan's
blind spot is different. A loop that fluctuates once with columns at beta^0, then reports the
projection of that frozen `Q*`, is not caught by any assertion in this test. T7's exactness
check would catch it as a code change, but nothing shows that this variant misses by more than
the floor. I computed the plan's variant through the code on the six-cell law: max calibration
miss 0.0760 (`("S", "SB")`) and 0.0870 (`("S",)`).

Smallest fix. In the test, with the cap at 0, take `ec._target_scores(...).pooled` and
project its `q_t, q_r` with `ec._log_ratio_projection` for each score. Assert that the result
misses `six_calibration(SIX_Q, s)` by more than `MUTATION_FLOOR`. Keep the current assertion as
a second case if you like. Update decision 1 in `progress.md`.

### 3. minor: the support flags `score_assessment` derives from the fit are untested

`src/cleverly/effect_curves.py:1422-1438` derives `outcome`, `known_mechanism`, `missing` and
`arms` from `data` and `fit`, and builds the key a second time instead of calling
`score_assessment_support`. The T14 departure tests exercise only `score_assessment_support`.
Through a fit, only weights (T11), clusters (T12) and `cross_fit=False` (T14 fitted test) are
asserted. I ran two mutations, and each passed every score test, `test_conditional_contrast`
and `test_summary_contract`:

- `known_mechanism=False` hard-coded: 52 passed, and 325 passed in the other two suites.
- `missing=False` hard-coded: 377 passed.

Under either mutation, a missing-outcome assessment, or a known-mechanism log-ratio assessment,
in an otherwise measured configuration would read `supported` with the wrong evidence.

Smallest fix. Have `score_assessment` call `score_assessment_support` (one source of the key),
and add fitted assertions:

- T10's assessment reads `experimental` with "missing outcomes" in `status_reason`.
- A known-mechanism (trial design) log-ratio fit reads `experimental`.
- A known-mechanism difference fit names `paired_trial_2k` in its support evidence.

### 4. minor: a sibling of defect 2 (asymptotic reference on a few-cluster fit)

`src/cleverly/effect_curves.py:161`: `heterogeneity_test` uses `chi2(df)` with the
cluster-summed covariance whatever the cluster count. `TMLEResult.heterogeneity_test`
(`estimators/base.py:1514-1515`) refuses only withheld statuses. So on a `few_cluster_plugin`
fit (3 to 9 clusters), and in the 10 to 39 range where the coefficients' own intervals read
`t(J - 2)`, the test reads the asymptotic reference. That is the pattern defect 2 fixes for the
score assessment. It is the only other instance I found. The `make_estimate` calls in
`targets/base.py`, `iptw.py`, `longitudinal/*` and `_tilt_targeting.py` are stamped by
`stamp_inference` or carry the status explicitly. `iptw.py:1859` uses only `plugin_std_error`.

Smallest fix. Either use an `F(df, J - 2)` reference (or refuse) below
`FEW_CLUSTER_THRESHOLD` on a clustered fit, with a test at 5 and 20 clusters, or record in
`progress.md` why it stays. Under the defects rule, it is fixed in this row if it moves no
registered study. No registered heterogeneity cell is clustered, as far as I can see. Confirm
that before choosing.

### Nits

1. `tests/unit/test_score_assessment_tmle.py:864-865`: the registry test skips any slug
   missing from the registry. A misspelt slug in either table would therefore skip forever.
   Skip only `score-assessment` (the one known pending slug) and fail on any other unknown
   slug.
2. `src/cleverly/effect_curves.py:1165-1172`: with a user `tol` above `_UNSOLVED` (for
   example `tol=1e-5`), a tolerance exit with a shift in `(1e-6, tol]` raises the `DataError`.
   After a cap exit, the final round's projection is never compared with its beta. Both behave
   as `solve_with_projection` does, so this is consistency, not a defect. A comment saying so
   would help the next reader.
3. `src/cleverly/study.py:5323`: `compare=["SB"]`, a one-element list, raises
   `SCORE_MANY_REFUSAL`, whose text speaks of "three or more scores". A `DataError` saying
   "compare= takes one column name" would be clearer for that case.
