# X43 post-run review (`categorical-incremental`)

Reviewer: post-run subagent, 2026-10-16. Tree: `claude/project-thread-k08mub` at `32fbf3e6`
(merge of main after `de8cf8d6`). Scratch: `/tmp/claude-0/x43-postrun/`.

**Verdict: remediate then merge.** 0 blockers, 1 major, 5 minors, 8 nits. The evidence is sound.
The verdicts recompute, nothing moved after a verdict, the refit was stream-only, and HEAD
reproduces the committed rows exactly. The findings are about what the page and nearby docs say.

## Commands run

| check | command | result |
| --- | --- | --- |
| study gates in `test_method_evidence`, `test_evidence_framework`, `test_study_provenance`, `test_red_cell_ledger` | `pytest -n 2 -k "categorical_incremental or categorical-incremental"` | 60 passed, 11 skipped (no comparator, on the grid, no union cells) |
| design, declaration, support rows, dispositions, provenance | `pytest -n 2 tests/unit/test_categorical_incremental_design.py test_categorical_ipsi_declaration.py test_categorical_incremental_declaration.py test_support_rows.py test_support_dispositions.py test_study_provenance.py` | 565 passed |
| unparametrized gates (grid, property differential, declared rules, sample sharing, provenance revisions) and the categorical exact, targeting and mutation suites | `pytest` on those classes and files | 979 passed |
| primary replay at HEAD | `replay.py`: replicates 0 and 1 of all four scenarios, n = 8,000, against `replicates.csv.gz` | 40 rows, max relative difference **0.0** (estimate, SE, initial estimate) |
| property replay at HEAD | `replay_props.py`: replicates 0 and 1 of `mechanism_targeting`, `in_sample_fit`, `mechanism_term_necessity`, `single_robustness` | 20 cells x 2, max relative difference **0.0** |
| page numbers | `nums.py`, which imports the design-test helpers | see check 4 |
| prose | `python -m tests.prose --path docs/technical-reference/method-evidence/categorical-incremental.md` | no findings |

The post-run main merge changed 53 `src` files, including `estimators/targeting.py`, `tmle.py`,
`fluctuation/*` and `longitudinal/sequential.py`. The two replays show that it moves no X43 row.
No regeneration is needed.

## 1. Verdicts, declarations and the `in_sample_fit` refit — no finding

- The verdicts recompute from the committed artifacts. These tests passed:
  `test_published_summaries_are_recomputed_from_the_replication_rows`,
  `test_paper_property_verdicts_are_recomputed_from_the_replication_rows`,
  `test_each_shared_rule_reproduces_the_committed_verdicts`,
  `test_the_property_failure_accounting_is_recomputed...` and the others listed above. The results
  are primary 20/20 and properties 31 rows. 28 counted cells pass, and 3 are reported only
  (`complete_case`, `one_fold`, `mechanism_constant`). No cell is red. This matches the declared
  reading in the `regenerate.py` docstring at `7cb43c92`.
- I diffed `7cb43c92..2b5077d3` and `..HEAD` on `canonical_categorical_incremental.py`,
  `categorical_incremental_common.py`, `categorical_incremental_properties.py` and `regenerate.py`.
  The only change is the `in_sample_fit` fit set and its seed, `_seed("in_sample_fit", "law_l", 0)`.
  No margin, n, R, law, learner, fold count or other seed moved. The only `src` change between
  the two run commits is `_support_rows.py`, which does not determine results.
- The refit was stream-only and is honest. Between `88fd5c4e` and `d6c02852`, `replicates.csv.gz`,
  `summary.csv` and `performance-tests.csv` are byte-identical. In `property-replicates.csv.gz`,
  all 93,600 rows outside `in_sample_fit` are equal (`DataFrame.equals`). Only the 3,600 one-fold
  rows changed. `properties.csv` changed only on the one-fold row. Its bias moved from -0.000366
  to -0.000468, and both readings lie inside the 0.0021 margin with no verdict. The stream-reuse
  exemption is reverted: `gated_draws` is absent at HEAD, and
  `test_property_families_do_not_reuse_a_law_and_seed` passes unmodified.

## 2. Harness edits at registration — no finding

- `mechanism_targeting` is in `ENDPOINT_GATED_PROPERTIES`. Its row-by-row check in
  `TestPublishedVerdicts` is the study's rule, as `mechanism_targeting_verdicts` writes it:
  - each positive row needs `bias_equivalent` and an SE-ratio interval inside (0.90, 1.10);
  - the control needs `bias_discriminated` and `bias_ci_lower > 0`.

  The test also ANDs `_with_alternative`, which is at least as strict. Without a classification,
  the "unclassified family" assertion fails, so the edit adds a gate and weakens none.
- `in_sample_fit` is in `DIAGNOSTIC_PROPERTIES`. That subjects it to the reported-family checks:
  the role is `diagnostic` only, the row publishes no failed verdict, and the coverage interval is
  present. The artifact satisfies all three.
- `document.measured()` prints bias interval, margin and SE ratio for a positive targeting row. It
  prints bias interval and margin for the control, and bias, margin and coverage for `in_sample_fit`.
  Page lines 73 and 92 to 94 match the artifact.
- The 15 clause-binding rows have the right shape: 6 calibration, 3 targeting, 2 necessity, 1 power,
  1 single robustness and 2 type I. `TestPropertyDifferential` passes, including
  `test_each_binding_witness_names_what_exists`.
- `de8cf8d6` rewrote `test_no_registered_ipsi_row_covers...` as
  `test_only_the_categorical_incremental_rows_cover...`. This is not a weakening. It still requires
  binary IPSI rows, and it requires every wider row to be `G42.*` with treatment exactly `{"3"}`.
  The progress log said this edit needs Eric's word, so nit 7 asks for a record of that approval.

## 3. Support rows T35 / G42 — no finding (one doc-wording minor, m2)

| row | engine | treatment | splitting | qualifiers or missing | cells |
| --- | --- | --- | --- | --- | --- |
| `T35.in_sample` | tmle | `arms3` | in_sample | complete | `point_in_sample` |
| `T35.cross_fitted` | tmle | `arms3` | stacked | complete | `point_crossfit`, calibration `t_a` and `t_b`, `full_eif`, `sharp_null`, `alternative` |
| `T35.known` | tmle | `arms3` | stacked | `known_mechanism` | `point_known_t_a` |
| `T35.strata` | tmle | `arms3` | stacked | `strata` | `point_stratified_t_a_v1` |
| `G42.cross_fitted` | ipsi, tilt | `("3","3")` | cross_fitted | censoring | `longitudinal_dropout_folds_5`, dropout calibration |
| `G42.complete` | ipsi, tilt | `("3","3")` | cross_fitted | complete | `longitudinal_folds_5`, L0 calibration |

- Every key matches a gated cell. Outcome is `("gaussian", "bounded")`, which the study's
  `q_bounds` produce.
- These compositions have no row and stay `experimental`:
  - the one-fold longitudinal fit (diagnostic only);
  - four or more levels, and vector keys;
  - strata combined with a known mechanism;
  - weights;
  - survival or competing outcomes;
  - in-sample IPSI.

  Two tests confirm the label: `test_a_three_level_tilt_fit_is_experimental` and
  `test_a_categorical_fit_is_labelled_experimental_until_a_study_covers_it`.
- The rows do not restrict the learner or the fold count. The same holds for every row except
  the GLM rows at `_support_rows.py:2528-2572`, so this follows project convention.
  `simultaneous` is a band kind, not a key option, so it is correctly outside the key.

## 4. Evidence page, grid row, indexes and counts

The counts are correct. `registered()` returns 86 studies, the grid has 85 rows (87 table lines
less header and rule), and there are 86 study pages (90 `.md` files less index, grid, how-to-read
and red-cells). The merge agent's "eighty-five" and "eighty-six" are right. The technical-reference
index row links `interventions/incremental.py` and `longitudinal/ipsi.py`, and both files exist.

Page numbers checked by recomputing from the design-test helpers. Every one matches except the
three in m3 and m4.

| claim | recomputed |
| --- | --- |
| P truth -0.8124, SD 0.9468, share 0.62, g in [0.10, 0.70] | -0.81238, 0.94680, 0.6235, [0.1, 0.7] |
| L truth 0.9267, SD 1.0172, frozen 0.808, retention 0.833; L0 SD 0.9597 | 0.926745, 1.01716, 0.8080, 0.8326; 0.95966 |
| Pw scale 0.033, exact power 0.8724 | 0.033, 0.87238 |
| outcome-only 1.18, M6 0.37 | 1.18045, 0.3678 |
| rung pilots 0.164 / 0.054 | 0.1643 / 0.0538 |
| joint at 8,000 "0.99" | 0.9946 |
| targeting family 0.995 | 0.99469 |
| calibration family 0.966 | 0.96556 |
| pilot SE ratios 1.009, 1.016 | 1.0089, 1.0157 |
| bound SEs (e.g. `ate_ipsi[T_a]` 0.0106) | 0.9468/sqrt(8000) = 0.01059 |

The generated tables equal the artifacts (`test_the_published_table_is_the_one_its_results_render`
passes).

The page gives a reason for having no comparator: `npcausal::ipsi` is binary and `imtp` omits the
derivative term. This matches plan section 6 and `method-benchmarking.md:293-296`. A missing
comparator is correctly non-blocking (nit 5).

## 5. Stale docs — minor m1

Two docs still say a categorical fit is `experimental` until a study covers it (m1). All six docs
that `4b72f98a` edited are correct, and the G39 to G42 rename reached each of them.

## 6. Manifest, LF and seeds — no finding

- The six artifact sha256 values equal the files.
- All 15 study module hashes equal the bytes at the run commit `2b5077d3`.
  `evidence/property_verdicts.py` and `evidence/schema.py` differ at HEAD because of the main
  merge. They are ungated, and the replays show the change is result-neutral.
- `git ls-files --eol` reports `i/lf w/lf` on every text artifact, the page and the modules, and
  `-text` on the two `.gz` files.
- `test_study_provenance` and `test_no_provenance_revision_outlives...` pass.
- The seed is 20261843 and the resampling seed is 2026184301.
  `test_each_study_draws_from_the_seed_it_publishes` and
  `test_the_registered_studies_do_not_share_their_samples` pass.
- The manifest and `run.log` record the resumed run at `2b5077d3`. The `d6c02852` message states
  that checkpoints were carried over. That is honest, and M1 asks the page to say it too.

## Findings

### Blocker

None.

### Major

**M1. The page claims that every seed was fixed before any run, and that is false.** The page
does not disclose the post-run re-declaration.
- `categorical-incremental.md:134-135` says: "The study fixed every size, replication count,
  margin, law, learner, fold count and seed before any run."
- The `in_sample_fit` seed and fit set changed after run 1 (`2b5077d3`).
- Reproduction (line 236-237) gives "2.7 hours". The committed `run.log` and manifest describe the
  resumed run at `2b5077d3`: 3,870 s, with primary and other property checkpoints carried from the
  `7cb43c92` run.

Fix: add two sentences. The first says the one-fold diagnostic moved to its own seed stream
after the first run (`2b5077d3`), for stream independence, and that no verdict reads it. The
second says every other row equals the first run. Then name both runs: 2.7 h at `7cb43c92`, and
a 1.1 h resumed refit at `2b5077d3` that the run log records. No regeneration is needed.

### Minor

- **m1. Two docs are stale (check 5).** `docs/user-guide/capabilities.md:12` says a categorical
  fit "is labelled `experimental` until a registered study covers it".
  `docs/technical-reference/natural-extension-verdicts.md:62` (verdict (ae)) says "shipped, with
  the support label `experimental` until the registered study covers it". Both must name the study
  and the T35/G42 configurations, as `estimands.md` and `longitudinal.md` now do.
- **m2. Two docs say the rows check learners and folds, but they do not.**
  `longitudinal-tmle.md:1826` says the G42 rows "cover two nodes with three levels, saturated
  learners and five folds". `point-treatment-tmle.md:1660-1661` says the study covers T35 "with
  saturated learners, in sample and at five folds". The key has no learner or fold-count axis, so
  a flexible-learner fit with 10 folds on these configurations carries the study label. Say that
  the study fitted saturated learners and five folds, and that the label matches any learner and
  fold count. The page's "saturated learners" limit then states what is outside the evidence.
- **m3. One page number disagrees with the code.** Page line 146 says the complete-case limit is
  "5.9 standard errors from the truth". The recomputed value is 5.82
  (`test_the_complete_case_fit_misses_its_truth` arithmetic). `categorical_incremental_properties.py:119`
  and the study design say 5.8. Write 5.8.
- **m4. Two sizing statements disagree with the code.**
  - Line 139 says "joint probability about 0.3". The value is 0.25, which is
    `_primary_pass(P, 1000) x _primary_pass(L, 2000)` = 0.521 x 0.479. Line 139 is also 28 words.
  - Line 142 says 0.966 is the pass probability "under perfect calibration". It is the
    pilot-predictive family-wise probability (`family_pass_probability` with the pilot ratios and
    tau), not a probability at ratio 1.
- **m5. One page statement is false for two families.** Line 105 says "Every property fit uses
  saturated learners". The `single_robustness` cells use a constant outcome regression or a
  constant mechanism. `mechanism_targeting` uses `TiltedFrequencies`. Restrict the sentence to the
  calibration, necessity, rate and diagnostic families, or name the exceptions.

### Nit

1. Grid row (`validation-grid.md:87`) says "four scenarios of two laws". The scenarios use three
   laws (P, L, L0).
2. Page lines 121 and 124 give "1.18 SD" and "0.37 SD". Both are standard errors at n = 4,000
   (the efficient SD divided by sqrt n). Say "standard errors at n = 4,000".
3. The module docstring of `tests/unit/test_categorical_ipsi_declaration.py`, lines 18-19, still
   says "no registered `ipsi` row covers a node of other than two levels".
4. The `mechanism_targeting` control clause has a side component, "above the truth"
   (`side=1`, `bias_ci_lower > 0`). Its only binding is `pair_collapse`, and the row-by-row test
   reads the same published sign. A defect that drops the sign test would pass. The framework has
   no side-flip perturbation for any study, so record this framework-wide rather than as an X43
   defect.
5. Page line 10: "`imtp` 0.1.0 omits the derivative term" does not say which derivative. Link
   `method-benchmarking.md#...` (line 296) or name it as the derivative of the tilted propensity
   with respect to g. Optionally add that `lmtp::ipsi` is the risk-ratio tilt, a different
   intervention.
6. Page line 24: "The natural course keeps the first level at factor 1" reads as if the other
   levels move. Say that every factor is 1.
7. `X43-progress.md` says the `test_categorical_ipsi_declaration` edit needs Eric's word, but no
   approval is recorded before `de8cf8d6`. Record it in the progress log. The edit itself is
   sound (check 2).
8. In the accuracy table, every row's implementation reads "`cleverly` TMLE and `IPSI` with a
   categorical odds tilt". Point rows could say `TMLE` and longitudinal rows `IPSI`
   (`descriptions.py`).

## Remediation

Applied on `claude/project-thread-k08mub` (docs only, no study regenerated).

| finding | change |
| --- | --- |
| M1 | `categorical-incremental.md` Sizing: seeds fixed before the first run except `in_sample_fit`, re-declared at `2b5077d3`. A table names the first run (`7cb43c92`, 9,785 s) and the resumed run (`2b5077d3`, 3,870 s, carried checkpoints). Reproduction says about 2.7 h from scratch |
| m1 | `capabilities.md` and `natural-extension-verdicts.md` (ae) name the study, rows `T35` and `G42`, and label other compositions `experimental` |
| m2 | `longitudinal-tmle.md` and `point-treatment-tmle.md` say the study fitted saturated learners and five folds, and that the rows match any learner and fold count |
| m3 | 5.9 changed to 5.8 standard errors |
| m4 | "about 0.3" changed to 0.25. 0.966 is now the pilot-predicted family-wise pass probability |
| m5 | The saturated-learner sentence now names the `mechanism_targeting` and `single_robustness` exceptions |
| nits 2, 3, 5, 6 | Applied (standard errors at n = 4,000; test docstring label line; derivative named; "factor 1 at every level") |
| nits 1, 4, 7, 8 | Skipped: 1 and 8 need generator code, 4 is framework-wide, 7 was excluded |
