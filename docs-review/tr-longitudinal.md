# Docs review: longitudinal technical-reference pages

Reviewed at `esbraun/cleverly-tmle` `d30703e` (main, 2026-11-24, after #750; package 0.2.8).

Pages: `docs/technical-reference/longitudinal-tmle.md` (3,659 lines), `sequential-baselines.md`,
`structural-dynamic-effects.md`, `parametric-gformula.md`. No docs or code were edited, and no PR
was opened.

Counts: STALE 9, MISSING-USE 7, MISSING-PAGE 1. Sizes: S 14, M 2, L 1 (L is the optional section for
the survival drift-corrected TMLE, MP1, which is only worth writing if the owner wants a page of
its own rather than the pointer in ST1).

## How the checks were made

- Read each page against `src/cleverly/longitudinal/`, `src/cleverly/_inference_status.py`,
  `src/cleverly/inference/cluster.py`, `src/cleverly/sensitivity/` and the 0.2.7 and 0.2.8
  release notes.
- Ran the shipped estimators on `make_longitudinal(n=200, seed=0)` to confirm behaviour that a page
  states (bootstrap output, keyword refusals). Those runs are marked "ran it" below.
- Compared every constructor keyword of `LTMLE`, `SDR`, `IPSI`, `SequentialGComputation`,
  `SequentialIPW`, `ParametricGFormula`, `StructuralNestedMean`, `SurvivalCTMLE` and
  `SurvivalDRTMLE` with the text of the four pages.
- The pages are mostly current. The X70, X54, X103, X106 memory and heavy-ratio work all has
  a section. The findings below are the exceptions.
- Not checked: the numeric values quoted from studies (tests tie those), the 3,659-line page's
  Memory calibration tables, and anything a `docs/user-guide` or `docs/examples` reviewer owns.
  Guesses are marked "(guess)".

Suggested natural groups for roadmap rows are at the end.

---

## STALE

### ST1. "DR-TMLE has no longitudinal derivation" (M, high value)

- Page: `longitudinal-tmle.md:34`, and the intro table (`:10-30`) has no row for it.
- Evidence: `SurvivalDRTMLE` ships and is exported (`src/cleverly/longitudinal/__init__.py`,
  `longitudinal/drift.py`, Díaz 2019 Section 5, one binary baseline treatment, one event type,
  right censoring). `docs/technical-reference/index.md:52` and `evidence.md:528` list it, with
  support rows G51 and the study `survival-dr-tmle`. The same page even refuses it by name at
  `:1650`.
- Fix: replace the sentence with one that says DR-TMLE has a survival derivation, link
  `dr-tmle/theorem.md#time-to-event-outcomes`, and state its scope in one line. Add a row to the
  intro table ("you want an interval that stays valid when a nuisance converges slowly").
  `available_methods()` text should agree (not checked).

### ST2. Baselines and `ParametricGFormula` bootstrap: "no percentile inference" (S, high value, five places)

- Pages: `sequential-baselines.md:124`, `parametric-gformula.md:214`, `longitudinal-tmle.md:2811`
  (SDR) and `:3177` (IPSI).
- Evidence (ran it): `SequentialGComputation`, `ParametricGFormula`, `SDR` and `IPSI` with
  `n_bootstrap=10..20` print a "Bootstrap" table with `bootstrap SE` and `percentile 95% CI`,
  `bootstrap_interval="bca"` prints a BCa interval on the baselines, and a "Bootstrap sup-t band"
  is printed. Every one reads `experimental`. The same wrong sentence is in code docstrings,
  `longitudinal/estimator.py:9951, 10457, 10682`.
- Fix: say the bootstrap returns a percentile or BCa interval and a sup-t band under the
  `experimental` label, with no registered study for these four estimators. Fix the three
  docstrings in the same change. The `bootstrap_interval=` keyword is also missing from the
  baselines' Settings table (see MU4).

### ST3. Few-cluster floor of the baselines, SDR, IPSI and SNMM "is the LTMLE floor" (S)

- Pages: `sequential-baselines.md:129` ("The few-cluster floor of `LTMLE` applies unchanged"),
  `structural-dynamic-effects.md:216` ("floor of 20 is inherited from `LTMLE`"),
  `longitudinal-tmle.md:3155` (IPSI: "The few-cluster rules of `LTMLE` apply").
- Evidence: since #729 (0.2.8) `LTMLE` has floors 6 (in sample) and 4 (cross-fitted) for one
  measured contrast. `longitudinal_floor_family` (`_inference_status.py:267-289`) returns `None`
  for every estimator but `"tmle"`, so the baselines, `SDR`, `IPSI`, `ParametricGFormula` and the
  SNMM keep the default of 20 (`DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS`).
- Fix: say "20 positive-mass clusters, the default longitudinal floor; only `LTMLE` has lower
  measured floors" on each page, and link `inference.md#clusters`.

### ST4. Clusters text: "a fit with fewer than 4 takes `few_cluster_plugin`" (S)

- Page: `longitudinal-tmle.md:2567` (and the "status" row in the Clusters table, `:2537`).
- Evidence: `cluster_inference_status` (`inference/cluster.py:741-749`): below 3 positive-mass
  clusters the status is `no_cluster_variance_plugin` (point estimate only, no interval), and
  `few_cluster_plugin` is 3 up to one below the floor. For the 4-cluster cross-fitted floor that
  is exactly J = 3.
- Fix: write "3 clusters take `few_cluster_plugin`, fewer than 3 take
  `no_cluster_variance_plugin`".

### ST5. Hazard targeting intro row still says the hazard model needs one baseline treatment (S)

- Page: `longitudinal-tmle.md:21` (the "survival curve that never decreases" row).
- Evidence: the page's own table at `:1176` and the sections at `:1588-1667` say a categorical
  treatment at several nodes, with or without covariates after baseline, is supported (X70 parts
  (a), (b1), (b2); #659, #694; support rows G62, G63.multinode).
- Fix: rewrite the "what it costs" cell to "one baseline treatment, or a categorical treatment at
  several nodes; `targeting="one_step"` when a covariate is measured after baseline".

### ST6. `regimens=` row and intro row call learned rules "outside this contract" (S)

- Page: `longitudinal-tmle.md:2083` ("learned rules need additional inference and are outside this
  contract") and the intro row at `:12` ("a rule learned from the same sample needs additional
  inference that this estimator does not provide").
- Evidence: `LTMLE(regimens=LearnedRegimen())` ships for two binary nodes (section "Learned
  regimens", `:1852`, support row G47, study `learned-regimen-ltmle`).
- Fix: keep the sentence for a user-written rule and add "`LearnedRegimen` is the one shipped
  exception, two binary nodes with at least two folds" with a link to the section.

### ST7. Simulated common-cause surface scope omits survival and competing-risk fits (S)

- Page: `longitudinal-tmle.md:3655-3658` ("on an uncensored, unclustered end-of-study panel").
- Evidence: `sensitivity/_simulated_confounding_longitudinal.py` docstring and rules
  (`_refuse_censoring` only refuses a censored non-survival fit; `_refuse_outcome_kind` accepts a
  held survival fit): the contract covers "uncensored end-of-study fits and held survival or
  competing-risk fits, censored or not", with no time-varying covariate after the first
  treatment node. Release 0.2.7 (#700) fixed the summary text for the discrete-time survival fit.
- Fix: state the held survival or competing-risk case and the replay of follow-up
  (`_simulated_confounding_survival.py`). Link `validation-methods.md#simulated-common-cause-stress-surface`.

### ST8. Dangling retired roadmap labels (S)

- Pages: `structural-dynamic-effects.md:330` ("The rule of RM42b"), `:286` and `:462` ("the X44
  study", "The X44 law `N`").
- Evidence: RM42 is retired (0.2.5 notes, `roadmap.md` has no `RM42b`), and X44 appears in neither
  `roadmap.md` nor `roadmap-delivered.md` (grep count 0 and 0). The reader cannot follow either.
- Fix: replace with "the experimental label" (link `scope-and-refusals.md#experimental-compositions`)
  and "the structural nested mean study" (link `method-evidence/structural-nested-mean.md`).

### ST9. Memory calibration cites records in the private plans repository (M)

- Page: `longitudinal-tmle.md:3424, 3431, 3464, 3521` ("in the plans repository",
  `rows/X106/J2/evidence/...`, `design-review-j2d-rev11c.md`). Also `parametric-gformula.md:383`
  ("accepted in planning notes outside this repository").
- Evidence: CLAUDE.md says plans never enter a cleverly-tmle PR, and a public reader cannot open
  these. The Accuracy claims (1.35 to 2.50 times, 1.33 to 3.31) therefore have no checkable
  source on the page. (Whether a test in `tests/` pins them was not checked; guess: PEAKS in the
  memory tests do.)
- Fix: point each claim at the committed test or constants that pin it, or move the records into
  `tests/canonical/` and cite those. Delete the plans-repository paths.

---

## MISSING-USE

### MU1. `LTMLE(cluster_variance="jackknife")` is absent from the Clusters section and the options table (S)

- Pages: `longitudinal-tmle.md:2525-2606` (Clusters; its "curve and variance" row at `:2536` states
  only the cluster-sum variance) and the Variations table at `:2079-2097`.
- Evidence: shipped in 0.2.8 (#729): `estimator.py:5197, 9365-9380`; `inference.md:687-719`
  (construction), `inference.md:325` (status `jackknife_refit_plugin`), `scope-and-refusals.md:142`
  (refusals). The longitudinal page, user guide, tutorials and getting-started never mention it
  (grep of `docs/user-guide`, `docs/getting-started` and `docs/examples` finds nothing). It is not reachable through `CausalStudy` or `methods.py` either (grep of
  `study.py`, `methods.py`, `protocol.py` finds nothing; guess: no study route exists, so this is
  also an API gap for the roadmap).
- Fix: add a row to the Clusters table and the Variations table that says what the option replaces,
  its learner condition (GLM nuisances or declared factors), that it keeps the t(J-2) reference,
  and link `inference.md#cluster-jackknife`.

### MU2. SDR section does not link its registered comparator-backed study (S)

- Page: `longitudinal-tmle.md:2607-2711` (links only the long-horizon study at `:3624`).
- Evidence: `method-evidence/sequentially-doubly-robust-estimation.md` (comparator R `lmtp` 1.5.4
  `cf_sdr`, validation-grid row at `validation-grid.md:128`). The page links 0 of its sections to it.
- Fix: add a "What it was validated against" sentence in the Contract subsection.

### MU3. Repeated-outcome section does not link its study (S)

- Page: `longitudinal-tmle.md:526-607`.
- Evidence: `method-evidence/repeated-outcome-longitudinal-tmle.md` (R `ltmle` 1.3-0,
  `survivalOutcome=FALSE`, 13 paired verdicts; `validation-grid.md:166`) is not linked from the page.
- Fix: one sentence and link at the end of the section. Also link the `separable-effects` tutorial
  (`docs/examples/separable-effects.ipynb`) from the Separable effects section (`:391`): no
  technical-reference page links it (checked all four).

### MU4. Baselines and `ParametricGFormula` Settings tables omit keywords the code accepts (S)

- Pages: `sequential-baselines.md:132-145`, `parametric-gformula.md:294-307`.
- Evidence (ran it): accepted and undocumented: `reference=`, `horizons=`, `simultaneous=` (with
  the band keywords), `n_jobs=`, `n_bootstrap=`, `bootstrap_resampling=`, `bootstrap_interval=`,
  `learner_folds=`, `run_id=`. Refused and undocumented: `node_bounds=`
  (`MethodConfigurationError`) and `variance="policy_weighted"` (`CapabilityError`), on all of
  these estimators. `survival_model=`, `targeting=`, `isotonic=`, `cluster_variance=` and
  `max_memory_bytes=` raise `TypeError` (unexpected keyword). A one-line "other keywords" row
  closes it.
- Fix: add the rows. CLAUDE.md forbids refusals only to name a removed keyword, so the
  `TypeError` keywords need only a sentence that these estimators have no survival model switch,
  isotonic option or cluster jackknife.

### MU5. No statement of clustered handling and floor on the `ParametricGFormula` page (S)

- Page: `parametric-gformula.md` (Status and Refusals tables; the only cluster text is "A cluster
  is the unit of the curve" at `:166`).
- Evidence: `estimator == "parametric_gformula"` takes floor family `None`, so 20 clusters
  (`_inference_status.py:267-289`); the page's support rows exclude clusters (`:233`).
- Fix: add a short Clusters subsection like `sequential-baselines.md:127`, with the ST3 wording.

### MU6. Baselines, `ParametricGFormula` and the SNMM do not say what `planned_fits()` and the memory guard cover (S, guess)

- Pages: all three; `longitudinal-tmle.md:3230-3246` says the guard "does not cover ... the
  sequential baselines or `StructuralNestedMean`".
- Evidence: `longitudinal/structural.py:1811` and `longitudinal/gformula.py:1471`
  (`count_learner`) implement fit counting for the SNMM and the parametric g-formula, so
  `CausalStudy.planned_fits` counts them; the memory guard itself covers `LTMLE`, `SDR` and
  `IPSI` only (`release-notes-0.2.7.md`). Whether the baselines are counted was not run (guess).
- Fix: after confirming by running `planned_fits` on each, add one "Before a long run" sentence per
  page, and have the Memory section say which of the four have a fit count but no memory guard.

### MU7. Baseline, parametric and SNMM pages have no assessment paragraph (S)

- Pages: `sequential-baselines.md` (Diagnostics section covers support only),
  `parametric-gformula.md`, versus `structural-dynamic-effects.md:358-386`, which has one.
- Evidence: `validation-methods.md:3368` says `refute()` runs on "the baselines"; the longitudinal
  page at `:3645` lists `LTMLE`, `SDR` and `IPSI` only (and the simulated surface at `:3655` lists
  the baselines and `ParametricGFormula`). `validation/longitudinal.py:280, 1473` and
  `validation/refute.py:1277` have baseline and `parametric_gformula` branches.
- Fix: in `longitudinal-tmle.md:3645` list the baselines and `ParametricGFormula` consistently with
  `validation-methods.md`, and add a two-sentence "Refutation and sensitivity" paragraph to the two
  baseline pages that links `validation-methods.md#refutation-operations`. The same paragraph
  should say that over-time plots (overlap, learners, calibration, covariate balance) exist for
  these fits (`plotting/_overlap_time.py`, `_diagnostics_time.py`; the page has no plot text and
  one `plot` hit). The plots themselves belong to the user-guide reviewer.

---

## MISSING-PAGE

### MP1. Survival drift-corrected TMLE has no home on the longitudinal page (L, optional)

- Evidence: it is documented only in `dr-tmle/theorem.md:717` ("Time-to-event outcomes"), and
  registered with study `survival-dr-tmle` (rows G51). ST1 fixes the false sentence with a pointer.
  The roadmap row at `roadmap.md:1291` (g) lists what the code refuses. A section of its own in
  `longitudinal-tmle.md` is only worth it if the owner wants one page per estimator. I did not
  check whether `dr-tmle/theorem.md` documents every `SurvivalDRTMLE` keyword (`guard`,
  `reduction`, `reduced_crossfit`, `update_order`, `evaluation`, `randomized`); none of those
  keywords appears on the four pages in its `SurvivalDRTMLE` sense (guess for `guard`, which the
  page uses for the memory guard).
- Fix: add a section "Drift-corrected survival risk" that states the estimand, the keywords above
  and the refusals the code raises before any learner, linking the DR-TMLE pages for theory.

---

## Not a finding (checked and current)

- The hazard path sections (X70) and their refusal lists match `refuse_hazard_design`'s names.
- `variance="policy_weighted"` is documented in the SDR section with its refusals and study.
- The covariate-balance section (X103) matches `covariate_balance`.
- `max_memory_bytes=` is documented in Memory, including the guard's limits.
- `StructuralNestedMean` rows `G42.*` match `_support_rows.py:5652-5667`, and
  `structural_diagnostics` (0.2.7 rename) is used correctly.


## Suggested roadmap groups (priority order)

1. **Correct false statements on the four pages** (ST1, ST2 with its three docstrings, ST3, ST4,
   ST5, ST6, ST7, ST8). One PR, mostly sentence edits and one docstring fix. Size M overall.
2. **Document the 0.2.8 clustered-LTMLE options** (MU1; also reach the jackknife through
   `CausalStudy` if the owner wants it, as an API row). Size S to M.
3. **Evidence links and the Memory section's sources** (MU2, MU3, ST9). Size S to M.
4. **Baselines, parametric and SNMM page completeness** (MU4, MU5, MU6, MU7). Size M.
5. **Survival drift-corrected TMLE section** (MP1) if wanted. Size L.
