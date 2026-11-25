# X109 PR B accuracy review, round 2

Worktree `/home/user/x109b`, branch `claude/x109-b`, HEAD `c4918f7a`. Scope:
`git diff fc44f11c HEAD`. That covers the remediation commit `c14741e2` (point-fit refusal of
the three over-time learners, screening docstrings, generic changed-default derivation, page
fixes) and the three persona commits `5a64f721`, `413dc0f3` and `c4918f7a`.

Checks I ran:

- `pytest` on `test_documentation_settings.py` plus nine suites that build fits with the
  over-time learners or test refusals (`test_contrast_conveniences`, `test_refusal_codes`,
  `test_planned_fits_parity`, `test_study_protocol`, `test_refusal_paths`,
  `test_learner_object_contract`, `test_atmle_refusals`, `test_vector_density_route`,
  `test_mtp_tuned_compositions`): 419 passed.
- `test_documentation_runtime.py -k settings`: 1 passed.
- `python -m tests.prose`: no new finding on either page. The one on methods-learners.md:620
  predates this PR and is accepted in the ledger.
- `render_for_reader_review.py docs/user-guide/settings.md`: PASS, **2494** main-path words of
  2500.
- A scratch script that runs the `silent_problems` logic on all 11 typed methods, not only
  `TMLEMethod`, and scratch checks of `estimator_kwargs` (results below).

## Verdict: fix then pass

The refusal and its test are correct, and they break no point route. Findings 1 to 7 of round 1
are resolved. Three sentences or cells written since `fc44f11c` are false against the code:

- The band paragraph says collaborative TMLE over time reports an interval for each estimate. It
  reports none (finding 1).
- The same paragraph says a fit with repeated splits reports no band. Under the default, that fit
  raises an error (finding 2).
- The new `stratify_by` cell describes fold balancing that no fit performs (finding 3).

The page is 6 words under its budget, and finding 1 to 3's fixes add words, so re-set the
budget (finding 11).

## Round 1 findings: status

| # | round-1 finding | status |
| --- | --- | --- |
| 1 | screening threshold and default | resolved on the page (settings.md:49-51, :58-62) and in the `ModelSpec` and `CorrelationScreener` docstrings, matching `screen_by_correlation` (`learners/screeners.py:76-101`: p-value below `threshold`; `floor = p` when `min_retain is None`). The code defect, where the default keeps every column, is deferred to its own fix row by design. The page says the default keeps every covariate. |
| 2 | point fit ignores three learners | resolved in code (`methods.py:1355-1361`, `_point_over_time_learners`) with a test and a mutation control. See "The refusal and its test" below. |
| 3 | scope "over time" for C-TMLE and DR-TMLE | resolved: docstrings say "an event outcome over time", methods-learners.md:23-26 says "fit only an event outcome with one treatment at the start", and settings.md:129 says "which fit only an event outcome". |
| 4 | band default sentence | reworded, but the new wording is still false in two places (findings 1 and 2). |
| 5 | `isotonic` direction | resolved (settings.md:107, "the risk curve ... from going down"). |
| 6 | `g_bounds="auto"` | resolved. settings.md:94 matches `resolve_g_bounds` (`utils/bounds.py:123-150`, symmetric `(l, 1-l)`), the exact-times `_floor` (`survival/engine.py:926-929`) and the trial route (`atmle_result.py:874`). |
| 7 | "oat" interval status | resolved (methods-learners.md:142-146; matches `per_arm_parametric_support`, `ctmle.py:893`). |
| 8 | learned-rule value | resolved (methods-learners.md:519-520). |
| 9 | DR condition | resolved (settings.md:178-179; methods-learners.md:12). |
| 10 | `nuisance_bound` | reworded. The intermediate half of the new wording is wrong (finding 5). |
| 11 | exact-times `tol=None` | sentence added. Its phrasing misstates the rule (finding 6). |
| 12 | `selection_estimand` over time | resolved (settings.md:169; `methods.py:1749-1751`). |
| 13 | hard-coded changed-default derivation | resolved: generic diff over every method at both translations (`expected_changes`). |
| 14 | mutation controls | resolved: wrong value, wrong place and dropped kind controls added, plus `_IgnoresCensoring`. |
| 15 | weak no-options check | not changed. Acceptable, as round 1 allowed. |
| 16 | counts in prose | "Four keywords differ" dropped. methods-learners.md:584-585 still says "lists all 18". The count is true today (18 `Targeting` fields) but no test gates it. Still a nit. |
| 17 | writing nits | resolved apart from the methods-learners.md:139 `"derivative"` cell ("adds one extra covariate per option"), which is unchanged. Still a nit. |

## The refusal and its test

- **Correct.** `TMLEMethod.estimator_kwargs(longitudinal=False)` raises
  `MethodConfigurationError(INVALID_DECLARATION)` when any of `pseudo_learner`,
  `censoring_learner` or `competing_learner` is set. Every point route inherits it:
  `CollaborativeTMLEMethod` (`methods.py:1783`), `DRTMLEMethod` (`:1940`) and
  `AdaptiveIPTWMethod` (`:2055`) call `super().estimator_kwargs()`. `AdaptiveTMLEMethod` already
  refuses the three through `ATMLE_FIELDS`. The exact-times route (`continuous_kwargs`) never
  calls the point translation, and it refuses the three through `_READ`.
- **No legitimate route breaks.** The non-longitudinal callers are `study.py:6144`, `:6298` (the
  score assessment and the targeting curve, built from `TMLEMethod().with_overrides(...)` on a
  point design), `:7210` (EP), `:7349` (`_point_engine`) and `atmle_result.py:854`. All of them
  are point designs, where the three learners have no node to fit. No `src/` code outside
  `longitudinal/` sets these learners on a method object. The grep hits in `sensitivity/`,
  `plotting/`, `assessment.py` and `validation/` are longitudinal estimator docstrings or read
  attributes of a fitted longitudinal estimator. The 419 targeted tests pass.
- **The test is not vacuous.** `silent_problems()` is empty on `TMLEMethod`. Without the
  production refusal it would report three point entries. `_IgnoresCensoring` drops
  `censoring_learner` before the translation runs, so the refusal never fires, and the check
  reports exactly that one entry. If the production refusal were removed, the control's
  exact-list assertion would also fail, because `pseudo_learner` and `competing_learner` would
  appear too.
- **Coverage.** The check runs on `TMLEMethod` only. I ran the same logic on all 11 typed
  methods. The only entries come from a sample value that equals a method's own resolution:
  `simultaneous=False` and `survival_model="hazard"` on C-TMLE and DR-TMLE over time,
  `n_folds=5` on `AdaptiveTMLEMethod`, and `enabled=False` on the three baselines. These are
  artifacts of the check, not silent settings. The other entries are construction-time refusals,
  which count as refusals. No action is needed. Optionally, parametrize over `METHODS` with a
  per-method sample.
- nit: the alternative "declare a longitudinal or TimeToEvent design" is half wrong, because
  `TimeToEvent(grid="continuous")` also refuses the three. Write "declare a longitudinal design
  or a `TimeToEvent` design on a grid of check times".

## Findings

### 1. major: collaborative TMLE over time reports no interval

Where: settings.md:128-131.

Text: "Collaborative TMLE and DR-TMLE over time, which fit only an event outcome, report an
interval for each estimate but no band".

Evidence: `SurvivalCTMLE` is the only longitudinal route for `CollaborativeTMLEMethod`
(`study.py:7642-7666`). Its docstring (`longitudinal/collaborative.py:1616-1618`) says "Every
estimate is a point: `std_error`, `ci` and `pvalue` raise, and `plugin_std_error` and
`plugin_interval` keep the hazard influence curve ... as a diagnostic". The module docstring
(`:46-49`) gives every estimate the `"working_mechanism_plugin"` status, and
technical-reference/inference.md:313 lists that status as "raise `CapabilityError`". DR-TMLE over
time (`SurvivalDRTMLE`, `drift.py`) does report a Wald interval. The `fc44f11c` wording
("pointwise intervals only") had the same error, and round 1 missed it. The persona commit made
it explicit.

Fix: "Over time, DR-TMLE reports an interval for each estimate but no band, and collaborative
TMLE reports no interval at all (only a diagnostic `plugin_interval`)." Amend key Q7 and the
claim-ledger row "band absent ..." to match.

### 2. major: under the default, a repeated fit raises an error rather than reporting no band

Where: settings.md:128 and :130.

Text: "With `simultaneous=None` a fit with several estimates adds the band where it can. ... a fit
with repeated outer splits ... report[s] no band".

Evidence: `None` translates to `True` (`TMLEMethod().estimator_kwargs()["simultaneous"]` is
`True`, at a point and over time). In `TMLE`, `if self.simultaneous and len(estimands) > 1 and
self.learned_rule is None:` calls `refuse_after_repeats(...)` (`estimators/tmle.py:3314-3328`). So
a point fit with `repeats > 1` and several estimates raises, with the alternative "Set
simultaneous=False, report one estimate, or fit one split" (`_REPEATED_BANDS_ALTERNATIVE`,
`:704`). It does not fit and drop the band. "Adds the band where it can" therefore suggests a
silent fallback that the code refuses. For the selecting C-TMLE strategies, "no band" is right
in effect: the fit runs, and the band accessor refuses (`ctmle.py:1945-1947`).

Fix, rewriting the paragraph with finding 1 and staying in budget:

> With `simultaneous=None` a fit with several estimates adds the band. Over time, DR-TMLE
> reports an interval for each estimate but no band, and collaborative TMLE reports no interval.
> The collaborative TMLE strategies that select a model report no band. A fit with repeated
> outer splits (`repeats` above 1) raises an error until you set `simultaneous=False`.
> [How every method reports uncertainty](../technical-reference/inference.md) states when each
> interval and band holds.

This also breaks up the run-on sentence at :129-131 (finding 12).

### 3. major: the `stratify_by` cell describes balancing that no fit performs

Where: settings.md:76.

Text: "folds balanced on the treatment (`"treatment"`) or also the outcome. Only an in-sample fit
(`cross_fit=False`) accepts a value other than `"none"`".

Evidence: the `CrossFitting.stratify_by` docstring (`methods.py:577-585`) says the other values
are "refused with `enabled=True`" and refused at every setting by selector C-TMLE, and that
"In-sample outcome-adaptive fits draw no such split and accept the unused declaration".
`TMLE._fold_strata` (`estimators/tmle.py:6921-6940`) says: "Every fit reaches this method with
`stratify_folds="none"` ... The remaining branches are therefore reachable only by replacing this
method". An in-sample fit returns `Folds.single(n)` before stratification is read (`:5680`). So
no fit balances folds. A reader who sets `cross_fit=False, stratify_folds="treatment"` gets no
balancing and no error. The cell's first clause says the opposite, and this is also an exception
to the intro's refusal sentence (finding 4). The `fc44f11c` cell ("the fold policy. Only
`"none"` is accepted when folds are drawn") was vague but not false.

Fix: "a fold-balancing policy no fit applies yet: a cross-fitted fit refuses any value but
`"none"`, and an in-sample fit (`cross_fit=False`) draws no folds, so it accepts the value and
ignores it".

### 4. minor: the intro refusal sentence holds per kind of fit, not per fit

Where: settings.md:29-30.

Text: "When you change a setting from its default, a fit that does not read it raises an error."

Evidence: the test enforces the sentence per kind (point, over time) and per field in
isolation, and there the sentence holds. But a fit can still ignore a setting its kind reads
when a companion setting turns it off. Three cases:

- `stratify_by` in sample (finding 3).
- `CrossFitting(enabled=False, n_folds=5)` translates to `n_folds=1` without error, on
  `TMLEMethod` and the baselines (checked).
- `Targeting(step_size=0.01)` under the default `algorithm="iterative"` constructs `TMLE` without
  error. The page's own cell says `step_size` is the step of `"one_step"`.

Fix: tie the sentence to the column. "When you change a setting from its default, a kind of fit
whose "used on" cell does not name it raises an error." Alternatively, keep it and add "A
setting that only matters with another one, such as `step_size` without `algorithm="one_step"`,
has no effect on its own."

### 5. minor: `nuisance_bound` intermediate gloss

Where: settings.md:96.

Text: "the smallest fitted chance of an observed outcome (and of an observed intermediate
variable)".

Evidence: the floor applies to the observation probabilities (outcome, and treatment when a
missing treatment is declared) and to `P(Z = z | A, W)`, the chance that the intermediate takes
the level the controlled direct effect fixes (`estimators/tmle.py:6346-6358`, then the
`missingness_bound` check at `:6364`). An intermediate variable is not "observed" or missing in
this sense.

Fix: "the smallest fitted chance the fit allows for an outcome (or a declared missing treatment)
being observed, and for the intermediate variable taking the level a controlled direct effect
holds fixed".

### 6. minor: exact-times `tol=None` rule is misphrased

Where: settings.md:266-267.

Text: "stops the correction once the mean of each score is within 1/(√n log n) of its standard
deviation".

Evidence: `ContinuousSurvivalTMLE` (`survival/engine.py:462-464`): "Stop when the largest
|P_n D*| / σ̂ is at or below `tol`. `None` uses 1/(√n log n)". "Within x of its standard
deviation" reads as |mean − σ| ≤ x.

Fix: "stops the correction once every score's mean, divided by its standard deviation, is at
most 1/(√n log n)".

### 7. nit: "Each round shrinks the score"

Where: settings.md:87-88.

Evidence: the `iterate` docstring (`methods.py:712-713`) says the walk can oscillate (for
example, under `step_search=False`), which is why `iterate="best"` exists. A round need not
shrink the score.

Fix: "The rounds drive the score, an average over the rows that measures the bias left, toward
zero." The gloss of the score is acceptable.

### 8. nit: DR-TMLE "extra" against "reduced" regressions

Where: settings.md:184-188.

Evidence: the `reduction` cell now glosses "the extra regressions". The next three rows and
`reduced_crossfit` still say "reduced regression", so a newcomer cannot tell that they are the
same thing. The `reduction` cell also no longer names its two values (`"univariate"`,
`"bivariate"`, `methods.py:1826`).

Fix: "the form of the reduced regressions, the extra regressions of the outcome and the treatment
on each other's fitted values (`"univariate"` or `"bivariate"`)".

### 9. nit: "`effect` is the question `study.identify(...)` returned"

Where: settings.md:22-23.

Evidence: `identify` returns an `IdentifiedEffect` (`study.py:502-504`), the object you call
`estimate` on, not the question itself. quickstart.md:116 shows `effect =
study.identify(ATE(reference=0))`.

Fix: "where `effect` is what `study.identify(...)` returns for your question".

### 10. nit: `IPWMethod` intro leaves out censoring weights

Where: settings.md:228.

Evidence: the `IPWMethod` docstring (`methods.py:2567-2578`) says it "reads the treatment and
censoring mechanisms". The intro is a simplification, not false.

Fix (optional): "weights each row by the inverse of its fitted chances of following the plan and
staying in follow-up".

### 11. Budget: re-set it, do not keep 2500

The page measures 2494 of 2500. Round 1 approved 2500 as about 2246 × 1.1. The growth since
then is glosses that the persona rounds asked for, and those are legitimate. A budget equal to
the measure leaves no room for the fixes above (findings 1 to 3 add about 15 to 25 words net), or
for the next field a group gains. The script's own comment says "the budget follows the number of
settings". Re-measure after the fixes, set `BUDGETS["settings"]` to about the new measure × 1.1
(about 2750), and record the reason in the comment and in key.md. Trimming back under 2500 would
mean cutting the newcomer glosses that the persona review requested, which is the wrong trade on
a lookup page whose table rows count as main path.

### 12. Writing (writing-for-readers.md)

The persona commits add no em dashes, boilerplate openers or page narration ("These two give the
same fit:" is acceptable). One tell remains: settings.md:128-131 is a run-on sentence joined by
"and ... and" with a dangling "report no band". Finding 2's rewrite removes it. The section
headings "Models and learners: `ModelSpec`" and the others are landmarks that name the object,
which is fine. The paragraph sentence counts are all at most six.

### 13. Answer key

- Q7: replace with "With `simultaneous=None`, DR-TMLE over time reports an interval for each
  estimate and no band, and collaborative TMLE over time reports no interval. The selecting
  collaborative TMLE strategies report no band. A repeated fit with several estimates raises an
  error until `simultaneous=False`. Other fits with several estimates add the band."
- Q6: add the in-sample `stratify_by` exception, or drop the claim that every unread setting
  raises (finding 4).
- Claim ledger: correct the row "band absent on repeated point fits ..." to "repeated point fits
  refuse the default band (`tmle.py:3314-3328`)". Add a row "C-TMLE over time reports no interval
  (`collaborative.py:1616`; inference.md:313)" and a row for `stratify_by` in sample
  (`methods.py:577-585`, `tmle.py:6921-6940`).
- Rounds: add this review.

## Re-review needs

Findings 1 to 3 fixed on the page, key Q7 and the ledger amended, and the budget re-set and
re-measured. Then rerun `test_documentation_settings.py`, `test_documentation_runtime.py -k
settings`, `python -m tests.prose` (update the ledger if line numbers move) and `nox -s docs`.
Findings 4 to 10 are cheap and should go in the same commit.
