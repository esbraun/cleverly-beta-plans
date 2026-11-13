# Fix-8 Part A implementation review

Reviewed: cleverly-tmle `fix8-part-a` at 4c313cd (8ccdd5b "Widen the interval of a fit under a
declared stopping rule by its residual", 4c313cd "Declare the option-stopping-point and
option-stopping-ltmle studies") against origin/main 776e367. Plan rev 2.1 sections 2.1, 3.2, 4
(Part A rows) and 6; Eric's OQ1 choice (psi ± (z·se + |r_n|), derived estimates inherit it).
Snapshot `/tmp/claude-0/fix8-A-review/src`, run with the main venv. Mutations were applied to the
snapshot only and reverted (diff against a pristine copy is clean).

## Verdict

**Fix, then proceed.** The core widening is correct: right residual, right scale, p-value
inverts the interval, bands widened, and production sites set the flag only from
`stopping != "relative"`. Four majors remain. Some intervals reported under a rule bypass the
margin. A NaN p-value changes at default settings. The plan's relative-fit control cannot fail.
Four inheritance sites survive mutation. None of these touches the study design, so the design
review and queue run can go ahead once the fixes land. No study artefact has to change.

Counts: 0 blockers, 4 majors, 2 minors, 5 nits.

## Runs

- `test_rule_widened_interval.py`, `test_stopping_rule_report.py`, both design tests,
  `test_option_support.py`: 239 passed (20 s).
- `ruff check` and `ruff format --check`: clean. `python -m tests.prose`: no unjudged finding.
- Composition sweep under `scaled_var` (script `/tmp/claude-0/fix8-A-review/sweep.py`): every
  estimate carries `rule_widened=True`, and so does every `result.contrast`. Point kinds:
  arm-means, multi-arm, missing-outcome, clusters, weights, strata, one-step, shift, IPSI,
  IPSI-strata, MSM identity/logit/logit-strata, cross-fitted, cv-evaluation. LTMLE kinds:
  end-of-study (single and cross-fitted), survival, competing, MSM, long panel.
- Mutations (M1-M8) are listed under findings 3 and 4.

## Implementer decisions

1. **`plugin_interval` widened with `ci`: accepted.** `inference.md:149` states the contract
   that `plugin_interval` returns the numbers of `ci` on `"influence_curve"`. A plain diagnostic
   would report an interval without the guarantee. The plain interval stays reachable as
   `replace(e, rule_widened=False).ci`, and the `coverage_floor` docs name it. Consequence: the
   plan-4 control "relative fits: `ci == plugin_interval`" is now a tautology (finding 3).
2. **Property replications raised (point 16,400, LTMLE 6,800; primaries 3,200/2,800):
   accepted.** Plan 5.0 allows raising and never lowering. Treating cells on one law as perfectly
   correlated matches the pilot (r ≥ 0.998). The new budgets (about 4 and 13 CPU-h against the
   plan's 2 and 11) are not yet in the plan or TRACKER (nit 9).
3. **LN prediction at the pilot mean residual: accepted.** The design test still pins the worst
   case at the cap (0.817 at K·c_n = 1.053) and asserts plain > worst. It adds the prediction at
   the realized one-signed b (0.984), within 3 binomial SDs. That is a stronger check of the
   near-constant-b regime than the cap alone. The ceiling gate (< 0.92) is insensitive to the
   choice.

## Findings

### 1. (major) Intervals built outside `ParameterEstimate` are not widened under a rule

Some consumers build intervals from `psi`, `std_error` or a covariance directly. They never read
`residual_margin`, so their intervals under a declared rule are plain Wald intervals:

- `ProjectionCurve.predict(interval=True)` and `ProjectionCurve.band` (`effect_curves.py:575`,
  `:379`). **Verified**: a `ConditionalContrast` fit with `targeting="one_step",
  stopping="scaled_var"` at n = 2,000 (script `/tmp/claude-0/fix8-A-review/curve.py`) has
  coefficients flagged `rule_widened=True`, with `cate_projection[W]` at |r|/se = 0.112. Yet
  `effect_curve().predict(..., interval=True)` returns half-widths equal to z·se exactly
  (0.0412695 and 0.0553541).
- The working-model fitted means `lower`/`upper` (`msm.py:1704-1707`), computed from the
  coefficient covariance. By reading; the point MSM kinds run under a rule (sweep).
- `heterogeneity_test` (a joint Wald test on the projection coefficients), the
  omitted-variable-bound limits and robustness values (`sensitivity/omitted_variable.py:2689`,
  `:2797`, from `estimate.std_error` and a one-sided quantile), and bootstrap intervals and bands.
  By reading; not run.

Plan 2.1 says "Bands and the t reference widen the same way: each component's half-width gains
|r_n,j|". The docs go further. `user-guide/methods-learners.md:479` says "every interval of the
fit is widened". The summary note and `RESIDUAL_LINE` say "Each interval adds its own remainder".
`point-treatment-tmle.md` "The interval under a declared rule" lists the derived kinds as if
complete.

Remediation, per consumer: either widen it or refuse it under a declared rule, naming what is
missing (CLAUDE.md, refuse unsupported compositions). For a linear functional φ(v)'β, widen by
|φ(v)'s|, where s is the vector of coefficient scores (the mean of its own curve, as plan 2.1
derives). For the OVB limits, add |r_n| to each one-sided limit. Then reword the user-guide line
and the note so they claim only what is widened ("each Wald interval and band"). Add a witness
for each widened consumer, such as the effect-curve half-width minus z·se equal to |φ'(s)| > 0,
with a drop-the-margin mutation.

### 2. (major) A NaN statistic now reports p = 1.0 at default settings

`wald_statistic` (`inference/delta.py`) computes `distance = max(0.0, abs(z) - margin / std_error)`.
Python's `max(0.0, nan)` returns `0.0`, so a NaN statistic gives `2·sf(0) = 1.0`. Main
returned `nan`. Verified: `wald_statistic(nan, 0.0, 1.0)` and `wald_statistic(1.0, nan, 1.0)`
both return `(nan, 1.0)` on the branch, with `margin=0`. This changes output under the default
rule. A degenerate estimate, or a `wald_test(null=nan)`, now reports a confident-looking
p-value of 1 instead of "undefined". Rejection counts are unchanged, because `nan <= alpha` and
`1.0 <= alpha` are both false. The p-value column of frames changes, though.

Remediation: use `np.maximum(0.0, ...)`, which propagates NaN, or apply the margin only when
`margin > 0`. Add a unit test that a NaN value or null gives a NaN p-value with and without a
margin.

### 3. (major) The default-rule control cannot fail

`TestTheDefaultRule` (`tests/unit/test_rule_widened_interval.py`) asserts
`not estimate.rule_widened` and `estimate.ci == estimate.plugin_interval`. After decision 1,
both properties call `_wald_interval(widen=self.rule_widened)`, so the second assertion is
always true. The mutation test in the class (`rule_widened=True` at the TMLE site) only checks
the flag.

**M1**: `_residual_margin` returns `abs(self.score)` regardless of `widen`, so every relative
fit's interval leaks its roundoff residual. All 5 `TestTheDefaultRule` tests still pass. The
leak is caught elsewhere, by `test_inference.py:341` (a synthetic curve with a nonzero mean) and
by `test_a_t_reference_widens...`. So the suite catches it, but not through the control that the
plan and the evidence row (`evidence.md`, "every fit widened") describe.

Remediation: on the relative TMLE, DRTMLE, LTMLE and hazard fits, assert `residual_margin ==
0.0`. Also assert that `ci` equals `wald_ci(inference_value, std_error, alpha,
df=reference_df)`, mapped through the estimate's scale, exactly (`==`). The relative-fit score
is about 1e-10, not zero, so M1 then fails the test. Keep the flag assertion.

### 4. (major) Four inheritance sites survive mutation

Plan 3.2 says the field's default would let the direct constructions omit the flag, "so the
stratified route has its own exact test". Each of these mutations (flag forced `False`) leaves
`test_rule_widened_interval.py`, `test_stopping_rule_longitudinal.py`,
`test_stopping_rule_engines.py` and `test_stopping_rule_report.py` green (333 passed):

| | site | path that reaches it under a rule |
| --- | --- | --- |
| M4 | `median_estimates` (`inference/influence.py:1778`) | `repeats > 1`, point and LTMLE |
| M5 | `_average_over_folds` (`estimators/tmle.py:6534`) | `cv_evaluation=True` (the sweep's cv-evaluation kind runs under the rule) |
| M6 | `stratum_mixture` (`estimators/_strata.py:750`) | `cv_evaluation=True` with strata |
| M8 | `_msm_estimates` (`longitudinal/estimator.py:4333`) | LTMLE `msm=` |

The existing stratified test covers the in-sample stratum route (`tmle.py:6127`), not
`stratum_mixture`. M2 (band margin), M3 (p-value margin) and M7 (node-fluctuation flag in
`_rule_widened`) do fail the tests.

Remediation: one exact test per site, on the cheapest fit that reaches it: a `repeats=2` point
fit, a cv-evaluation fit with and without strata, and the `working_model` LTMLE fit. Each test
asserts `rule_widened` and `assert_widened`, with the per-site mutation as a control. Where the
residual is at roundoff (the MSM one is 5.6e-15 SE), use a one-step walk or `max_iter` small
enough for the witness |r|/se > 1e-4.

### 5. (minor) The stratum floor is read at a data-dependent bound, not the documented cap

`_rule_floor` returns the floor for any unit-weight single-column row and evaluates it at the
realized `rule_bound_se`. Its docstring says a stratum's arm mean has
`c = 1 / min(log n_u, 10)`, and so do `point-treatment-tmle.md` (output table: "a stratum's arm
mean ... the floor of the plain interval at its cap") and the `score.py` module docstring. On
the engines' strata fixture (n = 400, one-step, scaled_var), 1/log n = 0.1669. `att[V=·]` and
`atc[V=·]` read exactly that. `ey1[V=·]` and `ey0[V=·]` read 0.121-0.134, and their printed
floors are 0.932-0.934 instead of 0.927. `_rule_bound_se`'s own docstring already says
(declared difference D4) that on a stratified fit the thresholds come from the score columns,
"so the value is not c". The realized bound does bound |B| on every draw and converges, so the
floor is asymptotically valid at its limit. It is not the "fixed before the data are read" cap
the text promises, and the printed number is optimistic at finite n.

Remediation: either restrict `coverage_floor` to unstratified unit-weight columns, or evaluate
it at `1/min(log n_u, 10)` only where that is the cap. Otherwise, document that the stratum
floor uses the realized bound and why it is asymptotically valid. Fix the `_rule_floor`
docstring either way.

### 6. (minor) Docs wording in "The interval under a declared rule"

"The widened interval is conservative when the residual is small" misstates the point. The
widened interval is conservative by construction, and a small residual makes it cheap. Reword
to "costs little when the residual is small". The same sentence's bound ("at most c/z of
itself") holds only for an arm mean whose rule was met. Under `sample_size` with small units
the margin can exceed an SE, as `TestSampleSizeUnits` shows. The first paragraph after the
display formula has eight sentences; split it at "The p-value inverts" (paragraphs are at most
six sentences).

### 7. (nit) Test name

`test_the_pooled_predictive_rule_does_not_raise_it` asserts `max(3_200, pooled) == 16_400`, so
the rule does raise R. Rename it, for example `..._sets_the_replications`. The same applies to
the LTMLE design test if it uses the same name.

### 8. (nit) `_option_support` table text

The `stopping=` row's "why the evidence of the default does not cover it" now reads "the rule
leaves a score residual by design, which the interval adds to its half-width", which no longer
says why. Suggest: "... and no registered study measures the widened interval". The row goes
away with the registration, so this is optional.

### 9. (nit) Budget and hashes in the plans repo

Record the raised replications and budgets (point about 4 CPU-h, LTMLE about 13 CPU-h) in plan
5.1/5.2/5.9 or the declaration note before the queue brief. The progress entry names commits
9aaa30f/1b44239; the branch holds 8ccdd5b/4c313cd.

### 10. (nit) `ratio_estimates` has no caller

It gained a required `rule_widened` keyword, but nothing in `src/` calls it. Either delete it,
following CLAUDE.md (no compatibility), or leave it. No behaviour depends on it.

### 11. (nit) `to_dict` does not record the widening

`to_dict` and the frames publish the widened `ci_lower`/`ci_upper`, with no column saying they
include the margin. Consider a `rule_widened` key, emitted only when true, as `reference_df` is.

## Checks with no finding

- **Residual and scale.** `score` is the mean of the inference-scale curve. For a ratio it is
  the chain rule of the arm curves (log-scale residual); for a transform it is the slope times
  the reported curve. The margin is added inside `wald_ci` before `exp`/`inverse`. The
  RR/OR/log-contrast exact tests pass, and the reported-scale mutation fails the RR test. The
  logit band multiplies (z·se + |r|) by the range-logit slope (exact test). Bounded estimates
  have no logit `ci` on main, so the Fix-3 composition is correctly left to whichever PR lands
  second, through `_residual_margin`.
- **Sites.** All 17 `make_estimate` calls and the 4 direct constructions state the flag
  (AST scan of `src/`, `tests/`, `scripts/`: no call without it). Production flags come only
  from `self.stopping != "relative"` (TMLE) or from the hazard/fluctuation `stopping`
  (longitudinal). AdaptiveIPTW, dose-response, tilt, SNM and score-assessment pass `False` with
  a stated reason.
- **Default settings.** The margin is `0.0` when the flag is false. `x + 0.0` and
  `max(0, |z| - 0)` are bitwise unchanged for finite values (except the NaN case of finding 2),
  and bands add `0.0`. No registered study reads `coverage_bound`, which `score_check` emits
  only under a declared rule. `separable_effects_properties.py` gained only the keyword
  (result-neutral; module hashes ungated).
- **`rule_coverage_floor`.** 2Φ(z − c) − 1, floored at zero; 0.9325 at 0.1316. The docs table
  (0.9117, 0.9186, 0.9280, 0.9305, 0.9325, 0.9371) is reproduced by tests. The sharpness test
  integrates B = −c·sign(Z). NaN is returned for contrasts, `sample_size` and missed rules, and
  the contrast mutation fails.
- **Summary text.** The note, `RESIDUAL_LINE` and the score details state the residual and the
  widening, with no coverage number. The detail line prints the floor only where it is finite.
  `wald_coverage_bound` is gone with no alias.
- **Condition text.** The `stopping_conditions` refusal now says the interval adds the
  remainder and that no registered study measures it yet; `roadmap="X76"`. Deleting it waits
  for registration, as the progress note says.
- **Step bound and best iterate.** The key is untouched (PR 0) and no `T52`/`G55` row exists
  yet, so every rule fit, including `step_bound` and `iterate="best"`, stays experimental.
- **CLAUDE.md compatibility.** No migration, backfill or alias. An old pickle without the field
  takes the dataclass default.
- **Docstrings.** `rule_widened : bool` is under `Parameters`. `residual_margin : float` is
  under `Attributes` with no description. `wald_ci`/`wald_statistic` document `margin`, and
  `make_estimate` documents `rule_widened`. Ruff is clean.
- **Plan-4 exact tests present.** Widened `ci` for EY1, ATE, RR, OR, t reference, DRTMLE, hazard
  and end-of-study parameters; p-value inversion at five nulls; derived difference, log,
  ratio and `ratio_contrast` rr/or, plus in-sample strata; `sample_size` small-units test with
  |r|/se > 1; band identity and logit tests.

## Re-review (remediation 23a4da2, d58cccd, 3f5f7df; snapshot 3f5f7df)

**Verdict: queue both studies at 3f5f7df.** Every finding above is resolved. Two new nits, one
minor and one wording point, can land after the run: neither touches what the studies compute.
Counts: 0 blockers, 0 majors, 1 minor, 2 nits.

Runs: `test_rule_widened_interval`, `test_stopping_rule_report`, both design tests,
`test_stopping_rule_engines` and `test_stopping_rule_longitudinal` pass (440, 2 workers). The four
mutations below were run on the snapshot and reverted; a diff against the pristine copy is
clean.

### The original findings

| finding | status | evidence |
| --- | --- | --- |
| 1 consumers bypass the margin | resolved | effect-curve `predict` and band, MSM fitted means, `heterogeneity_test` and the OVB limits are widened, each with a witness (\|s\|/se > 1e-2) and a drop-the-margin mutation. Bootstrap is refused under a rule for TMLE and LTMLE (`check_rule_bootstrap` in `_validate_settings`). Note, `RESIDUAL_LINE`, user guide and technical pages say "each Wald interval and band" and name the refusal |
| 2 NaN p-value | resolved | `np.maximum`; `TestAnUndefinedStatistic` covers value, null and margin, with a builtin-`max` mutation |
| 3 vacuous default control | resolved | compares `ci` to the plain `wald_ci` exactly and asserts `residual_margin == 0`; the `abs(score)` mutation fails it |
| 4 inheritance sites | resolved | exact tests and mutations for `median_estimates`, `_average_over_folds`, `stratum_mixture` and `_msm_estimates`. The MSM residual is at roundoff, so that test checks the flag only. This is acceptable: the flag is what a mutation removes |
| 5 stratum floor | resolved | floor restricted to unstratified fits (`" | "` in the fluctuation names); docstrings and docs fixed. Mutation M-c (drop that clause) fails 2 report tests |
| 6 wording | resolved | "costs little", `sample_size` caveat added, paragraph split |
| nits 7, 8, 9, 11 | done | test renamed, `_option_support` text, budgets in the progress note, `to_dict` emits `rule_widened`/`residual_margin` when set |
| nit 10 | left | `ratio_estimates` is public in `cleverly.inference` and tested; fine |

### The new statistics

- **Effect curve, band and MSM fitted means: right residual.** The curve at v is φ(v)'β̂, with
  error φ'((P_n − P_0)D − s), so its residual is φ's. `residual_margin` takes
  φ·mean(influence columns), and those means are exactly the coefficients' `score`. The MSM
  margin is added on the link scale, where β and its curves live, before the inverse link. That
  is the same as how a coefficient's own interval works. The band adds it to critical·se at
  each grid point, which is valid jointly because the margin is deterministic given the data.
  M-b (drop the band margin) fails; M-d (|φ|·|s| in place of |φ's|) fails.
- **`heterogeneity_test`: valid and conservative, right reference.** Under the null β_0 = 0 for
  the tested terms, β̂ = ε − s + o_P(n^-1/2). In the Σ̂^{-1} norm the triangle inequality gives
  √T ≤ √T_ε + m with m = ‖s‖. The test rejects when (√T − m)_+^2 exceeds the reference
  quantile. That implies T_ε exceeds it, so the rejection probability is at most the level
  under the original chi-square or Hotelling law of T_ε. The reference is unchanged, which is
  correct because it describes T_ε. `np.clip` keeps NaN.
- **OVB limits: valid.** The bias term is a plug-in moment whose curve is centred, so only the
  estimate's curve carries a residual. Adding |mean(curve)| to the one-sided half-width keeps
  the one-sided level. On several draws, the largest draw's margin bounds the median point's
  residual. Robustness values solve through `_limit`, so they inherit the margin.
- **Bootstrap refusal: the right call.** Each refit stops with its own residual. The bootstrap
  law then mixes the residual's variability with the estimator's, and no source read here
  bounds it. CLAUDE.md asks for an explicit refusal over an unproven approximation, and the
  refusal names the Wald alternative.
- **Floor only for single-column unstratified fits: correct.** That is the only case where
  `rule_bound_se` equals the a priori cap 1/min(log n_u, 10), up to ddof.

### The `gating_findings` tests

They bite. I fed synthetic committed tables to `tools.gating_findings` with
`red_cells.frames` patched and the artefact made to exist (script
`/tmp/claude-0/fix8-A-rereview/gate.py`). Results:

- an all-green table returns `[]`;
- a red calibration positive with SE-ratio interval (0.85, 0.90) returns "red outside the
  finite-sample reading";
- a finite-sample red positive with no owner returns "no owner row";
- a red derived control and a red N positive each return "defect suspect";
- a red `cleverly` truth row returns a finding;
- a gating cell missing from the table returns a finding.

The point test's 28 and the LTMLE test's 15 gating cells match the declarations.

### The two studies are unchanged

The remediation touches the study code only in docstrings, the README, the `regenerate.py`
docstrings (the red-cell reading for truth rows and the L3 sentence) and the design tests. The
source changes affect consumers the studies never call: no bootstrap, no `to_dict`,
`score_check`, effect curve, MSM means or OVB in any `option_stopping` module (grep).
`np.maximum` is bitwise equal to the builtin `max` for finite values. The cell readings
(`replace(e, rule_widened=False).ci` and `ci`) go through code these commits did not change.

### New findings

R1. **(minor) The multi-term heterogeneity margin is unwitnessed.** The witness tests one term
(`Linear(["W1"])`), where m = |s|/se, so mutation M-a passes all 10 consumer tests. M-a replaces
s'Σ^{-1}s with Σ s_j²/Σ_jj, which ignores correlation. Add a two-term projection, such as
`Linear(["W1", "W2"])` with correlated coefficients, and check m against s'Σ^{-1}s computed from
`estimate_covariance`. Not study-relevant.

R2. **(nit) Wording of the red reading.** `gating_findings` labels a red N *positive* "a red
control or pair arm". A red W cell also fails the design test. The `regenerate.py` docstrings
now say "No red control, W cell or N cell takes an owner row", which is consistent, but they
should also say that such a red blocks registration until diagnosed. The W bullet still reads
as if it were only a witness red.
