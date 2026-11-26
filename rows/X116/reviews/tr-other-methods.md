# Docs review: technical reference, survival, dose, effects and DR-TMLE pages

Reviewer thread: tr-other-methods. Reviewed `esbraun/cleverly-tmle` at `origin/main` d30703e (2026-11-25).
Read-only review; no docs or code were edited and no PR was opened. Plans main at the time: 90056d6.

Pages:

- `docs/technical-reference/continuous-time-survival.md` (711 lines)
- `docs/technical-reference/dose-response.md` (289)
- `docs/technical-reference/conditional-effects.md` (1,014)
- `docs/technical-reference/msm-projections.md` (389)
- `docs/technical-reference/dr-tmle/` (index, supported-estimands, theorem, targeting, nuisance-conditions, diagnostics, validation-programme; 1,881 lines)

## Summary

These pages are in good shape. Nearly everything that can drift mechanically held up: every backticked
identifier exists in `src` or `tests`; every constant and default I read (jump bound, floors, block sizes,
failure share, sparse threshold 0.125, support floor 50, 40-cluster threshold, `max_outer` 50, `INNER_FOLDS` 5,
`TARGETING_MIN_TOP_ROWS` 50 and 200, `BLOCK_BYTES` 64 MiB) matches code; every roadmap anchor resolves except
four retired ids; the quoted counts of passed rows and cells match the committed `tests/canonical/*/performance-tests.csv`
and `properties.csv` (for example 27 dose-response rows with minimum coverage 0.9215, 12 continuous-survival rows with
coverage 0.942 to 0.952 and SE ratio 0.991 to 1.032 over 7,600 fits, 56 and 37 gated cells for projection-compositions
and projection-evidence). The conditional-effects P1 compositions (CDE projection, declared final learner, band label,
score compositions) and the continuous-survival X6 work (jump bound, bootstrap, causes, `n_jobs`, switched variance)
are all described and match code.

The findings are therefore few and mostly about what a reader cannot find, not about wrong statements.

Counts: STALE 2, MISSING-USE 4, MISSING-PAGE 4 (10 findings), plus 2 watch items that are not stale today.
Sizes: S 6, M 3, plus one L outside this brief (MP4, a continuous-time survival tutorial, which belongs to the
Examples reviewer).

What I did not verify (guesses are marked inline): I ran no code (the container has no `cleverly` install), so refusal
rows were checked by reading the raising code, its message text and the roadmap row, not by calling them. I did not
re-derive any formula or read any cited paper.

---

## STALE

### ST1. Dose-response page says the npcausal comparison is pending, but it has run

- kind: STALE, size S
- where: `dose-response.md:287-289` ("That study is declared, and its runs are pending a local R run"); also the
  last sentence of "Validation" at `dose-response.md:286` ("It has no comparator") sits in the same paragraph.
- evidence: `tests/canonical/dose_response_npcausal/` holds the declared run (manifest, `performance-tests.csv`,
  `equivalence.csv`, `failure-accounting.csv`, R and Python replicates). The study page
  `method-evidence/dose-response-npcausal.md` ("Results of the declared run") reads: 12 of 12 truth rows pass,
  3 of 6 paired rows pass, three are red under `reporting`. The validation grid row
  (`method-evidence/validation-grid.md:108`) and `method-evidence/red-cells.md:225-226` say the same, and
  `roadmap.md:600-601` names the owners `X93-upper-dose-calibration` and `X93-failure-worst-case`.
- why it matters to a reader: a statistician reading the page believes there is no R comparison and no known
  weakness. In fact the run found that at the upper dose (`h = 2`, `a_0 = 3.5`) the interval is too wide, not too narrow:
  SE ratio 1.068, coverage 0.963, calibration excess bound 0.0558 against a margin of 0.05, traced to the pooled-hazard
  conditional density of the dose (`roadmap.md:600`).
- fix: replace the last paragraph of "Validation" with the result (12 of 12 truth rows, 3 of 6 paired rows, three red
  cells with their owners, link to the red-cell list) and add one sentence under "Support label" or "Support" that the
  fitted-density SE is conservative at an upper dose in the comparison law, owned by X93. Keep the statement that the
  study compares only on a line-shaped curve.

### ST2. Retired roadmap ids used as bare names that no longer resolve

- kind: STALE, size S
- where:
  - `dr-tmle/supported-estimands.md:33` ("RM19 measured the two routes ...") and `dr-tmle/targeting.md:134`
    ("RM19 measured the prime ...");
  - `dr-tmle/targeting.md:227` ("Probe P1 (X83)");
  - `dr-tmle/theorem.md:574` ("RM40's pre-declaration probe", with `reviews/rm41/probe.py`);
  - `msm-projections.md:321` and `:333` (RM13, RM27, linked to roadmap.md at commit 4ce96cda).
- evidence: `roadmap.md` and `roadmap-delivered.md` have no RM19, RM13, RM27 or X83 entry (`grep` over both). RM40 does
  resolve in `roadmap-delivered.md:34`. The RM13 and RM27 links are pinned to commit `4ce96cda...` and the anchors
  (`#rm13-...`, `#rm27-...`, `#what-the-localization-design-found`) do not exist at HEAD; the pinned URLs presumably still
  render, but I did not fetch them (guess).
- why it matters: the reader meets a name with no definition. The numbers around each (2,000 draws, `n = 3000`,
  the 0.000833 to 0.001718 increment) are fine.
- fix: say what was measured in words ("a localization study on 2,000 fresh draws of the binary law at n = 3,000")
  and cite the evidence file or the pinned commit once, not the retired id. For RM40, link `roadmap-delivered.md`.

### Watch items (not stale today)

- W1. `continuous-time-survival.md:327` ("Neither has run") and `:710` ("No study has run on the full-refit bootstrap")
  become stale when X6 part D lands. Project memory says the in-sample bootstrap run was started locally on 2026-11-24 and
  is expected to take about five days, with the cross-fitted run after it. The page owner of that PR should change
  the support table at `:304-308` (label reasons stay experimental unless the study gates it) and these two sentences.
- W2. `conditional-effects.md:527` and `:919` say the `grf` and hte3 comparators are pending. `roadmap.md:1735` and
  `:1846` agree, so this is correct while the R comparator queue is idle-gated.

---

## MISSING-USE

### MU1. The refutation cost paragraph does not mention the cost tools that now exist

- kind: MISSING-USE, size S
- where: `continuous-time-survival.md:426-430` ("A refute ... costs 60 refits ..."), and the Memory section.
- evidence: `refute(result, sample_limit=m)` shipped in 0.2.8 (release notes 0.2.8:43, `roadmap.md:638`, owner page
  `validation-methods.md:3177`) and the continuous-time fit counts as a supported family
  (`src/cleverly/validation/_sampled_refute.py:302`). `planned_refits()` and the continuous-time preview
  (`ContinuousSurvivalTMLE._planned_fits` and `_planned_refit`, `survival/engine.py:736` and `:849`, including the
  bootstrap refits) are described only in `docs/user-guide/results-assessment.md` and `methods-learners.md`.
- fix: add two sentences after the cost figures: the refits can be counted before they run with `planned_refits()`, and
  `sample_limit=` refits on a random part of the units; link `validation-methods.md` for the rule. No new claim is needed.

### MU2. The two continuous-dose summaries do not point at each other

- kind: MISSING-USE, size S
- where: `msm-projections.md` (the "On a continuous dose" paragraph at about line 52 and "Variations"), and
  `dose-response.md:80-85`.
- evidence: `dose-response.md` says the weight form follows "the shipped continuous MSM" and links
  `msm-projections.md`; the reverse link is absent (`grep -i dose-response msm-projections.md` is empty). The two
  answer different questions with different guarantees: the continuous MSM (identity link supported only in sample or
  as calibrated under cross-fitting; no study of a nonlinear truth, `msm-projections.md:387-389`) against a kernel-smoothed
  curve with its own band and measured configurations.
- fix: one sentence in the MSM page under "What this solves" saying that a continuous dose can also be read as a
  kernel-smoothed curve at declared doses and bandwidths, with a link to `dose-response.md`, and stating which one has a
  simultaneous band and which has a registered study of cross-fitted fits.

### MU3. DR-TMLE refusal list misses the known-score form

- kind: MISSING-USE, size S
- where: `dr-tmle/supported-estimands.md`, "Refused by name" table (`att` / `atc` row, line about 190).
- evidence: `DRTMLE.__init__` raises `known_score_engine_refusal("DRTMLE")` for `conditional_form="known_score"`
  (`estimators/drtmle.py:661-662`; `data/known_mechanism.py:170-189`, `api_redirection`, names
  `TMLE(conditional_form="known_score")`); `CTMLE` does the same (`estimators/ctmle.py:2421`). Neither
  `scope-and-refusals.md` nor the DR-TMLE pages mention it (`grep conditional_form` over `docs/technical-reference` finds only
  `evidence.md:216` and the known-score ATT study page). The page's `att` / `atc` row says "no reduced-dimension derivation", which is true of the arm-mean
  form but leaves a reader who wants the efficient known-score ATT (X35, shipped 0.2.6) without the redirect.
- fix: add one row, "`conditional_form="known_score"`: `api_redirection`; the known-score ATT and ATC are a point `TMLE`
  report, see the known-score ATT study", and the same row in `scope-and-refusals.md` (owner of the refusal list).

### MU4. MSM page has no section on what the assessment surface reads

- kind: MISSING-USE, size S
- where: `msm-projections.md` (no assessment section; the closest text is the declaration table).
- evidence: `tests/unit/test_continuous_msm_assessment.py` pins that a continuous-dose MSM declares `support` as
  unavailable ("dose-grid support diagnostic"), while `score_equations` and `nuisance_models` run;
  `validation-methods.md:875` and `:2003-2008` hold the sensitivity and replay boundaries, and `scope-and-refusals.md:95`
  holds the missing-outcome refusal. The dose-response and continuous-survival pages each carry an operation table; the MSM
  page, which also covers a continuous dose and the longitudinal hazard fit, does not.
- fix: add a short "Assessing a projection" table (rows that run, rows unavailable, with the owning page linked for each),
  copying no case list, per the "facts a reader page borrows" rule. Check the table against `assessment_capabilities`.

---

## MISSING-PAGE

### MP1. Continuous-time survival has no table of settings by route

- kind: MISSING-PAGE, size M
- where: `continuous-time-survival.md`, "Initial fits" and "What is refused"; there is no settings table.
- evidence: `ContinuousSurvivalTMLE.__init__` (`survival/engine.py:525-556`) takes about 25 settings; the page names about
  half of them in running text. The page never mentions `norm=` (`"covariance"`, `"variance"`, `"euclidean"`), `tilt=`
  beyond the mutation control, `step_size`, `learner_folds`, `n_folds` (only "ten folds"), `tol`, `arms`, `reference`,
  `causes`, `multiplier_kind`, `n_multiplier`, `band_scale` (mentioned once for the bootstrap band), `bootstrap_interval`
  by value only. `MEASURED_DEFAULTS` (`survival/result.py:121-132`) lists the ten settings a `supported` label requires,
  which is the single most useful list for a reader and is not on the page. The two routes differ too:
  `continuous_kwargs` (`survival/data.py:214-307`) reads only cross-fit, folds, treatment learner, `g_bounds`,
  `max_iter`, `step_size`, `tol`, `alpha`, the band settings, `n_bootstrap` and the runtime settings, and turns the band on
  by default (`simultaneous=None` becomes `True`) where the class default is `False`. `restricted_horizons=`,
  `hazard_library=`, `censoring_library=`, `variance=`, `bootstrap_interval=`, `max_memory_bytes=`, `norm=` and `tilt=` are
  reachable only on the class.
- fix: a table with columns setting, default, who reads it (class, study route), and whether a non-default value changes
  the support label (from `MEASURED_DEFAULTS`). That also tells the study-route reader why `RMST` needs the class.

### MP2. Hazard learners and the Cox separation behavior are undocumented

- kind: MISSING-PAGE (small section), size M
- where: `continuous-time-survival.md`, "Initial fits" (lines 30-46) and "What is refused" (593-618).
- evidence:
  - `survival/cox.py` ships `CoxHazard(terms, penalty)`, `StratifiedNelsonAalen(by)`, `HazardSelection`, `select_hazard`,
    all exported from `cleverly.survival`. They appear in no reader page: `grep` for each name over `docs` hits only
    `release-notes-0.2.7.md`, `docs/api/object-index.rst` and `docs/api/methods.md`.
  - Fix-17 (commit d7feb9a, 2026-11-18) changed fit behavior on separated data: a monotone partial likelihood now stops along
    its Newton path inside the resolved range and emits a `ConvergenceWarning` naming the diverging columns
    (`cox.py:318-340`), with `monotone_likelihood_` set. The page says nothing; the `penalty=` and `StratifiedNelsonAalen`
    remedies appear only in the warning text.
  - Library rules that raise: more than one member must all be `CoxHazard` (`CapabilityError`, `implementation_gap`, roadmap X6,
    `cox.py:646-651`); a library whose every member has a non-finite cross-validated loss raises `DataError`
    (`cox.py:667-673`). Neither is in "What is refused".
- fix: a short subsection "Hazard learners" after "Initial fits": the three term sets, the ridge `penalty=`, the stratified
  Nelson-Aalen as a single-member option, the monotone-likelihood warning and what a statistician should read from it (the fit
  is not the maximum, the hazards go to their limit, positivity is the usual cause), and two added rows in "What is refused".
  I did not check whether a monotone-likelihood fit changes the support label; I believe it does not (no read in
  `survival/result.py`), which the subsection should state or the label should read (guess).

### MP3. The drift-corrected survival TMLE is documented only at the end of the DR-TMLE theorem page

- kind: MISSING-PAGE, size M
- where: `dr-tmle/theorem.md:717-774` ("Time-to-event outcomes"); absent from `dr-tmle/index.md`,
  `supported-estimands.md` (which opens "A discrete point treatment and the `mean` group") and `diagnostics.md`.
- evidence: `SurvivalDRTMLE` (`longitudinal/drift.py:1509`, `max_iter=200`, `result.drift` of `DriftRecord`) has its own
  estimator, estimand (risk at horizons), stopping rule, refusals (an estimated treatment mechanism with declared
  censoring), evidence study (`method-evidence/survival-dr-tmle.md`) and support rows (`G51.*`). The technical-reference
  index row 52 links straight to the theorem anchor, so a reader who enters through `dr-tmle/index.md` never learns that
  the variant exists for survival, and the DR-TMLE entry's "What this solves", "Variations" and diagnostic list all describe
  point treatment only. The user guide mentions it in `survival.md`.
- fix: either a "Time-to-event" row in `dr-tmle/index.md` "Variations" and a scope sentence at the top of
  `supported-estimands.md`, or move the section to `dr-tmle/survival.md` with its refusal table, support rows and diagnostics,
  and link it from the index.

### MP4. Cross-scope pointer: no example notebook for continuous-time survival or the DR-TMLE variants

- kind: MISSING-PAGE (outside this brief), size L, for the Examples reviewer
- evidence: `docs/examples/` has no continuous-time survival notebook (`grep` for `ContinuousSurvivalTMLE` and
  `grid="continuous"` finds only `plots.ipynb` and `user-guide/survival.md`), although the engine, its bootstrap, restricted
  means, risk ratios and assessment are all shipped and `supported`. `randomized-pilot.ipynb` is the only DR-TMLE example
  and it presents DR-TMLE as adding nothing there. `docs/examples/index.md` has no dose-response-with-strata or controlled
  direct effect projection example either (`conditional-effects.ipynb` covers the projection; I did not open it to see
  whether it shows `ControlledDirectEffect`).
- fix: leave to the Examples review; this reviewer only reports the missing pairing.

---

## Candidate roadmap grouping (for the coordinating thread)

1. One docs item for the survival pages: MU1, MP1, MP2 (one `continuous-time-survival.md` PR, sizes S + M + M), plus the W1
   update when X6 part D lands.
2. One docs item for dose, MSM and DR-TMLE hygiene: ST1, ST2, MU2, MU3, MU4 (small edits on four pages, plus the matching
   row in `scope-and-refusals.md`). ST1 is the only one that changes what a reader believes.
3. One docs item for the DR-TMLE survival entry: MP3.
4. MP4 goes to the examples group.

Each of these changes a data-scientist-facing fact only through links; all edited pages are statistician pages, so the
reader-review step in the guide does not apply, but `python -m tests.prose` and the ledger update do, per the CLAUDE.md
documentation procedure.
