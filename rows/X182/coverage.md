# X182 coverage

Verdict for every checklist item (plan sections 2 and 3) over X182's surface: `_support.py`,
`_support_rows.py`, `_inference_status.py`, `_declarations.py`, and the catalog surfaces it reads
(`available_methods()`, the `capabilities` facades, the implementation matrix,
`docs/user-guide/capabilities.md`, the refusal pages). Pinned cleverly-tmle commit `7fec4e78`.
Promise ids refer to [promises.md](promises.md); probes are in [probes/](probes/).

| item | verdict | evidence |
| --- | --- | --- |
| C1 promise inventory | pass | [promises.md](promises.md): 31 promises, each with a check |
| C2 correctness of the label (S1, S6, S8, S9) | pass | p02, p05: in-sample adaptive (HistGradientBoosting, CatBoost) reads experimental and names its row; cross-fitted adaptive reads `T02.binary`; ratios and arm means read their row's `derived` kind; clusters J = 2 (withheld, `no_cluster_variance_plugin`), 5 (`few_cluster_plugin`, shown, experimental), 12 and 30 (GLM supported on `T11.stacked`, CatBoost experimental below 40), 60 (both supported on `T10.unweighted`) |
| C2 exact identities | pass | p08: `AnalyticRepresenter()` equals `method="tmle"` to 0.0 on a solved binary ATE (capabilities.md claim) |
| C2 nonzero witness | not applicable | the label is a classification, not an estimator; its deliberate-mutation controls are the existing `test_a_synthetic_case_naming_another_studys_row_fails_the_evidence_check`, `test_dropping_an_entry_fails_the_check` and `test_every_shortfall_makes_the_fit_of_its_row_experimental` (read) |
| C2 Monte Carlo smoke | not applicable | no estimator in this surface |
| C3 edge cases | pass (label side) | p05: a constant arm (`constant_arm_cell_plugin`, withheld, point keeps the row), J = 2 clusters; p09: undeclared, estimated, unknown, array and `pd.NA` declarations. Data edge cases of each estimator belong to its row |
| C4 refusals: available_methods (A1) | finding | p04: 9 point estimands by 12 methods; `collaborative_tmle` listed available for `rr`, `or`, `ey1` raises a bare `ValueError` at defaults: [X182-F1](../../external-review/library-audit-2026-12-06/findings/X182-F1.md). Every other cell agrees (the other mismatches came from learners the probe passed) |
| C4 refusals: documented table (A3) | pass on the sample; full table pending | p07: 16 triggers across 7 sections of scope-and-refusals.md raise their stated code. The table holds about 650 rows; `test_refusals.py`, `test_refusal_codes.py` and `test_riesz_refusals.py` tie part of it to code. The full cross-check reads X145's composition fuzzer output when it lands |
| C4 error types and messages (A2) | finding | X182-F1 (bare `ValueError`); [X182-F4](../../external-review/library-audit-2026-12-06/findings/X182-F4.md) (a method's own keyword refused as an "unsupported tmle option") |
| C4 capabilities facades | pass so far | p06: for `tmle` cross-fitted and in sample, an `rr`-only fit and greedy C-TMLE, every `sensitivity` and `diagnostics` capability that reads available runs, and every other one refuses with a refusal code; adaptive IPTW, direct Riesz and a 5-cluster fit agree too, except that the direct Riesz fit at n = 600 (seed 1) refuses omitted-variable sensitivity because its doubly robust nu^2 is negative (-9.6); this is the documented data-dependent refusal, and p11 finds the direct nu^2 within 3% of the analytic one at n = 600 (seed 2), 2,000 and 8,000 |
| C5 every supported row has a registered study (S3) | pass | existing `test_every_evidence_slug_is_a_registered_study` (read) |
| C5 every licensed kind has a passing cell (S4) | pass | p03: every `wald`, `wald_t`, `band` and `bootstrap` kind of all 455 rows has a passing positive cell in an evidence study. Kinds with no property family (`derived` 46 rows, `bootstrap_bca` 10, `wald_policy` 6, `restricted_mean*` 5, `bootstrap_band` 1) are listed, not judged |
| C5 cited cells exist (S2) | finding | p01: 12 of 1,115 citations name no artifact cell: [X182-F2](../../external-review/library-audit-2026-12-06/findings/X182-F2.md) |
| C5 red cells are dispositioned (S5) | pass | p01 lists 48 rows whose cited cells include a failing positive cell; each is a stated shortfall, a stated limit or a control in the red-cell ledger (`support_dispositions.py`, its tests read), e.g. D01's RM18 one-sided-bias limits |
| C5 label surfaces (L1 to L6) | finding (nit) | p02: `to_dict`, `to_frame`, `summary` and `save`/`load` agree with `estimate.support`; `repr` prints `experimental`, not the documented `[experimental]`: [X182-F3](../../external-review/library-audit-2026-12-06/findings/X182-F3.md). L5: an in-sample adaptive fit's `support_evidence` is empty, which is honest (no roadmap item supplies that evidence under the 2026-11-30 learner decision) |
| C5 options kept out of the key (`OPTION_ALLOWLIST`) | finding | p12, p13: `g_bounds` far inside the propensity range still reads supported: [X182-F5](../../external-review/library-audit-2026-12-06/findings/X182-F5.md) (input from X163); a one-sided pair raises a bare `ValueError`: [X182-F6](../../external-review/library-audit-2026-12-06/findings/X182-F6.md). The other allowlisted options (learners, folds, seeds, `n_jobs`, `run_id`) are not judged here: learners by the 2026-11-30 decision, `n_folds` and `learner_folds` by their owning rows |
| C5 CatBoost reads adaptive (S7) | pass | p05: `nuisance_class(CatBoostClassifier())` is `adaptive` |
| C5 X145's automated cross-check | pending | read when X145 lands |
| C6 scale | pass | p10: the classification costs 0.03 s of a fit at 100k x 100 (cProfile, L0 learner); X182 feeds no scaling row |
| C7 API consistency | finding | X182-F4; the rest of the result surface belongs to X148 |
| T: capabilities page claims (A4 to A7) | pass | p08: direct Riesz arm means, ATE, RR and OR read `RZ01`; a constant arm stops `riesz_tmle` with an error while `tmle` keeps the point and withholds the interval; p02: the cross-fitted continuous default refuses without `q_bounds` as the quickstart says. A6 and A7 checked on the sample only (EP refuses ATE with `different_estimand`) |
| T: inference statuses (I1 to I3) | pass | p05: shown status returns an interval under experimental; withheld raises `CapabilityError` on `.ci` and keeps the point |
| T: declarations (DC1, DC2) | pass | p09 |
