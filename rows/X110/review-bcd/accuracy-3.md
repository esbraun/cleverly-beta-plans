# X110 (b)(c)(d) accuracy review, round 3

Reviewed: cleverly-tmle `6e53f20a9` (branch `claude/project-thread-p970c8`), the round-2 fix commit
`git diff ff32b0ca0..6e53f20a9`, against `accuracy-2.md`, `response-2.md`, the persona-2 reports and
`key.md`. Runs used a scratch worktree `/tmp/claude-0/acc3/wt` at `6e53f20a9` (removed after the
review) with `PYTHONPATH=<wt>/src /home/user/cleverly-tmle/.venv/bin/python`. Scripts and full
output are in `/tmp/claude-0/acc3/scripts/`: `qs.py` (quickstart summary, full summary, bootstrap
live and after `load()`, default `assess()`), `full.py` (the flagged `assess()`), `sens.py`,
`ref.py` (refutation fit, default report, placebo at 200 refits, bootstrap stability), `me.py`
(measurement error against bootstrap stability), `bs.py`, `tc.py`, each with a `.out`.

**Verdict: fix then merge.** Every `accuracy-2.md` finding is fixed. The new example outputs match
real output to the digit, and the bootstrap fence runs as shown on a live and on a loaded result.
Two new problems are material: the assessment page's report fence prints its first twelve lines a
second time, and the new gloss of the bound's weight term says it is right if either model is right,
which is false (the term reads only the treatment model). The minors are a placebo number taken from
a private run, a measurement-error drift that resampling alone explains, an unconditional
bootstrap-spread claim that the page's own output contradicts, one attribute path that raises, and
a yardstick applied to the wrong scale.

Counts: **0 blockers, 2 majors, 5 minors, 3 nits.**

## Checks that passed, run at `6e53f20a9`

- `pytest tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py -n 4`: 5483
  passed. `pytest tests/unit/test_documentation_runtime.py -k "results-assessment or assessment or
  sensitivity or refutation"`: 4 passed (the longitudinal balance fence raises
  `SparseInfluenceWarning`, as the page now says only fits over time do).
- Dropdowns: one colon fence on the four pages, `sensitivity.md:362-370`, closed on its own `:::`
  line. It holds only the plug-in bias order, the correction, the smooth-mechanism condition and
  the standard-error source. No `<details>`. No main-path explanation is in a dropdown; the
  material moved to Go deeper this round (interval cases, calibration slope, bootstrap stability,
  the `nu2_estimator` paragraph) is reference detail, and each main path keeps a one-sentence
  summary with a link.
- Headings and links. Removed anchors: `assessment.md#cost-classes-by-fit`, `#rows-that-did-not-run`,
  `#the-outcome-and-treatment-model-report`, `#weight-load-per-score-equation`,
  `#what-runs-by-default-and-what-needs-a-flag`; `sensitivity.md#e-value`,
  `#how-strong-would-a-missing-confounder-have-to-be`, `#sensitivity-rows-in-the-combined-report`;
  `refutation.md#all-three-readings-on-a-yes-or-no-outcome`,
  `#check-for-hidden-bias-with-a-control-outcome`, `#check-stability-on-bootstrap-samples`,
  `#count-the-refits-first`, `#which-outcome-to-declare`. A grep over `docs` (notebooks included),
  `README.md`, `src` and `tests` finds no reference to any of them (the one `#e-value` hit is
  `validation-methods.md`'s own heading). Every in-page anchor on the four pages resolves.
- Example outputs re-run against the page text:

  | page | fence | result |
  | --- | --- | --- |
  | results-assessment | quickstart summary with note [1] | matches, note included |
  | results-assessment | `summary(detail="full")` | Settings: "limited to [0.01471, 0.9853] ...; no row reached a limit", as the page says |
  | results-assessment | bootstrap, `result.identified_effect.estimate(result.method, alpha=0.1, n_bootstrap=20)` | runs; 90% CI [1.437, 1.589], bootstrap SE 0.036, percentile [1.472, 1.583], note [2] all match. After `save()`/`load()` the same call gives the same estimate and bootstrap. Label `experimental`, reason "Row T01.continuous licenses no bootstrap interval" |
  | assessment | default `assess()` | every line matches up to note [2]; the fence then repeats twelve lines (finding 1) |
  | assessment | flagged `assess()` with `discharge_risk`, `prior_utilization` | `Checks run: 13`, `Not run: 3`; the four rows shown match; 7.6 s |
  | sensitivity | `effect 1.463, 95% CI [1.338, 1.588]`; `run_all()` | match; the shortened report keeps the rows it shows verbatim |
  | refutation | default `refute()` | every number matches, including 0.660 and 0.073 |
  | refutation | bootstrap stability | `1.26  0.11  SD about 0.1107`, shift -0.025 match; SE 0.1287 ("0.13") |
  | refutation | measurement error | `1.27  0.11  moves from 1.2864` matches; fit CI (1.0325, 1.5443) ("1.03 to 1.54") |
- New readings and yardsticks traced:
  - 95% interval in plain words (`results-assessment.md:44-46`): repeated-sampling statement, with
    the large-sample condition. Correct.
  - Coverage (`results-assessment.md:84-86`, `refutation.md:6-7`), band ("the band of several
    estimates described below"), derived value ("a value computed from other estimates, such as a
    ratio"), TMLE (all four pages, with the accuracy-2 condition), one-sided limits
    (`sensitivity.md:132-133`), `DRTMLE` ("aims to stay valid when one of the two models is
    wrong"): correct. The marginal bound's "doubly robust" at `gamma=1` (`sensitivity.md:389-390`)
    is correct: the owner gives the cross-fitted AIPW estimate (`validation-methods.md`, marginal
    bounds table). The doubly robust gloss of $\nu^2$ is not (finding 2).
  - `cf_d` at 0.05 makes the average squared weight "about 5% larger (1 / (1 - 0.05) times)":
    `cf_d` stands for $1 - R^2_{\alpha\sim\alpha_s}$ (`validation-methods.md:1253`), so
    $\nu^2/\nu_s^2 = 1/(1-c_D) = 1.053$. Correct.
  - Gamma, robustness value and E-value (`sensitivity.md:23-29`): three scales (shares, risk ratios,
    odds of treatment), not converted into one another. Correct; no conversion exists in code.
  - Placebo `mean std. error / refit SD`: "no p-value or cutoff" matches the printed `-`. The 200-refit
    claim is finding 3.
  - Noise column against "about four standard errors": $2 \times 1.96 = 3.92$, arithmetic on the
    interval, and the page states "Neither has a fixed cutoff". Accept.
  - Measurement-error yardstick (the fit's interval 1.03 to 1.54): correct numbers; the attribution
    of the drift is finding 4.
  - Influence: `flag` column at 0.125, warning only on fits over time; accuracy-2 text, correct.
  - Balance 0.1: "the threshold the summary holds against"; correct.
  - "`cross_fit=False` ... as a continuous outcome with no fixed range requires" (sensitivity,
    refutation): a cross-fitted fit of the page's data raises `CapabilityError` ("a cross-fitted fit
    of a continuous outcome ... needs a declared q_bounds", `sens.out`). The flexible-model warning
    (`results-assessment.md:63-64`) is the `in_sample_flexible` note, `_point_summary.py:684-694`.
  - `GaussianAdjustmentOutcome` default noise SD 1 and `GaussianNoise(standard_deviation=...)`:
    signatures confirm. `result.method.targeting.q_bounds` is `None` on the page's fit.
  - "Before you report a result, run at least the refutation tests and the covariate benchmark"
    (`assessment.md:175`) repeats the quickstart (`quickstart.md:222-223`). Accept.

## Round-2 findings

| # | status | where |
| --- | --- | --- |
| 1 major | fixed; "when you have not declared it" for "without the design saying so" is accurate | `refutation.md:5-9` |
| 2 | fixed on all pages that carry the gloss | `results-assessment.md:55-58`, `assessment.md:5-7` |
| 3 | fixed | `assessment.md:267-269` |
| 4 | fixed; the fence ends with the real note and the notes paragraph reads it | `results-assessment.md:33-38, 73-74` |
| 5 | fixed | `results-assessment.md:461-463` |
| 6 | fixed; the full report is shown, so the "does not apply" rows are visible | `assessment.md:129-131` |
| 7 | fixed | `sensitivity.md:171-173` |
| 8 | fixed | `refutation.md:427-429` (moved under Go deeper) |
| 9 | fixed: the fence now bootstraps the quickstart result and shows `experimental` with note 2. The label attribute path is finding 6 | `results-assessment.md:137-172` |
| 10 | fixed, both clauses restored | `assessment.md:598, 617` |
| 11 | fixed | `results-assessment.md:448` |
| 12 | fixed | `sensitivity.md:96` |
| 13 | fixed | `refutation.md:328` |
| 14 | fixed | `assessment.md:300-302` |

## Findings

### 1. Major: the default report fence prints its first twelve lines twice

Page: `assessment.md:97-108`.

Quoted text: after note [2] ("... and report.report(name) the full report of one check."), the fence
continues with a second "Assessment of the fit" header, the `Result:` and `Checks run:` lines, and the
`overlap` and `outcome and treatment models` rows.

What is wrong. The real output ends at note [2] (`qs.out`, "=== ASSESS"). Lines 97-108 are a pasted
copy of lines 34-45. A reader comparing with their own run sees a report the package never prints,
and one who trusts the page reads the call as printing the report twice. The page's reading ("the
header is the summary", `:111-114`) then has two headers to point at.

Evidence: `/tmp/claude-0/acc3/scripts/qs.out`; the runtime test does not compare text, so it passes.

Replacement: delete lines 97-108, so the fence closes after note [2].

### 2. Major: the weight term's estimator is not right "if either model is right"

Pages: `sensitivity.md:326-330` and `assessment.md:453-455`.

Quoted text: "The default estimator of it is doubly robust in a narrow sense: it stays close to the
truth if either the outcome model or the treatment model is close, so small errors in the fitted
treatment model move it only slightly" (sensitivity); "the doubly robust estimate of $\nu^2$, the
average squared weight, which stays on target if either model is right" (assessment).

What is wrong. Both clauses are new in this commit (`ff32b0ca0` read only "small errors in the fitted
treatment model move it only slightly", which is right). $\nu^2$ is the second moment of the Riesz
representer, and its estimate $E[2m(\hat\alpha) - \hat\alpha^2]$ reads only the treatment model; no
outcome model enters it. The owner: "The estimate of $\nu^2$ reads the fitted treatment mechanism, so
it needs a consistent assignment model. On a wrong model, the doubly robust estimate of $\nu^2$ falls
below $\nu_0^2$ by $\lVert\hat\alpha - \alpha_0\rVert^2$. The bounds then read too narrow"
(`validation-methods.md:852-855`; also `:871`, `:915`). "Doubly robust in a narrow sense" means the
error is second order in the treatment model's error. A right outcome model does not rescue a wrong
treatment model, which is exactly the case the page's next sentence warns about, so the gloss
contradicts the condition beside it.

Replacement (sensitivity): "The default estimator of it is doubly robust in a narrow sense: its error
is second order in the treatment model's error, so small errors in the fitted treatment model move it
only slightly, and its one-sided limits hold for any treatment learner (the model you pass as
`treatment_learner`). It reads only the treatment model, so it still needs one that is right in large
samples; a wrong one makes the term too small and the bounds too narrow ([omitted-variable
bounds](...))."

Replacement (assessment): "(the estimate of $\nu^2$, the average squared weight, built from the
treatment model)".

### 3. Minor: the 200-refit placebo number comes from a run the page does not show

Page: `refutation.md:105-107`.

Quoted text: "rerun with more (`n_replicates=200`) before you read a low value, which on this fit
brings it close to 1."

What is wrong. The response cites `plac.py`, an author run. The claim reproduces: with
`tests=("placebo",), n_replicates=200` the ratio reads 0.932 at `random_state=21`, 0.995 at 5 and
0.976 at 9 (`ref.out`). But the page gives neither the call nor the output, so a reader cannot check
it, and `refute(random_state=21, n_replicates=200)` as the sentence implies runs all three tests at
200 refits (600 fits).

Replacement: "rerun the placebo with more refits before you read a low value:
`ate_result.diagnostics.refute(tests=("placebo",), n_replicates=200, random_state=21)` reads 0.93 on
this fit."

### 4. Minor: the measurement-error drift is resampling, not the declared noise

Page: `refutation.md:294-297`.

Quoted text: "Noise with a standard deviation of 0.1 times each covariate's own moves the mean of the
40 refits from 1.29 to 1.27. Error in a covariate weakens the adjustment for it, so the estimate
drifts toward the one you would get without adjusting for it".

What is wrong. Each draw also resamples the rows, and resampling alone moves the mean. The page's own
`bootstrap_stability` run, at the same seed and draw count, averages 1.2616 with no noise; the
measurement-error draws average 1.2653. The two sets of draws correlate at 0.990, so they share the
resamples, and the noise moved the mean by +0.004, away from the drift the sentence explains
(`me.out`). The mechanism sentence is the report's note and is true in general; attached to this
drift it misreads the output.

Replacement: "The 40 refits average 1.27 against the fit's 1.29. Part of any drift comes from
resampling alone: `bootstrap_stability` with the same seed and draw count averages 1.26, so on this
fit the declared noise moved the estimate by less than 0.01. Error in a covariate weakens the
adjustment for it, so a larger error moves the estimate toward the one you would get without
adjusting for it, and the report gives no pass or fail."

### 5. Minor: "the spread tends to exceed the standard error" omits its condition, and the example shows the opposite

Page: `refutation.md:429-431`.

Quoted text: "The spread tends to exceed the standard error, because each resample trains on fewer
distinct people, so the note under the report points to `subset`".

What is wrong. The report's note gives the reason for copy-fold resampling of a cross-fitted
estimator ("No result covers a refit bootstrap of a cross-fitted estimator", `refute.py:4024-4030`).
The page's fit is in sample (`cross_fit=False`), and its spread, 0.11, is below its standard error,
0.13, two lines above. A reader is told to expect the opposite of what the page shows. Also, the
`expected` column's "SD about 0.1107" is the observed spread restated (`refute.py:4004`,
`expectation=f"spread {spread}"`), so the page's general rule "compare each `mean` (or `SD`) with the
`expected` column" (`:100`) does not apply to this row.

Replacement: "On a cross-fitted fit the spread tends to exceed the standard error, because each copy
keeps its fold and each resample trains on fewer distinct people; here, on a fit without folds, it
is 0.11 against 0.13. The `expected` column repeats the spread and is not a reference. The note under
the report points to `subset` as the calibrated check of the standard error."

### 6. Minor: `result["ate"].bootstrap.support` raises on the page's `result`

Page: `results-assessment.md:166`.

Quoted text: "The bootstrap interval carries its own label, in `result["ate"].bootstrap.support`."

What is wrong. On the page, `result` is the fit without a bootstrap; the bootstrapped result is
`bootstrapped`. `result["ate"].bootstrap` is `None`, so the path raises `AttributeError: 'NoneType'
object has no attribute 'support'` (`bs.py`). `ff32b0ca0` wrote the generic `estimate.bootstrap.support`.

Replacement: "in `bootstrapped["ate"].bootstrap.support`".

### 7. Minor: the covariate benchmark is a yardstick for the robustness value, not the E-value

Page: `assessment.md:154-156`.

Quoted text: "Neither number has a fixed cutoff for "robust enough". The yardstick the package gives is
a covariate you did record: the covariate benchmark asks what a missing confounder as strong as that
covariate could do".

What is wrong. The benchmark returns `cf_y` and `cf_d`, shares on the scale of the robustness value
(`validation-methods.md:1247-1253`). It gives no risk ratio, and `sensitivity.md:23-26` says the
package does not convert the scales. Read with "Neither number", the sentence tells the reader to set
the E-value against the benchmark, which cannot be done. `sensitivity.md:199-200` gives the right
E-value advice.

Replacement: "Neither number has a fixed cutoff for "robust enough". For the strengths and the
robustness value, the package's yardstick is a covariate you did record: the covariate benchmark asks
what a missing confounder as strong as that covariate could do. The E-value has no such yardstick in
the package; judge it against how strongly your recorded covariates relate to the treatment and the
outcome. [Sensitivity analysis](sensitivity.md) shows both."

### 8. Nit: "lowers the outcome by 0.5 per standard deviation of it"

Page: `assessment.md:197-198`. "It" reads as the outcome, which gives 0.5 outcome standard deviations.
The code subtracts $k_Y U$ with $U$ standard normal, in the outcome's own units
(`simulated_confounding.py:1420-1423`; owner `validation-methods.md:1624-1625`, $Y' = Y - k_Y U$).
Replacement: "on a continuous outcome a strength of 0.5 lowers the outcome by 0.5, in its own units,
for each standard deviation of the made-up confounder." Out of scope, for the owner: the row at
`validation-methods.md:1641` ("$k_Y$ is no longer in outcome SD units"), which
`sensitivity.md:564` borrows, implies that the default law is in SD units, which the code does not do.

### 9. Nit: the weight-cap summary's `capped` column was dropped without a reason

Page: `assessment.md:251-253`. `ff32b0ca0` said `stability.summary()` shows "each estimate's change
from the fitted one and the share of units each cap changed". The second half is gone, and the
printed table has the column (`tc.out`: `capped`, note [2] "the share of units whose probability the
limits replaced at that cap"). Restore: "to see each estimate's change from the fitted one and the
share of rows each cap changed".

### 10. Nit: ragged and over-long source lines

Several edits left lines over 100 characters or broken mid-paragraph (`assessment.md:133, 198, 218,
313, 343, 414, 423, 598, 617`; `sensitivity.md:34-37, 137-138, 311-312, 418, 441, 541`;
`refutation.md:106, 382, 400, 428`). The built page is unaffected. Reflow the paragraphs.

## Claim ledger result

`key.md` now has a round-3 section with the moves. Every claim the response lists as moved was found
at its new place or on the linked owner: the replay refusal examples and slot codes at
`scope-and-refusals.md:552-553, 613`, the guarded DR-TMLE curve and its reduction refusals at
`validation-methods.md:218-229`, the calibration paragraphs, cost classes, deferral record, bias-only
rule, `passed`/`bool`, `seed_spread` and bootstrap stability under Go deeper. The two accuracy-2
losses are restored. One small claim was lost without a reason (finding 9). The full summary's "Study
description" section is no longer named (`results-assessment.md:77-79`); accept, since it is not a
scientific claim. Simplifications that change truth: finding 2 (and finding 7, a misapplied
yardstick).

## Quiz answers (for persona round 3)

`key.md` "Round 3" gives the lines. Three answers change: page 1 Q5 (the bootstrap fence needs no
`study` or learners), assessment Q6 (adds "that either number has a fixed cutoff"), and refutation Q5
(adds `effect` and `noise=`). The refutation Q6 change from round 2 is now in force. A persona that
reads the assessment report as printing twice is reading finding 1 and should not be marked down.
