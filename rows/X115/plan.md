# X115 plan

Row: technical reference shared pages (`index.md`, `evidence.md`, `inference.md`,
`validation-methods.md`, `scope-and-refusals.md`, `natural-extension-verdicts.md`,
`hard-stop-review.md`). Findings in `reviews/tr-core.md` and `reviews/tr-scope.md`, re-checked
against cleverly-tmle main `aad1d394` (2026-11-26). Reader: a statistician. Docs and tests only; no
study, no code change in `src/`. A finding that needs a code change goes to X124 or X123.

## Re-check against current main

| finding | state at `aad1d394` |
| --- | --- |
| core S1 | still stale (`evidence.md:69-70`) |
| core S2 | fixed: the `future_treatment` row is at `validation-methods.md:3027` and the defaults at `:3364`; no count remains. Dropped |
| core S3 | still stale (`validation-methods.md:2447-2448`); no X6 part owns the underflow, so the fix says none does |
| core S4 | still stale (`inference.md:823-830`) |
| core U1-U5, P1 | still open (`DEFAULT_GAMMA_GRID` unstated; no Bootstrap section) |
| scope S1 | still stale (`scope-and-refusals.md:899`, "a `cap=` fitted from the data on a shift ... none") |
| scope S2 | still stale (`scope-and-refusals.md:143`, "10 for `TMLE` and `DRTMLE` and 20 for `LTMLE` and `SDR`"); same simplification at `inference.md:525` (UG-01) |
| scope S3 | page count removed by X124 (#756); owner-page counts on `validation-methods.md` (UG-07) to re-check |
| scope S7 | fixed: the page names only `nu2_estimator="plugin"` rows (`:167-170`). Dropped |
| scope P3 note | the infinite-jump refusal on `continuous-time-survival.md` is a method page: X116 |
| UG-01, UG-07 | from `rows/X111/reviews/ug-analysis.md` (scope.md says X110) |
| scope M2 | already covered: `inference.md` "Inference status" lists every member of `InferenceStatus` and `tests/unit/test_inference_status_registry.py` pins it. Fix is a link from the scope page, not a second table |
| others | open as reviewed |

## PRs, in order

Each PR: plan check against code, edit, `python -m tests.prose` (judge, `--update`, record
`accepted:` reasons), the link and doc tests, `nox -s docs` (or the `-W` sphinx build), Opus 5.5
medium implementation review, merge on green. `scope-and-refusals.md` is shared with X116 (d);
X116 is unclaimed, so X115 lands its edits first and X116 starts from them.

1. **PR 1, part (a) + (f) + U5: stale statements and small additions.** core S1, S3, S4, U4, U5;
   scope S2; UG-01 at `inference.md:525`; UG-07 on the owner page. S1 (tuned cap) gets only a
   one-line correction here that points at PR 4's table. The band default becomes a one-row-per-
   estimator table (on: point and sequential estimators; opt-in: `ContinuousSurvivalTMLE`,
   `SurvivalDRTMLE`; refused: `SurvivalCTMLE`), each cell read from the constructor default.
   Cluster floors: link the `CLUSTER_INTERVAL_FLOORS` text in `inference.md#few-clusters` rather than
   repeating numbers. Where a count drifts, replace it with a list or link; add a test only where
   a registry exists (the refuter table against `_KNOWN_TESTS`; the `_FIT_WIDE_RULES` names are
   already pinned at `test_simulated_confounding.py:2229`). U5 names the marginal grid
   (`sensitivity/marginal.py:144`), not the public missingness `DEFAULT_GAMMA_GRID`.
2. **PR 2, part (b): shared inference sections on `inference.md`.** A "Bootstrap" section (full
   refit per replicate, percentile and BCa limits, dropped replicates in `n_failed` and the
   interval conditional on survivors, whole-cluster resampling, weights resampled with rows, the
   existing diagnostic naming) built from `src/cleverly/inference/bootstrap.py` and linking each
   method page for its conditions and evidence; one sentence on `variance_source` and its five
   values, pinned to `get_args(VarianceSource)`, with a row per owned rule in "What is not on
   this page" (U3); the continuous-time
   E-value row and scope clause on `validation-methods.md` (U1).
3. **PR 3, part (c): assessment coverage table.** A "Which operations each result family runs"
   table on `validation-methods.md` (families as columns, operations as rows, cell = run /
   unavailable / not applicable / deferred, and "runs once you pass X" for `requires_arguments`),
   captioned as the declarations rather than runtime statuses, with a test that rebuilds the table from
   `ASSESSMENT_CAPABILITIES` and fails on any difference, the way the status table is pinned.
   Narrow the page's opening claim to what it covers.
4. **PR 4, part (d): refusal indexes on `scope-and-refusals.md`.** Split if the diff passes about
   400 lines: 4a tuned caps (S1, M1, P1: each tuned cap, the compositions
   `refuse_tuned_compositions` refuses, code, roadmap id), known-score ATT/ATC and the DR-TMLE /
   C-TMLE redirect (M3, MU3), two-arm-only estimators (M4), simulated-confounding separable,
   node-law and clustered refusals (M5, also in `hard-stop-review.md` F13), the status link (M2);
   4b replay and refute refusals (scope S4, M6: sampled refute, checkpoint, `planned_refits`, the
   supplied-`split_plan` row), `SurvivalDRTMLE` (P2) and `ContinuousSurvivalTMLE` refusal and status
   tables (P3, M7 in F2). No tuned-cap registry exists, so the tuned-cap table is pinned by an AST scan of
   `refuse_tuned_compositions` reusing `roadmap_ids` and `_literal_code` from
   `tests/unit/test_refusal_codes.py`; other rows cite the raise site. A request for a new
   registry is a code change and goes to X124. PR 4b lands after PR 2 so P3 and M7 link the
   Bootstrap section.
5. **PR 5, part (e): verdict page.** Recommendation: keep it a dated audit. Say at the top that it
   records the source audit as of its commit, drop the count (S5), and link the live refusal index
   on `scope-and-refusals.md` for current behavior. Fix the X91 (d) lines on
   `hard-stop-review.md` (S6) to the shipped behavior. A living index would duplicate
   `scope-and-refusals.md` and the refusal-code test, so it is not proposed.

## Out of scope

Method pages (X116), user-guide pages (X110, X111), and X6 part D bootstrap sentences.
