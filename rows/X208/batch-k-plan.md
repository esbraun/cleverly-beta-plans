# Batch K · Clustered and survival evidence pages

Confirmed 2026-12-28 on `codex/batch-k` at `f51e492abca`. Stage 1 only. One review,
separate acceptance and commits by ID. No study, refit, artifact rewrite, statistical,
support or refusal change. Stop and split out any such requirement. Keep all registry
and longitudinal floor files untouched. A false manifest statement would get a linked
correction in the page and provenance record. The learner manifests checked here agree
with the fits.

## Shared publication checks

Paths below abbreviate `docs/technical-reference/method-evidence/*.md` and
`tests/canonical/*/`. CSVs and manifests are here. **Every folder below is incomplete**
by `git ls-files -t`. Restore the whole named folder before building. Each lacks
`replicates.parquet` and `property-replicates.parquet`. C-TMLE also lacks its pilot CSV.

| row | page | missing inputs under tests/canonical |
| --- | --- | --- |
| X208, X209, X285 | point-treatment-survival | point_survival |
| X209 | cross-fitted-point-treatment-survival | point_survival_crossfit |
| X209 | point-treatment-survival-policies | point_survival_policies |
| X209 | point-survival-hazard | point_survival_hazard |
| X285 | longitudinal-incremental-interventions-dropout | longitudinal_incremental_dropout |
| X285 | ctmle-derivative | ctmle_derivative |
| X244 | longitudinal-modified-treatment-policies | longitudinal_mtp |
| X266 | cumulative-bound-rate | cumulative_bound_rate |

Build update. The eight folders and `adaptive_iptw_pairing` were supplied complete.
Keep all new checks together in `test_method_evidence.py` because they verify publication
against existing records without refitting (including the X244 and X275 checks). The
generator also owns the affected setup and limitations rows outside the table markers.

Use `tests/studies/evidence/document.py:fill(record)` on just each row's records
from `registered()`. Keep `checkout.refuse_partial`. Avoid `main`'s global ledger and
navigation writes. Refill twice for stability and diff only intended sections. In
`tests/unit/test_method_evidence.py:TestThePublishedTestTables` check rendering and
independent CSV verdicts, including controls. Test facts, computed values and links,
never sentence snapshots. Check authored setup and limits alongside generated blocks.
Searches across studies, unit tests, src docstrings, docs, validation grid, red cells
and example notebook sources and outputs found no further copies requiring edits
beyond those below. Notebook hits link to related studies or count rules. Keep those
links, the ledger and grid unchanged. Run targeted link checks and `tests.prose --path`
on touched docs.

## X208 · Real, ordinary survival

`accuracy_table` and `agreement_table` omit absolute context across their shared
templates (243 and 77 pages by header scan). No false sign sentence to replace globally.
Scope the extra display to ordinary survival. Join `summary.csv` to `performance-tests.csv`
by scenario, estimand and implementation, then `equivalence.csv` by scenario and estimand.
For competing relapse at visit 4, arm 1 minus 0, these give truth +0.00337832,
Python mean +0.00243040, bias margins ±0.00512889 (Python) and ±0.00512797
(R), and paired margin ±0.00307706
in probability units. All ordinary rows use identity. The bias tolerance includes zero.

Add a scale-aware helper in document.py and put target, units, absolute margins and
a null-crossing indicator in the existing descriptive cells, preserving headers and
result readers. Explain the Monte Carlo bias and paired intervals separately from
chosen tolerances. Compare the unrounded target and null via `schema.truth_on_inference_scale`
for accuracy (ratio null 1 maps to log 0). Pairing uses original estimates even for
log inference (`comparison.equivalence`). Flag contrasts against zero and ratios
against one, distinguish levels and avoid relative accuracy guarantees.

Fail today on parsed missing values. Test a log RR from `adaptive_iptw_pairing`
summary and performance CSVs and the large competing death contrast at visit 2
(truth −0.07454046 versus Python margin ±0.00344417 from the ordinary CSVs). Replay copied
relapse rows with the recorded seed via `performance.summarize`,
`independent_performance_tests` and `comparison.equivalence`. Shift only Python arm 1
and arm 0 oppositely by half the contrast shift, including inference estimates and
interval ends, recompute coverage. At zero and −0.0028 require six accuracy and three
paired passes, at −0.010 require failure. The small shift gives a negative sample
mean by subtraction. Full replay awaits the missing rows. No population sign claim.

## X209 · Real, four survival pages

`claims.thresholds` supplies values but `fill` copies the source column. All four
pages say neither band is read. Their `*_properties.PROPERTY_RULES` use
`property_verdicts.calibration_rule` and `calibration_verdicts`. Positive cells check
both ends of coverage [0.92, 0.98] and SE ratio [0.93, 1.07] (each manifest's bands).
Ordinary `properties.csv`, weighted_t5 positive, gives coverage 0.942058–0.968892,
SE ratio 0.980745–1.076249 and both efficiency intervals inside their band. Only
the SE upper end fails. Keep `X13-finite-sample` and the separate cross-fit efficiency failure.

Generate these four source cells in `fill` via a descriptions.py helper keyed to the
declared positive calibration rule and endpoints. Preserve other sources. Scanning
unused calibration notes against shared and custom rules found these four contradictions.
Test all four endpoints per study with boundary violations on copies, compare published
usage to active clauses and refresh stale input twice. Today's sources contradict those
clauses. Keep `clustered-few-cluster-tmle` as an unused control (coverage floor and
bias), and `few-cluster-fold-variance`'s unused SE upper end (`POOLED_CENTERED_GATED`
is empty). Presence of a margin or diagnostic alone proves no use.

## X285 · Real, shared cluster caption

`document.property_table` passes the slug to `descriptions.cell`. Five pages inherit
`CELLS[clustered_inference, cluster_robust]`. Add `STUDY_ARM_CELLS` entries for
`point-treatment-survival/clustered_t5` (G16, in-sample LTMLE, one fold, arm-0
visit-5 risk per `point_survival_properties.LABELS` and `fit_label` defaults) and
`longitudinal-incremental-dropout/mean_x2` (G34.clustered, five-fold longitudinal
IPSI mean at doubled odds per `longitudinal_incremental_dropout_properties._fit`
and LAW_CK selection). The fifth user beyond these two and the two ordinary controls,
`ctmle-derivative`, really scores a five-fold point ATE but the caption obscures which
fit. Use `STUDY_CELLS` to identify derivative C-TMLE0, with plain TMLE only paired
(`ctmle_derivative_properties.fit_cell`, `Cell.estimand`).

Compare rendered method, target and folds to selectors and `properties.csv` keys.
The two levels currently render as ATEs. Keep the genuine five-fold ATE fallback
on `clustered-point-treatment-cv-tmle` and `clustered-unequal-cv-tmle`, G31's
single-fold hazard overrides on `point-survival-curve`, IID controls and gates unchanged.

## X244 · Real, categorical working models

The setup says generating probabilities and the generated positive says both models
are correct. `longitudinal_mtp_properties.categorical_fit` calls
`canonical_longitudinal_mtp._learners` through `fit`. Explain fitted saturated
weighted history proportions (`CellProbabilities`), the shared fitted ratio supplied
to R, additive quasibinomial logit at node 2 and additive linear continuation at node 1.
Correct setup and use `STUDY_ARM_CELLS` for `longitudinal-mtp`, interval_calibration,
categorical_mtp, correctly_specified. Preserve the stream ID and `cell`'s separate
exact-efficiency suffix and requirements (`EFFICIENCY_SD`, finite-law complex step).

In the publication test repeat direct substitution from
`longitudinal_mtp_common._categorical_law` and `_minus_one`. At both doses zero the
W by L2 odds cross-product is 16/17, violating unity. Summing mapped Q over g2 and
L2 for W and A1 each 0 or 1 gives 0.335, 0.38775, 0.39775, 0.45150, mixed difference
0.001 instead of zero. Check learner dispatch and rendered model facts against both
witnesses (currently contradicted), review setup against the same facts. Preserve
continuous descriptions, diagnostic explanation, red efficiency verdict and G10 routing.

## X266 · Real, cumulative bound

Setup, primary and limitations say default learners. `cumulative_bound_rate._estimator`,
`fit` and `manifest.json` configuration fit agree for LTMLE and SDR in sample and
cross-fitted. Name explicit logistic outcome, treatment and censoring regressions
(max_iter 1000) and linear pseudo-outcome regression. Reserve default for automatic
bounds. Omission selects Super Learner (`learners/super_learner.py:resolve_learner`).
Update setup and limits and `descriptions.IMPLEMENTATIONS["cleverly-cumulative-bound-rate"]`
for `primary_rows`, the in-sample LTMLE never mean with reference bounds, not auto.
Check captured constructor arguments without fitting against manifest and rendered
learner roles (missing today), including primary and both estimator branches. Keep
bound comparisons and results intact. Neither X244 nor historical diagnostics measure
an ensemble here.

## X213 · Already repaired

The audited denial is gone. Technical inference under arm leverage now explicitly
says `clustered-arm-reference` measured both assignment units and links F44(d).
User-guide inference describes the newer registered checks and concentration gap.
F44 retains experimental ATT and X151-F4. No edits or new tests.

Cross-check for closure. `few_cluster_point_estimands.PRIMARY_*` selects stacked
estimated ATT, unequal_share, ten clusters. `few_cluster_point_laws.py` draws uniforms
per row conditional on row covariates. Replacing that vector by one cluster assignment
would fail a mixed-treatment cluster witness. `few_cluster_point_estimands/performance-tests.csv`
still shows 3,000 draws, SE ratio 1.77955 outside [0.8, 1.2]. In
`sparse_arm_support/report.txt` the individual-treatment iid_equal100 ATT reading
covers 0.952 over 19,787 fits under `sparse_arm_support.supported` (sup and unlabelled),
not a public support decision. At library `e42b72ba` that folder's registered-report.txt
fails mutations and report.txt passes after restricting wrong_arm EY1 to newly
supported fits. ATT gates passed both. Current provenance.json and report.txt record
a later X313 pass with a labelled-share control. No general calibration follows.

## X275 · Real, registry portion open

`src/cleverly/_support_families/_tmle.py:_t_rows` gives T11.in_sample, T11.stacked
and T11.fold_evaluated only clustered-few-cluster-tmle / few_cluster_reference
for P1. `clustered_few_cluster_properties.TARGET` scores ATE. Leave those public
citation entries open for the registry owner. Keep both floor studies auxiliary
(`_support_families/_exempt.py`). No new licensing cells.

In technical inference **Few clusters** and the floor paragraph of
`technical-reference/evidence.md`, link both studies beside the primary contrast.
Filter `few_cluster_arm_means` and `few_cluster_point_estimands` properties.csv
to the three TMLE families, estimated mechanism, plain ey0/ey1, j30, t_reference.
Both pass on equal10 and equal10_arms, also unequal_informative and unequal_arms
outside fold evaluation. The second adds equal10_share, equal10_crd and, outside
fold evaluation, unequal_share. These measurements inform floors, not eligibility
on their own. Trace the retained pre-X151 floors through the point-estimands page
**What raised the shipped floors** and `_inference_status.POINT_ESTIMAND_FLOORS`.
In-sample and stacked went from 10 to 15, fold-evaluated stayed 8. All three T11
rows separately require at least 10 actual clusters.

Check the recorded levels and exercise the effective-count status and T11 raw-count
reason independently at, above and below the constants. Use equal masses and the
status functions directly because the build excludes refits.
Check public reasons, including fold evaluation at 8 below the row minimum.
Add a source-backed link check resolving both levels from the floor section
(missing arm-means link today). No regeneration or regrading.

## X289 · Partly repaired, historical variance still misattributed

The effective-count paragraph now dates the excess to 0.2.12 and says the factor
changed, but gives no estimand or direct measurement link. Replace the blanket
range there with attributed examples. In plans at `5c9ce2a4`,
`rows/X151/fixes/F1/cmc/result/summary.json` (library a8e33bfe5456) gives
ctk20_equal40 EY0 1.07342 and ctk12_equal40 **ATE** 1.17490, all 4,000 draws
each, fixed 20 or 12 treated among 40 equal clusters. The recorded head's
`src/cleverly/_version.py` says 0.2.10. Identify that run by commit and its stacked
TMLE library variance, equal-mass cluster sums with J/(J−1) correction for these
marginal targets, and RMS SE divided by empirical SD
(`cluster_mass_concentration.ratio_interval`, fixed). Drop unsupported version
attribution. Link the original X151-F6 finding separately from this measurement.

Distinguish reconstructed all-row V3 for ATT from issued SEs at the earlier audit
pin e42b72ba. In the same plans commit,
`external-review/external-follow-up-audit/runs/R-F6/main/logs/rmain-f6-main-a/{fixed,cond}-summary.jsonl`,
key att, version historical/public, raw.point gives 1.14435/1.27981 fixed and
1.03788/1.35613 conditional over 1,500 joint fits per law. Link these as descriptive
history only. Today's estimated-propensity ATT centres on treated mass, keeps nonzero
control totals and adjusts for residual arm leverage after centring (X313). Link
**Unequal cluster sizes** and **Clustered arm estimates**. Median interval widening
also reflects critical values. Keep the separate supported EY0 coverage check apart
from experimental joint ATT. No new coverage verdict or universal limit.

Check each example against the keyed source at printed precision. Name the studies
and library commits in prose instead of linking into plans. The technical-reference
gate in `test_documentation_links.py` forbids those citations. Keep internal links to
the current rules. No generated page.
