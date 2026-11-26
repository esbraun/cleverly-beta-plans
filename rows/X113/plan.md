# X113 plan, rev 1: conditional effects and trials with external data (user guide)

Base: cleverly-tmle `origin/main` `1e98b68c4` (merge of #788). Docs only. No code, study or
prelude change. The scope's 19 findings come from `reviews/ug-effects.md`, written at `d30703e`.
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
found 2 new page findings, CE-N1 and CE-N2, which belong to part (a).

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
| **CE-N1** (new) | page stale | Page `:138-140` says the confounding analyses "are not worked out for a curve ... Run them on `ATE()` or `RiskRatio()`". Page `:396` lists "checks of how much hidden confounding would move the coefficients" as refused. Run: `fit.sensitivity.omitted_confounding("cate_projection[age]", cf_y=0.05, cf_d=0.05)` returns bounds `[0.00574, 0.01038]`. In `fit.assess()`, `omitted_confounding`, `robustness_value`, `elements`, `benchmark`, `contour` and `refute` are `deferred`, meaning they run. `evalue`, `missingness`, `tipping_gamma`, `simulated_confounding` and `marginal_bounds` are `unavailable`. The curve's own rows redirect to the producing fit ("Run omitted_confounding on the fit that produced the curve"). Owner: reference "Assessing a projection fit" (`:702-729`, difference-scale bound, limits descriptive) and Refusals rows X82 (`:837-839`) |
| **CE-N2** (new) | page incomplete | `fit.summary()` of the page's first fence prints a "Simultaneous 95% bands" table over the coefficients, with note "[1] ... No validation study covers the bands for this kind of fit, so cleverly marks them experimental". The page's band paragraph (`:41-45`) says "the summary's note on the band" without saying which summary. The supported band is the curve's grid band (`curve.summary()` note [2], "A registered study measures its joint coverage"). Owner: reference `:917-922` |

### Trial with external data

| id | verdict | evidence at `1e98b68c4` |
| --- | --- | --- |
| TR-S1 | still true, evidence amended | Page `:160-162`. `src/cleverly/estimators/_working_basis.py:53,113-125`: a covariate with fewer than 9 values gets level indicators and no linear term or hinges. **Amended:** it still enters the pairwise products, because every non-constant covariate is paired (`:120-125`). Run with a binary `site` and a capped count `visits`: the selected names include `site==1` (in the dictionary), `visits==1`, `risk*site` and `site*visits`. The screen is `max(10, ceil(sqrt(n)/2))` (`:283-296`). The review's "no ... products" was wrong at `d30703e` too |
| TR-S2 | still true, evidence amended | Page `:164-170` omits weights, clusters, strata and repeats. **Changed:** `weights=`, `cluster=`, `strata=`, `intermediate=` and `treatment_missingness=` now raise `CapabilityError` with F40 and the alternative "Fit the trial rows alone with PointTreatment(weights=...)" (`src/cleverly/study.py:960-1034`, `TRIAL_ROLE_REFUSALS`), not `TypeError`. `CrossFitting(repeats=2)` raises "No source combines adaptive working-model fits across repeated splits". `n_folds=2` raises "...needs at least three folds. Use n_folds=3 or more, or form='pooled'." `n_bootstrap`, `simultaneous` and `n_jobs` are each refused by name. Owner: `scope-and-refusals.md` "Adaptive TMLE refusals" (`:303-323`) |
| TR-S3 | still true | Page `:87-89` has no source. Owner facts: `adaptive-tmle.md:486-492` (Karim (2026): main-terms GLM nuisances under selective enrollment undercover, 0.81 to 0.47 as n grows from 500 to 3,200; "a simulation caution from another paper"). `method-evidence/adaptive-tmle-selective.md`: Super Learner nuisances cover 0.937 for both forms. Control K6 with main-terms nuisances is a reporting row and reads 0.936 for the cross-validated form and 0.865 for the pooled form |
| TR-S4 | still true | Run: the summary has `df` (91.6) and `support` columns, and note [2] gives the t and skew wording. The page (`:94-99`, `:116-138`) says nothing about either. Owner: `inference.md#small-sample-scale` (df column below 250) |
| TR-S5 | still true | (a) `TrialATE()` raises `TypeError` missing `population` (`study.py:2410-2415`: required). (b) `trial=` (default 1, `study.py:1066-1067`); page `:50` comment omits it. (c) `ModelSpec(missingness_learner=)` fits the observation model (`methods.py:2517-2518`); the Options row `:153` omits it. (d) `atmle.py:2062-2066` warns (`PositivityWarning`) when there are between 1 and `max(20, 1%)` external treated rows |
| TR-S6 | still true | Page `:174-176` names four checks. Run: `influence()` returns `InfluenceReport(ate, effective rows=42.0)` and `run_all()` returns `DiagnosticReport(6 rows, 0 need attention)`. `assess()` shows the four checks `passed`, `truncation_curve` and `refute` `unavailable`, and the ten sensitivity rows `unavailable` |
| TR-U1 | still true | Page `:98-99` points to `result.working_models`, whose repr prints arrays. Run: `[(m.effect_columns, m.bias_columns) for m in result.working_models]` gives readable names per fold. Fold 0: `('1',)`, `('1', 'risk_hinge4', 'prior_visits', 'age*prior_visits')`. Fold 4: 16 effect terms. `result.diagnostics.nuisance_models().folds[k]` holds the same names |
| TR-U2 | **fixed** | Page `:140-147` now says the pooled fit estimates the treatment model and points to the trial-alone fit with `PointTreatment(treatment_probabilities=...)`. Page `:167-168` states the refusal. Code: `TrialWithExternalData(treatment_probabilities=...)` raises `implementation_gap` with F40 and that alternative (`study.py:1015-1034`; cleverly-tmle `40a43afe6`, X123 (f)). The capability does not exist, by decision. Nothing is left for X113 |
| TR-P1 | still true; the run moves to X121 (f) | The notebook still runs none of `force_arm`, `form="pooled"`, `outcome_family`, `missingness` or `working_basis` (grep: 0 hits). See part (d) |

### Code and reference findings, not for a docs PR

X124 and X123 are both closed (plans `archive/INDEX.md:16,19`). Everything below is X124-type,
meaning a message or docstring that misstates the code. None is X123-type: the API reaches every
call the pages need. The coordinator should decide whether to reopen X124 or open a fix row (open
question 1). X124 (d)'s two items are done: `weights=` now gives a typed refusal, and
`planned_refits()` names itself (`assessment.py`, "diagnostic 'planned_refits' previews 'refute'").
`docs/roadmap.md:89,644` still lists X124 as open, which is a separate roadmap tidy.

1. `src/cleverly/data/causal_data.py:608`. On the study route, the strata refusal says "add ['S']
   to covariates= (or leave covariates=None)". `PointTreatment` has no `covariates=`; the field is
   `adjustment=` (`study.py:669`).
2. `src/cleverly/bases.py:1476-1486`. The `UserBasis` docstring says `function(frame)` and
   "frame -> (n, p) array". The code passes a dict of column to array (`bases.py:1538`,
   `_values_for` `:557-582`). `len(frame)` therefore counts columns, and a function written from
   the docstring fails with a shape error.
3. `src/cleverly/assessment.py:477-485`. `CURVE_REFUTE_REFUSAL` always names
   `'cate_projection[W1]'`. On the page's fit the coefficients are `cate_projection[age]`, which
   the sensitivity rows of the same report name correctly. On a log-ratio curve the prefix is
   different again.
4. `src/cleverly/effect_curves.py:931-935`. `EffectCurveResult.plot` lists seven keyword
   arguments and omits `treatment_label=`, `truth=` and the others that `plotting.curve` takes
   (`plotting/_curves.py:179-203`). The conditional-effects notebook uses `treatment_label=`. Low.
5. Optional: trial summary note [4] says "result.working_models lists them". The readable route
   is `.effect_columns` and `.bias_columns`. The note is not false, so this is a judgement call
   for X124. The docs plan works either way (TR-U1).

Reference pages, owned by X116 (method pages), not by this row:

- `adaptive-tmle.md:113-115` puts "every pairwise product" in the bullet for covariates with nine
  or more values. The code pairs every non-constant covariate (TR-S1 run).
- `adaptive-tmle.md:517` still reads "study S6 | pending the declared run", while `:486-492` and
  the study page say it ran (the review's aside, still true).
- `results-assessment.md` "Which interval each estimate carries" says the `df` column appears on
  clustered and fold-evaluated fits. It omits the skew-t rule (df below 250) that
  `inference.md:105-107` states and that the trial summary shows. This is a user-guide owner page
  outside X113. Note it for whoever next edits that section. Part (c) links `inference.md`
  instead.

## 1. Scope per part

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
   `curve.summary()`". Add one sentence: `fit.summary()` also prints a band over the coefficients
   themselves, which no study measured, so its note reads experimental while the coefficients
   read supported. Link
   [status and evidence](../technical-reference/conditional-effects.md#status-and-evidence).
   About +35 words.
3. **"Other settings for the coefficients", `:330-349` (CE-S1).** Rewrite the lead-in. The
   coefficients of these settings read `supported` in the setting a study checked:
   - groups (`strata=`) and repeated splits (`repeats=`) with the default cross-fitting;
   - rows with no recorded treatment, fitted with `cross_fit=False`;
   - the bootstrap of a fit with `cross_fit=False`.

   The bootstrap of a cross-fitted fit reads `experimental`. Link the reference Status and
   evidence section and the
   [projection-compositions study](../technical-reference/method-evidence/projection-compositions.md).
   Do not copy the row list. In the groups bullet, add "the group column must also be an
   adjustment column, or the design is refused" and name `fit.heterogeneity_test(stratum=...)`
   and `fit.effect_curve(..., stratum=...)`. In the bootstrap bullet, say which fit reads which
   label. Rename the H2 to "More settings for the coefficients" only if it reads better. Nothing
   links to it. About +40 words.
4. **Targeting curve, `:301-318` (CE-S3).** After the 50-row sentence (`:318`) add: when any
   listed fraction reports no interval, the band is left out at every fraction, and
   `grid=[0.2, 0.4, 0.6, 0.8, 1.0]` drops the small fractions so that the band prints. Change the
   page's fence (`:289-296`) to pass that `grid=`, so that its own output shows a band (run
   above). Link [targeting curves](../technical-reference/conditional-effects.md#targeting-curves).
   About +35 words.
5. **Check the curve, `:138-140` (CE-N1).** Replace the sentence "Run them on `ATE()` or
   `RiskRatio()`". The bound on how much a missing confounder could move a coefficient, its
   robustness value, and the refutation tests run on the fit the curve came from
   (`fit.sensitivity.omitted_confounding("cate_projection[age]", ...)`, `fit.assess()`), and the
   curve's report points there. The E-value and the bounds defined for a mean read not run, with
   the reason. Say that the bound's limits on a coefficient are descriptive (no study covers
   them). Link the reference
   [assessing a projection fit](../technical-reference/conditional-effects.md#assessing-a-projection-fit)
   and the [sensitivity guide](sensitivity.md). About +25 words.
6. **"What is not supported yet", `:394-400` (CE-S4, CE-N1).** Delete "checks of how much hidden
   confounding would move the coefficients". Add the continuous or vector treatment refusal and
   its two ways out: cut the treatment into levels and declare `treatment=` and `reference=` on
   the contrast, or estimate a dose-response curve
   ([a curve over a continuous dose](estimands.md#a-curve-over-a-continuous-dose)). Add one
   sentence sending the reader to the reference
   [Refusals](../technical-reference/conditional-effects.md#refusals) table for the score-check
   and targeting-curve combinations. Do not list them. About +45 words.

Fences: only the `grid=` argument in (a)4. No prelude change. Main path: about +180 words.

### (b) Conditional-effects surface: CE-U1 to CE-U5

1. **Read the result, after `:103-107` (CE-U1).** Add `curve.plot(modifier="age")` to the first
   fence, after `curve.predict(...)`, as one line with a comment. Add two sentences after the
   `effect_curve` paragraph. The plot draws the curve with its pointwise interval, the band at
   the grid points, a tick for each row's modifier value along the axis, and, on the difference
   scale with an intercept, the average effect as a line. The interval widens where the ticks
   thin out, because fewer rows inform the curve there. Source: `effect_curves.py:920-929`.
   About +45 words.
2. **Basis table, `:73-79` (CE-U2).** Add two rows:
   - `interactions(Additive(Linear(["age"]), Linear(["W2"])), order=2)`: the main terms plus their
     products, for an effect of one modifier that changes with another. Needs what each part
     needs.
   - `UserBasis(function, terms=..., columns=..., basis_kind="known")`: your own fixed function of
     the modifiers. It is refused unless `basis_kind="known"` states that the function was fixed
     without reading this study's rows.

   Add a clause after the table: `Constant()` alone returns the average effect. No fence. About
   +55 words.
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
   It reuses the second fence's `effect`, so there is no prelude change, and it runs in under a
   second on 400 rows. In `:209-210`, add that this fixed-basis EP fit reads `supported`: the
   [EP study](../technical-reference/method-evidence/ep-cate.md) measured it. Keep "the default
   fit is the better choice there", because it adds intervals. About +50 words.
   - To hold the section's length, move the study numbers of `:178-182` (8%, 1,000 to 4,000 rows,
     log-ratio) and `:195-200` (twice, twenty times, four times) into one dropdown, "Details: what
     the EP studies measured". The label sentences `:182-186` stay on the main path. This takes
     about 170 words off the main path. See open question 3.
5. **Check the curve, `:133-143` (CE-U5).** After the `assess` sentence, add two items.
   `include_retargets=True` also runs the truncation curve, which refits the coefficients at each
   limit on the treatment probabilities, read from the fit the curve came from. The influence
   checks of the coefficients are on `curve.fit.diagnostics.influence()`. Drop nothing. Source:
   reference `:654-658`, `:689-694`. About +35 words.

Fences: one new line in fence 1 (`curve.plot`) and one new fence (`final_learner=`). Both use
names the page already defines. Add `from sklearn.ensemble import GradientBoostingRegressor` to the
new fence. Matplotlib runs headless in the runtime test (`_headless_matplotlib`,
`test_documentation_runtime.py:848`). No `PRELUDES` change. Main path: about +245 words, or about
+75 with the dropdown.

### (c) Trial page accuracy: TR-S1 to TR-S6

1. **Options, `:160-162` (TR-S1).** Rewrite the dictionary sentence. A covariate with nine or more
   distinct values gets its standardized value and five bent-line pieces (each is zero below a cut
   point and rises in a straight line above it). A covariate with fewer values, such as a yes/no
   site flag or a short count, gets one on/off column for each value above the smallest. Every
   pair of covariates gets its product. The screen keeps a column only if at least
   `max(10, ceil(sqrt(n)/2))` rows are nonzero in each group it separates, with `n` the rows
   the terms are selected on. Link [the dictionary](../technical-reference/adaptive-tmle.md#the-dictionary). Do not
   repeat that page's continuous-only wording for products (see section 0). About +35 words.
2. **What the method refuses, `:164-170` (TR-S2).** Add one sentence. Sampling weights,
   clusters, groups (`strata=`), a held intermediate and a missing treatment are refused when the
   design is declared, each pointing to the trial-alone `PointTreatment` fit that takes them.
   Repeated splits (`CrossFitting(repeats=...)`) are refused too, and the bootstrap and the bands
   do not apply to this fit. Keep the existing link to
   [scope and refusals](../technical-reference/scope-and-refusals.md#adaptive-tmle-refusals),
   changed to that anchor. About +45 words.
3. **Fit and read it, `:87-89` (TR-S3).** Attribute the claim. Another paper's simulation (linked
   through [the method's studies](../technical-reference/adaptive-tmle.md#studies)) found that
   intervals from main-terms learners undercover badly when enrollment depends on the covariates
   and the external bias is large, and that flexible learners restore coverage. This library's
   [selective-enrollment study](../technical-reference/method-evidence/adaptive-tmle-selective.md)
   found flexible learners covering about 94%, and it reports the main-terms fit without a
   pass/fail verdict. Keep "report a fit with flexible learners". Do not quote the K6 numbers on
   the reader page. About +30 words net.
4. **Summary reading, `:94-99` (TR-S4).** Add a sentence after "read the estimate and its
   interval first". The interval uses a t distribution, with its degrees of freedom in the `df`
   column, and it may be wider on one side for a skewed outcome, so it need not be centred on the
   estimate. Compare the trial-alone interval on its width, not on its centre. Link
   [small-sample scale](../technical-reference/inference.md#small-sample-scale). About +40 words.
5. **Declared arguments (TR-S5).**
   - `:63` "Pick the effect first": add "`population=` has no default".
   - `:50`: change the comment to say the trial value is `trial=`, which defaults to 1.
   - Options row `:153`: add "and `ModelSpec(missingness_learner=...)` fits who has a recorded
     outcome".
   - New sentence in the summary reading: the fit warns when the external treated rows number 20
     or fewer (or 1% of the external rows, whichever is larger), because their difference from
     the trial is then learned from too few rows. Source: `atmle.py:2062-2066`. No owner page
     states it, so cite the warning text the code emits.

   About +55 words.
6. **Checks, `:174-176` (TR-S6).** Replace the bare list with one clause per check:
   - `support()`: the trial and external counts and the lowest chance of trial membership among
     the external rows;
   - `score_equations()`: whether the fit solved its equations;
   - `nuisance_models()`: the learners and the terms each fold kept;
   - `corrections()`: the adjustment steps;
   - `influence()`: how many rows effectively carry the estimate.

   `result.assess()` runs them all in one report and lists the refused rows with their reasons.
   About +50 words.

No new fence in (c). Main path: about +255 words.

### (d) Trial options in use: TR-U1, TR-U2, TR-P1

1. **TR-U1, `:98-99`.** Replace "`result.working_models` lists them for each of the five groups"
   with a short fence after the summary fence:
   `for model in result.working_models: print(model.fold, model.effect_columns, model.bias_columns)`.
   Add a reading. Each fold selects its own terms, so the lists differ between folds. A short
   effect list with a longer bias list is common: the effect varies little, and the external rows
   differ in several ways. Names such as `age_hinge3` are the bent-line pieces and `A*age` is an
   arm-specific term. The page's prelude gives fold 0 `('1',)` and a four-term bias list, and fold
   4 sixteen effect terms, so the reading holds on the page's own data. No prelude change. About
   +50 words.
2. **TR-U2.** Fixed (section 0). No edit.
3. **TR-P1.** No run on the guide page. A Markdown guide stores no output, so a run "against the
   known truth" cannot be read there. The notebook stores output and has a semantic callback
   (`tests/unit/tutorial_semantics/trial_with_external_data.py`) that pins its numbers. X121 (f)
   already plans the `force_arm=True` and `form="pooled"` cell (ETD-M5) and a flexible-learner
   cell (ETD-M6) under the notebook's "Go deeper". Recommendation: the whole options run lives
   there. The binary outcome, missing pilot outcomes, controls-only records and a custom
   `working_basis=` join the same Go deeper group, each against the generator's truth, each from
   its own seeded stream so that no stored number moves. Each fit takes about 1 s at the
   notebook's size (`form="pooled"` 0.2 s, `cv` 1.0 s on the 500-row prelude). This reverses
   ETD-M10's "leave the notebook as is". The guide side is one sentence under the Options table:
   "[Go deeper](../examples/trial-with-external-data.ipynb#go-deeper) in the worked example runs
   each option on simulated data with a known answer." The X121 (f) PR adds that sentence when its
   cells land, so the guide never points at runs that do not exist yet. X113 (d) closes TR-P1 by
   handing it over in writing (open question 2).

Main path for (d): about +50 words.

## 2. PRs

- **PR 1: (a)+(b), the conditional-effects page.** One page, one prose-ledger refresh, one
  runtime test. About +255 to +425 main-path words over 11 edits, each tied to a finding id in the
  PR body. This is reviewable as one diff. The status corrections in (a) and the surface in (b)
  touch the same sections (`:133-143`, `:330-349`, `:394-403`), so splitting them would produce
  conflicting PRs.
- **PR 2: (c)+(d), the trial page.** About +305 words, one new fence. TR-P1 goes to X121 (f).
- CE-P1 stays in X122 (b), as the scope says.

PR 1 and PR 2 touch different files and can run in parallel.

## 3. Checks, per PR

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
- Reader review: not required. Neither PR rewrites a whole page or adds one. The implementation
  review reads each changed paragraph as the data-scientist reader and checks every borrowed fact
  against its owner page and the runs in section 0.

## 4. Order and dependencies

1. PR 1 and PR 2 in parallel. Neither depends on another open row.
2. X121 (f) adds the TR-P1 cells and the guide's one-line link (above).
3. X122 (b) adds its tutorial link to the conditional-effects closing paragraph.
4. The X124-type items and the X116 reference items in section 0 go to their owners through the
   coordinator. Nothing in X113 waits on them. PR 1 states the strata condition in terms of
   `adjustment=`, which is correct whatever the message says.

## 5. Open questions

1. **Where do the five X124-type items go, now that X124 and X123 are closed?** Recommend one small
   fix row, "messages that misstate the code, round 2", or reopening X124 if the coordinator
   prefers. Items 1 to 3 are the ones a reader hits. Items 4 and 5 are low. Also remove the stale
   X124 section from `docs/roadmap.md` in that row.
2. **TR-P1 placement.** Recommend the notebook's Go deeper under X121 (f), as in part (d)3, with
   the coordinator adding one line to `rows/X121/scope.md` (f): "takes over X113 TR-P1: binary
   outcome, missing outcomes, controls-only, custom `working_basis`, beside ETD-M5 and ETD-M6;
   adds the guide's Go deeper link". The alternative, a guide section with fences, cannot show
   output against a truth.
3. **The conditional-effects page is 3,238 words with no Go deeper.** Recommend only the EP study
   dropdown in (b)4, which keeps PR 1 near +75 to +255 words. A wider restructure (a Go deeper for
   EP, DR-TMLE and the controlled direct effect) would be a whole-page rewrite, would need the
   reader review, and would collide with X122 (b)'s links. Leave it to a later row if the owner
   wants it.
4. **CE-N1 and CE-N2 are outside the scope's list.** Recommend fixing them in PR 1 (a). They are
   stale status claims on the same page, and leaving one would make (a)'s rewrite of `:394-400`
   still say something false.
5. **Combine PRs as proposed, or one PR per part as the scope says?** Recommend the two combined
   PRs. Each stays one page and under about 450 changed words.

## 6. Decisions (thread, 2026-11-26)

1. The four X124-type code items (causal_data.py:608 "covariates=", the `UserBasis` docstring,
   assessment.py:484's hard-coded coefficient example, the `EffectCurveResult.plot` docstring)
   are message and docstring fixes. X123 and X124 are closed, so they ride in-row in the PR for
   the page they affect (the coordinator applied the same fix-within-row rule to X110's blip-fit
   refusal). Item 5 (trial note [4]) is optional and stays out. The stale X124 roadmap entry is
   reported to the coordinator, not edited here.
2. TR-P1 moves to X121 (f): a handover line is added to `rows/X121/scope.md` in this commit.
3. Only the EP dropdown on the conditional-effects page; no restructure.
4. CE-N1 and CE-N2 are fixed in PR 1.
5. Two PRs: (a)+(b) and (c)+(d).
6. Coordinator 11-26 00:24Z: PR 1 also moves X124 to delivered in cleverly-tmle docs/roadmap.md (table row :89, section :644, a roadmap-delivered.md row) and fixes X120's dependency cell that names X124.
