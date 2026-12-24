**Verdict: merge after fixes.** (F1 changes the shipped number on some fits, so its fix needs a short re-read, not a full review.)

Counts: 0 blocker, 4 major, 4 minor, 1 nit. Reviewed `b10cc1be...9ea54c4b` of cleverly-tmle against plan.md rev 5, Part A only.

# X326 Part A: implementation review

## Verified, no finding

- Theory to code: the sign of c and r at both ends, outer q and inner q_in, the cut at 1 only, the margin outside the root, the t quantile, the leverage factor on all three errors, the clamp after the rule.
- The three errors come from one quadratic variance operator, so r is a correlation on one split, also for a fold-evaluated learned rule and for the mean curve of a repeated one (read, and mutated below).
- Several splits: the end, own and bias parts each take the median rule, and the half-width is added to the median end.
- Root finder: on one split the distance of the limit is convex in the strength and starts below the null, so the root is unique. The bracket loop stops, except as in F2. Strengths from 1e-8 to 1e-40 give the estimate's own limit with no cancellation.
- Withheld status, traced with a forced `out_of_range_plugin` on `ey1`: the identity path is taken (.3462, .9733 against .3451, .9723 for the joined rule). No test holds it, see F4.
- Pattern search in `src`: the only reads of an interval scale at a moved end are `_clamped_limit` (`omitted_variable.py:3896`) and `marginal.py:1637`. The marginal end is itself a mean and rightly keeps the logit. `plotting/_diagnostics.py:1394` maps an estimate's own interval, not a bound. No other place in `src` rebuilds an omitted-variable limit.
- Scope: nothing of Part B is in the diff. `ruff check`, `ruff format --check` and mypy on `_limits.py` pass.
- Tests: 571 passed and 1 xfailed over the six core modules, the three harness design modules and `test_asymmetric_audit.py`. The fast suite was not run.

Mutations, each in a scratch copy:

| mutation | result |
| --- | --- |
| own error of a learned rule by the centred operator | caught |
| bias error of a learned rule by the centred operator | caught |
| bias from the point scale, not the limit scale | caught |
| leverage factor dropped from the bias error | caught |
| old rule put back in `end_interval`, and in `end_reading` | caught, both |
| withheld guard removed in `_clamped_limit` | **survives** (F4) |
| inner side reads the outer rule in `end_interval`, and in `end_reading` | **survives**, both (F3) |
| inflated factor dropped for a moved mean in `end_reading` | **survives** (F3) |
| `_moved_entry` always raises | **survives** (F5) |

## Findings

### F1, major. The log interval explodes when nu^2 is poorly estimated

`src/cleverly/sensitivity/_limits.py:130`. q = b (exp(z k) - 1), with k the relative standard error of the bias term. k does not depend on the strength, so a doubly robust nu^2 near zero gives a huge limit at *any* strength.

A real fit does this: n = 150, 4 covariates, 5 folds, unpenalized logistic nuisances, seed 180, `ey0`, default strengths (.03, .03). The estimate is .350, nu^2 is .22 and k is 3.6.

| lower limit | value |
| --- | ---: |
| normal | .196 |
| old rule | .202 |
| shipped now | **-9.40** |

`robustness_value_ci` is .0009. In 799 bounds of that law the three largest k were 3.6, 1.9 and 1.8. All three estimates read `experimental`, but the limits print. The O(1/n) argument of plan section 2 needs a small k, and the four laws that chose the rule never test a large one. No doc states the condition.

Smallest fix: choose and pin the behavior at large k. Either bound the log interval's use (for example the symmetric distance z S se_b past a stated k), or keep the rule and state in the `moved_mean_half_width` docstring and `inference.md` that a poorly estimated nu^2 makes the limit very wide. Add a test at k = 3.6. The first option changes the plan's rule, so it is a decision for the row's owner.

### F2, minor. `OverflowError` between "very wide" and "infinite"

`_limits.py:136`. `moved` is a Python float, so `(moved - correlation * own) ** 2` raises `OverflowError` once |moved| passes about 1e154. With b = .001 at level .95 it raises at k = 220, 300 and 430, and returns `inf` from k = 432. The test of the infinite case (`test_moved_mean_limits.py`, k = 10,000) jumps over that band. `omitted_variable_bounds` and the robustness value would both crash. I reached it with constructed parts only, not with a fit: it needs nu^2 far below its own error.

Smallest fix: write the root with `math.hypot` when r >= -1, or square `np.float64` values under the same `errstate`. Add k = 300 to the test. A fix of F1 that caps q removes this too.

### F3, major. Nothing checks the inner side or the inflated control in the harnesses

`tests/studies/ovb_limit_coverage.py:326` (`end_interval`) and `tests/studies/_learned_rule_ovb_limits_law.py:1028` (`half_widths`). The harness gate compares the outer limit with the reported one, and the package never reports an inner limit. With `side=end` for both sides, all three design modules pass, and so does `test_learned_rule_ovb_limits_registry.py` or `test_x26_crossfit_bias_reading.py`. Dropping `factor` for a moved mean passes the two design modules that use it. The learned-rule study and study D's primary phase gate the *two-sided* coverage of this interval, and the running probe reads it, so a wrong inner side would pass or fail a gate for the wrong reason. The code is right today, by reading.

Smallest fix: one test per harness function, on one draw with a binary mean (O1 `ey1`, S1 `value`). It compares both distances with `by_hand`'s outer and inner values, and the inflated distances with 1.5 times them.

### F4, major. No test holds the withheld-status path

`src/cleverly/sensitivity/omitted_variable.py:3919`. Removing `estimate.inference not in UNREPORTED_INTERVAL_STATUSES` passes 383 tests in six modules. `test_inference_status_reach.py`, which forces each withheld status, bounds `ate` only, so it cannot reach this branch (by reading). Plan section 3 item 2 requires that such an estimate keep its diagnostic path.

Smallest fix: in `test_moved_mean_limits.py`, replace the status of a fitted `ey1`, call `_limit` at a nonzero strength, and expect end -/+ z se. Assert that the joined rule differs.

### F5, minor. The recorder change needs a test

`tests/studies/evidence/asymmetric_refit.py:248` and `:352`. `logged_moved` swallows every exception, so a broken `_moved_entry` silently logs nothing and the row reads `own`, which is what the recorder's version 2 was made to stop. With `_moved_entry` raising, all 44 tests of `test_asymmetric_audit.py` pass. `range_logit` is not in `NEW_SCALES`, so no committed verdict moves today.

Smallest fix: extend `test_the_recorder_reads_an_omitted_variable_bound_at_the_row_alpha` with `ey1`, and check the matched entry's scale and both shipped limits at the row alpha. `_moved_entry` also records no degrees of freedom where `_bound_entry` does, so record the reference's or say why not.

### F6, major. A page explains the defect as a finite-sample effect

`docs/technical-reference/method-evidence/ovb-limit-default-level.md:450-462`. It says that the range-logit limits "keep inside [0, 1]", that this costs four upper ends .6 to .9 points, and that "None of the three is a coding defect." The first is false of the shipped package now, and the last contradicts this change, which repairs exactly that loss. The pending page note must also correct these sentences and not only sit above them.

Smallest fix: say that the committed run read the old rule, that X326 replaced it, and drop the range-logit item from "none is a coding defect".

### F7, minor. Other text that still states the old rule

- `docs/technical-reference/validation-methods.md:1507`: the repeated-split table extends the median edge "by the estimate's interval rule at the standard error". A binary mean now needs the median rule of its three parts.
- `docs/technical-reference/method-evidence/ovb-limit-coverage.md:18`: "The limits now read the estimate's own interval rule (MOVER, range-logit or identity, by parameter)."
- `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:14` and `:107`: "range logit for a bounded mean", and the inflated control "with the reported interval rule at that SE". For a mean the control is now 1.5 times both distances.
- `tests/studies/_learned_rule_ovb_limits_law.py:163` and `:916-920`: the same two statements, in the comment on `INFLATED_SE_FACTOR` and in the `EndReading` docstring.
- `omitted_variable_bounds` (`omitted_variable.py:3568`) and `SensitivityBounds.ci_lower` (`:3090`): plan section 3 item 3 asks the first to state the new rule, and the diff does not touch it. A user is not told in the API docs that the limit of a probability can leave [0, 1].

Smallest fix: one sentence in each place.

### F8, minor. A new sentence is too broad

`docs/technical-reference/validation-methods.md:1366-1368`: the limits "follow the interval rule of the estimate, so at zero strength they reduce to the reported interval", "for every target". The `_bound_std_error` docstring names an exception: a fold-evaluated estimate without a learned rule reads the centred variance. The level must also be 1 - alpha/2, and a withheld interval has nothing to reduce to.

Smallest fix: add "at the matching level" and name the fold-evaluated exception.

### F9, nit. A docstring promises more than its test

`tests/unit/test_x326_moved_mean_limits_reading.py`, module docstring: "Each test rebuilds a number ... or refits a committed draw, so neither the page nor the shipped rule can drift". `test_a_committed_draw_gives_the_columns_of_the_reading` checks the column names and the exact mean, not a reading. The page's table is not read either: the test pins its own copy of the numbers. Narrow the sentence.

## Remediation

Every finding is adopted; none is rejected. Code at cleverly-tmle `565c5fc2` unless a line says otherwise.

| finding | fix |
| --- | --- |
| F1 | Past a relative error z k of 1 the exponential continues along its tangent (`_log_scale_distance`), so q stays below e times the symmetric distance. Plan rev 6, section 2 records it. A test pins the seed-180 kind of case and the bound |
| F2 | Gone with F1: no exponential of a large argument is formed. The test covers the band that raised |
| F3 | One two-sided test for each harness function, against hand-made outer and inner values, and the inflated distances |
| F4 | A test replaces the status of a fitted `ey1` and expects the diagnostic limits |
| F5 | The recorder test reads `ey1`, its scale and both limits at the row level; the entry records the degrees of freedom |
| F6 | The page names the old rule as a defect that X326 repaired |
| F7, F8, F9 | The sentences are corrected in each place named |
