# Review: technical reference, method-evidence pages

Scope: `docs/technical-reference/method-evidence/` of `esbraun/cleverly-tmle` at
`d30703e68f980df2d99ab31f3a14281df3307c3e` (main after #750). The tables on the pages are
generated and tied to tests, so no number was checked.

Method: ran `tests.studies.evidence.registry.registered()` (171 studies) and compared it with the
pages, the `index.md` toctree, `validation-grid.md` and the implementation matrix in
`docs/technical-reference/index.md`. Checked every backticked keyword argument, call name,
`src/` and `tests/` path and GitHub `blob/main` link on the 171 pages against the code. Compared each
shipped `*Method` class and public module with the registered studies. No test suite was run.

## Result in one paragraph

The registry, the pages and the toctree agree exactly: 171 studies, 171 pages, no orphan, no study
without a page, and every study's anchor resolves. The grid has 166 rows, which is 171 minus the
five studies that have neither property cells nor a comparator. Every shipped `*Method` class has at
least one study. No keyword, call name or GitHub link on the pages is stale, and one `tests/` path
is. What is wrong is smaller: a few stale sentences, an index that does not say who is off the grid,
a matrix that omits the unweighted ordinary study, one shipped method with no study
(`variable_importance`), and a flat 174-entry list that is hard to navigate.

Counts: STALE 8, MISSING-USE 2, MISSING-PAGE 2. Sizes: S 8, M 3, L 1.

Verified means checked against the code or a test at the SHA. A guess is marked.

## STALE

### TR-EV-01 · STALE · S
`method-evidence/index.md:19-22` says the learned-rule boundary and collaborative-TMLE risk-curve
studies "declare neither", and that the adaptive TMLE trial study and the selective-enrollment
study "are the third and fourth such studies". There are five off-grid studies.
`tests/unit/test_method_evidence.py:96-104` (`GATED_OFF_GRID`) names `continuous-survival-variance`,
which has no grid row ("declares no property cell and no comparator, so the switched variance has no
grid row of its own"). Verified: `_on_the_grid()` is false for it, and
`continuous-survival-variance` is one of the 5 registry names missing from `validation-grid.md`.
Fix: name the fifth study, or stop counting ("these studies have a page and no grid row:" and a
list). Prefer the list; it cannot go stale by count.

### TR-EV-02 · STALE · S
`ordinary-end-of-study-longitudinal-tmle.md:186` says `tests/e2e/test_ltmle_targeting_slow.py`
"asserts exactly which estimands survive, so the limitation is measured on every run". The file does
not exist at the SHA (`ls tests/e2e` has no `*targeting*`). The same path is cited in the docstring
at `tests/studies/canonical_ltmle.py:277`. Verified missing. The clone is shallow, so whether it
ever existed is unknown (guess: it was planned and never written).
Fix: cite the test that does witness the claim, or delete the clause "so the limitation is measured
on every run". The `targeting_necessity` cells (`tests/studies/canonical_ltmle.py:138`) carry the
claim; say that alone.

### TR-EV-03 · STALE · S
`point-treatment-survival.md:266` says the `survtmle` `bounds=` comparison "is not paired" because
the node-bounds study "declares that comparison, and its runs are pending". The registry record for
`survival-node-bounds` sets `reference="survtmle"`, `comparison="matching implementation"`, and
`survival-node-bounds.md` publishes paired `R survtmle` rows that pass (lines 43-49). Verified.
Fix: rewrite the row as "paired in the node-bounds study" with the link, and drop "pending".

### TR-EV-04 · STALE · M
The adaptive-IPTW gate study still declares a pending comparator that has since run elsewhere.
`tests/studies/canonical_adaptive_iptw.py:61-68` (`PENDING_REASON`) says the pairing runs in the
study `adaptive-iptw-pairing` and "that change clears pending_reference and comparison". That study
is registered (`reference="drtmle"`) and `adaptive-iptw-pairing.md` publishes the paired verdicts.
The record still has `pending_reference="drtmle"`. Prose repeats "comparator runs pending":
`method-evidence/adaptive-iptw.md:60`, `validation-grid.md:155`, `technical-reference/adaptive-iptw.md:342`
(which in the next sentence says the pairing study passes), `technical-reference/index.md:55`, and
`docs/examples/randomized-pilot.ipynb` cell text ("Its comparison with the R package `drtmle` is
pending"). Verified in code and prose. Two readings are possible: the gate study keeps the label by
design because it runs no R process (the reason string says so), or the pairing study clears it as
its own text promises. The page contradicts itself either way.
Fix: decide one. If the pairing clears it, set `pending_reference=None` and update the five prose
sites; if the label stays, say in the pages that the comparison is registered as a separate study and
the gate study alone has no comparator, and drop "pending". A change to the record changes the
manifest's comparator state, so treat the manifest edit as a result-neutral declaration in
`tests/canonical/provenance-revisions.md` (guess; not run).

### TR-EV-05 · STALE · S
Pages call comparators "pending" where the registry declares none, so the three declared pending
references (`mtp-pricing-censored` lmtp, `longitudinal-incremental` npcausal, `adaptive-iptw` drtmle)
are not the whole list. Examples: `eliminated-competing-events.md:198` ("R `lmtp` runs with a
composite censoring column are pending"; the record has `reference=None`, no pending reference),
`validation-grid.md:97` (the `grf` comparison for targeting curves), `adaptive-tmle-trial.md:20` (the
R `atmle` pairing, declared as a separate record, which the page explains cannot be a pending
reference). Verified against `registered()`. Fix: one list of every pending comparator, its study and
its owning roadmap row, on `how-to-read.md` or `index.md`, so a reader and a test can tell a promised
comparison from a declared one. Whether a test should gate that list is a design choice (guess).

### TR-EV-06 · STALE · S
Public pages point at the private plans repo and at plan ids a reader cannot open. Verified:
`hazard-time-varying.md:45,93,428` ("Plan X70 named ...", "plan X70 puts a rule ... in scope"),
`hazard-multinode.md:40,298` ("the law of plan X70 section 4.3", "the rule of plan X70 rev 2.7"),
`hazard-mtp.md:42` ("Plan X70 named the shared `dose` scenario"),
`omitted-variable-bound-plugin-standard-error.md:522` (`esbraun/cleverly-beta-plans`, `_x26/pilot/no_vc_fresh`),
`dr-tmle-foldwise.md:165` (`cleverly-beta-plans`, `reviews/x83/spline-diagnosis.md`). X70 is delivered
(`roadmap-delivered.md`). Also a dated person-decision in three hazard pages
(`hazard-mtp.md:283`, `hazard-multinode.md:342`, `hazard-time-varying.md:349`: "the owner's decision
of 2026-11-13") and `adaptive-tmle-selective.md:68` ("The repo owner decided on 2026-11-10").
CLAUDE.md says plans never enter a cleverly-tmle PR. Fix: state the declared rule in the page's own
words (what the study required, and why) and drop the plan id, the repo name and the decision date.
The readers of this area are statisticians (`writing-for-readers.md`).

### TR-EV-07 · STALE · S
Titles and names. 44 of 171 page titles differ from the grid name in the study record; most are
harmless trims, three are not. (a) "Canonical point-treatment TMLE" and "Canonical DR-TMLE"
(`canonical-point-treatment-tmle.md`, `canonical-dr-tmle.md`) use "canonical" for the study's own
subject, while the same pages use "canonical implementation" for the comparator; the grid calls them
"ordinary point-treatment TMLE" and "DR-TMLE for binary complete data". (b)
`dr-tmle-foldwise-n1500.md` is titled "DR-TMLE fold-wise default on the RM18 binary draws"; `RM18`
is an internal red-cell owner name and appears on 13 pages (the owner ids in the ledger are fine; a
title is not). (c) Titles built from a dataset or tutorial name rather than the method: `mtp-pricing`
("MTP pricing"), `mtp-tuning`, `mtp-boundaries`, "Point survival hazard", "Point survival curve",
"Projection evidence", "Option ..." pages. Eric's 11-14 rule is to describe methods generally in
titles. Verified against `registered()` names and the H1 of each page. Fix: rename H1s only (file names
and anchors can stay, so links hold; the registry `anchor` field moves with the H1); give "MTP" its
full words in the title.

### TR-EV-08 · STALE · S
Nine pages open with a "Status of this page" paragraph that narrates the registration and the
completion of the run (`boundary-node-ltmle.md:10`, `few-cluster-floor-cross-fitted-ltmle.md:10`,
`few-cluster-floor-tmle.md:10`, `few-cluster-fold-variance.md:9`, `mtp-boundaries.md:10`,
`mtp-policy-variance.md:13`, `mtp-pricing.md`, `mtp-tuning.md:9`,
`vector-modified-treatment-policies.md:11`). Each is true now (checked against the records and, for
the few-cluster-floor page, the red-cell count 74 + 1 = 75 rows in `red-cells.md`), but it is project
history, which `writing-for-readers.md` lists as a tell, and it hand-types counts the generated blocks
already carry. This is a judgement call (guess). Fix: keep the two facts a reader needs (publication
policy, whether a comparator exists) in the first paragraph and drop the status sentence.

## MISSING-USE

### TR-EV-09 · MISSING-USE · M
`method-evidence/index.md:35-205` is one flat toctree of 174 entries (171 studies plus the grid, the reading guide and the ledger) in registry order, and
`validation-grid.md` is one 166-row table. A reader asking "what has been validated for DR-TMLE" or
"for survival" has to scan 171 titles. The index says "Read the pages in this order" and then gives
no order for the study pages. Verified: no caption or grouping in the toctree; grid has no family
column. Fix: split the toctree into captioned toctrees by family (point treatment, longitudinal,
survival and hazard, policies and incremental, collaborative and DR, conditional effects and
learned rules, options, intervals and bands, sensitivity and refutation) and add the same family as
a first column or anchored subheadings in the grid. The test that ties the grid to the registry
needs a `family` field on `StudyRecord` or a mapping in the docs (guess at the cheaper route: a
mapping in the docs with a test that every page is placed once).

### TR-EV-10 · MISSING-USE · S
The implementation matrix (`docs/technical-reference/index.md`) does not use the studies it is
about. Verified by link count: 30 of the 171 study pages are not linked from the matrix. The two
that matter most: row 1 (line 20, "Counterfactual means; ATE; risk and odds ratios; multi-arm
contrasts") links the weighted and learned-weighted studies but not `canonical-point-treatment-tmle`,
the unweighted ordinary study, nor `ordinary-multi-arm-tmle`; row 2 (line 21, "ATT and ATC") links
no study at all, though the grid row for `canonical-point-treatment-tmle` lists ATT and ATC and
`known-score-att` exists. The others omitted are the stratified, DR-TMLE multi-arm and fold-wise,
cross-fitted longitudinal variants, the few-cluster family, the band and bootstrap pages,
`missingness-tilt` and `refuter-sampled`. Every one is reachable from other pages, so this is a
matrix completeness issue, not an orphan. Fix: add the links to the matching rows.

## MISSING-PAGE

### TR-EV-11 · MISSING-PAGE · L
`variable_importance` has no study and no roadmap owner. It is shipped
(`src/cleverly/variable_importance.py`; `validation-methods.md:4128`): it fits the causal estimator once
per candidate covariate, reports the target-relevant change, and adjusts the p-values with
Benjamini and Hochberg. That is a multiplicity claim about repeated sampling. The only checks are
`tests/unit/test_variable_importance.py` and `test_variable_importance_plan.py`. Verified: no file in
`tests/studies/` or `docs/technical-reference/method-evidence/` mentions it, and `docs/roadmap.md` has
no hit for "variable importance". Fix: a registered study with null and non-null covariates (and a
correlated null, since the candidate fits share data) measuring the false-discovery rate and power of
the adjusted p-values at declared margins. Whether BH controls the rate under the dependence between
candidate fits is not established by a source in the repo (guess: needs a read first; per CLAUDE.md a
missing theory blocks only that claim, so the page can report the rate and label the claim
experimental). Also the first thing to settle is whether `variable_importance` stays on the
data-scientist pages as a supported method; the user guide (`methods-learners.md`) already presents it.

### TR-EV-12 · MISSING-PAGE · M
The nuisance learner library has no evidence page and no technical-reference page: `SuperLearner`,
the `GLM` and hazard-binned `ConditionalDensity`/density-ratio learners, and the screeners
(`src/cleverly/learners/`). Verified: no page of `docs/technical-reference/` is about learners
(`SuperLearner` appears in six pages as a setting); the checks are unit tests only
(`tests/unit/test_super_learner_refit_and_simplex.py`, `test_density.py`,
`test_density_bins_consistency.py`, `test_density_ratio_vector.py`, `tests/unit/test_crossfit_leakage.py`).
The estimator studies use them as inputs, so the studies do not measure them. A causal estimate's
validity does not rest on the learner (the estimator is double robust), so a coverage study would be
the wrong instrument (guess). Fix: a technical-reference page "Nuisance learners" that states each
learner's construction, the checks that exist and what none of them establishes (rate conditions), so a
statistician can see where the evidence stops. Size M for the page; no study proposed. The roadmap's
X94 (PyTorch learners) would need this page to say what a learner claim means.

## Checked and fine (no finding)

- All 171 registered studies have exactly one page, the page's `document` path exists, and every
  `anchor` is a heading on that page.
- All 171 pages are in the toctree; the grid rows (166) equal registered studies minus the five off-grid.
- Every backticked `name=` argument and `Name(` call on the pages exists in `src/` or `tests/`
  (the only hits are `variable_type`, an R `tmle3` call). No `src/cleverly/...` path is missing;
  every GitHub `blob/main` link in the technical reference and user guide resolves to a file.
- Each shipped method class (`TMLEMethod`, `EPMethod`, `CollaborativeTMLEMethod`, `DRTMLEMethod`,
  `AdaptiveIPTWMethod`, `AdaptiveTMLEMethod`, `SDRMethod`, `GComputationMethod`, `IPWMethod`,
  `ParametricGFormulaMethod`, `IPSIMethod`) plus `ContinuousSurvivalTMLE` and `DoseResponseTMLE`
  has at least one study.
- Statements that the red-cell count on `few-cluster-floor-tmle.md` matches `red-cells.md` (75 rows).

## Owned elsewhere, no new item

These look like gaps and are not: the roadmap already owns them. A new row would duplicate it.

- Refutation verdict rules exist for point, longitudinal, band-rank, continuous-time survival and
  sampled refits. Structural nested mean, learned rules, AdaptiveIPTW and dose-response refits print
  descriptive readings. Owner: X82 (parts D, I, K and the study rows SI and SJ in `docs/roadmap.md`
  "X82"). Read from the roadmap text, not checked in `refute.py`.
- The two continuous-time survival bootstrap studies (`continuous_survival_bootstrap`,
  `continuous_survival_bootstrap_cross_fitted`) are declared in `tests/studies/` and not registered,
  so they have no page. Owner: X6 part (d), runs waiting on the local queue.
- The simulated common-cause surface (`validation-methods.md:1569`) rests on a zero-strength
  reproduction and a nonzero witness for each table row, by design (X82 part F). No study is owed.
- `canonical_long_horizon_lmtp_parity` and `canonical_long_horizon_ltmle_parity` define a `STUDY` and
  are not registered; the long-horizon pages describe them as parity records of the registered studies.
- Deterministic diagnostics (positivity, truncation curve, covariate balance over time, nuisance
  quality) make no repeated-sampling claim, so no study is owed.

## Suggested roadmap groups

1. Index and matrix hygiene: TR-EV-01, 02, 03, 10 (one S-sized docs change).
2. Pending-comparator accounting: TR-EV-04, 05 (one M change; needs Eric's call on the gate-study
   reading in TR-EV-04).
3. Reader-facing wording: TR-EV-06, 07, 08 (S, one prose pass; run `python -m tests.prose`).
4. Navigation by family: TR-EV-09 (M).
5. Variable importance study: TR-EV-11 (L, a new row; needs the source read first).
6. Nuisance learners page: TR-EV-12 (M, one page).
