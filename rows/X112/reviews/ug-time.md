# Docs review: user guide, longitudinal and survival pages

Pages: `docs/user-guide/longitudinal.md` (1,096 lines) and `docs/user-guide/survival.md` (778 lines)
in `esbraun/cleverly-tmle` at `origin/main` d30703e (PR #750). Method: read both pages whole, read the
code and technical-reference pages behind them, read the 0.2.5 to 0.2.8 release notes for shipped
features, then ran the page's own examples and probes in a fresh venv (`pip install -e .[all]`, 0.2.8
code). Nothing was edited and no PR was opened. The full test suite was not run.

Verification tags: **[ran]** I executed it at d30703e and saw the result. **[read]** read in code or in
a technical-reference page, not executed. **[guess]** inferred, not confirmed.

Counts: **4 STALE, 9 MISSING-USE, 4 MISSING-PAGE** (17 findings). Claims I checked and found current are
listed at the end, so the next reviewer does not redo them.

## Suggested roadmap groups

Highest value first. Each group is one natural PR or one small row.

| group | findings | size | why it goes first |
| --- | --- | --- | --- |
| A. Correct four false or misleading sentences | S-1, S-2, S-3, L-1 | S | a reader acts on each one: S-1 and S-2 tell people a check does not exist when it does, S-3 says a method accepts a setting it refuses |
| B. Continuous-time survival page: finish the result surface and add the tutorial | S-4, S-5, X-3 | M | the newest shipped method has one worked example on the page and no tutorial; its `curve`, `contrast`, `refute` and band are undocumented in the guide |
| C. Dose-shift policies over time | L-2 | M | shipped and studied (six registered studies), documented only in a technical page and one tutorial, and the default ratio route has weaker evidence than the route the tutorial uses |
| D. Working-model summaries of a risk curve or a longitudinal mean | L-3 | M | shipped with three registered studies, four sentences in the guide, no example, nothing on the survival page |
| E. Other estimators on survival outcomes | S-6 | M | SDR, sequential g-computation and IPW, the parametric g-formula and IPSI all fit survival and competing-risk outcomes; the survival page never says so |
| F. Clustered and known-mechanism longitudinal designs | L-4, L-5 | M | `cluster_variance="jackknife"` shipped in 0.2.8 and appears in no reader page; known node mechanisms have a registered study and no section |
| G. Plots, diagnostics and tutorial cross-links | S-7, L-6, L-7, X-1, X-2 | S | each is a missing pointer to something that already exists |

## STALE

### S-1. `assess()` paragraph says refutation and sensitivity do not run on a continuous-time fit
- Kind: STALE. Page: `survival.md:237-242`. Size: S.
- The page says the refutation tests and the sensitivity analyses "do not run on this fit yet" except
  the E-value. `ContinuousSurvivalResult` has run `refute()` (placebo, random common cause, subset),
  `diagnostics.truncation_curve()` and `sensitivity.simulated_confounding()` since 0.2.6 and 0.2.7.
  The same page says so at `survival.md:749` and `:765-771`, so it contradicts itself.
- Evidence: release notes 0.2.6 (lines 76-81: `diagnostics`, `sensitivity`, refit, `refute()` and
  `truncation_curve` run) and 0.2.7 (lines 59-62: placebo and subset verdicts from
  `refuter-calibration-continuous-survival`; `simulated_confounding` runs). Code:
  `src/cleverly/validation/_continuous_survival_refute.py:1-40` (`_RUNS`: "The placebo,
  random_common_cause and subset tests run on this fit"), `src/cleverly/_continuous_survival_family.py:1-20`,
  `src/cleverly/survival/diagnostics.py:395` (`continuous_truncation_curve`). **[ran]** `assess()` on the
  page's own fit prints "Checks run: 3, Not run: 13": refute and truncation curve need a direct call,
  `simulated_confounding` needs a grid, the E-value needs the two risks, and the omitted-variable,
  marginal-bound and missingness-tilt rows refuse with a reason.
- Fix: replace the sentence with what runs, how to call it, and what refuses: `result.diagnostics.refute()`
  runs placebo, random common cause and subset (the placebo and subset readings print a verdict only
  inside the `refuter-calibration-continuous-survival` scope); `truncation_curve()` runs;
  `simulated_confounding(...)` and `evalue(...)` run when called with their arguments; the
  omitted-variable bound, the marginal bound and the missingness tilt refuse; negative controls and the
  generated-outcome checks refuse (roadmap X105).

### S-2. "No simultaneous band is drawn, because this fit did not compute one"
- Kind: STALE. Page: `survival.md:255-258`. Size: S.
- The sentence is true for a direct `ContinuousSurvivalTMLE(...)` fit (its `simultaneous` defaults to
  `False`), but the page's own fit comes from `CausalStudy.estimate`. The study route turns the band on
  whenever the setting is unset, so that fit holds a multiplier band and `curve(...)` draws it.
- Evidence: **[ran]** `exact_risks.simultaneous` is a `SimultaneousBands` for the page's example.
  **[read]** `src/cleverly/survival/data.py:296-298` (`"simultaneous": True if inference.simultaneous is
  None`), `src/cleverly/plotting/_continuous_curve.py:200-206` (draws `result.simultaneous` unless
  `band="bootstrap"` or `"none"`), `:426-433` (the note "The simultaneous band drawn is the multiplier band").
- Fix: say the figure draws the multiplier band when the fit holds one (the study route does by default; a
  direct engine fit needs `simultaneous=True`), and name `band="bootstrap"` and `band="none"`. The same
  fit also reports `rr_regimen[...]` risk ratios beside the differences **[ran]**; the page's remark that
  `RegimeContrast` "reports only differences" (`:117-118`) is correct for grid fits, so add a clause only
  where the continuous fit is described.

## MISSING-USE

### S-4. The continuous-time result surface is shown through three methods only
- Kind: MISSING-USE. Page: `survival.md:156-331`. Size: S.
- The section uses `rmst`, `rmtl` and `ratio`. `ContinuousSurvivalResult` also has `curve()`,
  `contrast()` (smooth contrasts with delta-method inference), `to_dict()`, `to_frame()`,
  `plot(measure="rmst" | "rmtl", band=...)`, `refute()`, `truncation_curve()` and `max_memory_bytes=`,
  `n_jobs=` and `variance=` on the engine. `curve(scale="survival")` is refused with two or more causes
  **[ran]**, a refusal the page does not mention (the grid fits' `ratio(view="survival")` has the same rule).
- Evidence: `src/cleverly/survival/result.py:1291` (`curve`), `:1439` (`contrast`), `:1548` (`ratio`), `:1735`
  (`rmtl`), `:1793` (`rmst`), `:1863` (`to_dict`); `src/cleverly/plotting/_curves.py:178-250` (`measure`,
  `band`); release notes 0.2.6 line 45-48, 0.2.7 lines 54-64.
- Fix: add a short table after the restricted-means example: one row per call and what it returns,
  including `contrast` for a difference of two cause-specific risks and the survival-view refusal.

### S-5. Continuous-time fits show no figure of the risks over time and no refutation example
- Kind: MISSING-USE. Page: `survival.md:244-268`. Size: S.
- The page draws `curve(exact_risks)` but never shows `plot(band="bootstrap")`, the restricted-mean
  figure (`measure="rmst"`) or a `refute()` call, although 0.2.6, 0.2.7 and the study
  `refuter-calibration-continuous-survival` exist for them. The grid fits (`survival.md:29-111`, `:333-365`)
  print `.curve()` frames and never draw `cleverly.plotting.curve(result)`, the figure the plotting module
  describes for "a longitudinal fit with a report at each time point". Only `overlap` is drawn there.
- Evidence: `src/cleverly/plotting/__init__.py:1-40` (plot table), release notes 0.2.6 lines 112-128.
- Fix: add one `cleverly.plotting.curve(...)` call with a sentence to the grid and the hazard sections,
  and one `refute()` call to the continuous section after S-1's rewrite.

### S-6. Other estimators of a survival or competing-risk curve are not mentioned
- Kind: MISSING-USE. Pages: `survival.md` (whole), `longitudinal.md:585-682,771-826,828-893`. Size: M.
- `method="sdr"` (`SDRMethod`), `SequentialGComputation`, `SequentialIPW`, the parametric g-formula (with
  `hazard_learner=`; its competing-risk cumulative incidence is row `G29.g3`) and `IPSI`
  (`IncrementalEffect`) accept survival outcomes. **[ran]** `tmle`, `sdr`, `gcomp` and `ipw` fit a
  two-cause `TimeToEvent` fit with `eliminate=`; the study route took `SDRMethod()` on the same design.
  The survival page names none of them. The longitudinal sections for these estimators use end-of-study
  outcomes only. A reader who wants the sensitivity check "does a plug-in agree" on a risk curve cannot
  find that it exists. One refusal a survival reader needs: `method="sdr"` and `method="ipsi"` refuse
  `survival_model="hazard"` and `isotonic=True` (`src/cleverly/methods.py:215-219`).
- Evidence: `docs/technical-reference/longitudinal-tmle.md:2801-2820` ("survival, competing risks ...
  behave as they do for LTMLE"), `docs/technical-reference/parametric-gformula.md:104,227`, tests named
  there (`tests/unit/test_sdr_e2e.py`).
- Fix: one section, "Other estimators of the same risk curve", with a table (estimator, what it reads,
  when to use it, what it refuses on a survival outcome) and one short example.

### L-6. The Diagnostics section omits balance over time and the cost controls of `refute()`
- Kind: MISSING-USE. Page: `longitudinal.md:1009-1071`. Size: S.
- `covariate_balance(result)` returns a balance over time for a longitudinal, discrete-time survival or
  IPSI fit (Jackson 2016; 0.2.6) and is documented in `results-assessment.md:715-765`, but the longitudinal
  Diagnostics section does not link it. The section describes `refute()` but not the 0.2.8 additions that
  matter for panels: `planned_refits(...)`, `sample_limit=` and `checkpoint=` with `progress=`. A refute
  call on a long panel is the most expensive thing on the page.
- Evidence: release notes 0.2.6 lines 37-43, 0.2.8 lines 31-44; `docs/technical-reference/longitudinal-tmle.md:2011-2078`.
- Fix: two sentences and links under Diagnostics.

### L-7. Plots on the longitudinal page stop at overlap, weights, learners and calibration
- Kind: MISSING-USE. Page: `longitudinal.md:57-77`, `:390-533`, `:905-959`. Size: S.
- `cleverly.plotting.curve` (the risk or mean curve over time), `repeats` (the fold-draw spread, 0.2.6),
  `bootstrap` (is the bootstrap distribution normal) and `influence` (how few rows carry the interval) each
  answer a question the page asks in prose in the sections on repeated fold draws, the bootstrap and the
  influence report. None is shown.
- Evidence: `src/cleverly/plotting/__init__.py:15-30`, release notes 0.2.6 line 127-128.
- Fix: one plotting call and its question per section.

### L-5. Known treatment and censoring mechanisms over time have no section
- Kind: MISSING-USE. Page: `longitudinal.md:100`, `:882`. Size: S.
- `treatment_probabilities=`, `censoring_probabilities=` and `mechanism_law=` appear in the `LongPanel`
  table and one IPSI table row. A sequentially randomized design is the standard use for them. The page
  gives no example, and `data-design.md#known-chances-beside-weights` is a point-treatment page
  (its three examples use `treatment_probabilities={0: ..., 1: ...}`).
- Evidence: `docs/technical-reference/longitudinal-tmle.md:1732-1851` ("Known node mechanisms"), the
  registered study `known-node-mechanisms-ltmle`, release notes 0.2.6 lines 12 and 93.
- Fix: a short section with one example that passes a node's known probabilities and shows the support
  label; link the study.

### L-8. `LearnedRegimen` has no code
- Kind: MISSING-USE. Page: `longitudinal.md:302-316`. Size: S.
- The section tells the reader to "fit `LTMLE(regimens=LearnedRegimen())`" with no code, no output and no
  mention of `result.learned_regimen`. No tutorial uses it (`grep LearnedRegimen docs/examples/*.ipynb` finds none).
  The refusals that matter in practice (two nodes only, at least two folds, no `n_bootstrap`, no
  `repeats`, a `pseudo_learner` that selects by internal cross-validation) are only in the technical page's
  table (`longitudinal-tmle.md:1852-1935`).
- Fix: one runnable example with `LearnedRegimen`, a sentence on the record, and the three refusals a
  first user hits, with the link.

## MISSING-PAGE

### L-2. No section for a continuous dose or a dose shift over time
- Kind: MISSING-PAGE. Page: `longitudinal.md` (mention only at `:421-424`; `survival.md:80-82,615-621` for one baseline dose). Size: M.
- The page never shows how to declare a continuous treatment node (`continuous_treatment=`, a `Support`
  band, `Shift`, `Scale`, `ModifiedPolicy` with `Piece` maps), what a policy does at a dose above its cap,
  or which ratio route is the default. The only reader-facing explanation is the
  `sequential-pricing` tutorial; `estimands.md:466-520` covers the point-treatment form.
- The ratio-route default matters for what to claim. `ModelSpec.ratio` defaults to `"density"` (histogram
  density, `density_bins` growing with n; `src/cleverly/methods.py:456-461,514`, `estimator.py:9444`). The
  registered cells that test the default density read "oracle bins that grow as n^(2/3), 320 at n = 2,000"
  (`longitudinal-tmle.md:836-840`), the learned-density arms of `mtp-pricing` publish as reporting,
  censoring at a dose node is covered only on the cross-fitted classifier route at three nodes
  (`mtp-pricing-censored`), and the tutorial uses `ratio="classifier"`. A reader following the guide gets
  the default and no hint that the evidence is on the other route.
- Also missing: a continuous outcome needs `Targeting(q_bounds=...)` or the fit refuses
  (`longitudinal-tmle.md:850`); a `variance="policy_weighted"` refusal list (it refuses censoring,
  weights, clusters, vector nodes, held treatments, tuned caps: `estimator.py:543-600`); vector nodes
  with a continuous component (`longitudinal-tmle.md:856-925`); data-tuned caps (`DoseQuantile`,
  `SupportBoundary`); the risk-ratio tilt `RiskRatioTilt`, which `longitudinal.md:891` names without a
  declaration.
- Evidence: technical page `longitudinal-tmle.md:746-925`; studies `longitudinal-modified-treatment-policies`,
  `mtp-pricing`, `mtp-pricing-censored`, `mtp-boundaries`, `mtp-tuning`, `vector-modified-treatment-policies`;
  tutorial `sequential-pricing.ipynb`. None of those studies is linked from either page (checked by
  searching both pages for each study file name).
- Fix: add "Shift a continuous dose over time" after "Declare a stochastic policy": declaration, the cap,
  the two ratio routes with the evidence statement, the `q_bounds` rule, and a link to the tutorial.

### L-3. Working-model summaries (MSM) over time have no example and no survival section
- Kind: MISSING-PAGE. Pages: `longitudinal.md:895-903`, `survival.md` (only `:495`). Size: M.
- `MSMProjection(model=MSM(...), regimens=..., horizons=...)` and `LTMLE(msm=...)` project regimen means
  onto a working model, including the coefficients of a risk curve through `survival_model="hazard"` with
  `targeting="one_step"` (0.2.5; support rows `G60`, studies `hazard-msm`, `ordinary-longitudinal-msm-projection`,
  `cross-fitted-longitudinal-msm-projection`). The longitudinal section is four sentences without a
  declaration or output; the survival page does not say that a curve can be summarized this way.
  `examples/msm-projections.ipynb` contains no `LongitudinalTreatment` or `TimeToEvent` (counted in the
  notebook source).
- Evidence: `docs/technical-reference/msm-projections.md:110-205`, `:165-171`; `src/cleverly/study.py:2980`.
- Fix: a short section on each page, with one projection of a risk curve onto a line in time or a spline,
  its coefficient table and the refusals (rank-deficient grid, `isotonic=True`, `variance="policy_weighted"`).

### L-4. Clustered and weighted longitudinal fits: no section, and `cluster_variance="jackknife"` is in no reader page
- Kind: MISSING-PAGE. Page: `longitudinal.md` (`cluster=` only at `:98,104`, floors only inside the bootstrap
  section `:399-406`). Size: M.
- 0.2.8 shipped `LTMLE(cluster_variance="jackknife")`, the delete-one-cluster jackknife with a Student t
  reference (`estimator.py:9365-9380`; release notes 0.2.8 lines 52-55). `grep -rn jackknife docs/user-guide`
  returns nothing; only the technical reference, the roadmap and release notes mention it. The per-family
  few-cluster floors (6 in sample, 4 cross-fitted, 20 otherwise) appear only as a bootstrap caveat, though
  they decide whether any clustered longitudinal interval is printed. Survey or known weights over time
  (`weights=`, `weights_estimated=`) have no section either.
- Evidence: `docs/technical-reference/longitudinal-tmle.md:2525-2606` ("Clusters"), studies
  `few-cluster-floor-cross-fitted-ltmle`, `clustered-cross-fitted-longitudinal-tmle`,
  `few-cluster-cross-fitted-longitudinal-tmle`, `cross-fitted-weighted-end-of-study-longitudinal-tmle`.
- Fix: a "Clustered units and weights" section: when to declare `cluster=`, the floors and what prints
  below them, the jackknife and its requirements (GLM nuisances, no bootstrap, `repeats=1`, no continuous
  node), and the weights contract.

## Cross-page and tutorial gaps

### X-1. Tutorials that exist but are not linked where the topic is taught
- Kind: MISSING-USE. Size: S.
- `separable-effects.ipynb` is not linked from the separable section (`survival.md:441-485`). `weekly-outcomes.ipynb`
  (repeated outcomes, SDR, IPSI), `model-based-over-time.ipynb` (g-formula, blip models) and
  `sequential-pricing.ipynb` (dose shifts) are not linked from the matching longitudinal sections
  (`:534-583`, `:684-826`, none for dose shifts). Found by listing every `examples/*.ipynb` link in both pages:
  only `sequential-offers`, `discharge-to-readmission` and `longitudinal-survival` appear.
- Fix: one link sentence per section.

### X-2. Tutorials that do not exist for shipped options these pages teach
- Kind: MISSING-PAGE (tutorial). Size: M each, so list for triage, not a single item.
- No tutorial fits `TimeToEvent(grid="continuous")` or `ContinuousSurvivalTMLE` except one cell in `plots.ipynb`.
  None fits `SurvivalDRTMLE` (the only `DRTMLEMethod` use is `randomized-pilot.ipynb`, a point-treatment
  design **[ran: checked the notebook source for `TimeToEvent` and `LongitudinalTreatment`]**), `LearnedRegimen`,
  `isotonic=True`, `markov_order=` or `node_bounds=`. Found by grepping each name in `docs/examples/*.ipynb`.
- Fix: the continuous-time tutorial is the one worth a row (a clinical trial with relapse and death, exact
  times, restricted means, the bands, `refute()`), and it feeds group B. The rest need only the user-guide
  examples above.

### X-3. The continuous-time section carries no pointer to its limits in one place
- Kind: MISSING-USE. Page: `survival.md:156-331`. Size: S.
- The support rules are correct but spread over four paragraphs: share of events 40% to 85% for risks,
  67% to 85% for restricted means, n of at least 500 for two causes and 1,000 for one, three or restricted
  means, cross-fitted fits only, default libraries, `variance_rel_sd` at most 0.246, jump bound makes
  everything experimental. The page states the share rules and "from 1,000 people" for one and three causes,
  but not the n floor of 500 for two causes, the cross-fit requirement or the relative-SD floor
  (`src/cleverly/survival/result.py:30-60,252-330`). **[ran]** On the page's example, `rmst` and `rmtl`
  read `experimental` and the ratio reads `supported`, as the page says.
- Fix: one table of the label rules, linked from the study page's limits section.

## Checked and current (no finding)

- **[ran]** The first, second and continuous-time examples of `survival.md` run on d30703e. The
  printed labels match the prose: the 0.5 risks read `experimental`, the time-2 relapse risks read
  `supported`, the time-2 ratio reads `supported`, `rmst` and `rmtl` at 2.0 read `experimental`.
- **[ran]** `RegimeContrast` on a grid fit reports differences only (`ate_regimen[...]`); `ratio` on it raises
  `KeyError` naming the keys it holds, so the page's switch to `RegimeMean` is needed.
- **[read]** Memory numbers in `survival.md:209-218` match `continuous-time-survival.md:475-535` (0.7 GB,
  0.4 GB, 0.3 GB, `variance="switched"` and `"influence_curve"`).
- **[read]** Study numbers in `longitudinal.md`: cross-fitted study 0.9797 to 1.0130 over 1,600 replications
  (`cross-fitted-end-of-study-longitudinal-tmle.md:51,168`); learned-regimen study 0.954 over 1,200
  (`learned-regimen-ltmle.md:34,51`); the 2 GiB path limit (`hazard.py:2051`).
- **[read]** `SurvivalCTMLE` reports points with a plug-in diagnostic and no interval (status
  `working_mechanism_plugin`); `SurvivalDRTMLE` refuses two or more causes. **[ran]** both messages.
- **[read]** The longitudinal simulated-confounding scope at `longitudinal.md:1062-1065` matches roadmap
  F13; `evalue` runs on a binned `TimeToEvent` fit only (`sensitivity/evalue.py:496-510`).
- **[read]** `LongPanel` fields: the table at `longitudinal.md:87-100` lists every argument except
  `continuous_treatment`, `treatment_support`, `dose_atoms`, `outcome_family`, `weights_estimated` and
  `eliminate` (`study.py:1848-2100`); fold these into the L-2 and S-3 edits.
- **[read]** A statement I could not confirm either way: the 0.2 s per bootstrap resample on 64,000 rows
  (`longitudinal.md:519-522`, labelled a development measurement). **[guess]** it is still true.

## Outside the two pages (one observation)

- **[ran]** `SDR(..., n_folds=1, n_bootstrap=20)` prints percentile bootstrap intervals and a bootstrap
  band, while `docs/technical-reference/longitudinal-tmle.md:2801-2812` says the SDR full-refit bootstrap
  "reports `bootstrap sd` with no percentile inference". The user page (`longitudinal.md:529-533`) agrees
  with the code. The technical row looks stale; a reviewer of that page should check it.

## Skipped as style

- `longitudinal.md:409-410` repeats the three long-horizon study links already given at `:254-257` and
  names the support rows `G46`, a term the reader pages avoid. `survival.md` uses "regimen" and
  "targeting" in code comments only after defining them.
