# X113 plan, rev 2: conditional effects and trials with external data (user guide)

Base: cleverly-tmle `origin/main` `1e98b68c4` (merge of #788). PR 1 changes the conditional-effects
page, five messages, docstrings or figure notes in `src/` with their tests, and the X124 roadmap
entry. PR 2 changes the trial page only. No study or prelude changes. Rev 2 answers the plan
review (section 7). The scope's 19 findings come from `reviews/ug-effects.md`, written at `d30703e`.
Line numbers below are the pages at `1e98b68c4`. The conditional-effects page has moved about 15
lines since the review.

Pages: `docs/user-guide/conditional-effects.md` ("CE", 403 lines, 3,238 prose words outside fences
and dropdowns, no Go deeper) and `docs/user-guide/trial-with-external-data.md` ("TR", 192 lines,
1,385 words). Reader: the data scientist of `docs/development/writing-for-readers.md`.

## 0. Findings re-checked on current main

### How they were checked

Each page's fences ran with its prelude (`_CONDITIONAL`, `_TRIAL` in
`tests/unit/test_documentation_runtime.py:240-292`), with variants. Learners were
`LogisticRegression(max_iter=1000)` (CE), and `LinearRegression` plus `LogisticRegression` (TR).
`outcome_by_arm=True` and `random_state=0` were used throughout, as the page does. The scripts are
in the session scratchpad (`ce1.py` to `ce9.py`, `tr1.py` to `tr4.py`) and are not committed. The
page tests pass at base:
`test_every_nonsemantic_example_runs[...conditional-effects.md]` and `[...trial-with-external-data.md]`,
2 passed in 4.2 s.

Counts: 18 still true (four of them with amended evidence), 1 fixed, 0 wrong. The re-check also
found 2 new page findings, CE-N1 and CE-N2, which belong to part (a). The review added one code finding
(code fix 5).

### Conditional effects

| id | verdict | evidence at `1e98b68c4` |
| --- | --- | --- |
| CE-S1 | still true | Page `:330-349` still labels all four settings experimental. Run: `repeats=3`, `cross_fit=False`, `cross_fit=False, n_bootstrap=20` (`bootstrap_support` = supported on both rows), `strata=["S"]` with `S` in `adjustment` (6 rows), and `treatment_missingness="R"` with `cross_fit=False` all give `support == "supported"` in `to_frame()`. The cross-fitted `n_bootstrap=30` prints note "[2] No validation study covers the bootstrap interval ... experimental". `strata=["S"]` without `S` in adjustment raises `DataError` "baseline strata must also be adjustment covariates" (`src/cleverly/data/causal_data.py:608`). `heterogeneity_test(stratum=None)` and `effect_curve(..., stratum=None)` exist. A missing treatment with cross-fitting refuses and names X53. The owner is the reference Status table (`technical-reference/conditional-effects.md:906-910`) |
| CE-S2 | still true | Page `:35-36`. `fit.summary()` prints no status line and no `support` column. `fit.to_frame()["support"]` reads supported on both rows. `curve.summary()` prints `Status: supported` |
| CE-S3 | still true | Page `:305-306`, `:318`. `targeting_curve` at the default grid: q = 0.1 has 40 rows, no interval, and every band cell is `-`. With `grid=[0.2, 0.4, 0.6, 0.8, 1.0]` the band prints at the four points below 1 (note "[2] The band holds jointly at 0.950 over the 4 grid points"). `grid=` and `groups=` are in the signature. Reference D2: the band "is withheld when any point's SE is 0 or withheld" (`natural-extension-verdicts.md:74`) |
| CE-S4 | still true, evidence amended | Page `:394-400` omits it. Run: `PointTreatment(treatment_kind="continuous")` then `identify(ConditionalContrast(...))` raises `CapabilityError`: "...Discretize the treatment and declare treatment= and reference=, or fit DoseResponseTMLE for the dose-response curve." The reference now lists it as `invalid_declaration` (`technical-reference/conditional-effects.md:827`), not `implementation_gap` P1 as the review said. The other omitted refusals (X98, X92) are unchanged in the reference Refusals table |
| CE-U1 | still true | No `curve.plot` on the page; only `gain.plot()` at `:298`, `:306`. `EffectCurveResult.plot` is at `src/cleverly/effect_curves.py:920` |
| CE-U2 | still true | Table `:73-79`. `cleverly.bases.__all__` ships `Constant`, `Interactions`, `interactions` and `UserBasis`. Run: `interactions(Additive(Linear(["age"]), Linear(["W2"])), order=2)` gives terms `(intercept), age, W2, age:W2`, all supported. `UserBasis(...)` without `basis_kind` refuses ("UserBasis(basis_kind=None) does not declare whether its function is known..."). With `basis_kind="known"` it fits and reads supported. `Constant()` gives one row, supported |
| CE-U3 | still true | No link to `examples/conditional-effects.ipynb` or `treatment-rules.ipynb`. The page ends at `:402-403` with a link to the reference. `estimands.md:253-262` documents `LearnedRule(loss="ep", modifiers=...)` |
| CE-U4 | still true | Page `:188-193`, `:209-210`. Run: `estimate("ep", sieve=..., final_learner=LinearRegression())` reads experimental. `effect.estimate("ep")` with `model=Linear(["age"])` reads supported, with reason "The registered ep-cate study measures the EP coefficients of a declared model at a fixed size...". A fixed `size=3` with `model=None` reads experimental, as the page says |
| CE-U5 | still true, evidence amended | Page `:133-143`. `curve.diagnostics.influence()` refuses and redirects to `curve.fit.diagnostics.influence()`, as the review said. **Changed:** `curve.diagnostics.truncation_curve()` now runs on a projection curve (a `TruncationCurve` of 16 rows), and `curve.assess(include_refits=True)` lists it as `deferred` with "pass include_retargets=True". With that flag it reads `completed` (reference `:654-658`). The review's advice, "refit at the `g_bounds=` you want", is obsolete. `corrections` reads `not_applicable`. 21 rows, 0 need attention |
| CE-P1 | still true; X122 (b) | No notebook calls `heterogeneity_test`, `assess_score`, `BSpline` or `Indicators(` |
| **CE-N1** (new) | page stale | Page `:138-140` says the confounding analyses "are not worked out for a curve ... Run them on `ATE()` or `RiskRatio()`". Page `:396` lists "checks of how much hidden confounding would move the coefficients" as refused. Run: `fit.sensitivity.omitted_confounding("cate_projection[age]", cf_y=0.05, cf_d=0.05)` returns bounds `[0.00574, 0.01038]`. That holds on the difference scale without `strata=`: a log-ratio fit's bound raises "a log-ratio coefficient is not linear in the outcome regression", a `strata=` fit's raises "not built for a stratified projection", and `benchmark` refuses a modifier (reference `:836-837`). `refute` prints readings with no pass or fail (reference `:704-705`). In `fit.assess()`, `omitted_confounding`, `robustness_value`, `elements`, `benchmark`, `contour` and `refute` are `deferred`, meaning they run. `evalue`, `missingness`, `tipping_gamma`, `simulated_confounding` and `marginal_bounds` are `unavailable`. The curve's own rows redirect to the producing fit ("Run omitted_confounding on the fit that produced the curve"). Owner: reference "Assessing a projection fit" (`:702-729`, difference-scale bound, limits descriptive) and Refusals rows X82 (`:837-839`) |
| **CE-N2** (new) | page incomplete | `fit.summary()` of the page's first fence prints a "Simultaneous 95% bands" table over the coefficients, with note "[1] ... No validation study covers the bands for this kind of fit, so cleverly marks them experimental". The page's band paragraph (`:41-45`) says "the summary's note on the band" without saying which summary. The supported band is the curve's grid band (`curve.summary()` note [2], "A registered study measures its joint coverage"). Owner: reference `:917-922` |

### Trial with external data

| id | verdict | evidence at `1e98b68c4` |
| --- | --- | --- |
| TR-S1 | still true, evidence amended | Page `:160-162`. `src/cleverly/estimators/_working_basis.py:53,113-125`: a covariate with fewer than 9 values gets level indicators and no linear term or hinges. **Amended:** it still enters the pairwise products, because every non-constant covariate is paired (`:120-125`). Run with a binary `site` and a capped count `visits`: the selected names include `site==1` (in the dictionary), `visits==1`, `risk*site` and `site*visits`. The screen is `max(10, ceil(sqrt(n)/2))` (`:283-296`). The review's "no ... products" was wrong at `d30703e` too |
| TR-S2 | still true, evidence amended | Page `:164-170` omits weights, clusters, strata and repeats. **Changed:** `weights=`, `cluster=`, `strata=`, `intermediate=` and `treatment_missingness=` now raise `CapabilityError` with F40 and the alternative "Fit the trial rows alone with PointTreatment(weights=...)" (`src/cleverly/study.py:960-1034`, `TRIAL_ROLE_REFUSALS`), not `TypeError`. `CrossFitting(repeats=2)` raises "No source combines adaptive working-model fits across repeated splits". `n_folds=2` raises "...needs at least three folds. Use n_folds=3 or more, or form='pooled'." `n_bootstrap`, `simultaneous` and `n_jobs` are each refused by name. Owner: `scope-and-refusals.md` "Adaptive TMLE refusals" (`:303-323`) |
| TR-S3 | still true | Page `:87-89` has no source. Owner facts: `adaptive-tmle.md:486-492` (Karim (2026): main-terms GLM nuisances under selective enrollment undercover, 0.81 to 0.47 as n grows from 500 to 3,200; "a simulation caution from another paper"). `method-evidence/adaptive-tmle-selective.md`: Super Learner nuisances cover 0.937 for both forms. Control K6 with main-terms nuisances is a reporting row and reads 0.936 for the cross-validated form and 0.865 for the pooled form |
| TR-S4 | still true | Run: the summary has `df` (91.6) and `support` columns, and note [2] gives the t and skew wording. The page (`:94-99`, `:116-138`) says nothing about either. Owner: `inference.md#small-sample-scale` (df column below 250) |
| TR-S5 | still true | (a) `TrialATE()` raises `TypeError` missing `population` (`study.py:2410-2415`: required). (b) `trial=` (default 1, `study.py:1066-1067`); page `:50` comment omits it. (c) `ModelSpec(missingness_learner=)` fits the observation model (`methods.py:2517-2518`); the Options row `:153` omits it. (d) `atmle.py:2062-2066` warns (`PositivityWarning`) when there are between 1 and `max(20, 1%)` external treated rows; owner `adaptive-tmle.md:352-354` |
| TR-S6 | still true | Page `:174-176` names four checks. Run: `influence()` returns `InfluenceReport(ate, effective rows=42.0)` and `run_all()` returns `DiagnosticReport(6 rows, 0 need attention)`. `assess()` shows the four checks `passed`, `truncation_curve` and `refute` `unavailable`, and the ten sensitivity rows `unavailable`. `influence()` is in neither `assess()` nor `run_all()`, and on the page's fit it flags the estimate `noisy` (relative SD 0.148, trigger 0.125) |
| TR-U1 | still true | Page `:98-99` points to `result.working_models`, whose repr prints arrays. Run: `[(m.effect_columns, m.bias_columns) for m in result.working_models]` gives readable names per fold. Fold 0: `('1',)`, `('1', 'risk_hinge4', 'prior_visits', 'age*prior_visits')`. Fold 4: 16 effect terms. `result.diagnostics.nuisance_models().folds[k]` holds the same names |
| TR-U2 | **fixed** | Page `:140-147` now says the pooled fit estimates the treatment model and points to the trial-alone fit with `PointTreatment(treatment_probabilities=...)`. Page `:167-168` states the refusal. Code: `TrialWithExternalData(treatment_probabilities=...)` raises `implementation_gap` with F40 and that alternative (`study.py:1015-1034`; cleverly-tmle `40a43afe6`, X123 (f)). The capability does not exist, by decision. Nothing is left for X113 |
| TR-P1 | still true; the run moves to X121 (f) | The notebook still runs none of `force_arm`, `form="pooled"`, `outcome_family`, `missingness` or `working_basis` (grep: 0 hits). See part (d) |

### Code findings, fixed in this row

X124 and X123 are both closed (plans `archive/INDEX.md:16,19`), so these fixes ride in PR 1, the
PR for the page they affect (decision 6.1). Each one corrects a message, docstring or figure note
that misstates the code. No estimate, interval or label changes. Section 1, "In-row code fixes",
gives the fix, the tests and the checks for each.

1. `src/cleverly/data/causal_data.py:608`. The strata refusal says "add ['S'] to covariates= (or
   leave covariates=None)". That is right on `CausalData.from_frame(covariates=...)` and wrong on
   `PointTreatment(strata=...)`, whose field is `adjustment=` (`study.py:669`, default `()`).
2. `src/cleverly/bases.py:1476-1486` and `:1502`. The `UserBasis` docstring and its
   `__post_init__` message say the function takes a frame. The code passes a dict of column
   name to array (`bases.py:1538`, `_values_for` `:557-582`). Run: `len(frame)` then counts
   columns, and the call fails with a shape error.
3. `src/cleverly/assessment.py:477-485`, `:918-925`. The `refute` row of every curve carries the
   constant `CURVE_REFUTE_REFUSAL`, which names `'cate_projection[W1]'`. Run: the page's curve
   (terms `age`) prints that name from `curve.diagnostics.refute()`, `planned_refits()` and
   `capability("refute")`. On a log-ratio curve the prefix is `log_crr_projection`. On an EP
   curve the producing fit has no coefficients at all: its sensitivity rows redirect to the
   `method="tmle"` projection on `curve.model.basis` (`assessment.py:5955-5965`).
4. `src/cleverly/effect_curves.py:931-935`. `EffectCurveResult.plot` lists seven keyword
   arguments and omits `treatment_label=`, `truth=` and the others that `plotting.curve` takes
   (`plotting/_curves.py:179-203`). The conditional-effects notebook uses `treatment_label=`.
5. **(new, review M3)** `src/cleverly/plotting/_curves.py:2459-2465`. The `curve.plot()` note
   always says "No registered study measures its joint coverage, so it is experimental". Run on
   the page's curve: the note reads that, while `curve.band.support.label == "supported"` (row
   T49) and `curve.summary()` note [2] reads "A registered study measures its joint coverage".
   The summary chooses between `CURVE_BAND_MEASURED` and `CURVE_BAND_UNMEASURED`
   (`_summary/vocabulary.py:4688-4699`) from `band.support`; the plot does not.

Out of scope: trial note [4] (item 5 of rev 1; it is not false; decision 6.1). Delivering X124
in the roadmap is in PR 1 (decision 6.6, section 1).

Reference pages, owned by X116 (method pages):

- `adaptive-tmle.md:113-115` puts "every pairwise product" in the bullet for covariates with nine
  or more values. The code pairs every non-constant covariate (TR-S1 run).
- `adaptive-tmle.md:517` still reads "study S6 | pending the declared run". Only the study page
  (`method-evidence/adaptive-tmle-selective.md`) records that S6 ran. `adaptive-tmle.md:486-492`
  describes S6 and Karim (2026), without saying whether S6 ran.
- `results-assessment.md` "Which interval each estimate carries" says the `df` column appears on
  clustered and fold-evaluated fits. It omits the skew-t rule (df below 250) in
  `inference.md:105-107`. This is a user-guide owner page outside X113. Part (c) links
  `inference.md` instead.
- Karim (2026) sits under the "Collaborative TMLE" heading of `references.md` (`:1081`, entry
  `:1229`), so no anchor there names it. Part (c) links the arXiv record directly. Note this for
  X117.

## 1. Scope

PR 1 changes the conditional-effects page, five messages, docstrings or figure notes in `src/`,
their tests, and the roadmap entry of X124. PR 2 is docs only. Neither PR changes a study or a
prelude.

Common rules: lead with the answer. Define terms in plain words. Paragraphs have at most six
sentences. Each borrowed fact links its owner in the same paragraph. Keep the inbound anchors:
`#fit-the-effect-without-choosing-a-basis` (`methods-learners.md:127`, `settings.md:227`) and the
H2 names that `capabilities.md:51-54` quotes. Write no "alpha" or "beta". Describe methods
generally, and keep the TMLE fit first.

### (a) Conditional-effects status claims: CE-S1 to CE-S4, CE-N1, CE-N2

1. **Opening status paragraph, `:33-39` (CE-S2).** Replace "The status line of `fit.summary()`
   reads `supported`" with this: the label is in the `support` column of `fit.to_frame()`, and the
   curve's summary prints it on its `Status:` line. Say that a supported fit's `summary()` prints
   no label column, and that an experimental one adds a `support` column and a note. Link
   [read the support label](results-assessment.md#read-the-support-label). Same length.
2. **Band paragraph, `:41-45` (CE-N2).** Name the summary: "the note on the band in
   `curve.summary()` and in the figure of `curve.plot()`". The figure agrees only after code fix
   5. Add one sentence: `fit.summary()` also prints a band over the coefficients themselves,
   which no study measured, so its note reads experimental while the coefficients read
   supported. Link
   [status and evidence](../technical-reference/conditional-effects.md#status-and-evidence).
   About +40 words.
3. **"Other settings for the coefficients", `:330-349` (CE-S1).** Rewrite the lead-in. The
   coefficients of these settings read `supported` in the setting a study checked:
   - groups (`strata=`) and repeated splits (`repeats=`) with the default cross-fitting;
   - rows with no recorded treatment, fitted with `cross_fit=False`;
   - the bootstrap of a fit with `cross_fit=False`.

   The bootstrap of a cross-fitted fit reads `experimental`. Link the reference Status and
   evidence section and the
   [projection-compositions study](../technical-reference/method-evidence/projection-compositions.md).
   Do not copy the row list.
   - In the groups bullet, add "the group column must also be an adjustment column, or the
     design is refused".
   - Name `fit.heterogeneity_test(stratum="S=1")` and `fit.effect_curve(..., stratum="S=1")`,
     with the label form. Run: `stratum=1` raises "not a baseline stratum of this fit; its strata
     are ['W3=0', 'W3=1']", and `stratum="W3=1"` returns a test.
   - Correct the example name at `:341` from `cate_projection[W1][S=1]` to
     `cate_projection[age][S=1]`, to match the page's fit (run: names such as
     `cate_projection[age][W3=1]`).
   - In the bootstrap bullet, say which fit reads which label.

   Keep the H2 name. About +45 words.
4. **Targeting curve, `:289-318` (CE-S3).**
   - Change the page's fence (`:289-296`) to pass `grid=[0.2, 0.4, 0.6, 0.8, 1.0]`, so that its
     output shows a band (run: note "[2] The band holds jointly at 0.950 over the 4 grid points
     below the whole population").
   - Reword `:301` ("10%, 20%, up to 100%") to describe the treated fractions in `grid=`, which
     default to every tenth.
   - After the 50-row sentence (`:318`), add one sentence. When any fraction below 100% reports
     no interval, the band is left out at every fraction, so the example drops 10%, whose top
     group has 40 rows here. At 100% the TOC is 0 by definition and carries no interval, which
     does not withhold the band (`natural-extension-verdicts.md:74`, "at each grid point
     below 1").
   - Link [targeting curves](../technical-reference/conditional-effects.md#targeting-curves).
   - The rows still read `experimental`, because each top group has fewer than 200 rows. The
     page's `:320-326` already explains that.

   About +40 words.
5. **Check the curve, `:133-143` (CE-N1).** Split the paragraph in two: what `assess` runs, then
   what it leaves to the producing fit. The current paragraph has about seven sentences, one of
   58 words (`python -m tests.prose`, longest at `:133`). Replace "Run them on `ATE()` or
   `RiskRatio()`" with the following.
   - On the difference scale, and on a fit without `strata=`, the producing fit runs the bound
     on how much a missing confounder could move a coefficient, its robustness value, and the
     contour (`fit.sensitivity.omitted_confounding("cate_projection[age]", ...)`; run: bounds
     `[0.00574, 0.01038]`). Their limits are descriptive: no study covers them.
   - The refutation tests run on that fit too. They print readings with no pass or fail
     (reference `:704-705`, "every reading prints `passed = None`").
   - The curve's report points to that fit.
   - On the log-ratio scale, or with groups, the bound is refused, and so are the E-value and
     the bounds defined for a mean. Run: a log-ratio fit's `omitted_confounding` raises "a
     log-ratio coefficient is not linear in the outcome regression"; a `strata=["W3"]` fit's
     raises "not built for a stratified projection".
   - Do not name `benchmark` on the page: it refuses a modifier (reference `:837`), and the
     page's fit has `age` as its only modifier.
   - Link the reference
     [assessing a projection fit](../technical-reference/conditional-effects.md#assessing-a-projection-fit)
     and [Refusals](../technical-reference/conditional-effects.md#refusals), and the
     [sensitivity guide](sensitivity.md).

   About +50 words.
6. **"What is not supported yet", `:394-400` (CE-S4, CE-N1).**
   - Replace "checks of how much hidden confounding would move the coefficients" with "the
     hidden-confounding checks on the log-ratio scale or with groups".
   - Add the continuous or vector treatment refusal and its two ways out: cut the treatment into
     levels and declare `treatment=` and `reference=` on the contrast, or estimate a
     dose-response curve
     ([a curve over a continuous dose](estimands.md#a-curve-over-a-continuous-dose)).
   - Add one sentence sending the reader to the reference
     [Refusals](../technical-reference/conditional-effects.md#refusals) table for the
     score-check and targeting-curve combinations. Do not list them.

   About +45 words.

Fences: only the `grid=` argument in (a)4. No prelude change. Main path: about +220 words.

### (b) Conditional-effects surface: CE-U1 to CE-U5

1. **Read the result, after `:103-107` (CE-U1).** Add `curve.plot(modifier="age")` to the first
   fence, after `curve.predict(...)`, as one line with a comment. Add two sentences after the
   `effect_curve` paragraph.
   - The plot draws the curve with its pointwise interval, the band at the grid points, a tick
     along the axis for each row's modifier value (up to 20,000 rows per panel,
     `plotting/_curves.py:308-315`), and, on the difference scale with an intercept, the average
     effect as a line.
   - The interval is widest where few rows sit, at the ends of the range. Source:
     `effect_curves.py:920-929`.
   - Its note on the band reads the band's label, after code fix 5.

   About +50 words.
2. **Basis table, `:73-79` (CE-U2).** Add two rows:
   - `interactions(Additive(Linear(["age"]), Linear(["W2"])), order=2)`: the main terms plus their
     products, for an effect of one modifier that changes with another. Needs what each part
     needs.
   - `UserBasis(function, terms=..., columns=..., basis_kind="known")`: your own fixed function of
     the modifiers. The function receives a mapping from each column name to its array of
     values. It is refused unless `basis_kind="known"` states that the function was fixed without
     reading this study's rows.

   Add a clause after the table: `Constant()` alone returns the average effect. No fence. About
   +65 words.
3. **New closing paragraph before the reference link, `:402` (CE-U3).** Name three places to go
   next:
   - the [worked example](../examples/conditional-effects.ipynb), which fits the EP curve on
     simulated data;
   - [treatment rules](../examples/treatment-rules.ipynb);
   - [learned treatment rules](estimands.md#learned-treatment-rules), where
     `LearnedRule(loss="ep", modifiers=...)` fits this EP curve in each fold and treats where it
     is above zero. Link [its study](../technical-reference/method-evidence/learned-rule-ep.md)
     for the label.

   Do not restate the label. When X122 (b) lands, its PR adds the projection tutorial to this
   paragraph. About +60 words.
4. **EP section, `:188-193` and `:209-210` (CE-U4).** In `:188-189`, name the argument:
   `final_learner=` takes a scikit-learn regressor on the difference scale, or a classifier with
   `predict_proba` whose `fit` takes `sample_weight` on the log-ratio scale, and reads
   `experimental`. Add a two-line fence after it:
   `effect.estimate("ep", sieve=..., final_learner=GradientBoostingRegressor(max_depth=2, n_estimators=50), outcome_learner=..., treatment_learner=..., outcome_by_arm=True, random_state=0)`.
   It reuses the second fence's `effect`, so there is no prelude change, and it runs in about
   0.2 s on 400 rows. In `:209-210`, add that this fixed-basis EP fit reads `supported`: the
   [EP study](../technical-reference/method-evidence/ep-cate.md) measured it. Keep "the default
   fit is the better choice there", because it adds intervals. About +50 words.
   - To hold the section's length, move the study numbers of `:178-182` (8%, 1,000 to 4,000 rows,
     log-ratio) and `:195-200` (twice, twenty times, four times) into one dropdown, "Details: what
     the EP studies measured". The label sentences `:182-186` stay on the main path. This takes
     about 170 words off the main path (decision 6.3).
5. **Check the curve, `:133-143` (CE-U5).** In the first of the two paragraphs from (a)5, add
   two items after the `assess` sentence:
   - `include_retargets=True` also runs the truncation curve, which refits the coefficients at
     each limit on the treatment probabilities, read from the fit the curve came from;
   - the influence checks of the coefficients are on `curve.fit.diagnostics.influence()`.

   Source: reference `:654-658`, `:689-694`. About +35 words.

Fences: one new line in fence 1 (`curve.plot`) and one new fence (`final_learner=`). Both use
names the page already defines. Add `from sklearn.ensemble import GradientBoostingRegressor` to the
new fence. A plot already runs on this page (`gain.plot()`, `:298`) under `_run_document`
(`test_documentation_runtime.py:746-775`), so the new plot line needs nothing more. No `PRELUDES`
change. Main path: about +260 words, or about +90 with the dropdown.

### In-row code fixes, in PR 1 (decision 6.1)

Each fix keeps the numpydoc rules of `CLAUDE.md` (`name : type`, one entry per parameter) and
leaves the existing `Examples` sections running.

1. **Strata message, `causal_data.py:606-610`.** Keep the prefix "baseline strata must also be
   adjustment covariates" (`tests/unit/test_stratified_targets.py:224` matches it). Make the
   rest right on both routes: "add ['S'] to the adjustment set (`adjustment=` on
   `PointTreatment`, `covariates=` on `CausalData.from_frame`)". Drop "or leave covariates=None",
   which has no `PointTreatment` equivalent. Test: extend `test_stratified_targets.py:224`, or
   add a case beside it, to assert that the message names `adjustment=` when the design is
   `PointTreatment(strata=[...])`.
2. **`UserBasis` docstring and message, `bases.py:1476-1493`, `:1502`.** The docstring says
   `function(values)` receives a mapping from each declared column name to its array of values
   (checked and clipped to the domain), and returns an `(n, p)` array. The `__post_init__`
   message says "takes a callable mapping of column arrays -> (n, p) array". Add an `Examples`
   section with a two-column `UserBasis` evaluated on a small dict, so the documented call form
   runs in the fast tier. Test: `pytest tests/unit/test_documentation_api.py` (numpydoc), plus
   the new doctest.
3. **Curve `refute` row, `assessment.py:477-486`, `:918-925`, `:1183-1221`.** Resolve the row per
   curve in the resolver loop that already rewrites `truncation_curve` and `corrections`.
   - A projection curve keeps the condition and gets the alternative "Run refute on the fit that
     produced the curve, naming a coefficient such as '{_projection_coefficient(curve)}'"
     (`assessment.py:5874-5881`).
   - An EP curve redirects to the `method="tmle"` projection on `curve.model.basis`, using the
     same wording as its sensitivity rows (`:5955-5965`).
   - Keep `CURVE_REFUTE_REFUSAL` as the static row's record (the capability tuple), with the
     placeholder coefficient removed from its alternative.
   - Tests: `tests/unit/test_curve_assessment.py:83` and
     `tests/unit/test_projection_refutations.py:392` compare the row with the constant. Change
     them to compare with the resolved record. Add nonzero witnesses: a difference-scale curve
     on `age` names `cate_projection[age]`, a log-ratio curve names `log_crr_projection[age]`,
     and an EP curve names `model=curve.model.basis` and no coefficient. These cover what
     `curve.diagnostics.refute()` and `planned_refits()` raise and what `capability("refute")`
     reports.
4. **`EffectCurveResult.plot` docstring, `effect_curves.py:931-935`.** Replace the list of seven
   keyword arguments with a reference to every keyword `cleverly.plotting.curve` takes for an
   effect curve: `modifier=`, `by=`, `at=`, `alpha=`, `outcome_label=`, `treatment_label=`,
   `units=`, `truth=`, `max_rug_points=` and the title and label arguments. Check each against the
   branch at `plotting/_curves.py:470`. Test: `test_documentation_api.py`, and the existing
   docstring example.
5. **The band note of `curve.plot()`, `plotting/_curves.py:2459-2465` (review M3).** Read
   `band.support.label` as the summary does. When it reads `supported`, print the measured
   sentence ("A registered study measures its joint coverage in this kind of fit, with {kind}
   multipliers and {draws} draws"). Otherwise print the current unmeasured sentence. Share the
   two strings with `_summary/vocabulary.py:4688-4699` rather than copying them. Tests:
   `tests/unit/test_plotting_curves.py:1760` asserts the hard-coded sentence. Split it into a
   supported witness (a band with `support.label == "supported"` prints "A registered study
   measures") and an unmeasured control (a band whose support reads experimental, such as one
   built with other multipliers or fewer draws, prints "No registered study measures"). Keep
   the brackets assertion. This changes a figure note, not a number, so no figure artifact or
   study is regenerated.

**Roadmap (decision 6.6).** In cleverly-tmle:
- delete the X124 row from the documentation table (`docs/roadmap.md:89`) and its section
  (`:644-669`);
- add a newest-first row to `docs/roadmap-delivered.md`: "X124 | messages, docstrings and records
  that misstated the code: (a) to (g) | link to `docs/roadmap.md` at
  `1e98b68c49b0c7d8d874488df5ef876023cfaeea#x124-messages-docstrings-and-records-that-misstate-the-code`";
- change X120's "depends on" cell (`:99`, "X124 for the separable method table") to `none`.

No test or page links the X124 anchor (grep of `src`, `tests` and `docs`).
`tests/unit/test_roadmap_layout.py` checks the layout.

### (c) Trial page accuracy: TR-S1 to TR-S6

1. **Options, `:160-162` (TR-S1).** Rewrite the dictionary sentence.
   - A covariate with nine or more distinct values gets its standardized value and five
     bent-line pieces (each is zero below a cut point and rises in a straight line above it).
   - A covariate with fewer values, such as a yes/no site flag or a short count, gets one on/off
     column for each value above the smallest.
   - Every pair of covariates gets its product.
   - The fit drops a bent-line, on/off or product column unless at least
     `max(10, ceil(sqrt(n)/2))` rows are nonzero in each group it separates, with `n` the rows
     the terms are selected on. The linear terms always stay (`_working_basis.py:113-128`,
     reference `:120-123`).
   - Link [the dictionary](../technical-reference/adaptive-tmle.md#the-dictionary), which also
     gives the treated-rows rule for a column that carries the treatment. Do not repeat that
     page's continuous-only wording for products (section 0).

   About +40 words.
2. **What the method refuses, `:164-170` (TR-S2).** Add one sentence. Sampling weights, clusters,
   groups (`strata=`), a held intermediate and a missing treatment are refused when the design is
   declared, each pointing to the trial-alone `PointTreatment` fit that takes them, and so are
   repeated splits. Leave the bootstrap, band and `n_jobs` cases to the owner. Change the
   existing link to
   [scope and refusals](../technical-reference/scope-and-refusals.md#adaptive-tmle-refusals).
   About +35 words.
3. **Fit and read it, `:87-89` (TR-S3).** Attribute the claim and give the library's own reading.
   - A simulation in [Karim (2026)](https://arxiv.org/abs/2607.02787) found that intervals from
     main-terms learners cover far less than 95% when enrollment depends on the covariates and
     the external bias is large and irregular, and that flexible learners restore coverage.
   - In this library's
     [selective-enrollment study](../technical-reference/method-evidence/adaptive-tmle-selective.md),
     flexible learners covered close to 95%. With main-terms learners, the default
     (cross-validated) form also covered close to 95%, and the faster pooled form fell short.
     That study reports the main-terms fits without a pass or fail verdict.
   - Keep "report a fit with flexible learners", because the outside paper's condition stands
     and the library's reading covers one law.

   No numbers on the page. About +45 words net.
4. **Summary reading, `:94-99` (TR-S4).** Add after "read the estimate and its interval first":
   for a continuous outcome, the interval uses a t distribution, with its degrees of freedom in
   the `df` column, and it may be wider on one side for a skewed outcome. It need not be centred
   on the estimate, and neither need the trial-alone interval below. A yes/no outcome gets the
   ordinary interval and no `df` column. Run: binary outcome `interval_scale == "identity"`, no
   `df`; trial-alone fit `skew_t`, df 128. Link
   [small-sample scale](../technical-reference/inference.md#small-sample-scale). Leave the
   page's comparison of the two estimates (`:134-135`) as is. About +45 words.
5. **Declared arguments (TR-S5).**
   - `:63` "Pick the effect first": add "`population=` has no default".
   - `:50`: change the comment to say the trial value is `trial=`, which defaults to 1.
   - Options row `:153`: add "and `ModelSpec(missingness_learner=...)` fits who has a recorded
     outcome".
   - New sentence in the summary reading: the fit warns when the external treated rows number 20
     or fewer (or 1% of the external rows, whichever is larger), because their difference from
     the trial is then learned from few rows. Link the owner,
     [refusals](../technical-reference/adaptive-tmle.md#refusals) (`adaptive-tmle.md:352-354`).

   About +55 words.
6. **Checks, `:174-176` (TR-S6).** Replace the bare list with one clause per check:
   - `support()`: the trial and external counts and the lowest chance of trial membership among
     the external rows;
   - `score_equations()`: whether the fit solved its equations;
   - `nuisance_models()`: the learners and the terms each fold kept;
   - `corrections()`: how many adjustment passes the trial-membership model took and whether
     they met the stopping rule (run: `passes=1, converged=True`).

   Add:
   - `result.assess()` collects those four and lists the refused rows with their reasons
     (16 rows on the page's fit). `result.diagnostics.run_all()` gives the four plus the two
     refused refits (6 rows).
   - `result.diagnostics.influence()` runs on its own. It counts how many rows effectively carry
     the estimate, and it flags the estimate `noisy` when the standard error is itself uncertain
     enough that the interval can miss its level. Run on the page's fit: 42 effective rows, flag
     `noisy` (relative SD 0.148 against the 0.125 trigger), while `run_all()` reports 0 needing
     attention.
   - A `noisy` flag says to read the interval with caution, and it is one more reason to fit
     flexible learners on more data.

   About +80 words.

No new fence in (c). Main path: about +300 words.

### (d) Trial options in use: TR-U1, TR-U2, TR-P1

1. **TR-U1, `:98-99`.** Replace "`result.working_models` lists them for each of the five groups"
   with a short fence after the summary fence:
   `for model in result.working_models: print(model.fold, model.effect_columns, model.bias_columns)`.
   Add a reading.
   - Each fold selects its own terms, so the lists differ between folds.
   - A short effect list with a longer bias list is common: the effect varies little, and the
     external rows differ in several ways.
   - In the names, `A` stands for the treatment column (`program` here). `A*age` is a term whose
     slope differs by arm, and `age_hinge3` is a bent-line piece.
   - The page's prelude gives fold 0 `('1',)` and a four-term bias list, and fold 4 sixteen effect
     terms, so the reading holds on the page's own data.

   No prelude change. About +55 words.
2. **TR-U2.** Fixed (section 0). No edit.
3. **TR-P1.** Handed to X121 (f) (decision 6.2). A Markdown guide stores no output, so a run
   "against the known truth" cannot be read there. The notebook stores output and has a semantic
   callback (`tests/unit/tutorial_semantics/trial_with_external_data.py`).
   - X121 (f) already plans the `force_arm=True` and `form="pooled"` cell (ETD-M5) and a
     flexible-learner cell (ETD-M6) under the notebook's "Go deeper".
   - The binary outcome, missing pilot outcomes, controls-only records and a custom
     `working_basis=` join the same group, each against the generator's truth and each from its
     own seeded stream.
   - The X121 (f) PR adds the guide's sentence under the Options table: "[Go
     deeper](../examples/trial-with-external-data.ipynb#go-deeper) in the worked example runs
     each option on simulated data with a known answer."
   - This commit adds that duty to the handover line in `rows/X121/scope.md` (f).

Main path for (d): about +55 words.

## 2. PRs

- **PR 1: (a)+(b), the in-row code fixes, and the X124 roadmap move.** Title: "Correct the
  conditional effects guide, the curve figure's band note and four messages that misstate the
  code". The body says it changes messages, docstrings and a figure note in `src/`, with tests,
  and moves X124 to delivered. Page: about +90 to +260 main-path words over 11 edits, each tied
  to a finding id. Code: five small changes, each with its test. The status corrections in (a)
  and the surface in (b) touch the same sections (`:133-143`, `:330-349`, `:394-403`), so
  splitting them would produce conflicting PRs.
- **PR 2: (c)+(d), the trial page.** Docs only. About +355 words, one new fence. TR-P1 goes to
  X121 (f).
- CE-P1 stays in X122 (b), as the scope says.

PR 1 and PR 2 touch different files and can run in parallel.

## 3. Checks

Both PRs:

- `pytest -q tests/unit/test_documentation_runtime.py -k "conditional-effects or trial-with-external-data"`
  (the page fences), and `pytest -q tests/unit/test_documentation_links.py` (anchors resolve only
  against headings).
- `ruff format` over the tree, then `ruff check`.
- `python -m tests.prose`. Judge each finding. Run `python -m tests.prose --update` and record
  `accepted: <reason>` in `tests/prose-report.md`, keeping the two TR reasons at `:35-36` if they
  still apply. The rewritten refusal sentences carry owner links, so they should raise no new
  `unlinked-claim`.
- `nox -s docs` (the docs CI job builds with `-W`).
- The fast suite `pytest -q -n auto --dist loadgroup` before handoff.
- No study and no regeneration: nothing that determines a result moves.

PR 1 also:

- `pytest -q tests/unit/test_stratified_targets.py tests/unit/test_curve_assessment.py tests/unit/test_projection_refutations.py tests/unit/test_plotting_curves.py tests/unit/test_documentation_api.py tests/unit/test_roadmap_layout.py`;
- the doctests of `cleverly.bases.UserBasis` and `EffectCurveResult.plot`, which
  `test_documentation_api.py` runs (`_package_doctests`, `:143-160`);
- `mypy` over `src/`, with the version pinned in the `dev` extra;
- a deliberate-mutation check for code fix 5: hard-code the old sentence and confirm the
  supported witness fails. For code fix 3: restore the constant alternative and confirm the
  `age` and `log_crr` witnesses fail.

Reader review: not required. Neither PR rewrites a whole page or adds one. The implementation
review reads each changed paragraph as the data-scientist reader and checks every borrowed fact
against its owner page and the runs in section 0.

## 4. Order and dependencies

1. PR 1 and PR 2 in parallel. Neither depends on another open row.
2. X121 (f) adds the TR-P1 cells and the guide's one-line link.
3. X122 (b) adds its tutorial link to the conditional-effects closing paragraph.
4. The X116 reference items and the X117 references note in section 0 go to their owners through
   the coordinator. Nothing in X113 waits on them.

## 5. Open questions

All of rev 1's questions are settled in section 6. One remains:

1. **Should PR 1 also fix trial note [4] ("result.working_models lists them")?** Recommend no,
   as decision 6.1 says. TR-U1 gives the readable route on the page, and the note is not false.

## 6. Decisions (thread, 2026-11-26)

1. The four X124-type code items (causal_data.py:608 "covariates=", the `UserBasis` docstring,
   assessment.py:484's hard-coded coefficient example, the `EffectCurveResult.plot` docstring)
   are message and docstring fixes. X123 and X124 are closed, so they ride in-row in the PR for
   the page they affect (the coordinator applied the same fix-within-row rule to X110's blip-fit
   refusal). Item 5 (trial note [4]) is optional and stays out. The stale X124 roadmap entry was
   first left to the coordinator; decision 6 moves it into PR 1. The band note of `curve.plot()` (review M3)
   joins them as code fix 5 (coordinator, 2026-11-26).
2. TR-P1 moves to X121 (f): a handover line is added to `rows/X121/scope.md` in this commit.
3. Only the EP dropdown on the conditional-effects page; no restructure.
4. CE-N1 and CE-N2 are fixed in PR 1.
5. Two PRs: (a)+(b) and (c)+(d).
6. Coordinator 11-26 00:24Z: PR 1 also moves X124 to delivered in cleverly-tmle docs/roadmap.md (table row :89, section :644, a roadmap-delivered.md row) and fixes X120's dependency cell that names X124.

## 7. Response to review (rev 1 to rev 2)

All 10 majors and all 10 minors are accepted. Each was reproduced at `1e98b68c4`, except that
M1's test lines and M8's owner lines were read rather than run.

| finding | where rev 2 answers it |
| --- | --- |
| M1 | Header, section 0 "Code findings, fixed in this row", section 1 "In-row code fixes" (fix, files, tests for each), section 2 PR 1 title and body, section 3 "PR 1 also" |
| M2 | (a)5 and (a)6. Run: log-ratio `omitted_confounding` refused; `strata=["W3"]` refused |
| M3 | Code fix 5. Run: `notes(fig)` says experimental while `curve.band.support.label == "supported"` |
| M4 | Code fix 3: resolved per curve, with an EP redirect |
| M5 | Code fix 1: names both routes and keeps the tested prefix |
| M6 | (c)1: the linear terms always stay |
| M7 | (c)4. Run: binary `identity`, no `df`; trial-alone `skew_t`, df 128 |
| M8 | (c)5 links `adaptive-tmle.md#refusals` |
| M9 | (c)6. Run: `assess()` 16 rows, `run_all()` 6, neither holds `influence()`, which flags `noisy` (0.148) |
| M10 | (c)3. Karim is linked by arXiv, because `references.md` files it under "Collaborative TMLE" and no anchor names it |
| minors 1 to 4 | (a)4, (b)1, (b)2 and code fix 2, (a)3. Run: `stratum=1` refused, `"W3=1"` accepted |
| minor 5 | (a)5 splits the paragraph |
| minor 6 | (b) fences: the reason is now that `gain.plot()` already runs under `_run_document` |
| minor 7 | `rows/X121/scope.md` (f) handover line now says X121 adds the guide sentence |
| minor 8 | Section 0, X116 bullets |
| minor 9 | (d)1 |
| minor 10 | (c)2 keeps the roles and repeated splits and leaves the rest to the owner |
