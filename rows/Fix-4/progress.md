# Fix-4 progress

## 2026-11-12, stage A (code, fast-tier tests, study modules)

Base `1136744`, branch `claude/project-thread-91h5zs` (origin/main had not moved).

### Eric's decisions

- **Q1 approved (2026-11-12):** implement the (f) refusal and redirect. Condition: the redirect
  message must be plain language for a data scientist who is not a causal-inference specialist.
  The plan's 1.3 wording ("ratio of two cluster sums", "V/sqrt(J)") is replaced by:
  - message (means and ATE): "cv_evaluation=True cannot be used with these clusters: their
    sizes differ (from {low} to {high} rows across {J} clusters). With clusters of different
    sizes, giving every fold the same weight biases the estimate, and the bias is largest when
    bigger clusters have different outcomes." Weighted fits say "total weight"; ATT/ATC say
    "the number of treated rows per cluster differs" / "control rows".
  - alternative: "Use the default, cv_evaluation=False. It estimates the same effect from all
    folds at once, avoids this bias, and its interval still accounts for the clustering."
  - no jargon (ratio bias, J, V, fluctuation) in the user-facing text; the technical reason
    lives in the `fold_evaluated_cluster_refusal` docstring (and the stage B technical pages).
  - the exact text is pinned in `tests/unit/test_fold_evaluated_cluster_refusal.py`.
- Q2 to Q10: the plan's recommended answers.

### Decisions taken here (plan silent or adjusted), with reasons

1. **Wording details around Eric's template.** ATT/ATC messages name the estimand ("for att");
   a multi-arm ATT names the reported estimate ("for att[c vs a]") and says "rows in arm c";
   a weighted ATT says "total weight of treated rows". The alternative adds
   "(CrossFitting(fold_evaluation=False) on a method)" so method-layer users see their switch.
   When only an ATT/ATC triggers and the total masses are equal, the alternative adds
   "Or leave out att: estimands=(\"ate\", \"ey1\", \"ey0\") can use cv_evaluation=True with these
   clusters" (Q10: tell the user the explicit request that works). Weight masses print to 3
   significant digits on the package's normalised (mean-one) weights.
2. **Helper shape.** One `cluster.unequal_positive_cluster_mass(cluster, mass, total)` that
   returns `(low, high, J)` or `None`, instead of the plan's bool plus a separate
   `denominator_mass` in `cluster.py`. The message needs the range and count, and the noun text
   is user-facing wording that belongs beside the refusal in `tmle.py`, not in the variance
   module. Same trigger: `ptp > WEIGHT_MASS_RTOL * max` over clusters with positive total mass,
   arm masses of zero kept.
3. **(d) support rows.** `T10.fold_evaluated` and `T37.clustered` take `kinds=_WALD_T`
   (`{"point", "wald_t"}`) rather than adding `wald_t` beside `wald`: after (d) a clustered
   fold-evaluated estimate always carries a df, so `wald` cannot occur there. The F28 shortfall
   of `T10.fold_evaluated` and its disposition are re-keyed from `wald` to `wald_t` so the fit
   stays experimental until the covariate pair is regenerated (its key and disposition stay,
   per the stage-A brief).
4. **(g) lost-replicate worst case of clause 1.** The plan says "IID arm's lost values at their
   worst, the cluster arm's at the survivor mean" (the S9 pattern). That pattern is right for a
   spread (an SD is convex in its fills, so the mean fill minimises it) but not for a mean SE:
   the mean is linear in its fills, so the ratio's largest value takes the lost cluster SEs at
   the survivor **minimum**. Implemented: control fills at the survivor max, positive fills at
   the survivor min; one candidate, exact because every bootstrap draw's ratio of means is
   monotone in each fill. The test pins that the mean-fill version gives a lower bound.
   Statistic label `S9m` (added to the `Clause` docstring list).
5. **(g) clause 2 as its own clause type.** `pf.se_interval_clause` reads the row's own cell, so
   clause 2 is `pf.paired_positive_se_clause`: S5 over the positive cell's S4 set, under the
   positive cell's seed, judged on the control row and published as
   `paired_positive_se_ratio_ci_upper`. The pairing comes from declared `PROPERTY_GROUPS` (both
   few-cluster modules), never from cell names; `few_cluster_reference_verdicts` takes the
   groups as an argument.
6. **`paired_se_ratio_interval` lives in `tests/studies/evidence/properties.py`** beside
   `paired_spread_ratio_interval` (same shared-index bootstrap) and returns `PairedSpreadRatio`
   (docstring widened to "a paired ratio").
7. **Identity check frame.** The R9 witness needed a frame where the fold plug-ins differ:
   cluster sizes 2 to 40 and a covariate that tracks size with an effect rising in it. On the
   plan's simple 10/20 frame the equal average differed from the stacked point by only 6e-4.
8. **Few-cluster study grid.** `fits_at(clusters, sizes)` now requires the size label, and the
   study module declares `REFUSED = ("tmle_cv_evaluation", "unequal_informative")`; the
   cross-fitted cells expect `clusters - N_FOLDS` df.
9. **Support rows after the unequal fold-evaluated pair left the grid.** `T10.fold_evaluated`
   now cites the equal-size covariate cell (`cluster_robust_fold_evaluated_cluster_covariate`,
   40 clusters, n 1200, ey1) with an "equal cluster sizes only" limit; T11's limit says the
   fold-evaluated cells use equal sizes because `cv_evaluation=True` refuses unequal ones; the
   `("T11.fold_evaluated", "wald_t")` shortfall, the three T11 informative dispositions and the
   three `tmle_cv_evaluation` informative F28 red-cell keys are removed (cells removed from the
   grid); the F28 FLAGGED_EXPERIMENTAL reason now names the covariate cell.
10. **Covariate-pair design tests** live in `tests/unit/test_clustered_unequal_study.py`
    (R = 4,000, stream `covariate_fold_evaluated_t_reference`, pass probability >= 0.95 at
    ratios 1.0 / 0.9917 / 0.98, kurtosis ratio from 40,000 clusters of the exact ey1 curve,
    committed re-score 0.9325 normal vs 0.9425 t30).
11. **Not done (out of scope):** the S2 pilot pass probabilities; no study was run and no
    artifact regenerated.

### Commits (pushed to origin/claude/project-thread-91h5zs)

- `40c3c94` (d) J - V df at every cluster count
- `0459101` (f) cv_evaluation=True refusal on random fold denominators
- `a780325` (g) paired two-clause IID control
- `e011c63` study modules, support rows, dispositions, red keys

### Validation

- `ruff format .` (2162 files unchanged) and `ruff check .`: clean.
- `mypy` (pyproject config): no issues in 231 source files.
- Targeted pytest, `-n 2`: d1 925 passed; f 369 passed; refusal/status/ratio-variance 93 passed;
  `test_few_cluster_control` 12 passed; `test_documentation_api` 266 passed; cluster.py doctests 7.
- Study/support set (16 files): 1097 passed, 5 failed (below).
- `test_method_evidence -k "clustered-unequal or few-cluster"`: 173 passed, 28 skipped, 12 failed
  (below). Every failure traced to committed artifacts that still hold the removed cells or lack
  the new `paired_*` columns.
- Not run: full suite (forbidden here), `nox -s docs`, prose check (no doc pages changed).

### Tests that fail until regeneration (clustered-few-cluster-tmle, clustered-unequal-cvtmle, few-cluster-cross-fitted-ltmle)

- `test_support_dispositions.py::TestCommittedDecisions::test_the_committed_table_has_no_problem`
- `test_red_cell_ledger.py::test_every_red_row_has_an_owner`, `::test_the_ledger_has_no_findings`,
  `::test_the_published_block_is_the_one_the_results_render[red-cell-summary]` and `[red-cells]`
  (the red-cells.md block must be re-rendered with `python -m tests.studies.evidence.red_cells`
  after regeneration)
- `test_method_evidence.py`, for `[clustered-few-cluster-tmle]`:
  `TestPropertyTruthsAreTheDeclaredLawsOwn::test_each_committed_truth_is_the_declared_laws_integral`,
  `TestPublishedVerdicts::test_paper_property_verdicts_are_recomputed_from_the_replication_rows`,
  `TestPropertyFailures::test_each_se_ratio_candidate_at_no_loss_reproduces_the_published_ratio`,
  `TestNegativeControls::test_a_control_that_leaves_its_exact_limit_fails_alone`,
  `TestPropertyFailures::test_each_paired_clause_reads_one_positive_and_one_control`,
  `TestPropertyFailures::test_each_shared_rule_reproduces_the_committed_verdicts`
- same file, for `[clustered-unequal-cvtmle]`: the truth-integral, recompute, paired-clause and
  shared-rule tests (4)
- same file, for `[few-cluster-cross-fitted-ltmle]`: the recompute and shared-rule tests (2,
  KeyError `paired_se_ratio_ci_lower`)

## 2026-11-12, stage B (docs, except generated blocks)

Branch `claude/project-thread-91h5zs`, on top of stage A (`e011c63`). Commit `55d6c57`, pushed.

### Pages changed

- `technical-reference/inference.md`: few-cluster intro (fold-evaluated exception at 40+), the
  `reference_df` row ($J-V$ at every count), the band row (no band at 40+ for a clustered
  fold-evaluated fit; R7), the fold paragraph (exactness, no cutoff, which studies measure it),
  the "Prefer the stacked report" paragraph replaced by the refusal, the unequal-size path table
  row, two new rows in the `cleverly.inference.cluster` function table.
- `technical-reference/cv-tmle.md`: the $J-V$ sentence; the unequal-size bias table and "The fit
  keeps the interval" removed; new heading `### Clusters of unequal mass` under "Fold and
  outcome-scale rules" (after "Grouped folds"): per-estimand trigger table, Eric's alternative
  text, `all` drops att/atc, ratio-bias expansion, measured biases (first run) and the oracle
  test, the identity (R9 wording), the mixed `pooled` form, the row-level boundary decision
  (2.2(7)), learned-rule exemption, Q6 sentence. New row in "The refusals a caller can meet".
  Clusters row of the first table and the Grouped-folds / Nugent paragraphs updated.
- `technical-reference/point-treatment-tmle.md`: clusters paragraph (~581) gains the refusal;
  learned-rule `id=` row gains $J-V$ at every count and the experimental note; the ratio-bias
  paragraph and the stacked-motivation paragraph link the new heading.
- `technical-reference/scope-and-refusals.md`: new `api_redirection` row; band row covers
  fold-evaluated estimates at any count.
- `method-evidence/clustered-few-cluster-tmle.md`: intro; control description (two clauses);
  "Readings of the red cells" replaced by "Changes since the first run" (removed cells and why,
  df rule, old control reading, Finding 1 and its bound).
- `method-evidence/clustered-unequal-cv-tmle.md`: intervals row, three pairs, covariate pair on
  $t_{30}$ at R = 4,000 fresh stream, removed informative pair, new Limits row.
- `method-evidence/few-cluster-cross-fitted-longitudinal-tmle.md`: two-clause control.
- `method-evidence/learned-rule-compositions.md` (:45, :230) and `learned-rule-stacked.md`
  (fold-evaluated diagnostic now $t_{190}$).
- `user-guide/data-design.md`: one plain paragraph (Eric's tone), linking inference and cv-tmle.
- `technical-reference/hard-stop-review.md` (F28 row: the fold-evaluated point dropped; the df
  rule and the DR-TMLE variance reworded as their pending registered measurements; X54 lists drop
  (f)), `natural-extension-verdicts.md`, `evidence.md`.
- `roadmap.md`, `roadmap-delivered.md` (X54 (f) row, linking `1136744`).
- `tests/canonical/{clustered_unequal_cvtmle,ltmle_few_cluster,few_cluster_crossfit_ltmle}/README.md`.

### Decisions taken here

1. **Roadmap, per the brief.** X54 (f) is written as delivered (row deleted, intro sentence,
   `roadmap-delivered.md` row). X54 (d) and (g) stay, reworded as "shipped: ... Pending: the
   regenerated study". The fixes-order row 3 now names parts (d) and (g); the main-roadmap X54
   tier reads "fix for parts (d) and (g); 3 for the rest". The F28 owner row and paragraph list
   only the pending cells (covariate pair, four DR-TMLE `iid_t_control`) and say the three
   `tmle_cv_evaluation` cells left the grid. F28 section keeps "X54 is the work that closes
   them"; its X54 part list drops (f).
2. **The tier-legend "fix" line stays**: X76 still has tier `fix`, so the plan's "delete the fix
   line" would orphan it.
3. **`point-treatment-tmle.md:1680` keeps "fewer than 40 clusters"**: that row is the stacked
   learned-rule report, which keeps $J-2$ below 40 and matches no support row under the $t$
   reference (`_support_rows.py`, T42 comment), so it is still experimental. The plan's line
   looks like it meant the fold-evaluated row, which gained the $J-V$ note at :1312.
4. **New anchor** `cv-tmle.md#clusters-of-unequal-mass` (a heading meant to stay) instead of a
   subsection inside "The algorithm as implemented", which would have captured the stratum
   material below it. The old link to `clustered-few-cluster-tmle.md#readings-of-the-red-cells`
   is gone with that heading.
5. Fixed two older wrong statements in text I touched: "below 10 the fit withholds it"
   (cv-tmle.md clusters row, point-treatment-tmle.md) and "Below 10 clusters a fit reports no
   interval" (few-cluster page intro and Limits row); the code shows an experimental interval
   from 3 to 9 and withholds below 3.
6. The unequal-study README said "The policy is gated"; the module declares `reporting`. Fixed.
7. Private diagnostic numbers (Finding 2, `diag/g_diag.py`) are not cited on public pages; the
   few-cluster page states the first run's committed reading and says the regenerated cells give
   the shipped DR-TMLE reading.

### After registration (not done here)

- Regenerate the generated blocks (method-evidence pages, `red-cells.md`, `validation-grid.md`).
- If the covariate pair and the four DR-TMLE controls pass: delete X54 (d) and (g) rows, the
  fixes-order row 3 (renumber), set the X54 tier to "3", delete the F28 owner row and its
  paragraph, drop "and X54 is the work that closes them" from F28, add (d) and (g) to
  `roadmap-delivered.md`, and drop "Pending" wording on the method-evidence pages,
  and in `hard-stop-review.md` drop the two "registered measurement" items and (d), (g) from
  its X54 part lists (they now exclude (f) only). If any stays red,
  reword the F28 row to those cells.
- `clustered-few-cluster-tmle.md` "Changes since the first run" may then add the regenerated
  DR-TMLE SE reading.

### Validation (stage B)

- `python -m tests.prose`: no unjudged finding after splitting six paragraphs; `--update` left
  `tests/prose-report.md` unchanged (22 findings, 0 undecided).
- `ruff format .`: 2162 files unchanged. `nox -s docs` (-W): build succeeded.
- `tests/unit/test_documentation*.py -m "not slow" -n 2`: 4799 passed.
- `test_inference_status_registry`, `test_refusals`, `test_red_cell_ledger`: 165 passed, 4 failed,
  the same four red-cell-ledger failures stage A lists as waiting on regeneration.

## 2026-11-12, implementation-review remediation (impl-review.md: 0 blockers, 2 majors, 3 minors, 4 nits)

Pulled `55d6c57` (stage B docs) first. Commits pushed: `e79ae8e`, `44d3ee6`, `ae922b1`,
`e470ed4`, `0f16612`, `0596bca`.

### M1: S2 pilot (plan 5.2), run

`diag/s2_pilot.py`: 400 fits of each `drtmle_crossfit` cell with the study's own `_cell_rows`,
stream `stream_seed(STUDY, "pilot", f"{sizes}/J{J}", r)`, shipped code, 3 processes, about
5.5 minutes per cell, **0 failed fits**. Rows are in `diag/pilot/*.parquet`. `diag/s2_pilot_power.py`
resamples 4,000 of the 400 whole fits (keeping the positive and control of a fit paired, and the
tail) 400 times and scores each resample with the study's rules, margins and 10,000 inner
replicates (`diag/pilot/power_*.json`). The run with 1,000 outer resamples was too slow (about 2 h)
and was restarted at 400 outer resamples, which gives a Monte Carlo SE of about 0.015 near 0.9.

| cell | P(positive) | P(clause 1) | P(clause 2) | pilot coverage | paired ratio | SE ratio | max SE / SD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| equal10 J10 | **0.9075** | 1.0 | 1.0 | 0.9175 | 0.7776 | 0.9941 | 7.23 |
| equal10 J20 | 1.0 | 1.0 | 1.0 | 0.9550 | 0.7318 | 1.0617 | 3.60 |
| equal10 J30 | 1.0 | 1.0 | 1.0 | 0.9675 | 0.7295 | 1.0391 | 1.63 |
| unequal J10 | 1.0 | 1.0 | 1.0 | 0.9300 | 0.6748 | 0.9758 | 3.55 |
| unequal J20 | 1.0 | 1.0 | 1.0 | 0.9500 | 0.6246 | 0.9540 | 1.78 |
| unequal J30 | 1.0 | 1.0 | 1.0 | 0.9525 | 0.6112 | 0.9942 | 2.61 |

The 99th percentiles of the resampled endpoints at R = 4,000 are as follows. Clause 1 (paired
upper endpoint): 0.794 at equal J10, and at most 0.739 elsewhere. Clause 2 (positive SE-ratio
upper endpoint): at most 1.127. Every number clears 0.90 by the plan's metric. **Equal J10 is
marginal:** the exact binomial pass probability of the coverage floor at its pilot coverage
(0.9175, SE 0.014) is 0.891. Nothing was changed: not R, not a margin, not a ceiling, not the law.
The constants and the marginal mark are in
`tests/unit/test_clustered_unequal_study.py::TestTheFewClusterPilot`.

### M2, minors and nits

- M2: `descriptions.py` now states the two clauses for `iid_t_control` and gives the
  `t_reference` arm as "J - V for the fold-evaluated fit". The dead `*_fold_evaluated` entries are
  deleted, and the generated cells exclude `tmle_cv_evaluation` at informative sizes.
  `document.py` prints the paired ratio interval and the paired positive upper endpoint on control
  rows. A table summarised before the rule, which lacks those columns, prints the row's own
  reading. Without that guard, 19 red-cell ledger and disposition tests error on the committed
  tables until the regeneration.
- Minor 1: "biases the estimate" now reads "can bias the estimate", in the code and the pins.
  The coordinator tells Eric.
- Minor 2: weighted masses are multiplied by `data.weight_spec.scale`, so they print in the
  user's weights. Weights 1 and 3 on 10-row clusters now print "from 10 to 30". A test pins that
  10/30 weights print 100 to 300.
- Minor 3 (decision 12): the learned-rule exemption is kept for all three targets, and its
  reason is corrected in the docstring and cv-tmle.md. Every learned-rule fold estimate carries
  the ratio term. The learned value weights V fold rules equally, so no fold aggregation avoids
  the term. The known-regime value shares the folds, so the contrast differences one fold set.
  All three stay experimental with `unequal_clusters`, which a test now pins. A regime fit with
  `cv_evaluation=False` estimates the known-regime value without the term. Refusing
  `ey_known_regime` and `ate_learned_rule` was rejected for three reasons: `ey_learned_rule` has
  the same term and no alternative, the contrast has no alternative either, and the default
  request would refuse.
- Nits:
  - The att/atc hint names "att and atc" when both differ.
  - The T10 and T11 limits name size, total weight or treated count.
  - The T10 shortfall says "under the normal reference it had before Fix-4".
  - The stale comment in `test_learned_rule_compositions.py` is fixed. The hashed
    `learned_rule_compositions_properties.py:98` comment is left alone, because S3 regenerates.
- The 18th failure is fixed at its root: the validation-grid row now counts "six declared
  limits", matching the limit the stage B page added.

### Validation

- `ruff check .` and `ruff format --check .`: clean. `mypy`: no issues.
- `python -m tests.prose`: one new paragraph-length finding in cv-tmle.md, fixed by a split;
  `--update` left the ledger unchanged.
- Test runs:
  - Refusal, cluster status, ratio variance and support label: 121 passed.
  - test_clustered_unequal_study: 39 passed.
  - Support rows, label, surfaces and key, documentation links and prose: 4906 passed.
  - The method-evidence grid tests pass.
- Failures that wait on the regeneration: 22 in total.
  - The 17 listed in stage A, less the grid row that is now fixed.
  - `TestThePublishedTestTables::test_the_published_table_is_the_one_its_results_render` for
    `[clustered-few-cluster-tmle-properties]`, `[clustered-unequal-cvtmle-properties]` and
    `[few-cluster-cross-fitted-ltmle-properties]`. The page blocks must be re-rendered from the
    regenerated tables.
  - `test_every_key_a_result_file_uses_has_a_description` for `[clustered-few-cluster-tmle]` and
    `[clustered-unequal-cvtmle]`. The committed rows still hold the removed cells.

## 2026-11-12, design-review remediation and declaration (design-review.md: 0 blockers, 5 should-fix, 4 nits)

Commits pushed after `0596bca`: `e52c016`, `baaf418`, `362eb5b`, and the declaration commit
**`2d70b571cb99950dadfbbd520937c85cff8f023b`**. At that commit HEAD equals its upstream, the tree is
clean, and `git ls-files --eol` shows every study input as LF.

- **Finding 1.** S3 and S4 are `gated`, not `reporting`. Plan 5, 5.3 and Q8 now say: S1, S2 and S5
  `reporting`; S3 and S4 keep `gated`. Nit 6 is also corrected in plan 5.3: the 200-cluster S3
  controls keep the normal critical value. No policy changed. No cleverly doc claimed otherwise.
  Progress line 182 refers to S1's README and was already correct.
- **Finding 2.** `tests/canonical/few_cluster_crossfit_ltmle/regenerate.py` now uses
  `tests.canonical.declared_run.run`, and its README gives the declared form. Checks run:
  - `--cache` is refused;
  - the guard refuses unset thread variables;
  - a 2-replicate smoke into scratch wrote 6 artifacts and a manifest.

  Run with `python -m` (a script path needs `PYTHONPATH=.`). Not done here: the guide's queue
  format still asks for `--cache` and `--reference-jobs`, which declared runs refuse. That is the
  coordinator's edit.
- **Finding 3.** I recomputed the reviewer's extension from its rows and got the same numbers.
  The rows are copied to `diag/pilot/extension/`, and the probe is saved as
  `diag/s2_pilot_extension.py`.

  | equal10 J10 draws | DR-TMLE coverage | TMLE coverage | DR - TMLE | DR SE ratio | paired IID/cluster |
  | --- | --- | --- | --- | --- | --- |
  | 0 to 399 | 0.9175 | 0.9300 | -0.0125 (SE 0.0109) | 0.994 | 0.7776 |
  | 400 to 1199 | 0.9463 | 0.9337 | +0.0125 (SE 0.0061) | 1.027 | 0.7711 |
  | all 1,200 | 0.9367 | 0.9325 | +0.0042 (SE 0.0055) | 1.016 | 0.7732 |

  Unequal J10, 400 pairs: DR-TMLE 0.9300 against TMLE 0.9300, difference 0.0000 (SE 0.0100).
  The prediction is the committed `tmle_crossfit` coverage (equal 0.935, unequal 0.931, which
  reproduces bit for bit) plus the paired difference. The threshold is 3,649 of 4,000 covered
  (0.91225). The predictive SD combines the pilot difference's SE with the spread of the run's own
  difference.
  - Equal J10: predicted 0.9392, pass probability about 1.0.
  - Unequal J10: predicted 0.931, pass probability about 0.96.

  `TestTheFewClusterPilot` now records the plug-in table (labelled plug-in), the extension and the
  paired difference. It recomputes the threshold and the prediction from the committed rows. The
  "marginal" mark is replaced by `PLUG_IN_BELOW_BAR`.
- **Finding 4** (decision 13). Option (a). S1 adds the reported arm
  `normal_reference_fold_evaluated_cluster_covariate`: diagnostic role, the covariate stream,
  R = 4,000, no extra fit, the positive's point and SE with the normal quantile, and placed in the
  covariate `PROPERTY_GROUPS` group. Every diagnostic row of the family is set passed. Supporting
  changes:
  - a description entry;
  - a renderer branch, so the arm prints no paired coverage gain;
  - docs: the study page, the fixture README and the module docstring;
  - a design test that one fit yields three rows with the same point and SE and normal-quantile
    coverage.
- **Finding 5.** Settled by the coordinator: Fix-6 changes no library code.
- **Nits.**
  - 6: the `learned_rule_compositions_properties.py:96` comment reads J - V (a hashed module; S3
    regenerates).
  - 7: S3 and S4 design tests now check 190 df on one declared clustered draw, and that the S4
    stacked fit's df is `None`.
  - 8: the S1 covariate IID-control description says it uses the normal quantile.
  - 9: the S1 module docstring declares the red-cell reading, with the first comparison for a low
    SE-ratio red against rho_kappa and 0.981.
- **Validation.**
  - `ruff check` and `ruff format`: clean. `mypy`: clean. `python -m tests.prose`: no new finding.
  - Targeted runs: S1 tests, property loops, provenance and declared run, 261 passed. The S3 and
    S4 design tests, 30 passed.
  - Method-evidence subset: 17 failed, 2,068 passed. Ledger, dispositions, property failures,
    provenance and declared run: 5 failed, 709 passed.
  - The same 22 tests as before wait on regeneration. No new failure.

### Run order and commands (commit `2d70b57`, repo root)

Each run uses an empty `--output` outside the repo, set the five thread variables to 1, and runs
one study at a time, committing and pushing its artifacts before the next study starts.

1. S1, 8 to 12 min: `python -m tests.canonical.clustered_unequal_cvtmle.regenerate --output <scratch>/s1 --jobs 16`
2. S3 (gated), 12 to 15 min: `python -m tests.canonical.learned_rule_compositions.regenerate --output <scratch>/s3 --jobs 16`
3. S4 (gated), 20 to 25 min: `python -m tests.canonical.learned_rule_stacked.regenerate --output <scratch>/s4 --jobs 16`
4. S5, 3 to 6 min: `python -m tests.canonical.few_cluster_crossfit_ltmle.regenerate --output <scratch>/s5 --jobs 16`
5. S2 (Python and R in one run; needs Docker image `cleverly-ltmle-reference:1.3-0`), 40 to 50 min:
   `python -m tests.canonical.ltmle_few_cluster.regenerate --output <scratch>/s2 --jobs 16`

## 2026-11-13, registration (reading, red-cell close-out, roadmap, generated pages)

Branch `claude/project-thread-91h5zs`. origin/main had moved in files we touch (roadmap,
inference.md, scope-and-refusals.md, `_support_rows.py`, `support_dispositions.py`); `git
merge-tree` was clean, so it was merged first (`f73d383`) with no conflict.

### Reading (from the committed properties.csv / performance-tests.csv)

- S1 13/13 rows (10 verdict cells), 9/9 primary; S3 15/15, 3/3; S4 11/11, 3/3; S5 12/12, 5/5;
  S2 78/78 (50 cells), 6/6 performance with R ltmle. Zero failed replicates anywhere.
- F28 key cells all pass. S1 covariate positive (t30, R 4,000): coverage 0.9568 (0.9478 to
  0.9646), SE ratio 1.019 (0.991 to 1.049); IID control SE-ratio upper 0.369. Normal arm on the
  same fits: coverage 0.9473 (0.9375 to 0.9559), so t30 adds about 0.0095; on this stream the
  normal arm would also clear the 0.92 floor (first run read 0.9325, lower 0.918).
- S2 drtmle_crossfit: `t_reference` SE ratios 1.069 / 1.042 / 1.021 (equal J10/20/30) and
  0.956 / 0.980 / 0.990 (unequal), upper endpoints at most 1.106, coverage 0.933 to 0.954. IID
  controls: paired upper endpoints 0.774 / 0.738 / 0.731 / 0.693 (the four F28 cells), 0.627 and
  0.612 for unequal J20/J30; positive-clause upper endpoints at most 1.106. All pass both clauses.

### Changes

- `red_cells.py`: F28 entry removed. `support_dispositions.py`: F28 FLAGGED_EXPERIMENTAL entry and
  the T10.fold_evaluated disposition removed. `_support_rows.py`: the T10.fold_evaluated
  shortfall and both "cell is red" limits removed (a 40-cluster fold-evaluated fit now reads
  `supported`; `test_few_cluster_reference` updated). `test_support_dispositions` uses F27 as the
  flagged owner in its synthetic cases.
- `document.py`: the clustered_inference diagnostic branch crashed on the new normal arm (NaN
  SE-ratio interval); it now prints the point SE ratio when no interval exists.
- `test_clustered_unequal_study::test_the_committed_rescore` pinned the first run's re-score
  (0.9325 / 0.9425) against the committed rows, which the regeneration replaced. It now checks
  that the published t30 and normal-arm coverages are the positive's rows under each critical
  value.
- Generated: `python -m tests.studies.evidence.document` (only the five studies' pages kept;
  seven unrelated pages showed 4th-digit library drift and were reverted) and
  `python -m tests.studies.evidence.red_cells`. Validation grid S1 row 10/10, S2 row 50/50
  (hand-edited, test-checked). Hand-quoted numbers updated: learned-rule-compositions (0.9465,
  0.8977), learned-rule-stacked (0.9451, first run 0.9433), point-treatment-tmle.md (0.9465).
- Roadmap: fixes row 3 deleted and renumbered; X54 tier 3; X54 intro says (d), (f), (g)
  delivered; rows (d), (g) deleted; F28 owner row and paragraph deleted; "X54 is the work that
  closes them" dropped in F28 and X54 (the "F28 stays the owner id" routing sentence kept); F28
  section's part list now (a) to (c), (e), (h). `roadmap-delivered.md` row for (d) and (g),
  linking `f73d383`. `hard-stop-review.md` F28 row and X54 list trimmed. Few-cluster page: "every
  retained cell passes" and the regenerated DR-TMLE SE reading; unequal page: the covariate-pair
  reading with the normal arm.
- Post-regeneration test fixes (root causes, not thresholds): `test_method_evidence` judged the
  new normal arm as a control and counted it as a third S7 role (both now skip the diagnostic
  role); the two few-cluster pages gained the `margin:*failure*` rows their new manifests declare.

### Commits (pushed to origin/claude/project-thread-91h5zs)

- `f73d383` merge origin/main (clean)
- `acbcf0c` renderer and tests read the normal-reference arm
- `6c9c7ca` regenerated tables and readings
- `285645d` close X54 (d), (g) and the F28 red cells

### Validation

- `ruff format` / `ruff check`: clean. `mypy`: no issues (231 files). `python -m tests.prose`:
  no new finding; `--update` left the ledger unchanged (22, 0 undecided). `nox -s docs`: passed.
- pytest `-n 2`: support/cluster/refusal/few-cluster set 1,072 passed (after the rescore fix);
  `test_method_evidence -k "clustered-unequal or few-cluster or learned-rule-compositions or
  learned-rule-stacked or grid or red"` 2,584 passed + 4 failed, the 4 fixed and re-run (188
  passed on the two slugs); `test_documentation*.py -m "not slow"` + ledger + dispositions +
  unequal study 4,950 passed. All 22 tests listed in stage A/remediation now pass.
- PR body drafted at `rows/Fix-4/pr-body.md`. No PR opened.
