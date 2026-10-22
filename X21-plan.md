# X21 plan: adaptive-propensity IPTW (rev 3.9)

## Rev3.9: pre-queue design review (2026-10-22)

This revision resolves `X21-study-design-review.md` (1 blocker, 3 majors, 7 minors, 3 nits) under
the row owner's decisions of 2026-10-22. The rev3.8 text is saved as `_x21_plan_rev38.md`. No
estimator design, theory claim or scope item changed. The changes are to one study learner, the
role rule, the red-row reading, the run form and the study descriptions. Commit: see
`X21-progress.md`.

| finding | disposition | sections changed |
| --- | --- | --- |
| B1 `bias/rate_reduced` passes for the wrong reason (law M is not H1, and the `(1 + W_1)` shift breaks the level sets of each `g_a`, so `b` grows with `n`) | adopted, option 2: the law M `rate` learner shrinks each arm probability to uniform, `(1 - e) p + e / K` with `e = 2 n^(-1/3)`. Each shrunk probability is a function of the true one, so the level sets survive. A logit scale as in PD `rate_scaled` has no sum-to-one form on three arms, and a renormalised scale couples the arms. `b` is below 1e-3 at 1,000 to 128,000 rows, so the five rows are positive at `R_BIAS` = 400, and `m_rate` leaves `R_RAISED`. `DESIGN_ROUTED` is empty. VL1 `level_set_breaking` still measures the failure | 3.5 |
| M1 role rule in code is not item 2 | adopted: a middle-band row is positive only when some declared `R` of at most 1,600 passes it with probability 0.90 and `\|b(4n)\| < \|b(n)\|`; otherwise reporting, pre-routed. The design test computes the trend and has a deliberate-mutation control (VL1 `lsb` grows). The law P `rate` rows and the three ladder rungs keep their positive role: their bias falls with `n`. The rev3.8 progress claim "no role override" was inexact and is corrected | 3.5 |
| M2 no objective reading of a non-calibration chance red | adopted: `RED_READING` in the runner module and the `regenerate.py` docstring. A red positive bias, ladder or targeted row is finite-sample only when its 99% interval contains the predicted `b`, its scene agrees and the diagnosis finds no defect. A red displacement or a control that does not fail is a defect suspect. Expected chance reds: 3.4 (2.0 calibration, 1.5 other); P(all 124 green) about 0.03 | 3.5 |
| M3 run not in the declared-run form | adopted: `regenerate.py` calls `declared_run.run(..., reference=REFERENCE)`. Resume: rerun at the same commit with a new empty `--output`; checkpoints sit in `~/.cache/cleverly/runs/adaptive-iptw/<key>`; a container that loses `~/.cache` restarts (about 4 CPU-hours). `pending_reason` records that the declared reference sources are a placeholder | 3.5, 3.6 |
| m1 calibration sensitivity | recorded for the evidence page: a true SE ratio of 0.99 passes at `R_CAL` with 0.88, 0.98 with 0.72. `R_CAL` is unchanged | 3.5 |
| m2 descriptions | fixed: `wrong_mechanism` is the main-terms GLM that omits the `W1 W2` interaction; `lsb` moves the error across the level sets | descriptions |
| m3 primary at `R_CAL` | accepted (0.20 CPU-h, 5%) | 3.5 |
| m4 law M unprojected SD | no change; after B1 `b = 0` | 3.5 |
| m5 duplicate necessity and bias verdicts | the evidence page says the targeted rows repeat the `bias` verdict | 3.5 |
| m6 progress figures | corrected: item 3 budget 0.01 expected clipped rows; fit calls 30,400 including the 2,000 primary fits (28,400 property); 3.99 CPU-hours | progress |
| m7 exact paired variance | reported beside the bound in the design test (`rm_d` 0.999 against 0.961) | 3.5 |
| n1, n2, n3 | adopted: README smoke command, unused `_calibration` argument removed, module comment on `PRE_ROUTED` | README, runner |

Rejected: none.


## Rev3.8: rev3.7 review remediated (2026-10-21)

This revision resolves `X21-plan-review-rev37.md` (0 blockers, 4 majors, 8 minors, 9 nits) under
the row owner's decisions of 2026-10-21. The rev3.7 text is saved as `_x21_plan_rev37.md`. The
reviewer's probes are in `/tmp/claude-0/x21/review-scratch/`. No estimator design, theory
claim, study law or scope item changed. The changes are to witnesses, study registration, the
F21 wording, support rows, refusal codes and texts, and roadmap owners.

| finding | disposition | sections changed |
| --- | --- | --- |
| M1 witnesses blind to M5, M7, M9, M12 | adopted, as a rule for every mutation: a witness counts only when it compares with an independent test-side value or a count. New W1 (d), W1b (GLM `Qr`, test-side IRLS refit), W4 (b), W6 (a)-(b), W10 weights (b); W11 uses a spy learner; M7 redefined (drop the `P(Delta_A = 1 \| W)` factor). Re-check of all 21 mutations: M3, M6 and M10 also leaned on identities and now name test-side witnesses | 3.2, 3.3, 3.6 |
| M2 follow-up cannot regenerate only comparator columns | adopted: separate study `adaptive-iptw-pairing` (`reference="drtmle"`, own seed and scenarios, own budget about 9,800 Python fits and 15,100 R calls). The gate study keeps its seeds and is never rerun; the follow-up clears its `pending_reference` | 2.9, 3.5, 3.6, 4 |
| M3 stale F21 reasoning | adopted: the cross-fitted missing-data keys share F21's open pooled term [B]; they report points only, and point consistency does not need `[B] = o_P(n^(-1/2))`. X53 (c) is cited for the composite mechanism only. Each cross-fitted missing-data row carries a term-[B] limit | 2.2, 2.9, E2, Q14, Q21 |
| M4 two rows cover one fit | adopted: `merge_rows` of the cross-fitted binary composite row and the natural-course row (P1 and P4); every row expands over `splitting`, and the in-sample natural course is experimental. Merging states the evidence correctly; narrowing would drop P1 from the joint CN fit | 2.9 |
| minor 5 one-step band | adopted: `known_arms` split by `form`; the one-step row licenses no band | 2.9 |
| minor 6 shown reason | adopted: the exact clause appended to the shipped reason; no "no confidence interval" text | 2.5 |
| minor 7 alternative | adopted: "or fit tmle or drtmle for an interval" | 2.5 |
| minor 8 R1, R2b, R3 codes | adopted, texts reworded as redirections; `API_REDIRECTION` kept. No source derives AdaptiveIPTW for these targets, so a roadmap gap item would have no base result, and TMLE already serves each request | 2.6 |
| minor 9 nonexistent keywords | adopted: `shift=`/`shifts` removed; R1 tests `treatment_kind != "discrete"` and redirects to `policies=[Shift(...)]` | 1.1, 2.1, 2.6 |
| minor 10 owners and placement | adopted: every refused surface has an owner or redirection; each refusal also lives in its operation function; R10 names a new X55 part | 2.6, 2.7, E2 |
| minor 11 R20 trigger | adopted: a known `g` with a declared missing treatment | 2.6 |
| minor 12 stale text | adopted: D2, D3, D4, 3.5 header and paired row, `reference_sha256` | 3.5, 4 |
| nits 1-9 | adopted: `failure_bound` mapping; `treatment_covariates=` on `fit()`; hard-stop path; `_variant_roadmap` site; `_reduced_column` `constant_folds` pass-through; `density_bins` in R13; the status hook reads stored keys; `FixedFoldDRTMLE` at 219; `modules=` | 2.1, 2.2, 2.5, 2.6, 3.2, 3.6, 4 |
| Q26 | adopted: X61 part (d) for R8, R9; X55 part (d) for R10; X67 part (f) for `refute`; X66 (e) for `simulated_confounding`; `API_REDIRECTION` to TMLE for the omitted-variable, `missingness` and `tipping_gamma` surfaces (each needs an outcome regression, which this estimator does not fit by design); a new headed item for R16, R17 and `truncation_curve` (id: Q32) | 2.6, 2.7, E2 |
| Q27 | R17 stays refused; the RM42 note is recorded | Q27 |
| Q28 | per-fit status; the per-parameter form is recorded as an X36 option | Q28, E2 |
| Q29 | adopted: `rr` and `or` readings on the `known_arms` draws; the row licenses P2 and `derived` | 2.9, 3.5 |
| Q30 | adopted, partial: the `ipw` point refusal names `adaptive_iptw`; `SDR_POINT_REFUSAL` and the `gcomp`/`gformula` text stay | B3, Q30 |
| Q31 | adopted with both limits (selecting `Qr` under `cross_fit` outside (E)/(S); no default super learner `Qr` cell) | 2.9 |

Rejected: none.


## Rev3.7: drift after X33 (2026-10-21)

Step A1 re-read every cited site at `01d85381` (main after X33). The rev3.6 text is saved as
`_x21_plan_rev36.md`. `X21-progress.md` holds the full file:line map and one disposition per
2.7 grep hit. The settled decisions stand: points everywhere, intervals only under H2, the
per-fit status, the plain plug-in wording, X36, scope S1-S11, the refusal set, the chance-red
reading, the study laws and the design-test items. Rev3.7 adds Eric's rule of 2026-10-14,
"Python studies gate, R studies follow" (3.6).

| # | finding at `01d85381` | fix | section |
| --- | --- | --- | --- |
| A1 | `NON_INFERENTIAL` is now `STATUS_RECORDS` (`_inference_status.py:226`). `StatusRecord` (137-219) adds `alternative`, `code` (default `INFERENCE_GAP`), `interval` (`"shown"` or `"withheld"`, default withheld) and `shown_reason`. Precedence has two tiers: a withheld status beats a shown one, then table order | the new record is `interval="withheld"`, `code=INFERENCE_GAP`. The remedy sentence ("pass treatment_probabilities= ... on their own") moves from `reason` to `alternative`; `summary_note` appends it. The member still goes after `generated_design_plugin` (third in `PRECEDENCE`), which the two-tier rule keeps valid. `SHOWN` is unchanged | 1.3, 2.5 |
| A2 | `estimated_weight_plugin` and `few_cluster_plugin` are now `interval="shown"`: the interval appears under the experimental label. The `estimated_weight_plugin` reason (295-330) was rewritten and already lists DRTMLE, the sequential baselines, the per-arm CTMLE and `StructuralNestedMean` | the m1/N7 rewrite of that reason is dropped. AdaptiveIPTW joins the shipped list of estimators in one clause. A known-`g` fit with declared-estimated weights shows a labelled interval (W18 i). `estimated_mechanism_plugin` (withheld) still beats it (W18 f) | 2.5, W18, E1 |
| A3 | RM42b support labels (`_support.py`, `_support_rows.py`): every estimate is `supported` only when a `SupportRow` covers its key with the kind its status needs (`point` under a withheld status, `wald` or `wald_t` under an inferential one); a shown status, a missing row or a group-A condition gives `experimental` | new section 2.9: the AdaptiveIPTW rows, `default_options("adaptive_iptw")`, `RowCase`s and the `OPTION_ALLOWLIST` entry | 1.3, 2.9, D1 |
| A4 | RM42a refusal records (`_refusal.py`): `CapabilityError` needs `reason=`; `IMPLEMENTATION_GAP` must name a roadmap item with a heading; only the gap codes may name one; a built-in `ValueError` means a malformed argument | 2.6 gains a code per refusal, and 2.7 a code per refused surface. R8, R9 and R16 need roadmap owners (Q26) | 2.6, 2.7, Q26 |
| A5 | `KNOWN_TREATMENT_DELTA_REFUSAL` ships (`data/known_mechanism.py:105`, `INVALID_DECLARATION`). Both `missing_treatment_refusal` (546-547) and `missing_treatment_design_refusal` raise it for every method. It states the missing result: the composite needs `P(A = a \| recorded, W)`, which equals the declared mechanism only when recording is independent of the treatment | R20 becomes the shipped refusal, reached once `"adaptive_iptw"` is in the method tuple. No `adaptive_iptw` branch and no new text. The fit and the design surface then say the same thing. R20 stays refused, as settled | 1.1, 2.2, 2.6, 3.4, B2 |
| A6 | `missing_treatment_refusal` moved: method tuple at `composite.py:538`; the `cross_fit` branch (557-578) names F21 for DRTMLE and X53 for TMLE with `IMPLEMENTATION_GAP`; `_message` at 463 | the tuple member, the `cross_fit` exemption and the method-aware `_message` land at the new lines; TMLE and DRTMLE text stays bit-identical | 2.2 |
| A7 | roadmap F21 (2207-2224) now holds only the cross-fitted DRTMLE compositions. X53 part (c) (1234) holds the cross-fitted TMLE missing treatment, by the same fold-local factor argument as Q21 | E2 no longer narrows F21. It adds one sentence under F21 that AdaptiveIPTW cross-fits the composite outside F21, citing X53 (c) for the shared argument, plus the triage sentence | 2.2, E2, Q14, Q21 |
| A8 | `SHORTCUTS` (`methods.py:781`) holds group shortcuts, not one entry per method | the DoD's "`SHORTCUTS` entry" is dropped | 1.3, B3 |
| A9 | `available_methods` (`study.py:4095`) builds a fixed tuple (about 4183-4217); `MethodAvailability` moved to `methods.py:258`; the doctest at 4084-4085 shows `['collaborative_tmle', 'drtmle']` | add an `adaptive_iptw` entry to the tuple; the doctest still changes, because `'adaptive_iptw'` sorts first | 2.1, B3 |
| A10 | `TMLE.__init__` (980-1032) gains `outcome_by_arm`, `ratio`, `stopping`, `step_bound`, `step_search` and `iterate`. `TMLEMethod` gains the `_ratio_refusal` and `_density_bins_refusal` ClassVars (965-1005). The point path refuses `ratio_trim`, `node_bounds`, `hazard_pooling`, `survival_model` and `isotonic` | R13 adds `ratio=`. `AdaptiveIPTWMethod` sets both ClassVars to AdaptiveIPTW texts. The X33 `Targeting` fields meet the shipped point-path refusal unchanged | 2.1, 2.6 |
| A11 | `RESTRICTION_TEMPLATE` (`data/treatment_covariates.py:43`) claims double robustness ("or when the outcome regression is consistent"); DRTMLE uses `drtmle_restriction_line` (74, read at `base.py:1572-1576`) | AdaptiveIPTW adds `ADAPTIVE_IPTW_LINE_TEMPLATE`, a single-robust summary line, in place of the planned `model_restrictions` label. W13 pins it | 2.1, W13 |
| A12 | `point_option_conditions` (`estimators/_option_support.py`) adds a group-A condition for `treatment_adjustment=` (X76) | an AdaptiveIPTW fit with `treatment_adjustment=` is experimental, as for TMLE. No row lifts it | 2.9 |
| A13 | `TMLE._resolve_estimands_for_data` (2252) now applies the natural-course contract (2683) and the arm-indexed contract (2496). Their texts are TMLE-specific: they demand `q_bounds` and add experimental notes for weights, `id`, strata and repeats | AdaptiveIPTW overrides `_resolve_estimands_for_data`, as DRTMLE does (1148). It keeps `_refuse_fold_policy`, `_refuse_undeclared_functions`, `check_stratified_targets` and `point_option_conditions`, and adds its own `_check_iptw` | 2.1, 2.2 |
| A14 | `_preflight_fit_configuration` (1687) runs `_refuse_vector_compositions`, the known compositions, the missing-treatment gate, then `refuse_learned_rule_composition`, which indexes `{...}[method]` (`interventions/learned.py:386-388`): a `KeyError` for `adaptive_iptw` | AdaptiveIPTW overrides `_preflight_fit_configuration` and calls `_check_iptw` first, so R2b refuses `learned_rule=` before that lookup. Data-free refusals sit in `__init__`, as DRTMLE does | 2.6, B3 |
| A15 | `cross_fit_companion` (`_nuisance.py:895`) has a `constant_folds`/`ConstantFit` branch for a constant binary target; `_preflight_training_support` (`tmle.py:3177`) checks each training fold | the `Qr` call passes `constant_folds` when a binary `Y` is constant on a key's training rows (beside D7, which covers a constant design). A per-key training-support preflight joins `_check_iptw` | 2.2 |
| A16 | the comparator framework has `pending_reference` (`tests/studies/evidence/registry.py:192`, with `pending_reason`); the driver then runs no reference process. Support rows already cite pending studies with a stated limit (`_support_rows.py:2544`) | the gate study registers `pending_reference="drtmle"`. Every R phase moves to the follow-up | 3.5, 3.6, 4 |
| A17 | RM39 harness: `replication.PhaseResult` (96), `fit_replicates` (452), `FAILURE_BOUND = 0.01`, `StudyRecord.failure_bound`, and `study_stage` in `tests/canonical/study_harness.R` (88) | the study module uses `fit_replicates` and `PhaseResult` with `failure_bound=0.01`. The follow-up R runners source `study_harness.R` and wrap each call in `study_stage` | 3.5, 3.6, D1 |
| A18 | `inference.md`'s status table now has the columns status, declared by, accessors, label, reopen | E1's row follows that form | E1 |
| A19 | `data/weighting.py:122-130` and `655-670` still say that the `estimated_weight_plugin` interval is withheld | E1 corrects both texts to the shown interval and adds AdaptiveIPTW | E1 |
| A20 | `BASELINE_POINT_REFUSAL` (`methods.py:110`) and `SDR_POINT_REFUSAL` name "tmle, drtmle or collaborative_tmle" as alternatives | unchanged (Q30) | Q30 |
| A21 | no `### X36.` heading exists yet; TRACKER reserves the id | E2 adds it as planned (Q26 may add parts) | E2 |

**Design fork: where the pairing evidence comes from (rev3.7).** The rev3.6 design drew folds in
R (phase 0) and fitted the property cells on them, so the gate cells depended on R. The cloud
has no `Rscript`, and the rule says R follows. Two forms were open. (i) Keep the gate cells'
seeds and folds, and add dedicated paired scenarios in the follow-up, with R-drawn folds.
In-sample paired keys (`cvFolds = 1`) pair on the gate draws, because no fold enters. (ii)
Re-draw the gate cells' folds from R in the follow-up, so one draw serves both purposes. The plan
takes (i). Re-drawing a cell after its verdict is a second test of the same cell, and form (ii)
would make the property verdicts depend on the comparator plumbing. Form (i) costs more fits;
cost did not decide it. Rejected as well: reimplementing R's generator in Python, which is
fragile and fails only in the follow-up.

**Review scope.** The changed sections are 1.1, 1.3, 2.1, 2.2, 2.5, 2.6, 2.7, the new 2.9, 3.4,
3.5, the new 3.6, 4 and 5. Sections 1.2, 1.4, 2.3, 2.4, 2.8, 3.1-3.3 change only by anchor or by
the pending note.

### Rev3.7 anchor map

The body keeps its `d7727727` file:line citations. This map supersedes each of them. The full map,
with the grep dispositions, is in `X21-progress.md` (A1 entry).

| site | `01d85381` |
| --- | --- |
| `InferenceStatus`, `StatusRecord`, `STATUS_RECORDS`, `precedent_status` | `_inference_status.py:56-67, 137-219, 226-523, 618` |
| `PRECEDENCE`, `SHOWN` | `tests/unit/test_inference_status_registry.py:40-50, 54` |
| `missing_data_route`, `composite_bounds`, `composite_mechanism`, `_message` | `composite.py:117, 223, 253, 463` |
| `missing_treatment_refusal` (tuple, known branch, `cross_fit` branch); `missing_treatment_design_refusal` | `composite.py:484` (538, 546-547, 557-578); `636` |
| `KNOWN_TREATMENT_DELTA_REFUSAL` | `data/known_mechanism.py:105` |
| `fit_nuisances`, `UnfittedPropensity`, `NuisanceEstimates`, `missingness_at_realised_arm`, `cross_fit_companion`, `ConstantFit` | `_nuisance.py:1723, 300, 463, 661, 895, 1061` |
| `fit_reduced` (partial-refit refusal), `reduced_designs`, `_reduced_column`, `_stratified_column`, `_pooled_column` | `reduced.py:425 (580-585), 800, 832, 901, 965` |
| `solve_bounded_mechanism` (now takes `carry=`), `solve_armwise_bounded_mechanism` | `fluctuation/mechanism.py:645, 815` |
| `stratify_columns` | `fluctuation/submodel.py:1554` |
| observation tilt bound `(missingness_bound, nextafter(1, 0))` | `targeting.py:2879-2898` |
| `make_estimate`, `std_error`, `plugin_std_error`, `ci`, `plugin_interval`, `pvalue` | `inference/influence.py:1184, 844, 857, 878, 891, 905` |
| TMLE `_assessment_method`, `__init__`, `_preflight_fit_configuration`, `_fit_single`, `_resolve_estimands_for_data`, `_outcome_scale_refusal`, `_reference_arm`, `_nuisances` | `tmle.py:853, 980-1032, 1687, 1966, 2252, 2424, 3604, 3948` |
| natural-course predicates; `droppable` rule | `tmle.py:320, 345`; about 1771-1781 |
| DRTMLE class, `__init__`, `_inference_status`, `_nuisances`, `_resolve_estimands_for_data`, cross-fitted missing refusal | `drtmle.py:325, 567, 598, 805, 1148, 1238-1246` |
| `MethodAvailability`, `Targeting`, `SHORTCUTS`, `TMLEMethod`, `DRTMLEMethod` | `methods.py:258, 473, 781, 917, 1383` |
| `available_methods`, its doctest, constructor map, dispatch | `study.py:4095, 4084-4085, 4533-4542, 4575-4580` |
| point capability default tuple; `corrections` | `assessment.py:335-340, 390` |
| `Rule`, `Stochastic`, `refuse_regime_densities`, `RegimeSet`, `evaluate`, `is_static` | `interventions/base.py:267, 351, 755, 833, 883, 1011` |
| regime targets; `all_names`, `default_names` | `targets/builtin.py:763-776`; `targets/__init__.py:91, 104` |
| `is_natural_course_fit`, `natural_course_names`, `reads_natural_course_mean` | `targets/population_intervention.py:66, 106, 122` |
| E-value selection and refusal; score check | `sensitivity/evalue.py:409, 508`; `validation/score.py:742-758` |
| `point_key`, `support_for`, `classify_point_fit`; `point_row`, `EXEMPT_STUDIES`, `OPTION_ALLOWLIST` | `_support.py:475, 961, 1274`; `_support_rows.py:80, 3187, 3205` |
| `KINDS` | `tests/unit/_capability_sweep_support.py:879` |
| `BIAS_GATED`, `ENDPOINT_GATED`, `DIAGNOSTIC` | `tests/unit/test_method_evidence.py:1370, 1422, 1528` |
| roadmap X21 row and section; F21; X53; X61; X76 | `docs/roadmap.md:129, 611-627, 2207-2224, 1234, 1356, 1586` |


## Rev3.6: rev3.5 review text fixes (2026-10-08)

This revision folds in `X21-plan-review-rev35.md` (no blockers; 2 majors and 5 minors, all text)
under "Orchestrator decisions (rev3.5 review, 2026-10-08)". The rev3.5 text is saved as
`_x21_plan_rev35.md`. After rev3.6 the plan is ready for implementation.

| # | fix | where |
| --- | --- | --- |
| N1 | replicate rows keep the shared `schema.REPLICATE_COLUMNS` (`std_error`, `ci_lower`, `ci_upper`, `covered`), which hold the plug-in diagnostic on a non-inferential status, as the selector rows do. The evidence page says so for every estimated-mechanism row. No verdict outside `spread/parametric_q_ne_qr` reads them | 3.5 |
| N2 | the chance-red reading is the confirmed band: a red calibration row is finite-sample only when the 99% interval of its SE ratio contains 1, its coverage interval contains 0.95 (or lies inside its band), and the diagnosis finds no defect; then `reporting` with an owner. Every other red row is a defect suspect: diagnose, fix and re-run under a fresh declaration, and report only when no defect is found. An unfixed defect never ends as an owner row. The design test computes the band from `R_CAL` | 3.5 item 4 |
| N3 | `test_inference_status_registry.py`'s `PRECEDENCE` gains `"estimated_mechanism_plugin"` in third place, and its comment names AdaptiveIPTW. The record texts pass the test's other assertions as written | 1.3, 2.5 |
| N4 | `bias` and `root_n_points` are bias-gated and `spread` is diagnostic in `test_method_evidence.py`. The spread cell's `bias_equivalent` companion moves to the bias-gated family as `bias/parametric_q_ne_qr`. Item 2's "reporting" role maps to a positive role with a red pre-routed before D3. `root_n_points` publishes its slope as `property_name="root_n_rate"`, cell `empirical_sd`, with the shipped `_rate_row` lambda; the new family name avoids the shipped `property_role` rule. The checklist lists the classification and the `descriptions.py` keys | 3.5, D1 |
| N5 | `N_MA_CF = 7,000` (review: about 1.08 against the 1.05 threshold) | 3.5 |
| N6 | reason text: "It vanishes when", the plug-in sentence qualified by `Q_0 != Qr_0`, and "remains as a diagnostic under plugin_std_error and plugin_interval", so `summary_note()` has a referent | 2.5 |
| N7 | the generalized `estimated_weight_plugin` reason scopes "guard=() fits the ordinary TMLE" to DR-TMLE and gives the AdaptiveIPTW remedy; the hook reads `data.declares_estimated_weights`; E1 updates `data/weighting.py`'s note and the `inference.md` `few_cluster_plugin` row | 2.5, E1 |
| weights | an `ey_obs`-only fit with weights declared estimated keeps `influence_curve`, as TMLE does, because `ey_obs` reads no reduced regression. W18 case (j) | 2.5, W18 |
| budget | MA cross-fitted at n = 7,000: about 23,000 Python fits and 17,100 R calls, still an estimated 4 to 19 CPU-hours | 3.5 |

## Rev3.5: rev3.4 review remediated (2026-10-08)

This revision applies `X21-plan-review-rev34.md` under "User decision (2026-10-08): plug-in
diagnostics" and "Orchestrator decisions (rev3.4 review)" at the end of this file. The rev3.4 text
is saved as `_x21_plan_rev34.md`.

| # | finding | fix | where |
| --- | --- | --- | --- |
| B1 | main has one status per fit | the status is decided per fit from the configuration and the prepared data: `estimated_mechanism_plugin` when any reported key has an estimated mechanism, else `influence_curve`, then `precedent_status` with `estimated_weight_plugin` and `few_cluster_plugin`. A user who wants the H2 intervals fits those keys on their own; the docs say so. W18 (d) rewritten | 1.1, 1.3, 2.5, 2.8, W18, E1 |
| B2 | the record fails the registry test; the surface was misstated | the record has the three-accessor sentence, the plug-in sentence, "X36 in docs/roadmap.md" and "X36 in the roadmap" (user decision: the plug-in fields stay, with a plain statement that they are not valid inference here). `std_error`, `ci` and `pvalue` raise `CapabilityError`. E1 adds the `inference.md` row in precedence order; E2 uses the `### X36. ` heading | 2.5, W18, E1, E2 |
| B2-f | "curve spread" label | dropped (user decision). The label follows the siblings' form, `estimated-mechanism se`, and the reason names the plug-in fields as the one place the number appears | 2.5, 2.7, 3.5 |
| X3 | SE and coverage reads on estimated keys | no estimated cell gates on coverage, the SE ratio or `reported_se`. The root-n ladder becomes a points-only form (`root_n_points`). Bias rows carry the plug-in fields only under the plug-in names, and the evidence page labels them as the diagnostic. `AdaptiveIPTWFit` stores `plugin_std_error` | 2.1, 3.5 |
| X4 | role and power rules incomplete | items 2 and 4 apply to every `bias_equivalent` reader (bias cells, necessity positive arms, ladder sizes, the spread cell's companion). `b` is the population fixed point at the learner's limit, standardized by the estimator's true SD; the first-order term is a cross-check only. `R_NEC` is split into `R_LADDER` and the necessity rows' own R. The P `rate` role is set by item 2 | 3.5 |
| X5 | spread cell under-sized | the VL1 draws take `R_VL = 1,200` (P(interval excludes 1) at least 0.95 at the finite-n ratio of about 1.09) | 3.5 |
| m1 | `estimated_weight_plugin` reason names DR-TMLE only | the reason and the `inference.md` row are generalized to "a fit whose curve rests on a reduced-dimension regression"; a known-`g` AdaptiveIPTW fit with `weights_estimated=True` takes it. W18 case added | 2.5, W18, E1 |
| m2 | citations of the unread 2014 article | removed from R2b, the objection row and the references edit; the 2014 entries state only that the article is unread | 1.2, 2.6, E1 |
| m3 | MA on the item 5 boundary | `N_MA_CF = 6,500`, and the declared fallback is the smallest multiple of 500 with a ratio of at least 1.05 | 3.5 |
| m4 | "treatment mechanism" in the reason | "treatment or missingness mechanism"; the remedy is scoped to complete data | 2.5 |
| m5 | W18 cases | `treatment_adjustment=`, a known `g` with `delta=` and `ey_obs`, and a known `g` with `weights_estimated=True` added | W18 |
| m6 | ST stratum count | 3 strata; the ST rows count 3 calls per replicate | 3.5 budget |
| m7 | stale text | 2.2's opening sentence, Q5, the changelog's N2 list (law C added here: C is H1), the band-probe docstring, and 2.7's ScoreCheck row fixed | 2.2, 2.7, 5 |
| m8 | E-value and ScoreCheck settled | `_evalue_selection` refuses fit-wide when the source supplies no inference (`sensitivity/evalue.py:420-430`); `score_check` reads `plugin_std_error` under `spread_name` (`validation/score.py:354, 413`). Q12 and Q25 closed | 2.7, 5 |
| o1 | chance reds in calibration rows | declared before D3: a red calibration row with a point SE ratio in [0.97, 1.03], a point coverage in [0.93, 0.97] and no defect found reads as finite-sample, `reporting`, with an owner | 3.5 |
| budget | re-estimate | about 22,900 Python fits and 17,100 R calls, an estimated 4 to 19 CPU-hours | 3.5 |
| H2 audit note | PD "yes for arm 0" | means the `never` key only; both S11 arm components are non-H1 | 3.5 laws |

## Rev3.4: intervals only with a known mechanism (2026-10-08)

This revision applies "User decision (2026-10-08)" at the end of this file, the validity
verification `X21-validity-verification.md`, and the still-open items of the rev3.3 re-review
(`X21-plan-review-rev33.md`). The rev3.3 text is saved as `_x21_plan_rev33.md`. New probes (not
evidence): `_x21_rev34_lawm_probe.py`/`.log` (the N2 audit of law M) and
`_x21_rev34_band_probe.py`/`.log` (pass probability at R = 1,800 to 2,200).

| item | change | where |
| --- | --- | --- |
| user decision: points everywhere | every key reports a point estimate; points pair with drtmle wherever the D2a gate passes | 1.1, 1.4, 3.5 |
| user decision: intervals only under H2 | a key has an SE, interval and p-value only when its whole mechanism is known: S4 on complete data, and S9 and S11 with a known `g`. A known `g` times an estimated response factor is not H2 | 1.1, 1.2, 2.5 |
| user decision: new status | `estimated_mechanism_plugin`, with its `StatusRecord` texts, precedence (after `generated_design_plugin`), per-key rule and band behaviour. W18, W19, M20, M21 | 2.5, 2.6, 3.2, 3.3 |
| verifier: corrected condition | the contract states WP302 Theorem 1's second negligibility term, the verifier's identity (it is linear in `g_n - g_0`), H1, H2, the `c = 0` orthogonality as non-checkable, saturated fits as not H2, and the projection and bias consequences. The gloss and the Section 2.1 claim are recorded as WP302 defects beside the sign. The IJB 2014 version is unread, so the docs cite WP302 only | 1.2, E1 |
| N2 | audited: law P, WT, ST, CN, RM and MA are H1; M, CL, PD (arm 1, `d`, `s`) and VL1 are not. Route (ii) for every estimated key: status plus bias cells. No mechanism-estimator change (route i) is source-supported | 1.2, 3.5 |
| N1 | calibration cells only for H2 keys, with `R_CAL` sized for pass probability >= 0.90 (planning 2,000, probe 0.93). Bias cells sized for pass (or fail) probability >= 0.90 (planning `R_BIAS` = 400) | 3.5 design items 1, 4 |
| condition evidence | laws VL1 and VL0 (the verifier's L1 and L0): a control bias cell that must fail under a level-set-breaking learner, its H1 twin that must pass, and a reporting spread cell showing the conservative Theorem 1 curve under a parametric `g` | 3.5 |
| N3 | F21 edit states the true reasons: DRTMLE's missing-outcome theorem has no cross-validated extension (`drtmle.py:1259-1264`); TMLE's cross-fitting rests on CV-TMLE with no composite contract for a missing treatment. The `gr` claim and the self-contradiction across 2.2, Q14, Q21 and E2 are removed | 2.2, E2, Q14, Q21 |
| N4 | decided by the H2 rule: a regime with missing data is never H2, so R17 stays with an honest reason that cites no F21. E2's self-referential sentence is removed | 2.2, 2.6, E2 |
| N5 | response factor on the `(W, A)` cells; fold-to-fold SD defined; MA cross-fitted re-sized to n = 6,000; CN re-checked (passes) | 3.5, W17 |
| N6 | sweep: 1.1, 1.2, 1.3, 2.6, 3.4 and E1 rewritten to match rev3.3 and rev3.4 (the in-sample limits, the S3 x S5 verdict row, R20 as the X21 branch, the blind spots) | 1.1-1.3, 2.6, 3.4, E1 |
| n1 | Q19 restated: the known `g` cancels from the composite; no identification result is missing. R20 text corrected | 2.2, 2.6, Q19 |
| n2 | `_message`'s preamble becomes method-aware; TMLE and DRTMLE text bit-identical and pinned | 2.2, 3.4 |
| n3 | design item 6 restated in the unit of the rule that resolves each gap | 3.5 |
| n4 | composite, missing-treatment and regime-with-missing-outcome AdaptiveIPTW kinds join `KINDS`, plus a known-`g` kind | 2.7, 3.4 |
| n5 | a known rule on `TWO`'s three `W` cells joins the in-sample MA draws (`bias/insample_regime_missing_treatment`) | 3.5 |
| n6 | a W9 fixture per call kind (the S11 gaussian call and the cross-fitted MA call added); `family` stated on every row; the Python-R `Qr` metric recorded on every D4 replicate, with a declared exclusion rule | 3.2, 3.5 |
| n7 | W17 uses `TWO.frame()` (N = 2,048) with a fixed split holding every cell, and states the clip | 3.2 |
| n8 | the necessity-row rule is stated; RM S11's gap is named | 3.4, 3.5 |
| n9 | refusal ids listed, not ranged | 3.4, B3, E1 |
| budget | about 22,400 Python fits and 15,900 R calls, an estimated 4 to 18 CPU-hours (cap 30); no cell cut | 3.5 |
| roadmap | E2 adds post-beta row X36 (projected variance for a declared parametric mechanism; id to be reserved, Q22) | E2 |

## Rev3.3: cross-fitted missing treatment supported (2026-10-07)

This revision applies "Orchestrator decision (rev3.2 question, 2026-10-07)" at the end of this
file. The Q21 argument of 2.2 covers a missing treatment: each key reduces to binary-treatment
data `O'_a = (W, C_a, C_a Y)` with `C_a = Delta_A Delta 1{A = a}`, and the only reduced
regression is the `qr` family that S5 covers.

| change | where |
| --- | --- |
| a cross-fitted fit with `treatment_delta=` is supported. R18 is deleted (the id is not reused). `missing_treatment_refusal`'s `cross_fit` branch skips `"adaptive_iptw"`; TMLE and DRTMLE still meet it unchanged | 1.1, 1.4, 2.1, 2.2, 2.6, 2.8 |
| R17 now covers a cross-fitted regime with any missing data (outcome or treatment), so regimes stay in sample, as F21's regime listing records | 2.6, 2.8 |
| witness W17 (two-fold composite with a missing `A`: the fold-local composite equals the product of out-of-fold factor fits, and an independent expected value) and mutation M19 (full-sample factor fits in the cross-fitted composite) | 3.2, 3.3 |
| cell `interval_calibration/missing_treatment_crossfit` on law MA, sharing the MA draws, with fitted saturated factor learners, paired with drtmle `cvFolds` under the D2a gate, sized by design items 2-5 | 3.5 |
| E2 narrows F21's missing-treatment hard stop to the estimators the argument does not cover: TMLE and DRTMLE, whose outcome regression (and DRTMLE's `gr` reduced regression) lie outside S5 | E2, Q21 |
| budget: about 20,000 Python fits and 18,600 R calls, an estimated 4 to 19 CPU-hours | 3.5 |

## Rev3.2: rev3.1 questions answered (2026-10-07)

This revision applies "Orchestrator decisions (rev3.1 questions, 2026-10-07)" at the end of this
file. Sizing probe (not evidence): `_x21_rev32_design_probe.py`, log `_x21_rev32_design_probe.log`.

| item | decision | change | where |
| --- | --- | --- | --- |
| Q18 | keep regime and natural-course keys under weights, clusters and strata | supported. The evidence page states "witness-covered, no dedicated cell" for each | Q18, 3.4, E1 |
| Q19 | admit a known mechanism with a missing treatment if no new result is needed | the argument shows that a new identification result **is** needed: the composite mechanism needs `P(A = a \| Delta_A = 1, W)`, and a known `P(A = a \| W)` equals it only if recording is independent of `A` given `W`, which the composite contract does not assume. The refusal stays, now as an explicit `adaptive_iptw` gate branch (R20) that states the missing result | 1.1, 2.2, 2.6, 3.4, Q19 |
| Q20 | pair the stochastic-regime keys by a transformed outcome | one drtmle call per S11 arm key, `Y' = g*(a \| W) Y`, `family = gaussian()`, under the same 1e-8 nuisance gate | 1.4, 3.5, budget, Q20 |
| Q21 | keep cross-fitted missing-outcome arm and natural-course keys unless F21's reason applies | the argument shows that F21's DRTMLE reason does not apply: X21 has no outcome regression and one reduced regression, the `qr` family that S5 covers, and its fold-local composite mechanism is an out-of-fold estimate of `P(C_a = 1 \| W)` on the reduced data. The argument also reaches the missing-treatment case, which stays refused only because F21 records it for every estimator (flagged) | 2.2, Q21 |
| law P blind spot | each regime truth must differ from the static arms and the other regimes by at least 3 Monte Carlo SE | law PD gets an effect-modified outcome, `logit Q(a, W) = -W1 + 2 W1 W2 + a (0.2 + W1)`, and the stochastic regime becomes `s(1 \| W) = expit(W1)`. The separations are 39 to 159 MC SE at n = 2,000. New design item 6 asserts at least 3 for PD and RM | 3.4, 3.5 |
| new finding (probe) | n/a | the rev3.1 directed offset fails design item 2 on PD: targeted remainder -0.28 SD for the `never` key and -1.84 SD for the S11 key, because the offset moves each arm key's mechanism off its own level sets. Rev3.2 replaces it with the scaled-logit perturbation `logit g1_n = (1 + 2 n^(-1/3)) logit g1`, which gives `logit g_k,n = (1 + eps) logit g_k` for every key of a binary treatment. Remainders are at most 0.006 SD, and every necessity key has a displacement of at least 1.98 | 3.5 |
| budget | re-estimate | about 19,200 Python fits and 17,800 R calls, an estimated 4 to 18 CPU-hours | 3.5 |

## Rev3.1: rev3 review remediated (2026-10-07)

This revision applies `X21-plan-review-rev3.md` (1 blocker, 6 majors, 11 minors) under the
"Orchestrator decisions (rev3 review, 2026-10-07)" at the end of this file. Sizing probes (not
evidence): `_x21_rev3_review_probe.py`/`.log` (the review's) and `_x21_rev31_design_probe.py`/`.log`
(new: the undirected PD record, the stochastic regime, the CN `ey0` key, and the RM cell).

| # | severity | finding | fix | where |
| --- | --- | --- | --- | --- |
| 1 | blocker | the missing-treatment gate refuses every `adaptive_iptw` fit, and F21 records cross-fitted missing-treatment fits and cross-fitted regimes with missing outcomes as open | decision: in sample only. `"adaptive_iptw"` joins the method tuple of `missing_treatment_refusal` (`composite.py:465`), so in-sample fits pass and the shipped F21 branch refuses `cross_fit=True` with `treatment_delta=` (R18, which already names `cross_fit=False`). New R17 refuses a cross-fitted regime with missing outcomes, citing F21. W6, W14 and W16 composite variants run in sample. E2 edits F21 to name AdaptiveIPTW and moves the DRTMLE note from F5 to F21 | 1.1, 1.4, 2.2, 2.6, 2.8, 3.2, 3.4, E2, Q14, Q19, Q21 |
| 2 | major | the CN cubic `Qr` basis cannot reach `Qr_0` on six values, so the remainder is first order and item 2 fails at every size | CN uses an unpenalized logistic basis of degree 5 in `logit(pi)` (saturated), and R gets the same `glm_Qr` formula. The `ey0` key uses degree 2 (three values). Sizing uses the curve SD at the declared learner's limit (0.772, equal to the EIF SD because the basis is saturated). The population remainder is exactly zero, so the cell measures calibration and necessity, not C3. The 3.4 blind-spot sentence is corrected | 3.4, 3.5 (law CN, design test), Q7 |
| 3 | major | the regime axis has only `ey_regime` and `ate_regime`; "filtered to the mean group" is empty, and regime `rr`/`or` do not exist | default and `"all"` on the regime axis are `("ey_regime", "ate_regime")`, unfiltered. `rr`, `or` and the per-regime range rule are dropped from S9. Cell estimands, `available_methods` and the B3 doctest scope use the regime names | 2.1, 2.8, 3.5, B3 |
| 4 | major | Q15 not folded into the body, and its 1e-8 check cannot run in the design test | Q15 folded: the regime, natural-course and RM cells pair with `drtmle::adaptive_iptw` by the binary recode, MA by the standard composite call. Full runner details are in 3.5 "Recode pairing". The 1e-8 nuisance check runs in the C2 recode fixtures and in a pre-declaration R probe (new step D2a), not in the design test. Metric, threshold and the action on a miss are fixed. The SEs of `ate_regime`, `par` and `paf` come from curves the runner rebuilds, declared as a runner computation | 1.4, 3.2 W9, 3.5, budget, C2, D2a, Q15 |
| 5 | major | the Q16 cell is unspecified, and `par`/`paf` with `delta=` have no cell | new law RM (l1, `d(W) = 1{W != 0}`, quadratic basis, in sample) with cell `insample_regime_missing`. CN becomes a joint fit (`ey_obs`, `ey0`, `par`, `paf`), so S10 x S2 has a cell. A unit test pins the `ey_obs` key bit-identical between the scalar and joint fits | 1.3, 3.2 W15, 3.5, D1, budget, Q16 |
| 6 | major | R2b states a false reason for a known stochastic regime | decision: supported as new step **S11** (arm keys with outcome `g*(a \| W) Y`). Witness W16, mutations M17 and M18, cell `interval_calibration/stochastic_regime` (shares the PD fits). The stochastic regime is also an entry of the RM fit (S11 x S3, in sample). R2b no longer lists stochastic entries | 1.1, 1.2, 2.1, 2.6, 2.8, 3.2, 3.3, 3.5 |
| 7 | major | the W14/W15 identities hold for any `g`, so they cannot see a wrong mechanism | W14, W15 and W16 assert an independent expected value (the test's own numpy fixed point from its own `g~`/`pi~` and a saturated `Qr`, to 1e-10 on `psi` and round-1 `eps`) and the shipped round-0 mechanism row by row. The static variant is `[Static(0), Static(1)]`. M16 runs on the joint stack. 3.3 names the assertion each mutation fails | 3.2, 3.3 |
| 8 | minor | the sizing rule gives `N_REGIME = 1,000`, not the stated 2,000 | the grid floor is 2,000 (the size of the law M and law C cells; no finite-sample SE-ratio check exists at 1,000 rows over 10 folds, and rev3 cells are not pre-routed). Grid {2,000, 3,000} | 3.5 design test |
| 9 | minor | the undirected displacement was misquoted; the `Static(0)` bias and the PD remainder were undisclosed | corrected to 0.530 (n = 1,000) and 0.504 (n = 3,000), recorded in `_x21_rev31_design_probe.log`. The method-evidence scope states the `Static(0)` untargeted bias (+0.038, +0.028, +0.023) and that PD cannot measure a C3 failure (remainder about 0) | 3.5, E1 |
| 10 | minor | complete-data `ey_obs` must not use the S10 key | the S10 key exists only when `data.has_missing_outcome`. Complete data uses the closed form, pinned bit for bit in W15 | 1.1, 2.3, 2.8, W15 |
| 11 | minor | support defined by class names misses edge cases | support is defined by the evaluated `values` after `refuse_regime_densities`: a regime whose density is 0/1 on every row takes S9, any other known regime takes S11. Both edge cases are pinned | 1.1, 2.1, 2.8, 3.4 |
| 12 | minor | R2b and R3 open with "arm means" only | both reworded to name arm means, regime means and the natural-course mean | 2.6 |
| 13 | minor | W15 support has 18 points, and one candidate tie pair has equal `Q_0` | 18-point support stated. The pair `(W = 1, A = 0)` and `(W = 2, A = 1)` (both `Q_0 = 0.20`) is excluded from the tie choice | W15 |
| 14 | minor | the Q17 pin should cover every branch and field; the S10 bound needs a name | the pin covers binary, three arms, the stratum-major slice, non-constant weights and a bound-binding (`hybr`) case, and compares `propensity`, `epsilon`, `score`, `score_scale`, `converged` and `failure`. The S10 bound is `(missingness_bound, nextafter(1, 0))`, as the shipped observation tilt uses | 2.3, 2.8, 3.4 |
| 15 | minor | the capability sweep invariant needs `KINDS` entries | arm, deterministic-regime, stochastic-regime and natural-course AdaptiveIPTW kinds join `KINDS` (`tests/unit/_capability_sweep_support.py`) | 2.7, 3.4 |
| 16 | minor | the scalar natural-course fit records route `"composite"` | it records `"missing_outcome"`, as TMLE records the same request. A1 adds the case to the reader dispositions | 2.2, A1 |
| 17 | minor | stale header, Q1 and section 6 row 16 | header and Q1 marked confirmed; Q15-Q17 folded into their rows; row 16 marked historical | header, 5, 6 |
| 18 | minor | law C l3 has no missing treatment, so no cell exercises a missing `A` | law C corrected (l1 and l3 miss `Y` only). New law MA (`discrete_law_composite.TWO`, missing `Y` and `A`) with cell `insample_missing_treatment`, paired with the standard drtmle composite call | 3.5, 1.3 |
| consistency | n/a | S9 x S5 and S10 x S5 named only in 2.8; Q7 conflicts with CN; Q14 must name F21 | the E1 verdict list adds S9 x S5, S10 x S5, S11 x S3 and S11 x S5. Q7 excepts the saturated bases. Q14 names F21 | 1.2, E1, 5 |

Rev3.1 budget: about 19,200 Python fits and 14,500 R calls, an estimated 4 to 16 CPU-hours (3.5).

## Rev3: X34 folded in (2026-10-07)

The roadmap consolidation (`ROADMAP-MERGE-map.md`, section 1) folds the planned row X34 (IPTW
indicator reductions) into X21. All five merge criteria hold. X34 never reaches the roadmap.

| change | where |
| --- | --- |
| deterministic regimes `d(W)` (new step **S9**, indicator `1{A = d(W)}`) and the missing-outcome natural course (new step **S10**, indicator `Delta`) are supported | 1.1, 1.2, 1.4, new 2.8 |
| refusal R2 is deleted. R2b keeps stochastic regimes (rev3.1: moved to S11), shifts, incremental, `learned_rule=` and `policies=`. The natural course with `treatment_delta=` meets the shipped `missing_treatment_refusal` | 2.1, 2.6 |
| every key runs through the binary solver with an explicit indicator `I_k` (the loop that `solve_armwise_bounded_mechanism` runs). For a complete-data arm key this is bit-identical to the armwise wrapper | 2.3, 2.8 |
| witnesses W14 and W15 (nonzero tilt at a known law), mutations M13-M16 (M13 and M14 drop the tilt) | 3.2, 3.3 |
| study cells `interval_calibration/regime` and `/natural_course`, each with a `targeting_necessity` pair, sized on the exact law in the design test | 3.5 |
| budget re-estimated: about 17,600 Python fits, an estimated 3 to 13 CPU-hours | 3.5 |
| definition of done, checklist (C1, C3, D1, E1, E2) and open questions (Q1, Q15-Q17) updated. Roadmap edit E2 no longer adds X34 | 1.3, 4, 5 |

Planning probe for the sizing (not evidence): `_x21_x34_design_probe.py`, log
`_x21_x34_design_probe.log`. Orchestrator decision Q1 (2026-10-07) reserved X34 for these two
reductions. The orchestrator confirmed that the consolidation supersedes that part of Q1
(section 5).

Revision 2 (2026-10-07). Revision 1 is saved as `_x21_plan_rev1.md`. This revision adopts all 16
findings of `X21-plan-review.md` and the orchestrator decisions of 2026-10-07. Section 6 records
each disposition.

Row: roadmap priority 1.17 (1.18 after X32 lands), `#x21-adaptive-propensity-iptw`. Worktree
`cleverly-tmle-beta-x21`, branch `agent/beta-x21`, read at `d7727727`. Implementation starts
after X33 merges (step A0). Every file:line is a reading aid at `d7727727`; rev3.7's anchor map gives the `01d85381` lines. Step A1 re-reads
each site after the merge, because X12, X13, X15, X16, X17, X22, X29, X30, X32 and X33 land
first.

Sources read first-hand (copies in `_x21_src/`):

| source | file | what it fixes |
| --- | --- | --- |
| van der Laan (2012), *Statistical Inference when using Data Adaptive Estimators of Nuisance Parameters*, U.C. Berkeley Division of Biostatistics Working Paper 302 | `_x21_src/wp302_wb.pdf`, `wp302.txt` (Wayback copy; bepress is behind Cloudflare) | Section 2, pp. 4-6: the IPTW and the super learner as the example `g_n`. Theorem 1, pp. 5-6 (the influence-curve display is on p. 6). Section 2.1, pp. 6-8 (the curve is printed again on p. 7, and p. 7 also gives the reduced-data EIF reading). Appendix, "Proof of Theorem 1": the preamble expansion on p. 26, Lemma 1 on p. 27, Lemma 2 on pp. 27-28 |
| van der Laan (2014), *Int J Biostat* 10(1):29-57, DOI 10.1515/ijb-2012-0038 | not readable (closed; De Gruyter refuses; not in PMC). Rev3.5: no doc cites it; the references entry states only that it is unread | the journal version of WP302. The theorem numbering matches: Benkeser et al. (2017), Section 3.1 cites the double-robust recursion as "Theorem 3 of van der Laan (2014)", and WP302's Theorem 3 is that recursion (Section 4, p. 10). The repository already cites the article without a locator for this reason (`docs/references.md:940-945, 1886-1892`) |
| `drtmle` 1.1.2 at `538a3a2` (the pinned comparator) | `_x21_src/drtmle-538a.../` | `R/adaptive_iptw.R` (whole file, including the inline fold draw at l. 129), `R/fluctuate.R:93-131` `fluctuateG`, `R/estimate.R:1053-1200` `estimateQrn` with `Qn=NULL` (the constant-design branches at l. 1110-1121 and 1166-1172), `R/inf_functions.R:118-159`, `R/estimate.R:587-596` (the `tolg` floor), `R/confint.R:247-330`, `vignettes/using_drtmle.Rmd:1296-1354`. The vignette is the source of the one-step form (l. 1317-1324) |

---

## 1. Scope, contract, definition of done, parity

### 1.1 Scope

X21 adds one estimator, `AdaptiveIPTW`, and one study-API method, `AdaptiveIPTWMethod`. For each
arm, it reports the Horvitz-Thompson IPTW mean with a propensity that is targeted along the
reduced regression of the outcome on the fitted propensity. It reports the targets that the
package builds from those arm means.

**Rev3.4 inference rule (user decision, 2026-10-08).** Every key reports a point estimate. A key
reports a standard error, an interval and a p-value only when its **whole** mechanism is known
(H2, 1.2 "validity condition"): S4 on complete data, and the S9 and S11 keys whose `g` is known.
Every key with an estimated mechanism takes the non-inferential status
`estimated_mechanism_plugin` (2.5), which names the WP302 condition. Rev3.5 (B1): main has one
status per fit, so a fit with any estimated key reports every estimate under that status. A
user who wants the H2 intervals fits those keys on their own.

| path | point estimate | interval (rev3.4) |
| --- | --- | --- |
| binary treatment, complete data: `ey0`, `ey1`, `ey`, `ate`, `rr`, `or`, and the X20 contrasts and tests | supported (S1, S2). `form="targeted"` (drtmle `iptw_tmle`, the default) and `form="one_step"` (drtmle `iptw_os`). Every fit computes both forms. `form` chooses the reported one, and `extra` records the other | with a known mechanism (S4, H2): Wald. With an estimated mechanism: none, `estimated_mechanism_plugin` |
| complete-data `ey_obs` | the sample mean (closed form, no key) | an `ey_obs`-only fit: Wald from `Y - P_n Y`, which reads no nuisance. Beside an estimated key (with `ey0`, `par` or `paf`): none, because the fit's status is `estimated_mechanism_plugin` (B1) |
| several treatment arms, `(n, K)` mechanism | supported (S1, S2) | as the binary row |
| missing outcome (`delta=`), observational MAR, arm keys, in sample **and** cross-fitted | supported through the composite indicator `Delta * 1{A = a}`, chosen by X21's own route rule (2.2) (S3, S3 x S5) | none: the response factor is estimated, so no key is H2 |
| missing treatment (`treatment_delta=`), with or without a missing outcome, in sample **and** cross-fitted | supported (rev3.3; S3, S3 x S5, composite `Delta_A * Delta * 1{A = a}`), through the shipped gate `missing_treatment_refusal` with `"adaptive_iptw"` in its method tuple and exempt from its `cross_fit` branch (2.2) | none |
| known treatment mechanism (X15 carrier `data.known_treatment`) | supported (S4) | complete data: Wald (H2). With `delta=`: none, because a known `g` times an estimated response factor is not H2. With `treatment_delta=`: refused by R20, which is the shipped `KNOWN_TREATMENT_DELTA_REFUSAL` (rev3.7, A5) |
| `cross_fit=True` (the default), pooled targeting | supported (S5) | H2 keys: Wald, with the inherited open condition (S) stated (1.2) |
| `weights=` (fixed, or declared estimated) | supported (S6, a known weight by the chain rule on the weight-tilted law) | H2 keys: Wald. Declared-estimated weights take `estimated_weight_plugin` (2.5 precedence) |
| `id=` | supported (S7, a cluster as the unit), with the shipped whole-cluster folds | H2 keys: Wald, with the shipped `few_cluster_plugin` rules |
| `strata=` | supported (S8, a finite partition): one tilt and one reduced regression per stratum and key | H2 keys: Wald |
| `treatment_adjustment=` (X22) | supported. It is Theorem 1 on `(Wg, A, Y)`. The fit records a single-robust restriction line (2.1, rev3.7 A11) and is labelled experimental through X76 (A12) | none: the mechanism is fitted on `Wg` |
| `screen_treatment=True`, any arm-coded treatment learner, `g_bounds` | supported. They are part of the estimator `g_n` | none (estimated mechanism) |
| untargeted IPTW (drtmle `iptw`) | point estimates in `extra["adaptive_iptw"].untargeted` | none. drtmle's `ci` refuses it too |
| known regimes: `interventions=` on an arm-coded treatment, every entry passing the shipped `refuse_regime_densities` (`Static`, `Rule(..., rule_kind="known")`, `Stochastic(..., density_kind="known")`, or any `Intervention` declared known) | supported (rev3, rev3.1; 2.8). The evaluated density sets the route (finding 11): 0 or 1 on every row gives **S9** (one indicator key); any other gives **S11** (one key per arm, outcome `g*(a \| W) Y`). Targets `ey_regime` and `ate_regime`. Composes with S3 in sample (R17 refuses the cross-fitted form), with S4, with S5 on complete data, and with S6-S8 (Q18) | known `g` and complete data: Wald (H2). Otherwise none |
| missing-outcome natural course: `ey_obs` with `delta=`, alone, or stacked with arm targets (`par`, `paf`, `ey_obs` beside `ey0` etc.) | supported (S10, rev3; 2.8), in sample and cross-fitted. The S10 key exists only when `data.has_missing_outcome` (finding 10). `estimands="all"` drops `ey_obs`, `par` and `paf` beside `delta=`, as TMLE does (`tmle.py`, the `droppable` rule) | none: `pi` is estimated, and no API supplies a known response mechanism |
| refused (messages in 2.6) | a non-discrete treatment (R1); `incremental=`, `learned_rule=`, `policies=` (R2b); a cross-fitted regime with missing data (R17); a known mechanism with a missing treatment (R20); the natural course with a missing treatment (the shipped gate); ATT, ATC, MSM; an intermediate variable; `n_bootstrap`; `repeats > 1`; `targeting_scheme="fold"`; `cv_evaluation=True`; longitudinal data; and the outcome-fluctuation keywords of 2.1 | n/a |

Rev3: X34 is folded into X21 (`ROADMAP-MERGE-map.md`). No roadmap row X34 is opened. Rev3.1 adds
the known stochastic regime (S11). Rev3.3 supports the cross-fitted missing treatment. Rev3.4
limits intervals to H2 keys.

### 1.2 Contract

| item | contract |
| --- | --- |
| base result | van der Laan (2012), *Statistical Inference when using Data Adaptive Estimators of Nuisance Parameters*, U.C. Berkeley Division of Biostatistics Working Paper 302 (WP302), Theorem 1, Section 2, pp. 5-6, with Lemmas 1 and 2, pp. 27-28. Rev3.4: the docs cite WP302 only. The published version, *Int J Biostat* 10(1):29-57 (2014), is paywalled and unread, so the docs say so and cite no locator from it. Treatment-specific mean `psi_0 = E_0 E_0(Y | A = 1, W)`. IPTW `Psi(g) = P_n D(g)`, `D(g) = Y I(A = 1)/g(1 | W)` (Horvitz-Thompson, not Hajek) |
| reduced regression | `Qr_0 = E_0(Y | A = 1, g_0(W))`. The estimator `Qr_n` regresses `Y` on `g_n(W)` among rows with `A = 1`, "treating `g_n` as a fixed covariate". `H_n = Qr_n / g_n` |
| targeting | the submodel `logit g_n(eps) = logit g_n + eps H_n`, fitted by maximum likelihood, so `P_n H_n (A - g*_n) = 0`. drtmle refits `Qr` on `g*` and fluctuates again until the score is small. Lemma 2 covers that loop: it is stated for **any** `H_n` consistent for `H_0` and **any** `g*_n` that solves `P_n D_{H_n}(g*_n) = 0`. So the refitted `H* = Qr*/g*` at convergence is covered. Cite Lemma 2 for the loop |
| influence curve | `IC = D(g_0) - psi_0 - H_0 (A - g_0)`. WP302 prints the last term with a **plus** sign twice: in the Theorem 1 display (p. 6) and in Section 2.1 (p. 7). Four sources give **minus**. (i) The proof: the preamble (p. 26) gives `P_0(D(g_n) - D(g_0)) ~ -(Psi^r_1(g_n) - Psi^r_1(g_0))`, and Lemma 2 gives `Psi^r_1(g_n) - Psi^r_1(g_0) = (P_n - P_0) D_{H_0}(g_0) + R`. (ii) WP302 p. 7 itself says that the curve is the EIF of `E Y(1)` for the reduced data `(g_0(W), A, Y)`, and that EIF is `AY/g - psi - (Qr/g)(A - g)`. (iii) drtmle `cov.t` uses `eval_Diptw - eval_Diptw_g`. (iv) The planning probe gives a Monte Carlo SD of 0.78 for arm 1, against 0.762 for minus and 1.228 for plus. The package uses minus. The contract page records both printed locations. W3 and M2 pin it |
| one-step form | not in WP302. Its source is the drtmle vignette (l. 1317-1324) and `adaptive_iptw.R:208-215`: `psi_os = P_n D(g_n) - P_n D_{H_n}(g_n)` at the initial `(g_n, Qr_n)`. It is an estimating-equation one-step. The exact identity `P_0 D(g) - P_0 D_{Qr/g}(g) - psi_0 = P_0[(Qr_{0,g} - Qr)(g_0 - g)/g]` holds, with `Qr_{0,g} = E_0(Y | A = 1, g_0(W), g(W))`, because `Q_0 - Qr_{0,g}` is orthogonal to the functions of `(g_0, g)`. The remainder is second order under H1 and identically 0 under H2 (validity row). Otherwise `Qr_n` estimates `E_0(Y | A = 1, g_n)`, not `Qr_{0,g_n}`, and the remainder carries the linear term of the validity row, so the one-step form takes the same H2 rule (X21-impl-review-2 M1). The steps are linearity and this identity, so they are standard. A verdict row records them |
| steps beyond Theorem 1 | **S1** indicator reduction: `1{A = a}` with `g(a | W)` for each arm. **S2** fixed-dimension stack: the arm curves sit on the same rows, so contrasts, RR and OR follow by linearity and the delta method. For complete data, `ey_obs` is the sample mean with curve `Y - E Y`, so PAR (`ey_obs - ey0`) and PAF follow by linearity and the delta method. **S3** composite indicator: `Delta_A * Delta * 1{A = a}` with the composite mechanism, under the MAR identification that X23 records. **S4** known mechanism: Theorem 1 at `g_n = g_0`. Then `eps = O_P(n^(-1/2))` and the remainders are `O_P(1/n)`. **S5** cross-fitting: Theorem 1 assumes a Donsker class. With `cross_fit=True`, the one reduced regression is the DR-TMLE `qr` family. "Reduced-regression cross-fitting" in `docs/technical-reference/dr-tmle/targeting.md:166-218` supplies the argument for the pooled construction: term [A] by conditional independence, and term [B] under conditions (E) and (S). That page states that "(S) is the open condition" and that the pooled construction is "supported, not shown". X21 inherits both conditions and that status unchanged, and quotes them. **S3 x S5**: S3 is applied on the reduced data `O'_a`, then S5 is applied to `O'_a` unchanged. **S6** weights: Theorem 1 on the weight-tilted law, by the chain rule for a known weight. The curve is `(w / P_n w)(D - psi - D_g)`. **S7** clusters: the iid result with independent clusters as the units, and cluster-summed curves. **S8** strata: Theorem 1 inside each of a fixed number of baseline strata (`1{V = v}` times the arm indicator), then stacked. **S9** deterministic regime (rev3): for a known rule `d` (`rule_kind="known"`, a fixed function of `W`), `B = 1{A = d(W)}` is a binary treatment with mechanism `g_d(W) = P(B = 1 \| W) = sum_a g(a \| W) 1{d(W) = a}`, and `E Y(d) = E_0 E_0(Y \| B = 1, W)` under consistency, no unmeasured confounding and `g_d > 0`. Theorem 1 on `(W, B, Y)` gives `Qr_d = E_0(Y \| B = 1, g_d(W))`, `H_d = Qr_d/g_d`, the tilt `logit g*_d = logit g_d + eps H_d`, and `IC_d = B Y/g_d - psi_d - H_d (B - g_d)`. With missing data, `B` is replaced by `Delta_A Delta B` with the composite `g_d` (S9 x S3). **S10** natural course (rev3): with `X = (A, W)` as the covariate and `Delta` as the treatment, the missing-outcome natural-course mean `E_0 E_0(Y \| Delta = 1, A, W)` is the treatment-specific mean of Theorem 1, under MAR (C5) and `pi(A, W) = P(Delta = 1 \| A, W) > 0`. Then `Qr_nc = E_0(Y \| Delta = 1, pi_0(A, W))`, `H_nc = Qr_nc/pi`, the tilt `logit pi* = logit pi + eps H_nc` on response `Delta`, and `IC_nc = Delta Y/pi - psi_nc - H_nc (Delta - pi)`. Stacked with arm keys on the same rows (S2), it gives `par = ey_obs - ey0` and `paf` under missing outcomes. **S11** known stochastic regime (rev3.1): for a known density `g*(a \| W)`, `E Y(g*) = sum_a E_0 E_0(Y'_a \| A = a, W)` with `Y'_a = g*(a \| W) Y`, a bounded function of `(W, Y)`. Each summand is Theorem 1 for arm `a` (S1) with outcome `Y'_a` (the chain rule for a known weight), and the sum is linearity. Per arm: `Qr'_a = E_0(Y'_a \| A = a, g_a(W))`, the tilt `logit g*_a = logit g_a + eps_a Qr'_a/g_a` on response `1{A = a}`, and `IC_s = sum_a [1{A = a} Y'_a/g_a - psi'_a - (Qr'_a/g_a)(1{A = a} - g_a)]`. With missing outcomes, `1{A = a}` becomes `Delta 1{A = a}` with the composite `g` (S11 x S3, in sample only). Each of S1-S4, S6-S11 is a standard step in the Eligibility table (S9-S11 are indicator reductions; S11 adds the chain rule for a known weight and linearity). S5 reuses a shipped, written argument. Rev3.3, rev3.4: S3 with a missing treatment is supported in sample and cross-fitted. S9 x S3 and S11 x S3 are in sample only (R17: no registered cell measures their cross-fitted form). S4 is the H2 case: the validity row's term is identically 0. Every key with an estimated mechanism reports a point estimate only |
| validity condition (rev3.4) | WP302 Theorem 1, "Negligibility of second order terms": it defines `Qr_{0,n} = E_0(Y \| A = 1, g_0(W), g_n(W))` (foot of p. 5) and assumes, in the second of the three displays at the top of p. 6 (WP302 numbers no equations), `P_0 (Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0 = o_P(n^(-1/2))`. The verifier's derivation (`X21-validity-verification.md`, section 2): (1) for any fixed `g`, `P_0 D(g) - psi_0 = P_0[Q_0 (g_0 - g)/g]`; (2) linearizing the targeted score at `g_0`, the `Qr_0` part of `Q_0` cancels, and `psi*_n - psi_0 = (P_n - P_0) IC_Th1 - P_0[(Q_0 - Qr_0)(g*_n - g_0)/g_0] + O(‖g*_n - g_0‖^2 + ‖g*_n - g_0‖ ‖H_n - H_0‖)`; (3) because `(g_0 - g_n)/g_0` is a function of `(g_0(W), g_n(W))`, WP302's term equals **exactly** `P_0[(Q_0 - Qr_0)(g_0 - g_n)/g_0]`, which is **linear** in `g_n - g_0`. For `logit g_n = logit g_0 + delta_n h` it is `-delta_n E[(Q_0 - Qr_0)(1 - g_0) h] + O(delta_n^2)`. No rate makes a linear term `o_P(n^(-1/2))`. It vanishes when (H1) `Q_0 = Qr_0`, that is `Q_0` is a function of `g_0`, or (H2) `g_n` is a function of `g_0`, which design guarantees only when the key's whole mechanism is known (then the term is identically 0). For a parametric `g` with design `X`, `c = E[(Q_0 - Qr_0)(1 - g_0) X] = 0` also suffices; no fit can check it, so it is not a shipping condition. A saturated fit on a finite support is a function of `W`, not of `g_0`, so it is not H2. When the term does not vanish: a correct parametric `g` gives `IC = IC_Th1 - c' I^-1 S`, the residual after projection on the GLM score, so the Theorem 1 SE is conservative (verifier simulation: SE ratio 1.08 to 1.11, coverage 0.96 to 0.97); a learner whose error has a level-set-breaking component of order `r_n` gives a first-order bias of order `r_n` (verifier: bias/SD -0.61 to -1.25 at n = 1,000 to 64,000, coverage 0.93 to 0.82). **Shipping rule: an interval only under H2** |
| data-adaptive choices | Theorem 1 takes `g_n` as any estimator. Rev3.4: this supports the point estimate's consistency; the interval needs the validity condition above. It names the super learner, with its cross-validated weights, as the worked example (pp. 4-7). So learner selection inside `g_n` is published support, not a new selection step. `Qr_n` is "nonparametric estimation", so any learner that meets C2 and C3 is covered. The round count and the tolerance select nothing, because only the solved score matters (Lemma 2). `g_bounds="auto"` is a fixed function of `n` |
| inherited conditions (the contract page states each one) | **C1** Donsker: `D(g*_n)` and `D_{H_n}(g*_n)` lie in a `P_0`-Donsker class w.p. -> 1 (in sample), or (E) and (S) hold under `cross_fit=True`. **C2** consistency: `P_0{D(g*_n) - D(g_0)}^2 = o_P(1)` and `P_0{D_{H_n}(g*_n) - D_{H_0}(g_0)}^2 = o_P(1)`. **C3** second order: `P_0 Q_0 (g_0 - g_n)^2/(g_0 g_n)`, `P_0 (Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0` and `P_0 (H_n - H_0)(g_0 - g_n)` are each `o_P(n^(-1/2))`. The first and third terms hold when `g_n` converges at `o_P(n^(-1/4))` and `g_n > delta > 0`. The second term does not follow from any rate: it is linear in `g_n - g_0` (validity row). Under H2 it is identically 0. **C4** the targeted score `P_n D_{H_n}(g*_n) = o_P(n^(-1/2))`, which the fit's score check reports. **C5** identification: consistency, no unmeasured confounding and positivity, plus MAR of `Delta_A` and `Delta` for S3. What fails, stated on the page: a wrong `g_n` makes the estimator inconsistent (single robustness). A `Qr_n` that does not converge to `Qr_0` leaves a first-order term `P_0[(H_0 - H_infinity)(g_n - g_0)]`, which the reported curve omits. The one-step SE is evaluated at the untargeted `g_n`, so its error is first order in `‖g_n - g_0‖` (finding 1). The **default reduced learner** is the fit's outcome learner (Q4). A selecting learner, such as the default super learner, is outside (E) and (S) under the default `cross_fit=True`. The page recommends a fixed-basis one-dimensional learner. It also states the cost: `Qr` refits = folds x rounds x arms (x strata) |
| objection search | WP302 and Benkeser et al. (2017) record no step as open. Rev3.4: WP302 has three defects, each recorded on the contract page beside its correction. (i) The printed sign, twice, which the proof corrects. (ii) The p. 6 gloss, "The second and third condition again require that `g_n` converges to `g_0` at fast enough rate `o(n^-1/4)`": false for the second condition (validity row, step 3). (iii) The Section 2.1 claim (p. 7) that with a correct parametric model in the library "all the consistency and second order term conditions ... hold": false when `Q_0 != Qr_0`. Supporting open sources, read by the verifier: Williamson, Forbes and White (2014), *Stat Med*, doi:10.1002/sim.5991, Section 3.3 (sandwich variances that ignore an estimated propensity are conservative); Ertefaie, Hejazi and van der Laan, arXiv:2005.11303v2, p. 2 (the targeted IPW "has been shown to suffer from issues of irregularity"); Benkeser, Cai and van der Laan, arXiv:1901.05056v1, Appendix F, condition (v) (the mirror-image term needs an explicit smoothness assumption). The drtmle vignette (l. 1296-1324) states no condition. The vignette (l. 1345-1348) says only that "we expect" `iptw_tmle` to behave better in finite samples, "though further study is needed". It does not call `iptw_os` "not recommended" (rev 1 misquoted it). The `confint.R` docstring calls `iptw_os` "not recommended", and the contract page quotes it there, with its locator |
| status (rev3.4) | `influence_curve` for both forms on H2 keys only. Every key with an estimated mechanism takes the new member `estimated_mechanism_plugin` (2.5). `estimated_weight_plugin` and `few_cluster_plugin` resolve through `precedent_status` as before |

The contract goes to a new page, `docs/technical-reference/adaptive-iptw.md`. Verdict rows go to
`natural-extension-verdicts.md` for S1-S11, S3 x S5 (a missing outcome and a missing treatment),
S9 x S3 and S11 x S3 (in sample), S9 x S5, S10 x S5, S11 x S5 (complete data), S10 x S2, and the
one-step form. The S9-S11 rows cite the Eligibility table's "an indicator reduction" row,
whose example `Delta * 1{A = a}` already names a composite indicator. Rev3.4: each verdict row
states that the extension gives a point estimate everywhere and an interval only under H2, and
cites the validity row. The cross-fitted regime forms are refused by R17, which cites no F21.

### 1.3 Definition of done

- `AdaptiveIPTW` is exported from `cleverly.estimators`. `AdaptiveIPTWMethod` is exported from
  `cleverly` and has an `available_methods` entry (rev3.7: `SHORTCUTS` holds group shortcuts only, so no entry). Every public result
  method returns a value or raises a named refusal (2.7).
- `estimated_mechanism_plugin` is a member of `InferenceStatus` with its `STATUS_RECORDS` record
  (2.5; rev3.7: `interval="withheld"`, `code=INFERENCE_GAP`, the remedy in `alternative`). `test_inference_status_registry.py`'s `PRECEDENCE` tuple gains the member in third
  place, with a comment that names AdaptiveIPTW (N3), and the test passes. A fit with any estimated key
  takes it; a fit whose keys are all H2 takes `influence_curve` (W18, M20, M21).
- The exact-law, witness, mutation, refusal, keyword and surface tests in section 3 pass. Each
  refusal has a pre-fit test that pins its message. A spy learner asserts zero `fit` calls.
- The registered study `adaptive-iptw` is committed with `publication_policy="reporting"`. Each
  red cell has an owner in "Red-cell owners", under the pre-routing rule of 3.5. Rev3.7: it
  registers `pending_reference="drtmle"`, and its Python cells gate the merge (3.6).
- Rev3.7: the support rows of 2.9 exist with a `RowCase` each, `test_support_rows.py` passes,
  and every refusal carries the code of 2.6.
- A default fit of every shipped estimator is bit-identical before and after X21 (A2 and B4).
- For each indicator reduction (S9, S10, S11): an exact-law witness with a nonzero tilt and an
  independent expected value (W14, W15, W16), a mutation control that drops that tilt (M13, M14,
  M17), and a truth cell for bias in the registered study. S9 and S11 also have a calibration
  cell under a known `g` (H2).
- Each supported composition has a truth cell (3.5): a regime with missing outcomes (RM), `par`
  and `paf` with `delta=` (CN), a missing treatment in sample and cross-fitted (MA), and a regime
  with a missing treatment (the MA regime fit, n5). Points pair with `drtmle::adaptive_iptw`
  wherever the D2a gate passes. Intervals pair only for H2 keys, through `gn=`. Rev3.7: the
  pairing is the follow-up of 3.6, not a merge condition.
- At least one bias cell sits on a law where `Q` is not a function of `g`, with a learner whose
  error breaks the level sets of `g_0`, so the published evidence shows the validity condition
  failing (3.5, law VL1).
- `"adaptive_iptw"` is in the method tuple of `missing_treatment_refusal`, exempt from its
  `cross_fit` branch, with a method-aware preamble (n2). TMLE and DRTMLE stay bit-identical
  (A2, B4). Rev3.7: F21 already holds DRTMLE only; E2 adds the AdaptiveIPTW sentence (A7). The post-beta row for the
  projected variance is added (E2).
- The docs, references, evidence row, validation-grid row, method-evidence page, scope and
  refusals rows, and natural-extension verdicts are updated. The X21 row leaves the roadmap. No
  X34 row is added.
- `ruff format` and `ruff check` (whole tree), mypy, the fast suite, `python -m tests.prose` with
  `--update` and judged findings, and `nox -s docs` pass. CI is green.

### 1.4 Parity table (target state)

Rev3.4: points pair everywhere the D2a gate passes. Standard errors, covariances and intervals
pair only for H2 keys, where the runner passes the known `g` to R as `gn=`. For every other key
drtmle's `cov.t` is the same Theorem 1 curve, so pairing it would prove nothing (verification,
section 1).

| `drtmle::adaptive_iptw` 1.1.2 | cleverly after X21 | note |
| --- | --- | --- |
| `a_0 = c(0, 1)` | arms of a binary treatment | per-arm fluctuation on the `(n, 2)` mechanism (D1) |
| `a_0` with several levels | `(n, K)` mechanism | yes |
| `DeltaY`, `DeltaA` | `delta=`, `treatment_delta=` | composite indicator, in sample and cross-fitted. Points only |
| `stratify` (the missingness regression per arm) | the missingness learner's own design | no keyword |
| `SL_g`, `glm_g` | `treatment_learner` | yes, points only |
| `SL_Qr`, `glm_Qr` | `reduced_outcome_learner` | the default falls back to `outcome_learner` (Q4) |
| `gn=` | X15 `treatment_probabilities=` | yes, with intervals (H2). A constant `g` gives the arm mean as `Qr` (D7) |
| `cvFolds` | `cross_fit=True`, pooled targeting | yes. R draws its folds inline (3.5) |
| `maxIter`, `tolIC` | `max_iter=`, `tol=` | the shipped relative score rule (D3) |
| `tolg` | `g_bounds=(tolg, 1 - tolg)` | two-sided here, floor only there (D2) |
| `iptw_tmle` | `form="targeted"` | default |
| `iptw_os` | `form="one_step"` | yes |
| `iptw` (no `ci`: "Theory does not support inference for naive IPTW with super learner.") | `extra["adaptive_iptw"].untargeted` point estimates, no SE | yes |
| `ci(...)`, `wald_test` with an estimated `gn` | none: `estimated_mechanism_plugin` | declared difference D8: drtmle reports the Theorem 1 interval without the validity condition |
| `ci(contrast=c(1, -1))`, `ci(contrast=list(f, f_inv, h, fh_grad))`, `wald_test` with a known `gn` | `ate`, `rr`, `or`, `ey_obs`, `par`, `paf`, X20 contrasts and tests (H2 keys) | more than parity |
| none | `weights=`, `id=`, `strata=`, `treatment_adjustment=` | more than parity (S6-S8) |
| `a_0 = 1` on the recoded `A' = 1{A = d(W)}` with `gn = g_d` | deterministic `interventions=` (S9) | points by recode where the D2a gate passes. With a known `g`, intervals too |
| `a_0 = 1` on the recoded `A' = Delta` with covariates `(A, W)` and `gn = pi` | `ey_obs` with `delta=` (S10) | points by recode where the D2a gate passes |
| `a_0 = a` per arm with `Y' = g*(a \| W) Y`, `family = gaussian()` | known stochastic `interventions=` (S11) | points by transformed outcome where the D2a gate passes. With a known `g`, intervals too (the runner sums the rebuilt arm curves) |
| covariance `stats::cov(D)/n` (`n - 1`, centred) | the `make_estimate` convention | D4, H2 keys only |

---

## 2. Design

### 2.1 API and keyword inventory

- Engine: `class AdaptiveIPTW(TMLE)` in a new `src/cleverly/estimators/iptw.py`. It overrides
  hooks the way `DRTMLE(TMLE)` does (`drtmle.py:283`, `_nuisances` l. 779, `_inference_status`
  l. 579). `_assessment_method = "adaptive_iptw"`. New keywords: `form="targeted"` and
  `reduced_outcome_learner=None`.
- Default estimands: `estimands=None` resolves to `default_names(family, n_arms)` filtered to
  `MEAN_GROUP_ESTIMANDS`. That is `ate`, `ey`, `ey1` and `ey0` for a binary treatment, because
  the default set otherwise contains `att` and `atc` (`targets/builtin.py:559-617`).
  `estimands="all"` resolves to the mean-group names of `all_names(...)`. An explicit ATT, ATC or
  MSM request meets R3. Rev3.1 (finding 3): on a regime fit, `estimands=None` and `"all"` both
  resolve to `("ey_regime", "ate_regime")`, the regime axis's two targets
  (`targets/builtin.py:705-724`, `group="regime"`), with no mean-group filter. No regime `rr` or
  `or` exists. With `delta=`, `ey_obs`, `par` and `paf` are named requests only (2.8).
- `_outcome_scale_refusal` (`tmle.py:1767-1798`) is overridden to return `None`. IPTW does not
  scale `Y`, so a cross-fitted continuous outcome fits without `q_bounds`.
- `treatment_adjustment=` (X22): the mechanism fits on `Wg`. Rev3.7 (A11): the label below
  becomes `ADAPTIVE_IPTW_LINE_TEMPLATE` in `data/treatment_covariates.py`, read as
  `drtmle_restriction_line` is, because the shipped `RESTRICTION_TEMPLATE` claims double
  robustness. Its text: `"treatment-mechanism covariates: the treatment mechanism conditions on {Wg} only. AdaptiveIPTW is consistent only when {W minus Wg} holds no confounder given {Wg}."`
- Study API: `AdaptiveIPTWMethod(TMLEMethod)` in `methods.py`, `name="adaptive_iptw"`, with the
  fields `form` and `reduced_outcome_learner`. `estimator_kwargs(longitudinal=True)` raises R12,
  mirroring `DRTMLEMethod` (`methods.py:861-959`). Its numpydoc docstring has an example that runs
  in the fast tier. Rev3.7 (A10): it sets `_ratio_refusal` and `_density_bins_refusal` to
  AdaptiveIPTW texts; the X33 `Targeting` fields meet the shipped point-path refusal.
  Rev3.8 (nit 2): `fit()` and `AdaptiveIPTW` take `treatment_covariates=`; `treatment_adjustment=`
  is the study-API name. Every test names the keyword of the surface it calls.
  Rev3.8 (nit 4): `_variant_roadmap` (`study.py:3350-3384`) indexes `{...}[method]`; B3 adds an
  `adaptive_iptw` entry (owner `X81`) so it cannot raise `KeyError`.
- Rev3.7 (A13, A14): `AdaptiveIPTW` overrides `_resolve_estimands_for_data` (as DRTMLE does)
  and does not inherit TMLE's natural-course and arm-indexed contract conditions, whose texts
  demand `q_bounds` and add TMLE notes. It keeps `_refuse_fold_policy`,
  `_refuse_undeclared_functions`, `check_stratified_targets` and `point_option_conditions`. It
  overrides `_preflight_fit_configuration` and calls `_check_iptw` first.
- `IdentifiedEffect.available_methods` (`study.py:2675-2740`) gains
  `MethodAvailability("adaptive_iptw", ...)`. It is available on the `arm` axis for the
  mean-group targets, on the `regime` axis for `ey_regime` and `ate_regime`, and for `ey_obs`,
  `par` and `paf` beside `delta=`, with the `intermediate` and longitudinal blockers. It has no
  cluster blocker. With a missing treatment, `missing_treatment_design_refusal`
  (`composite.py:521-565`) applies at the design level, unchanged.
  Add the constructor-map entry (`study.py:2882-2886`) and the dispatch (`study.py:2913-2922`).
  Update the doctest at `study.py:2664-2665`, because `'adaptive_iptw'` now sorts first.
  Rev3.7 (A9): `available_methods` is a fixed tuple at `study.py:4183-4217`; add the entry there.
- `extra["adaptive_iptw"]` holds a frozen `AdaptiveIPTWFit` with these fields: `form`, `arms`,
  `strata`, `untargeted` (key to float), `one_step` (key to estimate and `plugin_std_error`),
  `targeted` (key to estimate and `plugin_std_error`; rev3.5 X3: the stored spread is named as
  the plug-in field on every fit; on an H2 fit it equals `std_error`), `epsilon` (key to the tuple of steps), `rounds`, `stop` (`"tolerance"` or
  `"cap"`), `score` (key to `P_n D_g`), `reduced_learner` (repr), `constant_design` (keys where
  the D7 branch ran), and `bound_active` (the rows clipped by `g_bounds`, per key). A key is an
  arm, or an arm and a stratum. Rev3: a key can also be a regime code (with `axis="regime"` and
  the regime labels recorded), a regime code and an arm (S11), or the natural-course key
  `"ey_obs"`, each optionally with a stratum. `AdaptiveIPTWFit` gains `axis` (`"arm"` or
  `"regime"`), `regimes` (labels, or `None`) and `regime_route` (regime label to `"S9"` or
  `"S11"`). Register the class in `estimators/serialize.py`.

Keyword inventory (every inherited `TMLE.__init__` keyword at `tmle.py:721-767`):

| keyword | X21 |
| --- | --- |
| `outcome_learner` | applies, as the default `Qr` learner. Giving it together with `reduced_outcome_learner` raises R13 |
| `treatment_learner`, `missingness_learner`, `screen_treatment`, `screen_threshold`, `min_retain`, `g_bounds`, `nuisance_bound`, `family`, `reference`, `alpha_sig`, `n_folds`, `learner_folds`, `stratify_folds`, `split_plan`, `max_iter`, `tol`, `random_state`, `run_id`, `n_jobs`, `estimands` (mean group) | applies. `family` sets the `Qr` task: classification for a binary `Y`, regression otherwise. S11 keys always regress (R19) |
| `simultaneous`, `n_multiplier`, `multiplier_kind` | applies to fits whose estimates are all inferential (H2, 2.5). The band is built from the stacked curves, and the study cell `simultaneous_coverage` measures it (3.5). Otherwise the fit skips the band (`NO_SIMULTANEOUS_BANDS`) |
| `intermediate_learner` | R4 |
| `fluctuation`, `q_bounds`, `alpha` (the outcome-submodel bound, default 0.9995), `target_weights`, `step_size`, `targeting="one_step"` | R13. Each acts on an outcome fluctuation that X21 does not run. `targeting="one_step"` would also read as a second meaning of "one step" beside `form="one_step"` |
| `targeting_scheme="fold"` | R8 |
| `cv_evaluation=True` | R9 |
| `repeats > 1` | R16. No registered study measures a repeat aggregate of this estimator |
| `n_bootstrap > 0`, a non-default `bootstrap_resampling` | R10 |
| `interventions` | applies to every entry that passes the shipped `refuse_regime_densities` (an undeclared or `"estimated"` entry meets it first). The evaluated density decides the route: 0 or 1 on every row gives S9, anything else gives S11 (2.8). With missing outcomes and `cross_fit=True`: R17 |
| `cross_fit` | applies. For a regime fit with any missing data, `True` meets R17 |
| `incremental`, `learned_rule`, `policies` (rev3.8: no `shift`/`shifts` keyword exists; a shift is `policies=[Shift(...)]`) | R2b |
| `msm` | R3 |
| `density_bins` | R13 (rev3.8, nit 6: TMLE ignores it on an arm-coded fit, so AdaptiveIPTW refuses a non-default value) |
| X22 `outcome_by_arm`, `iterate`, `stopping`, `step_bound`, `step_search`; rev3.7 `ratio` | R13 |
| X22 `treatment_covariates` (the study API calls it `treatment_adjustment`) | applies (above) |

### 2.2 Nuisances and the route

- Add an internal `fit_outcome: bool = True` to `fit_nuisances` (`_nuisance.py:1031`). `False`
  returns an `UnfittedOutcome` marker, like `UnfittedPropensity` (`_nuisance.py:272`), and no
  outcome learner runs. Its accessors raise `CapabilityError` (not `RuntimeError`) with this text:
  `"this fit has no outcome regression: AdaptiveIPTW weights the observed outcomes and fits only the treatment mechanism and the reduced regression of the outcome on it"`.
  The default branch is the unmodified old code (`if fit_outcome: <old code>`).
- Route rule: X21 has its own
  `iptw_missing_data_route(data, estimands) -> "complete" | "composite" | "missing_outcome"`. Any
  missing outcome or missing treatment gives `"composite"`, with or without a known mechanism.
  Rev3.1 (finding 16): the scalar natural-course request (`estimands == ("ey_obs",)` with a
  missing outcome) records `"missing_outcome"`, as TMLE records the same request, because it uses
  no composite mechanism. A joint natural-course fit records `"composite"`. A1 adds both cases to
  the reader dispositions.
  X21 never calls `missing_data_route`, which would give `"missing_outcome"` for an estimator
  without `guard` and `"randomized_missing_outcome"` under a known mechanism
  (`composite.py:117-127`). The route is recorded in `extra["missing_data"]`, as every fit records
  it. A1 checks every reader of that record (2.7). Rev3: the natural-course key (S10) is not a
  route value. It is a key kind beside the composite arm keys, and the fit records it as TMLE
  records a natural-course fit, so `is_natural_course_fit`, `reads_natural_course_mean` and
  `natural_course_names` (`assessment.py`) classify it. A1 confirms each of the three.
- The mechanism: the ordinary `(n, K)` propensity for complete data, in its **`(n, 2)` form at two
  arms**. X21 never uses the one-column `complement_form` carry (`composite.py:131`), because the
  fluctuation is per arm. Under the composite route, the mechanism is the product from
  `composite_mechanism` (`composite.py:211-255`) with its `composite_bounds`. With a known
  mechanism, its treatment factor is the known array. `cross_fit=True` with missing outcomes is
  **supported** for arm keys and the natural-course key. X21 does not call DRTMLE's refusal
  (`drtmle.py:1258-1264`), and it does not call `_refuse_cross_fitted_missing_off_contract`.
- Rev3.1 to rev3.4 (blocker 1). The gate design. (i) A missing treatment: X21 calls
  the shipped `missing_treatment_refusal` (`composite.py:428-518`) with `"adaptive_iptw"` added
  to the method tuple at l. 465, `("tmle", "drtmle", "adaptive_iptw")`. In sample the gate then
  applies only its identification tests (`_UNIDENTIFIED_TARGETS`, intermediate, incremental,
  policies, learned rule, known mechanism). Rev3.3: the `cross_fit` branch (l. 477-483) gains
  the condition `method != "adaptive_iptw"`, so a cross-fitted AdaptiveIPTW fit with a missing
  treatment passes (the Q21 argument below). Rev3.7 (A6): the tuple is at `composite.py:538`, the
  branch at 557-578 and `_message` at 463. TMLE and DRTMLE paths do not change (A2, B4), and
  unit tests pin the new tuple member and show that TMLE and DRTMLE still meet the branch.
  Rev3.4 (n2): `_message` (`composite.py:418-425`) prefixes every missing-treatment refusal with
  a sentence that names the supported compositions. It becomes method-aware: the TMLE and DRTMLE
  sentence stays bit-identical, and an AdaptiveIPTW fit gets "A missing treatment is supported
  for AdaptiveIPTW arm means, in sample and cross-fitted, and for its regime means in sample, as
  point estimates." Tests pin both. (ii) A regime (S9 or S11) with missing data and
  `cross_fit=True` meets R17 in `_check_iptw` (rev3.4, N4: its reason cites no F21).
- Rev3.2, corrected in rev3.4 (Q19, n1). A known treatment mechanism with a missing treatment
  stays refused, because the known `g` adds nothing. The composite indicator is
  `C_a = Delta_A Delta 1{A = a}`, and its mechanism is
  `P(Delta_A = 1 | W) P(A = a | Delta_A = 1, W) pi(a, W) = P(A = a, Delta_A = 1 | W) pi(a, W)`
  (`tests/discrete_law_composite.py` module docstring, "The composite identity"). With a known
  `g(a | W)`, `P(Delta_A = 1 | A = a, W) = P(A = a, Delta_A = 1 | W)/g(a | W)` is identified, but
  the known `g` then cancels: the composite is `P(A = a, Delta_A = 1 | W) pi(a, W)` with or
  without it, so it stays fully estimated. S4's premise `g_n = g_0` cannot hold for the
  composite, and the key is not H2. No identification result is missing. Refusing is honest,
  because ignoring a declared mechanism would be silent. Rev3.7 (A5): main ships this refusal
  for every method as `KNOWN_TREATMENT_DELTA_REFUSAL`, whose text states the missing
  `P(A = a | recorded, W)`. X21 adds no branch: R20 is that refusal, reached through the method
  tuple.
- Rev3.8 (M3; replaces the rev3.2-rev3.7 text, kept in `_x21_plan_rev37.md`). Cross-fitted
  AdaptiveIPTW keys with missing data. F21 (`roadmap.md:2207-2224`) now records the DRTMLE
  reason as the pooled reduced cross-fit term [B], which the package's argument leaves open
  (`dr-tmle/targeting.md:200-258`, "(S) is the open condition";
  `docs/technical-reference/hard-stop-review.md:110-116`). AdaptiveIPTW pools the same reduced
  regression (S5), so its cross-fitted keys share the open term [B] and condition (S). They
  are not outside F21's reason. They ship because each has an estimated mechanism and reports
  a point estimate only, and point consistency does not need `[B] = o_P(n^(-1/2))`: it needs
  the mechanism and `Qr` to converge (C2), which S5's term [A] argument and the fold-local
  factor fits give. The composite mechanism itself is built as X53 (c) builds it: the product
  of out-of-fold factor fits (`P(Delta_A = 1 | W)`, `P(A = a | Delta_A = 1, W)`, `pi(a, W)`),
  each fitted on the training folds only, so it is an out-of-fold estimate of
  `P(C_a = 1 | W)` on the reduced data `O'_a = (W, C_a, C_a Y)`. X53 (c) is cited for that
  construction only. Each cross-fitted missing-data support row states the open term [B]
  (2.9). Regimes with missing data stay in sample (R17). Cross-fitted intervals arise only for
  H2 keys on complete data, under S5 with (S) stated (1.2).
- The reduced regression: `Qr_{a(,v)}` regresses `Y` on `g_a` among rows with
  `Delta_A * Delta * 1{A = a} (* 1{V = v}) = 1`, and predicts on every row (of the stratum). Under
  `cross_fit=True` it uses the primary folds, as `reduced_crossfit="pooled"` does. Reuse
  `reduced._reduced_column` (`reduced.py:824`), which dispatches to `_stratified_column`
  (`reduced.py:893`) or `_pooled_column` (`reduced.py:952`). Call it directly with
  `design = g_a` (the current, untruncated `g`, as `reduced_designs` does), `target = Y` on the
  original scale, `fit_mask` as above, the fit's weights, and `task` from `family`. Do not go
  through `fit_reduced(families=("qr",))`, which refuses a partial refit (`reduced.py:572-578`),
  and do not build a fake `ReducedSet`.
- **Constant design (D7, drtmle parity):** when a training design has one distinct value (a known
  constant `g`, in sample or in a cross-fit training fold), `Qr` is the weighted mean of `Y` over
  the training rows of that arm (and stratum). This matches `estimate.R:1110-1121, 1166-1172`. The
  learner does not run. `constant_design` records the key.
- **Constant target (rev3.7, A15):** when a binary `Y` is constant on a key's training rows, the
  `Qr` call passes `constant_folds`, as `cross_fit_companion` does (rev3.8, nit 5: `_reduced_column`
  gains a `constant_folds=None` pass-through; the default keeps every shipped caller bit-identical), and `_check_iptw` runs a
  per-key training-support preflight in the manner of `_preflight_training_support`.

### 2.3 Targeting (the drtmle loop)

For each key `k` (an arm, or an arm and a stratum), with `I_k` the composite indicator, `w` the
weights (1 without `weights=`), and `g = g_n(a | W)` clipped to `g_bounds`:

1. `psi_naive(k) = P_n[w I_k Y / g] / P_n[w 1_v]`. Fit `Qr` on `g`. `D_g = (Qr/g)(I_k - g)`.
2. One-step: `psi_os(k) = psi_naive(k) - P_n[w D_g]/P_n[w 1_v]`. Its curve is
   `(w 1_v / P_n[w 1_v])(I_k Y/g - D_g - psi_os(k))`.
3. Targeted: loop while `max_k |P_n w D_g|` fails the shipped relative rule (D3) and
   `round < max_iter`:
   - `H = Qr/g`, built per key directly (finding 15). Fluctuate `logit g* = logit(clip(g)) + eps H`
     by weighted logistic MLE on `I_k` with an offset. Rev3: call the binary
     `solve_bounded_mechanism` (`fluctuation/mechanism.py:406`) once per key with the response
     `I_k`. That is the loop `solve_armwise_bounded_mechanism` (`mechanism.py:576`) runs, but
     the wrapper builds its response as `(a == arm)` from the treatment codes, so it cannot
     take `1{A = d(W)}`, `Delta`, or the composite `Delta_A Delta 1{A = a}`. For a
     complete-data arm key, `I_k = (a == arm)`, and a unit test pins the per-key result
     bit-identical to the wrapper (D1 and M4 are unchanged). Rev3.1 (finding 14): the pin covers
     every branch X21 now writes itself (binary `(n, 2)`, three arms, the stratum-major slice
     `h[:, column : k * width : k]`, non-constant weights, and a bound-binding case that takes
     the `hybr` branch) and compares `propensity`, `epsilon`, `score`, `score_scale`,
     `converged` and `failure`. For strata, use the stratum-major covariate layout of
     `mechanism.py:298-301` (`stratify_columns`).
   - Clip `g*` to `g_bounds`. Refit `Qr` on `g*`, then recompute `D_g = (Qr/g*)(I_k - g*)`.
4. `psi_t(k) = P_n[w I_k Y / g*] / P_n[w 1_v]`. Its curve uses the **refitted** `Qr` and `g*`, as
   `adaptive_iptw.R:286-296` does.
5. Build the estimates through `make_estimate` (`inference/influence.py:1049`), with `cluster=`
   when `id=` is set. Contrasts, RR, OR, `ey_obs`, PAR and PAF come from the shipped target
   machinery over the arm means. With complete data, `ey_obs` has the closed-form curve
   `w(Y - P_n wY)/P_n w` and never uses the S10 key (rev3.1, finding 10). With a missing outcome,
   `ey_obs` is the S10 key (2.8). The implementer adds no new delta-method code.
6. **Range rule (finding 9).** A Horvitz-Thompson mean is not a substitution estimator, so a
   binary-outcome arm mean can leave `(0, 1)`. If `rr`, `or` or `paf` is requested and a mean it
   needs leaves its domain, the fit raises `DataError` after targeting and before assembly. The
   message is `"AdaptiveIPTW estimated E[Y({arm})] = {value:.6g}, outside (0, 1). A Horvitz-Thompson mean is not confined to the outcome's range, so {estimand} is undefined on this sample. Request ate and the arm means, or use TMLE, whose substitution means stay in (0, 1)"`.
   (`rr` needs `> 0`, and its message says so.) The defaults (`ate`, `ey`, `ey0`, `ey1`) never
   trigger it. A unit test constructs `psi > 1`. The regime targets `ey_regime` and `ate_regime`
   need no range, so the rule never applies to them (rev3.1, finding 3).

Theorem 1 needs one MLE step, because the score equation holds exactly with `H` fixed. The loop
is drtmle's, and Lemma 2 covers it. X21 follows drtmle for parity.

### 2.4 Declared differences from drtmle (each pinned by a test)

| id | drtmle | cleverly | pin |
| --- | --- | --- | --- |
| D1 | one fluctuation per arm, so `g*_0 + g*_1 != 1` | the same at every arm count (not DRTMLE's shared tilt for a one-column binary mechanism) | W5, M4 |
| D2 | `tolg` floors an estimated `g` (`estimate.R:593-595`) but not a supplied one. It trims the offset to `[tolg, 1 - tolg]` (`trimLogit`), and it floors only the fluctuated prediction | `g_bounds` clips both sides at every step. `solve_bounded_mechanism`, the per-key solver (rev3), returns the unconstrained root bit for bit when no bound binds (`mechanism.py:439-446`) | the paired cells assert that no bound binds. The flexible cell clips the supplied `gn` to `[0.01, 0.99]` as part of the declared learner and records `bound_active`. W8 pins the clip where it binds |
| D3 | stop on `max |P_n D_g| <= tolIC` (default `1/n`), `maxIter = 2` | the shipped relative rule and `max_iter` | the R runner passes `tolIC = 1e-8` and `maxIter = 100` |
| D4 | `stats::cov(D)/n`: an `n - 1` denominator, centred | the `make_estimate` convention | the SE ratio is `sqrt(n/(n-1))`, which is 1.00017 at n = 3,000. The equivalence margin absorbs it |
| D5 | the GLM `glm_Qr` path keeps rows with `A == a & DeltaY == 1` (`estimate.R:1146-1150` repeats `trainDeltaY` and omits `DeltaA`) | `Delta_A * Delta * 1{A = a}` | equal in effect, because `A` is `NA` where `Delta_A = 0` and `Aeqa[is.na] <- FALSE`. W9's missing-`A` fixture pins it |
| D6 | the fluctuation GLM retries without `start`, and sets `eps = 0` when `|eps| > 1e3` or the fit fails | the shipped solver. The record states `stop` | a unit test on a separable sample |
| D7 | a constant design gives `Qr` as the arm mean | the same (2.2) | no difference. A unit test pins it in sample and in a cross-fit fold |
| D8 (rev3.4) | `ci`, `cov.t` and `wald_test` report the Theorem 1 interval for an estimated `gn` | `estimated_mechanism_plugin`: no interval unless the mechanism is known (2.5) | W18, M20; the paired cells compare points only for estimated keys (3.5) |

### 2.5 Inference and status

Rev3.4 (user decision, 2026-10-08). The H2 rule of 1.1 and 1.2 decides every key's status.

- **New status.** Add `"estimated_mechanism_plugin"` to `InferenceStatus` and a `StatusRecord` to
  `STATUS_RECORDS` (rev3.7, A1: `interval="withheld"`, `code=INFERENCE_GAP`) in `src/cleverly/_inference_status.py`. Insert it after
  `"generated_design_plugin"` and before `"estimated_weight_plugin"`, so an estimate with an
  estimated mechanism and estimated weights reports the mechanism reason, which has no remedy by
  reweighting. A1 re-reads the table order after the merge, because later rows may add members.
  `tests/unit/test_inference_status_registry.py` pins the member and the record.
- **Record texts** (rev3.5; each passes the STE prose check and
  the other assertions of `tests/unit/test_inference_status_registry.py` as written; only its
  `PRECEDENCE` tuple gains the member, N3):
  - `reason`: `An AdaptiveIPTW fit with an estimated treatment or missingness mechanism reports no confidence interval, no p-value and no standard error. Van der Laan (2012, WP302) Theorem 1 then needs P_0[(Q_0 - Qr_0)(g_0 - g_n)/g_0] = o_P(n^(-1/2)), where g is that mechanism and Qr_0 is the regression of the outcome on the true g. That term is linear in g_n - g_0. It vanishes when the outcome regression is a function of the true g, or when the fitted g is a function of the true one, and no fit can check either. The point estimate stands. The plug-in standard error of the Theorem 1 curve remains as a diagnostic under plugin_std_error and plugin_interval, but it is not valid inference here: when the outcome regression is not a function of the true g, it can be too wide under a parametric mechanism, and under a learner whose error is not a function of the true g the estimate it is centred on can be biased at first order. X36 in docs/roadmap.md reopens this for a declared parametric mechanism.`
  - `alternative` (rev3.7, A1; moved out of `reason`; rev3.8 minor 7): `On complete data, pass the known treatment probabilities (treatment_probabilities=) and fit those estimates on their own to get an interval, or fit tmle or drtmle for an interval.`
  - `assessment_note`: `the plug-in interval is not valid inference here: the mechanism is estimated, and the condition of WP302 Theorem 1 cannot be checked; X36 in the roadmap is the condition that reopens it`
  - `summary_label`: `estimated-mechanism se` (rev3.5, user decision: no separate "curve spread" label; the form follows the siblings, and the registry test's distinctness and no-bare-"se" checks pass)
  - `bootstrap_note`: `a diagnostic; AdaptiveIPTW refuses n_bootstrap=, so no bootstrap range is printed`
  - `diagnostic_noun`: `estimated-mechanism plug-in diagnostic`
  - `reopened_by`: `X36` (reserved in TRACKER; E2 adds the heading `### X36. Projected variance for AdaptiveIPTW with a declared parametric mechanism`)
- **Per fit** (rev3.5, B1). Main has one status per fit (`base.py:821-829`;
  `inference/results.py:103-150`; `inference.md`, "A fit has one status"). The estimator decides
  it from its configuration and the prepared data, reading no fitted quantity (rev3.8, nit 7: `_inference_status(self, data)` has no estimands
  argument, so the preflight stores the resolved key kinds on the estimator and the hook reads them): the fit takes
  `estimated_mechanism_plugin` when any reported key has an estimated mechanism, and
  `influence_curve` otherwise. A key has a known mechanism only on complete data with
  `data.known_treatment` (X15), for arm keys and for S9 and S11 keys, whose mechanisms are fixed
  maps of the known `g`. Every other key is estimated: an estimated `g`, any composite (a known
  `g` times an estimated response factor is not H2), the S10 key, and any `treatment_adjustment=`
  fit. A complete-data `ey_obs` reads no key, so an `ey_obs`-only fit keeps `influence_curve`, but
  `ey_obs` beside an estimated key loses its interval. The result then resolves with
  `estimated_weight_plugin` and `few_cluster_plugin` through `precedent_status`. The docs state:
  "A user who wants the intervals of the known-mechanism keys fits those keys on their own."
- **What a non-inferential fit carries** (rev3.5, B2 d-e). The point estimates, both forms and
  `untargeted`. `std_error`, `ci` and `pvalue` raise `CapabilityError` with the record's reason,
  as on main (`influence.py:796-860`). `plugin_std_error`, `plugin_interval` and the plug-in
  covariance return the Theorem 1 curve's spread as a diagnostic, as for every non-inferential
  status (`inference.md:94-96`; user decision). `to_frame()` and `to_dict()` emit
  `plugin_std_err`, `plugin_interval_lower` and `plugin_interval_upper`, and `__repr__` prints the
  plug-in interval as a diagnostic. The fit skips its default band and prints the shipped
  `NO_SIMULTANEOUS_BANDS` line.
- **`estimated_weight_plugin` (rev3.5, m1; rev3.6, N7; rev3.7, A2).** Rev3.7: main made this
  status `interval="shown"` and rewrote its reason to list DRTMLE, the sequential baselines,
  the per-arm CTMLE and `StructuralNestedMean`. The generic rewrite below is dropped: X21 adds
  AdaptiveIPTW to that list in one clause, and the fit shows the interval under the
  experimental label. Rev3.8 (minor 6): the exact addition is one sentence appended to the shipped `reason`, "An
  AdaptiveIPTW fit with a known treatment mechanism takes it too, because its curve rests on
  the reduced regression of the weighted law and holds the weights fixed." No other field
  changes, and no withheld wording enters the shown record. The hook reads
  `data.declares_estimated_weights`, as DRTMLE does, so constant weights keep the interval.
  An estimated-mechanism fit with estimated weights takes `estimated_mechanism_plugin`
  (withheld beats shown).
- **`ey_obs` only, weights declared estimated (rev3.6).** An `ey_obs`-only fit reads no key and
  no reduced regression, so the m1 argument does not reach it. It keeps `influence_curve`, as
  TMLE does under declared-estimated weights. W18 case (j).
- **H2 keys.** The reported curve of each key is the Theorem 1 curve (minus sign) at the final
  nuisances, or the one-step curve at the initial ones. The keys stack. Wald intervals use the
  shipped reference, and `few_cluster_plugin` uses its t rule. Bands come from the stacked
  curves. `estimated_weight_plugin` (weights declared estimated) and `few_cluster_plugin` resolve
  through `precedent_status`, as DRTMLE does.
- `untargeted` carries no SE, matching `ci.adaptive_iptw`'s refusal.
- **Not done (user decision):** intervals labelled conservative, the Benkeser et al. (2017) extra
  targeting, and dropping intervals entirely. The projected variance `IC_Th1 - Pi(IC_Th1 | T_g)`
  for a declared parametric `g` becomes post-beta row X36 (E2).

### 2.6 Refusals

Each refusal is pre-fit, except the range rule. A spy learner shows zero `fit` calls. Each row has
a test with `pytest.raises(match=re.escape(...))` and a `scope-and-refusals.md` row. Rev3: R2 is
deleted, because S9 and S10 are supported. The id is not reused.

| id | trigger | type | message |
| --- | --- | --- | --- |
| R1 (rev3.8) | `data.treatment_kind != "discrete"` (a continuous or vector dose), including a deterministic regime on such a dose | CapabilityError | `AdaptiveIPTW weights each row by the probability of its own treatment arm, so it needs an arm-coded treatment. For a continuous dose, use TMLE with policies=[Shift(...)]` |
| R2b (rev3.8) | `incremental=`, `learned_rule=`, `policies=` | CapabilityError | `AdaptiveIPTW estimates arm means, the means of known regimes, the natural-course mean, and the targets built from them. For {axis}, use TMLE, which estimates it` |
| R3 (rev3.8) | `att`, `atc`, or an MSM | CapabilityError | `AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the targets built from them. For {target}, use TMLE, which estimates it` |
| R4 | `intermediate=` | CapabilityError | the shipped `available_methods` blocker text (`study.py:2701-2703`) |
| R8 | `targeting_scheme="fold"` | MethodConfigurationError | `AdaptiveIPTW targets the propensity once on all rows, as drtmle does. targeting_scheme='fold' replaces that pooled update with one update per fold, and no reviewed result covers it` |
| R9 | `cv_evaluation=True` | MethodConfigurationError | `AdaptiveIPTW reports the pooled estimate. cv_evaluation=True evaluates each fold on its own, and no reviewed result covers that for the targeted propensity` |
| R10 | `n_bootstrap > 0`, or a non-default `bootstrap_resampling` | MethodConfigurationError | `AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a bootstrap of the targeted propensity, so n_bootstrap= is refused` |
| R11 | `form` not in the set | ValueError | `form must be 'targeted' or 'one_step'; got {form!r}` |
| R12 | longitudinal data, or `estimator_kwargs(longitudinal=True)` | MethodConfigurationError | `adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw')` (rev3.7) |
| R13 | `fluctuation`, `q_bounds`, `alpha`, `target_weights`, `step_size` or `targeting="one_step"` set to a non-default value; the X22 `outcome_by_arm`, `iterate`, `stopping`, `step_bound` or `step_search`; rev3.7 `ratio`; rev3.8 `density_bins`; `outcome_learner` together with `reduced_outcome_learner` | MethodConfigurationError | `AdaptiveIPTW fits no outcome regression, so {keyword}= does not apply. Remove it` (for the learner pair: `outcome_learner= and reduced_outcome_learner= both name the one reduced regression. Pass one of them`) |
| R16 | `repeats > 1` | MethodConfigurationError | `AdaptiveIPTW fits one split. No registered study measures a repeat aggregate of the targeted propensity, so repeats= must be 1` |
| R17 (rev3.1, rev3.3, rev3.4) | a regime (S9 or S11) with a missing outcome or a missing treatment, and `cross_fit=True` | CapabilityError | `AdaptiveIPTW does not cross-fit a regime with missing data. No registered study cell measures that composition. Pass cross_fit=False (CrossFitting(enabled=False) on a method). The in-sample fit reports point estimates` (rev3.4, N4: the reason cites no F21) |
| R18 | deleted in rev3.3: a cross-fitted fit with `treatment_delta=` is supported (2.2). The id is not reused | n/a | n/a |
| R19 (rev3.1) | an S11 regime with an explicitly passed `reduced_outcome_learner` or `outcome_learner` that is a classifier. Without one, S11 keys resolve the shipped default regression library, so a default fit never meets R19 | MethodConfigurationError | `A stochastic regime regresses the transformed outcome g*(a \| W) Y, which is not binary, so the reduced regression needs a regressor. Pass a regressor as reduced_outcome_learner=` |
| range | 2.3 step 6 | DataError | the text in 2.3 |
| R20 (rev3.2; rev3.7; rev3.8) | a known `g` (`treatment_probabilities=` or the X15 carrier) with a declared missing treatment (`treatment_delta=`), the path that reaches `composite.py:546-547` | the shipped type | rev3.7 (A5): the shipped `KNOWN_TREATMENT_DELTA_REFUSAL`, unchanged. The rev3.4 text below is withdrawn: `AdaptiveIPTW cannot use a known treatment mechanism when the treatment is missing. The known P(A = a \| W) cancels from the composite mechanism P(A = a, Delta_A = 1, Delta = 1 \| W), so the composite stays estimated and the known probabilities add nothing. Drop the known mechanism. The fit then estimates the composite from the data and reports point estimates` (rev3.4, n1 and N6 e) |
| shipped | the natural course (`ey_obs`, `par`, `paf`), an intermediate, `incremental=`, `policies=` or `learned_rule=` with `treatment_delta=` | the shipped type | the shipped `missing_treatment_refusal` branches, reached because `"adaptive_iptw"` is in its method tuple (2.2). X21 adds only the AdaptiveIPTW preamble sentence (n2) |
| status, not a refusal | any key with an estimated mechanism | n/a | `estimated_mechanism_plugin` (2.5). `result.ci()`, `pvalue` and bands meet the shipped non-inferential refusal with the record's `reason` |
| shipped | an undeclared or `"estimated"` regime entry | CapabilityError | the shipped `refuse_regime_densities` text |

Each message passes the STE prose check, with no em dash.

Rev3.7 (RM42a), rev3.8: each refusal carries a `Refusal(reason, condition, alternative, roadmap)`
record. `CapabilityError` takes `reason=`. Only the gap codes name a roadmap item, and
`IMPLEMENTATION_GAP` names one with a heading. E2 adds every part named here.

| id | code | roadmap or alternative |
| --- | --- | --- |
| R1, R2b, R3 | `API_REDIRECTION` (texts reworded, rev3.8) | TMLE |
| R4 | the shipped blocker's code | shipped |
| R8, R9 | `IMPLEMENTATION_GAP` | X61 part (d), new: fold targeting and fold evaluation for AdaptiveIPTW |
| R10 | `INFERENCE_GAP` | X55 part (d), new: a bootstrap of AdaptiveIPTW under a known mechanism |
| R11 | built-in `ValueError` (a malformed argument) | none |
| R12 | `API_REDIRECTION` | `SequentialIPW` (`method="ipw"`) |
| R13, R19, the range rule | `INVALID_DECLARATION` | none |
| R16, R17 | `IMPLEMENTATION_GAP` | `X81`, the new headed item "AdaptiveIPTW follow-ups" (id reserved under Q32), parts (a) repeats and (b) a cross-fitted regime with missing data |
| R20 | the shipped `KNOWN_TREATMENT_DELTA_REFUSAL` (`INVALID_DECLARATION`) | shipped |

### 2.7 Result surface

`assessment.py:306` gives every point capability to `("tmle", "collaborative_tmle", "drtmle")` by
default. X21 adds `"adaptive_iptw"` per operation, as the table says, and never by the default
tuple. A refused operation reports `available=False` with the reason, and calling it raises
`CapabilityError` with that reason.

| surface | X21 | how |
| --- | --- | --- |
| `estimate`, `psi`, `ate`, `n`, `estimates`, `influence_curves`, `influence_frame`, `covariance`, `contrast`, `ratio`, `to_frame`, `summary`, `save`/`load`, `inference_status`, `replayability` | supported | the shipped code over arm estimates and curves. `summary()` prints the form, the rounds, the stop reason and the route |
| `nuisance`, `nuisances` | supported | a `NuisanceEstimates` with an `UnfittedOutcome`. Its outcome accessors raise the named `CapabilityError` |
| `fluctuations` | supported | the mechanism tilts per key from `AdaptiveIPTWFit` |
| `n_repeats`, `split_plan`, `repeat_spread` | supported | one repeat (R16), so the shipped single-repeat values |
| `cv_targeting`, `ctmle_selection` | `None` | shipped |
| `coefficients` | refused | the shipped refusal for a fit without `msm=`. The sweep test pins it |
| `score_verdict` | supported | reads `P_n w D_g` per key (`ScoreCheck`). Settled on main (m8): `score_check` reads `plugin_std_error` and names its unit through `spread_name`, "plug-in standard errors" (`validation/score.py:354, 413`), so a non-inferential fit shows no hidden SE |
| `validate` | refused (rev3.7: `API_REDIRECTION`, to `nuisance_models`) | `CapabilityError`: `"validate() checks the outcome regression and the targeting of a TMLE fit, and AdaptiveIPTW fits no outcome regression. Use result.diagnostics.nuisance_models() for the treatment mechanism"` |
| `assess`, `diagnostics.run_all`, `sensitivity.run_all` | supported | they run the available operations and list the refused ones |
| `diagnostics.support` | supported | mechanism support only |
| `diagnostics.nuisance_models` | supported | the treatment, observation and missingness models. The outcome row reads "not fitted" |
| `diagnostics.score_equations` | supported | the mechanism score per key |
| `diagnostics.corrections` | refused | the shipped drtmle-only reason |
| `diagnostics.truncation_curve` | refused (rev3.8: `IMPLEMENTATION_GAP`, `X81` part (c)) | `"truncation_curve() refits the targeting of a TMLE fit at each bound, and no retargeting of the IPTW propensity is implemented"` |
| `diagnostics.refute` | refused (rev3.8: `IMPLEMENTATION_GAP`, X67 part (f), new) | `"refute() refits a TMLE under placebo and resampled data, and no refutation of AdaptiveIPTW is registered"` |
| `sensitivity.evalue` | supported on H2 fits; refused fit-wide on a non-inferential fit | settled on main (m8): `_evalue_selection` refuses when the source supplies no inference (`sensitivity/evalue.py:420-430`), and on an inferential fit reads `ci` or the reference arm's `std_error` |
| `sensitivity.omitted_confounding`, `robustness_value`, `elements`, `benchmark`, `contour` | refused (rev3.8: `API_REDIRECTION` to TMLE: the bound needs an outcome regression, which AdaptiveIPTW does not fit by design) | `"the omitted-variable bound needs the outcome regression's residual, and AdaptiveIPTW fits no outcome regression"` |
| `sensitivity.simulated_confounding`, `missingness`, `tipping_gamma` | refused (rev3.8: `simulated_confounding` `IMPLEMENTATION_GAP`, X66 (e); `missingness` and `tipping_gamma` `API_REDIRECTION` to TMLE, because each tilts an outcome regression) | `"{operation}() refits or tilts the outcome regression, and AdaptiveIPTW fits no outcome regression"` |

Rev3.8 (minor 10, placement): each refusal above also lives in its operation function, keyed on
`fitted_method == "adaptive_iptw"`, beside the `assessment._method_gated` route: for example
`sensitivity/omitted_variable.py` gains an `("adaptive_iptw", ...)` fit-wide rule (it keys on
`"drtmle"` only at 324 and 518), and `truncation_curve`, `refute`, `missingness`,
`tipping_gamma`, `simulated_confounding` and `validate` check it directly. The surface test
(3.4) calls each operation function directly as well as through `assess`.

A1 also greps for `_assessment_method`, `"drtmle"` and `isinstance(.*DRTMLE` over `src/` and
`tests/` (for example `tmle.py:979, 1751, 1852, 1962-1968, 2023, 2627`, `composite.py:457` and
`sensitivity/positivity.py`). It writes one disposition per hit to `X21-progress.md`. Any
`== "tmle"` branch that routes IPTW wrongly gets an explicit IPTW branch or a refusal. Rev3.7:
  done at `01d85381`; the dispositions are in `X21-progress.md`.

Rev3 surface notes: a regime fit uses the rows above with regime keys. A scalar natural-course
fit has an `UnfittedPropensity` and an `UnfittedOutcome`. `diagnostics.support` and
`nuisance_models` read the response model only. The treatment and outcome rows read "not
fitted". `sensitivity.tipping_gamma` keeps the shipped `_tipping_natural_course_reason` refusal
for a natural-course fit. The sweep test (3.4) adds a regime fit and a natural-course fit.
Rev3.1 (finding 15): `docs/architecture-invariants.md` requires every fit kind in `KINDS`
(`tests/unit/_capability_sweep_support.py`), so `test_capability_row_sweep.py` covers four
AdaptiveIPTW kinds: arm, deterministic regime, stochastic regime and natural course. An S11 fit
uses the regime rows, with keys per regime and arm. Rev3.4 (n4): add the kinds main lists for
composites, so the sweep sees the route, the `missing_data` record and the readers: an
AdaptiveIPTW composite with a missing outcome, a missing treatment in sample, a missing
treatment cross-fitted, and a regime with missing outcomes. Add one known-mechanism kind (H2),
so the sweep covers both statuses.

### 2.8 Indicator reductions folded from X34 (rev3, rev3.1)

The three reductions add key kinds to the loop of 2.3. None adds a solver, a reduced-regression
path or a curve formula. For each key `k`, the loop reads four arrays: the indicator `I_k`, the
mechanism `g_k`, the reduced-regression target `T_k` (`Y`, or `g*(a | W) Y` for S11), and the
fit mask (`I_k = 1`). Everything else in 2.3 (steps 1-6), 2.4 and 2.5 applies unchanged, with
`Y` read as `T_k` in steps 1, 2 and 4.

Route rule (finding 11): after `refuse_regime_densities`, `RegimeSet.evaluate(...)` gives
`values[i, a, r]`. A regime whose `values[:, :, r]` lie in {0, 1} on every row takes S9.
Any other known regime takes S11. The class does not decide: a degenerate `Stochastic` takes S9,
and a user `Intervention` declared known with a 0/1 density takes S9. 3.4 pins both.

| item | S9 deterministic regime | S10 missing-outcome natural course | S11 known stochastic regime (rev3.1) |
| --- | --- | --- | --- |
| API surface | `AdaptiveIPTW(interventions=[...])` and `AdaptiveIPTWMethod` on the regime axis. `reference=` names the reference regime, as in TMLE. Targets `ey_regime` (each regime) and `ate_regime` (each non-reference regime against the reference) | `AdaptiveIPTW(estimands=["ey_obs"])` with `delta=`. The joint forms `["ey_obs", "ey0", "ey1", "ate"]`, `["par"]` and `["paf"]` stack the natural-course key with arm keys. The key exists only when `data.has_missing_outcome` (finding 10) | the same as S9, with an entry such as `Stochastic(density, name=..., density_kind="known")`. A fit may mix S9 and S11 regimes |
| `available_methods` | the `regime` axis for `ey_regime` and `ate_regime` | `ey_obs`, `par` and `paf` beside `delta=` | as S9 |
| keys and indicator `I_k` | one key per regime `r`. `I_r = values[i, A_i, r]`, which is `1{A = d_r(W)}`. With a missing outcome (in sample), `I_r = Delta_A Delta values[i, A_i, r]`, with `values[i, A_i, r] = 0` where `Delta_A = 0` | one key `"ey_obs"`. `I = Delta`. With strata, one key per stratum, times `1{V = v}` | one key per regime `r` and arm `a`. `I_{r,a} = 1{A = a}`, or the composite `Delta_A Delta 1{A = a}` (in sample) |
| mechanism `g_k` | `g_r(W) = sum_a g(a \| W) values[:, a, r]`, the probability of the realized regime arm. Composite: `sum_a composite[:, a] values[:, a, r]` from `composite_mechanism`. Known mechanism (S4): the X15 array in place of `g` | `pi(A_i, W_i)` from `nuisance.missingness_at_realised_arm(data.treatment)` | `g(a \| W)`, or the composite column `a` |
| reduced-regression target `T_k` | `Y` | `Y` | `values[:, a, r] * Y`, that is `g*_r(a \| W) Y`. The `Qr` task is regression even for a binary `Y` (R19 refuses a classifier) |
| nuisances fitted | treatment (and observation factors under S3); no outcome | the response model only: `fit_nuisances(fit_outcome=False, fit_treatment=False)` for the scalar target, as TMLE passes `fit_treatment=not natural_course`. The joint stack fits the treatment model too | as S9 |
| bound | `g_bounds`, as for arm keys | `(missingness_bound, nextafter(1, 0))`, the bound the shipped observation tilt uses (`targeting.py:2530-2545`; finding 14) | `g_bounds` |
| reduced regression | `_reduced_column` with `design = g_r`, `target = Y`, `fit_mask = I_r` | `_reduced_column` with `design = pi(A, W)`, `target = Y`, `fit_mask = Delta` | `_reduced_column` with `design = g_a`, `target = g*_r(a \| W) Y`, `fit_mask = I_{r,a}`, `task="regression"` |
| estimating equation | `P_n w (Qr_r/g*_r)(I_r - g*_r) = 0`, then `psi_r = P_n[w I_r Y/g*_r]/P_n w` | `P_n w (Qr_nc/pi*)(Delta - pi*) = 0`, then `psi_nc = P_n[w Delta Y/pi*]/P_n w` | per arm `P_n w (Qr'_{r,a}/g*_a)(I_{r,a} - g*_a) = 0`, then `psi_r = sum_a P_n[w I_{r,a} g*_r(a \| W) Y/g*_a]/P_n w` |
| influence curve | `(w/P_n w)(I_r Y/g*_r - psi_r - (Qr*_r/g*_r)(I_r - g*_r))`, minus sign as in 1.2 | `(w/P_n w)(Delta Y/pi* - psi_nc - (Qr*_nc/pi*)(Delta - pi*))` | `sum_a (w/P_n w)(I_{r,a} T_{r,a}/g*_a - psi'_{r,a} - (Qr'*_{r,a}/g*_a)(I_{r,a} - g*_a))`, the sum of the arm curves |
| targets | `ey_regime` and `ate_regime` through the shipped regime-axis assembly (`tmle.py`, `_reference_arm(data, regimes, ...)`). `ate_regime` is a difference, so no range rule applies | `ey_obs`. `par = ey_obs - ey0` and `paf` by linearity and the delta method on the stack (S10 x S2). The range rule applies to `paf` | as S9 |
| one-step form | `psi_os = psi_naive - P_n w D_g` at the initial `(g_r, Qr_r)`, as for arms | the same at `(pi, Qr_nc)` | the same per arm, summed |
| reuse of S1 | the S1 per-key loop, keyed by regime code | the S1 per-key loop with one key | the S1 per-arm loop, once per regime, with the target `T_k` |
| reuse of S3 | the composite mechanism and indicator, read at the regime arm, in sample only | the response model, the composite route's MAR identification and its bound. The key reads the response factor alone, without `g` | the composite mechanism and indicator per arm, in sample only |
| cross-fitting | complete data only. With any missing data, R17 | supported (S10 x S5), points only | as S9 |
| status (rev3.4, rev3.5 per fit) | a fit whose keys all have a known `g` on complete data (H2) takes `influence_curve`; any estimated key makes the fit `estimated_mechanism_plugin` | always `estimated_mechanism_plugin` | as S9 |
| refused here | continuous dose (R1), MSM over regimes (R3), `learned_rule=` (R2b), cross-fitted with any missing data (R17) | `treatment_delta=` (shipped gate), `intermediate=` (R4) | as S9, plus a classifier as the reduced learner (R19) |
| static check | a static set `[Static(0), Static(1)]` equals the arm fit bit for bit (`RegimeSet.is_static`), pinned in W14 | complete data has no S10 key. W15 pins the closed form bit for bit | a degenerate `Stochastic` equals the matching `Rule` fit bit for bit (W16) |

The step list is unchanged in kind: S9-S11 are indicator reductions, and S11 adds the chain rule
for a known weight and linearity. S9 x S3 and S11 x S3 (in sample), S9 x S5 and S11 x S5
(complete data), S10 x S5 and S10 x S2 are compositions of rows already in the plan. The (E) and
(S) disclosure of S5 covers every new key.

### 2.9 Support rows (rev3.7, RM42b; rev3.8)

Main labels each estimate `supported` or `experimental` (`_support.py:961`, `support_for`). An
AdaptiveIPTW estimate under the withheld `estimated_mechanism_plugin` is supported when a row
covers its key with the `point` kind. An H2 estimate under `influence_curve` needs `wald`, and its
band needs `band`. A shown status (`estimated_weight_plugin`, `few_cluster_plugin`), a missing
row or a group-A condition gives `experimental`. The rows go in `_support_rows.py` through
`point_row`, `rows_over` and `merge_rows`, with engine `("adaptive_iptw",)`.

A row covers a fit when every non-family axis is equal and the row's families include the fit's
(`SupportKey.is_covered_by`, `_support.py:323`). `classify_key` raises when two rows cover one fit,
and `test_no_two_point_rows_cover_the_same_fit` (`tests/unit/test_support_rows.py:88-95`) checks
it. Rev3.8 (M4): the rows below keep exactly one row per configuration. Each row expands over
`splitting` (and `form` where named) with `rows_over`, so a splitting with no cell has no row.

Key changes:

- `point_key` reads `_assessment_method` as the engine, so the key is `adaptive_iptw` with no
  change there. `point_key` gains the option `form` for this engine, and `default_options` (49)
  gains `"adaptive_iptw"` with `form="targeted"`.
- `reduced_outcome_learner` joins `OPTION_ALLOWLIST` (3205) with its cited file: the key carries no
  learner class, so it stays outside the key.
- `tests/studies/support_cases.py` gains a `RowCase` for each row and each evidence slug,
  including `adaptive-iptw-pairing` once the follow-up lands (3.6).

| row (proposed id) | evidence cells | key | kinds |
| --- | --- | --- | --- |
| `AI.known_arms.targeted` | `interval_calibration/known_arms`, `simultaneous_coverage/known_band` | P1 and P2 (Q29), binary, complete, cross-fitted, `known_mechanism`, `form="targeted"` | point, wald, band, derived |
| `AI.known_arms.one_step` | `interval_calibration/one_step_known_arms` | as above, `form="one_step"` | point, wald, derived (no band: no one-step band cell, rev3.8 minor 5) |
| `AI.known_regimes.targeted`, `.one_step` | `interval_calibration/known_regimes`, `/one_step_known_regimes` | P5 (static and rule) and P6 (stochastic), binary, complete, cross-fitted, `known_mechanism`, per `form` | point, wald |
| `AI.known_weighted`, `.known_clustered`, `.known_stratified` | `interval_calibration/known_weighted`, `/known_clustered`, `/known_stratified` | P1, fixed weights / clustered / strata, `known_mechanism`, `form="targeted"` | point, wald |
| `AI.points.cross_fit`, `.in_sample` | `bias/correct`, `/rate`, `root_n_points`; `bias/insample_correct` | P1, binary, complete, `form="targeted"` | point |
| `AI.points_three_arm` | `bias/three_arm`, `/rate_reduced` (if positive by item 2) | P1, three arms, cross-fitted | point |
| `AI.points_missing_outcome.cross_fit` (rev3.8: `merge_rows` of the binary cross-fitted composite row and the natural-course row) | `bias/composite_l1`, `bias/natural_course` | P1 and P4, binary, missing outcome, cross-fitted | point |
| `AI.points_missing_outcome.in_sample` | `bias/insample_composite_l1` | P1, binary, missing outcome, in sample | point |
| `AI.points_composite_three_arm.cross_fit`, `.in_sample` | `bias/composite_l3`, `/insample_composite_l3` | P1, three arms, missing outcome | point |
| `AI.points_weighted`, `.points_clustered`, `.points_stratified` | `bias/weighted`, `/clustered`, `/stratified` | P1, the WT/CL/ST axes | point |
| `AI.points_regime` | `bias/regime` | P5 and P6, complete, cross-fitted | point |
| `AI.points_regime_missing` | `bias/insample_regime_missing` | P5 and P6, missing outcome, in sample | point |
| `AI.points_missing_treatment.cross_fit` | `bias/missing_treatment_crossfit` | P1, missing outcome and treatment, cross-fitted | point |
| `AI.points_missing_treatment.in_sample` | `bias/insample_missing_treatment`, `/insample_regime_missing_treatment` | P1 and P5, missing outcome and treatment, in sample | point |

The merged missing-outcome row licenses a P1-only fit from `composite_l1`, a P4-only fit from the
`ey_obs` key of `natural_course` (bit-identical to the scalar fit, 3.4), and the joint fit from
`natural_course`. An in-sample natural-course fit has no cell, so P4 is absent from the in-sample
row and that fit is experimental.

Limits on every row (rev3.8, Q31):

- "The study's drtmle comparator runs are pending, so the evidence is Python property evidence
  only." (the `_support_rows.py:2544` form), until `adaptive-iptw-pairing` lands; the follow-up
  then adds that slug and drops the limit.
- The learners the row's cells used (GLM or saturated mechanism, fixed-basis `Qr`), and that
  `bias/flexible` is a reporting cell.
- A selecting `Qr` learner under `cross_fit=True` is outside conditions (E) and (S), and no cell ran
  the default super learner as the `Qr` learner.
- On each cross-fitted missing-data row (rev3.8, M3): the pooled reduced cross-fit term [B] of
  `dr-tmle/targeting.md` stays open, so the row licenses the point only.

The condition cells (VL1, VL0, `spread`) license nothing.

Experimental by design (no row covers them, and the docs say why):

| configuration | why |
| --- | --- |
| `form="one_step"` with an estimated mechanism | no bias cell reads the one-step estimate under an estimated mechanism |
| a known `g` with `delta=` | no cell; the key is estimated (not H2) |
| `treatment_covariates=` (study API `treatment_adjustment=`) | the shipped X76 group-A condition |
| declared-estimated weights with a known `g` | the shown `estimated_weight_plugin` status |
| few clusters | the shown `few_cluster_plugin` status |
| an in-sample natural-course fit | no in-sample CN cell |
| `rr`, `or` with an estimated mechanism | no bias cell reads them |

A unit test in `tests/unit/test_adaptive_iptw_support.py` asserts one supported and one
experimental fit per row family, and the experimental table row by row.

---

## 3. Evidence

### 3.1 Exact-law construction (finding 5)

`tests/unit/test_adaptive_iptw_exact.py` uses a discrete law with 8 support points of `W`.
`A` is binary, or has three arms. Choose a fixed `g~ != g_0` with two tied pairs of support
points. In each pair the points have the same `g~` value but **different `g_0` and different
`Q_0`**, so `Qr_{0,g~} != Qr~` and the C3 term is nonzero. Ties in `Q_0` alone would give zero.

The test runs the **shipped** code paths, not a test-side `Qr`. The `Qr` learner is saturated:
one indicator per distinct value of its design. The shipped solver runs with the population
probabilities as row weights on the support rows. The internal functions take `weights` (and now
so does the public API).

### 3.2 Exact tests and nonzero witnesses

Rev3.8 (M1): 3.3 defines W1 (d), W1b, W4 (b), W6 (a)-(b) and W10 weights (b), which compare with
test-side values, and the rewritten W11. The identities below stay as tests.

| id | test | nonzero by construction |
| --- | --- | --- |
| W1 population fixed point | iterate the shipped loop (2.3) on the weighted support until `|P_0 D_{Qr*/g*}(g*)| < 1e-13`. Assert the fixed-point identity `psi(g*) - psi_0 = P_0[(Qr_{0,g*} - Qr*)(g_0 - g*)/g*]` to 1e-12 | `eps != 0` at round 1 (asserted `> 1e-3`). The remainder is above a named floor of 1e-6 |
| W2 score solved | on a finite sample, `|P_n D_g(Qr, g*)|` is below the fit's tolerance after targeting, and above it at round 0 | the initial score is asserted `> 1e-3` |
| W3 curve sign | on law P with oracle `g_0` and the exact `Qr_0` on a 2e5-row draw: the curve's SD equals the closed form (arm 1 0.7623, arm 0 0.7472, tolerance 1e-2), and the plus-sign curve's SD (1.228, 2.140) lies outside it | the two curves differ by `2 D_g`, whose SD is above 0.5 |
| W4 one-step identity | at `(g~, Qr~)` on the support, with `Qr~` the saturated fit on `g~`: `P_0 D(g~) - P_0 D_{Qr~/g~}(g~) - psi_0 = P_0[(Qr_{0,g~} - Qr~)(g_0 - g~)/g~]` to 1e-12. On a sample, `psi_os = psi_naive - P_n D_g` holds exactly, and the curve has mean zero to 1e-12 | the remainder and `P_n D_g` are above their floors |
| W5 per-arm tilt | binary: after targeting, `max |g*_0 + g*_1 - 1| > 1e-6` | asserted |
| W6 composite | missing `Y` and `A`: the indicator is `Delta_A Delta 1{A = a}`, `Qr` fits only on those rows, and W1 holds with the composite mechanism, in sample and with two folds (rev3.3). W17 checks the two-fold composite independently | rows with `Delta = 0` and `A = a` exist and would change `Qr` |
| W7 known mechanism | X15's known array on law P: `eps != 0`, and the targeted SE (0.762) is below the known-`g` IPTW SE (0.901, arm 1) | asserted |
| W8 bound | `g_bounds` binds on a constructed row. The clip applies at every step, and `bound_active` counts it | asserted |
| W9 drtmle fixtures (rev3.7: ship pending, 3.6) | small fixtures printed from the pinned image: binary complete, three arms, and missing `Y` with missing `A` (in sample, `cvFolds = 1`). Each passes Python's fitted (composite) `g` to R as `gn`, because no API supplies known missingness probabilities. Each uses `glm_Qr = "qlogis(gn)"` with `family = binomial()`, `tolIC = 1e-10` and `maxIter = 100`. The fixtures pin `iptw_tmle`, `iptw_os`, `iptw` and the covariances: rtol 1e-6 in CI, bit-level only locally. A fourth fixture uses `cvFolds = 3` with the folds R draws inline (3.5), and a fifth uses a constant `gn` (D7). Rev3.1 (finding 4): three recode fixtures, one per paired rev3.1 key kind (the PD regime key `A' = 1{A = d(W)}`, the CN natural-course key `A' = Delta`, and the RM regime key `A' = Delta 1{A = d(W)}` in sample), each run exactly as 3.5 "Recode pairing" states. Rev3.4 (n6): one fixture per call kind of the 3.5 pairing table, adding the S11 gaussian call and the cross-fitted MA call (`cvFolds = 10`); each fixture states `family`. Each records the nuisance metric of 3.5 (max absolute difference of the initial `Qr`) and pins `iptw_tmle`, `iptw_os` and the covariance | the fixture's `iptw_tmle` differs from `iptw` by more than 1e-3 |
| W10 weights, clusters, strata | weights: W1 on the weight-tilted support. Clusters: the cluster-summed curve equals the row curve summed per cluster. Strata: each stratum's targeted estimate equals a fit on that stratum's subset, with the same `g` passed in. Rev3: one regime key and one natural-course key are added to each case (Q18) | the weights are non-constant, the clusters have unequal sizes, and the strata have different `eps` |
| W11 constant design (rev3.8) | a constant known `g`, a spy `Qr` learner: zero `fit` calls in sample and in each cross-fit training fold, `constant_design` records the key, and `Qr` equals the arm mean | the spy's count (a GLM on a constant design also returns the mean, `probe_m12.py`) |
| W12 range rule | a constructed sample with `psi_1 > 1`: `or` raises the `DataError` text after targeting, and `ate` alone fits | asserted |
| W13 treatment adjustment | a fit with `treatment_covariates=["W1"]` (rev3.8, nit 2) fits the mechanism on `W1` only, and the summary shows the pinned `ADAPTIVE_IPTW_LINE_TEMPLATE` line (rev3.7, A11), not the double-robust template | asserted |
| W14 regime (rev3, rev3.1) | the 3.1 support (8 points of `W`; 32 rows of `(W, A, Y)`), population probabilities as row weights, and a known rule `d` that sends four points to arm 1 and four to arm 0. Fixed learners return `g~ != g_0`, chosen so that two pairs of points tie in `g~_d` and differ in `g_{0,d}` and in `Q_0(d(W), W)`, with one pair split across `d = 0` and `d = 1`. Run the shipped loop through `interventions=[Rule(d, rule_kind="known")]` to the population fixed point. Assert (a) the round-0 mechanism the shipped loop reads equals the test's `g~_d` row by row (to 1e-15); (b) an **independent expected value**: the test iterates the population fixed point itself in numpy from its own `g~_d` and a saturated `Qr` (score below 1e-13), and the shipped `psi_d` and round-1 `eps_d` equal it to 1e-10 (rev3.1, finding 7); (c) the W1 identity for `g_d` to 1e-12 and `|P_0 D_{Qr*/g*}(g*_d)| < 1e-13`. Variants: a three-arm `d` that uses all three arms; the composite form on the W6 support (S9 x S3), **in sample only**; and the static set `[Static(0), Static(1)]`, which equals the arm fit bit for bit | `eps_d` at round 1 is asserted `> 1e-3`. The remainder is above the 1e-6 floor. The arm-split tie makes the `d = 0` block nonzero, so a mechanism read at the wrong arm fails (a) and (b) |
| W15 natural course (rev3, rev3.1) | the law C l1 support: 18 points `(W, A, Delta, Y)` (3 values of `W`, 2 of `A`, and `Delta = 0`, `(Delta, Y) = (1, 0)`, `(1, 1)`), with population probabilities as row weights (finding 13). Fixed learners return `pi~ != pi_0`, chosen so that two cell pairs tie in `pi~` and differ in `pi_0` and in `Q_0`, with one pair split across `A = 0` and `A = 1`. The pair `(W = 1, A = 0)`, `(W = 2, A = 1)` is excluded, because both have `Q_0 = 0.20`. Run the shipped loop with `estimands=["ey_obs"]` to the population fixed point. Assert (a) the round-0 mechanism equals `pi~` at the realized arm row by row; (b) the independent numpy fixed point from the test's own `pi~` and a saturated `Qr`: the shipped `psi_nc` and round-1 `eps_nc` equal it to 1e-10; (c) `psi_nc(pi*) - psi_0 = P_0[(Qr_{0,pi*} - Qr*)(pi_0 - pi*)/pi*]` to 1e-12, with `psi_0 = sum P_W g Q = 0.494`; (d) zero `fit` calls on a spy treatment learner. Variants: the joint `["ey_obs", "ey0", "par"]` stack, where (a)-(c) hold for the `ey_obs` key, the `ey_obs` key is bit-identical to the scalar fit's, and `par`'s curve equals the `ey_obs` curve minus the `ey0` curve to 1e-12; and complete data, where no S10 key exists and `ey_obs` equals the closed form (sample mean, curve `Y - P_n Y`) bit for bit (finding 10) | `eps_nc` at round 1 is asserted `> 1e-3`. The remainder is above the 1e-6 floor. The joint-stack covariance between `ey_obs` and `ey0` is asserted above 1e-6 |
| W16 stochastic regime (rev3.1) | the 3.1 support, binary `A`, with a known `Stochastic(s, density_kind="known")` whose `s(1 \| W)` is non-degenerate and differs across each tie pair. Fixed learners return `g~ != g_0` with the W1 tie pairs. Per arm key: (a) the round-0 mechanism equals `g~(a \| W)` row by row; (b) the test's own numpy fixed point per arm, with target `s(a \| W) Y` and a saturated `Qr'` by least squares: the shipped `psi_r = sum_a psi'_{r,a}` and each round-1 `eps_a` equal it to 1e-10; (c) the W1 identity per arm key with `Y'_a` in place of `Y`, to 1e-12. Variants: three arms; the composite form on the W6 support (S11 x S3), in sample only; a degenerate `Stochastic` (0/1 density) takes S9 and equals the `Rule` fit bit for bit; and a user `Intervention` declared known with a 0/1 density takes S9 (finding 11) | each `eps_a` at round 1 is asserted `> 1e-3`. `s` differs within each tie pair, so the target `s(a \| W) Y` and the target `Y` give `Qr'` values that differ by more than 1e-3 on the tied points |
| W17 cross-fitted missing treatment (rev3.3, rev3.4) | the realized exact frame `discrete_law_composite.TWO.frame()` (N = 2,048 rows, which is the law) with a fixed row split into two folds, chosen so that each fold holds every `(W, A, Delta_A, Delta)` cell (n7), and fitted saturated factor learners: `P(Delta_A = 1 \| W)` and `P(A = a \| Delta_A = 1, W)` on the `W` cells, `pi(a, W)` on the `(W, A)` cells (N5). The composite is the product, clipped by the shipped `composite_bounds` (stated, n7). Assert (a) the composite the shipped loop reads equals, row by row (1e-15), the clipped product of the three factor fits made on the other fold, computed by the test in numpy; (b) an independent expected value: the test runs the cross-fitted loop itself (out-of-fold composite, saturated `Qr` on the primary folds, pooled tilt), and the shipped `psi` and round-1 `eps` equal it to 1e-10; (c) the score is below the fit's tolerance; (d) every estimate takes `estimated_mechanism_plugin` | the two folds' factor fits differ by more than 1e-3 on some cell (asserted), so a composite built from full-sample fits fails (a) and (b). Round-1 `eps` is asserted `> 1e-3` |
| W18 status routing (rev3.4, rev3.5) | small fits, each asserting the fit's `inference_status` and, per estimate, that `std_error`, `ci` and `pvalue` return values (H2) or raise `CapabilityError` with the record's `reason` (non-inferential), and that `plugin_std_error` and `plugin_interval` return values in both cases: (a) complete data with X15's known `g`, an arm fit and an `[Static(0), Rule(d), Stochastic(s)]` regime fit: `influence_curve`; (b) the same data with an estimated `g`: `estimated_mechanism_plugin`, the three accessors raise, the plug-in fields present; (c) known `g` with `delta=`: `estimated_mechanism_plugin` (a known `g` times an estimated response is not H2); (d) complete data, estimated `g`, `["ey_obs", "ey0", "par"]`: the fit is `estimated_mechanism_plugin` and `ey_obs` raises too (B1), while an `["ey_obs"]`-only fit is `influence_curve`; (e) a non-inferential fit with `simultaneous=True` prints `NO_SIMULTANEOUS_BANDS` and builds no band; (f) an estimated `g` with weights declared estimated: `estimated_mechanism_plugin` (precedence); (g) `treatment_adjustment=["W1"]` with a known `g` on complete data: `estimated_mechanism_plugin` (m5); (h) known `g` with `delta=` and `["ey_obs"]`: `estimated_mechanism_plugin` (the S10 key); (i) known `g`, complete data, `weights_estimated=True`: `estimated_weight_plugin`, the interval shown under the experimental label (rev3.7, A2); (j) complete data, varying weights declared estimated, `["ey_obs"]` only: `influence_curve` (rev3.6) | both statuses occur in one module, so a constant status fails (a) or (b) |
| W19 validity identity (rev3.4) | a discrete law with four `W` points where `g_0` ties on two pairs and `Q_0` differs within each pair (so `Q_0 != Qr_0`), with population weights. For a fixed `g_n` that breaks the ties, assert WP302's term `P_0[(Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0]` equals `P_0[(Q_0 - Qr_0)(g_0 - g_n)/g_0]` to 1e-14 (the verifier's step 3), and that it is above 1e-3. For a `g_n` that is a function of `g_0`, assert it is below 1e-14. For `logit g_n = logit g_0 + delta h`, assert the term divided by `delta` tends to `-E[(Q_0 - Qr_0)(1 - g_0) h]` (linear, not quadratic, in `delta`). It pins the condition the status text states | the tie-breaking term is asserted above 1e-3 |

### 3.3 Mutation controls

Take a hash-verified backup first. Run one mutation process at a time in the worktree. Record each
result in `X21-progress.md`.

Rule (rev3.8, M1). A witness counts against a mutation only when it compares the shipped result
with an independent value the test computes itself, or with a count (spy-learner calls, clipped
rows). An identity that holds at any solved score, such as the W1 fixed-point identity, cannot see
which `Qr` or which mechanism produced the score, so it counts against no mutation. A saturated
`Qr` makes the refit a no-op, so a mutation of the refit needs a non-saturated `Qr`
(`/tmp/claude-0/x21/review-scratch/probe_m5.py`: diff 0 saturated, -1.0e-4 under a GLM). Each
row below names the gate witness that meets this rule; W9 (follow-up, 3.6) is an extra column.

New and changed witnesses (3.2):

- **W1 (d)**: the test iterates the population fixed point in numpy from its own `g~` and its
  own saturated `Qr~` on the design `g` (the tie pairs make `Qr` on `g` differ from `Qr` on `W`),
  and the shipped `psi` and round-1 `eps` equal it to 1e-10.
- **W1b** (new): a finite sample from law P (n = 500, fixed seed) with a GLM `Qr` (logistic on
  `logit g`). The test refits `Qr~` by its own IRLS after each step and iterates to a score below
  1e-12. The shipped converged `psi` equals it to 1e-7. The no-refit value differs by about 1e-4
  (`probe_m5.py`: -1.43e-4), which the test asserts above 1e-5 as the nonzero witness.
- **W4 (b)**: the test computes `psi_os` from its own `Qr~` fitted on the initial `g~`, and the
  shipped one-step equals it to 1e-10. The value at `g*` differs by more than 1e-4 (asserted).
- **W6 (a)**: the composite the shipped loop reads equals, row by row (1e-15), the test's numpy
  product `P(Delta_A = 1 | W) P(A = a | Delta_A = 1, W) pi(a, W)` of the declared factor fits;
  `P(Delta_A = 1 | W) < 1 - 1e-3` on some row (asserted). **W6 (b)**: the test-side fixed point,
  as W1 (d).
- **W10 weights (b)**: the test-side weighted fixed point, as W1 (d), on the weight-tilted
  support. Unweighted, it differs by more than 1e-3 (asserted).
- **W11** (rewritten): a spy `Qr` learner asserts zero `fit` calls on a constant design, in sample
  and in each cross-fit training fold, and `constant_design` records the key. `Qr` equals the arm
  mean.

| id | mutation | gate witness (rule above) | follow-up |
| --- | --- | --- | --- |
| M1 | drop the targeting (`eps = 0`) | W2 (score above tolerance), W1 (d) | W9 `iptw_tmle` |
| M2 | flip the sign of `D_g` in the curve | W3 (SD against the closed form) | W9 cov |
| M3 | fit `Qr` on every row, not only where `I_k = 1` | W1 (d), W6 (b), W1b | W9 |
| M4 | one shared tilt of `g1` at two arms | W5 (`g*_0 + g*_1 != 1`) | W9 |
| M5 | keep the initial `Qr` (no refit after each step) | W1b | W9 |
| M6 | evaluate the one-step form at `g*` | W4 (b) | W9 `iptw_os` |
| M7 (rev3.8, redefined) | drop the `P(Delta_A = 1 \| W)` factor from the composite mechanism. The rev3.7 form (drop `Delta_A` from the indicator) is an equivalent mutant: an unrecorded `A` is NaN, so `1{A = a}` is already 0 there (`probe_m7.py`) | W6 (a) and (b), W17 (a) | W9 missing data |
| M8 | no clip after the fluctuation | W8 (the clipped value on the bound row and the `bound_active` count) | none |
| M9 | regress `Qr` on the support point (`W`) instead of on `g` | W1 (d), W4 (b), W1b | none |
| M10 | drop the weights from the fluctuation | W10 weights (b) | none |
| M11 | one tilt over all strata | W10 strata (each stratum equals its subset fit, which has one stratum and so one tilt under either code) | none |
| M12 | skip the constant-design branch | W11 (the spy's fit count) | W9 constant `gn` |
| M13 | drop the regime tilt | W14 (b) | none |
| M14 | drop the natural-course tilt | W15 (b) | none |
| M15 | read the regime mechanism at arm 1 on every row | W14 (a), (b) | none |
| M16 | divide the natural-course key by the arm composite | W15 joint (a), (b) | none |
| M17 | drop the stochastic-regime tilt | W16 (b) | none |
| M18 | regress `Qr'` on `Y` in place of `s(a \| W) Y` | W16 (b) | none |
| M19 | full-sample factor fits in the cross-fitted composite | W17 (a), (b) | none |
| M20 | give every key `influence_curve` | W18 (b), (c), (d) | none |
| M21 | treat a known `g` times an estimated response as H2 | W18 (c) | none |

The rev3.6 table cited the W14 (c), W15 (c) and W16 (c) identities and the W1 identity as
must-fail witnesses. Under the rule those identities stay as tests but count against no mutation.
M13, M14, M17, M20 and M21 are unit-level proofs on the witnesses. The study cells do not run
mutated code. Their `targeting_necessity` pairs (3.5) measure the same failure on the untargeted
estimate, which every fit publishes.

### 3.4 Refusal, keyword and surface tests

- `tests/unit/test_adaptive_iptw_refusals.py`: R1, R2b, R3, R4, R8-R13, R16, R17, R19, R20 and the
  range rule (n9: the ids are listed, because R2, R5-R7 and R18 are deleted), each with its message
  and type, and zero spy-learner fits for the pre-fit ones. It also asserts: a deterministic
  regime on a continuous dose meets R1; the natural course with `treatment_delta=` meets the
  shipped gate; a known mechanism with `treatment_delta=` meets **R20**, the shipped
  `KNOWN_TREATMENT_DELTA_REFUSAL` (rev3.7), in every known-mechanism form (N6 d); a cross-fitted regime with a missing outcome or
  a missing treatment meets R17; an in-sample and a cross-fitted arm fit with `treatment_delta=`
  each fit; the deterministic regime, the known stochastic regime and the natural course each
  fit; and the route edge cases of finding 11 (a degenerate `Stochastic` and a user
  `Intervention` declared known with a 0/1 density each take S9). Tests pin `"adaptive_iptw"` in
  the method tuple of `missing_treatment_refusal`, its exemption from the `cross_fit` branch, the
  method-aware preamble (n2), and that TMLE and DRTMLE still meet the shipped `cross_fit` and
  known-mechanism branches with their text bit-identical. One test per row of the keyword
  inventory (2.1) asserts "applies" by fitting, or the named refusal.
- Rev3.7: each refusal test also asserts the record's code (2.6), and
  `tests/unit/test_adaptive_iptw_support.py` covers 2.9.
- `tests/unit/test_adaptive_iptw_status.py` (rev3.4): W18 and W19, and the registry test
  `test_inference_status_registry.py` gains the new member and record.
- `tests/unit/test_adaptive_iptw_surface.py`: build a small binary fit with a known `g`, the same
  with an estimated `g`, a three-arm composite fit, a regime fit, a stochastic-regime fit, a
  natural-course fit, and an in-sample and a cross-fitted missing-treatment fit. Call every public
  method of the result, `result.diagnostics`, `result.sensitivity` and `assess()` with minimal
  arguments. Assert a value, or `CapabilityError` with the table text or the status `reason`.
  Never `AttributeError`, `RuntimeError`, `ValueError` or `NotImplementedError`. Also assert that
  `capabilities()` agrees with the calls in both directions.
- `KINDS` (`tests/unit/_capability_sweep_support.py`; finding 15 and n4): AdaptiveIPTW kinds for
  arm with a known `g`, arm with an estimated `g`, deterministic regime, stochastic regime, natural
  course, a composite with a missing outcome, a missing treatment in sample, a missing treatment
  cross-fitted, and a regime with missing outcomes, so `test_capability_row_sweep.py` covers
  them, as `docs/architecture-invariants.md` requires.
- `tests/unit/test_adaptive_iptw_api.py`: `AdaptiveIPTWMethod` round-trips through the study API.
  `available_methods` agrees with the fit for every capability cell, on the arm axis, the regime
  axis and for `ey_obs` beside `delta=`. `extra["adaptive_iptw"]` pickles. The default estimands
  are the mean-group defaults on the arm axis and `("ey_regime", "ate_regime")` on the regime
  axis (finding 3). A cross-fitted continuous outcome fits without `q_bounds`.
- Unit pins: the per-key binary solver is bit-identical to `solve_armwise_bounded_mechanism` for
  complete-data arm keys, over the cases and fields of 2.3 (finding 14); the `ey_obs` key is
  bit-identical between the scalar fit and the joint `["ey_obs", "ey0", "par", "paf"]` fit on one
  sample (finding 5); W10 gains one regime key and one natural-course key.
- `test_registry.py` needs no new target row. Add an `evidence.md` "Estimator variants" row. It
  names the instruments above and these blind spots (rev3.4, N6 f):
  - intervals ship only under H2, so interval evidence exists only for known-`g` cells (PD, WT,
    CL, ST); every estimated-mechanism cell measures bias only;
  - law P and the finite laws CN, RM, MA and WT are H1 laws (`Q_0` is a function of `g_0`), where
    the validity term vanishes for any learner; laws M, CL, PD and VL1 have `Q_0 != Qr_0`, and VL1
    with the level-set-breaking learner is the cell that shows the condition failing;
  - PD's scaled-logit perturbation preserves the level sets of `g_0` at the population level, so
    it cannot exercise a level-set-breaking failure; VL1 does (N2 iv);
  - regime and natural-course keys under `weights=`, `id=` or `strata=` are "witness-covered, no
    dedicated cell" (Q18, W10);
  - a cross-fitted regime with missing data is refused (R17), so it has no cell;
  - RM's S11 key has no necessity row (n8): S11 necessity rests on PD.

### 3.5 Registered study `adaptive-iptw`

Rev3.7, rev3.8 (M2): 3.6 splits this section. The Python cells are the gate study
`adaptive-iptw`. The R phases, the pairing tables, the nuisance gate and the paired-equivalence
row belong to the separate study `adaptive-iptw-pairing`, which has its own scenarios and seeds.

Modules: `tests/studies/canonical_adaptive_iptw.py` (the runner),
`tests/studies/adaptive_iptw_properties.py`, and `tests/canonical/adaptive_iptw/` (`draw_folds.R`,
`run_study.R`, `print_fixtures.R`, `regenerate.py`, `README.md`). The study reuses the image
`cleverly-drtmle-reference:538a3a2` from `tests/canonical/drtmle/Dockerfile` without change. It
records the new runner hashes in `reference_sha256` (rev3.8: in the pairing study, filled at
its declaration; the gate study is pending, so its `reference_sha256` stays empty). It has its own
`StudyRecord` and its own seed. It imports the laws, not another study's samplers. The policy is
`reporting`, declared in the record before the run.

**Cross-fit pairing (finding 2; the orchestrator's honesty requirement; rev3.7: follow-up only).** `adaptive_iptw` draws
its folds inline with `split(sample(seq_len(n)), rep(1:cvFolds, length = n))`
(`adaptive_iptw.R:129`). It never calls `make_validRows`, so the DR-TMLE runner's patch does not
reach it. X21 does not patch the package. Instead, **R draws the folds, and Python uses them**:

1. Phase 0 (R, `draw_folds.R`): for each paired cross-fitted replicate, set `RNGkind` to the R
   4.5.2 defaults, call `set.seed(r_seed)`, evaluate exactly that expression, and write the fold
   vector. `r_seed` comes from `stream_seed(record, "r-folds", replicate)`.
2. Phase 1 (Python): fit `g` and `AdaptiveIPTW` with those folds (the `FixedFoldDRTMLE` pattern,
   `canonical_drtmle.py:219`), and write `gn` (out of fold).
3. Phase 2 (R, `run_study.R`):
   - Assert that the redrawn vector under `set.seed(r_seed)` equals the supplied one.
   - Call `set.seed(r_seed)` again, then `adaptive_iptw(..., gn = ..., cvFolds = K)` at once.
     With `gn` supplied, nothing consumes the generator before line 129. `match.call`,
     `length(Y)` and the lazy defaults draw nothing.
   - Independent check on every replicate: rebuild the initial cross-fitted `Qr` by hand. Fit one
     `glm` per fold and arm on the supplied folds, and compare with `fit$iptw_os_nuisance$Qrn` to
     1e-10. A mismatch stops the run. This proves that the inline draw equals the supplied folds.
   - With `gn` supplied, R cross-fits only `Qr`. The page states this.

The in-sample cells pair at `cvFolds = 1`. The fold law (a uniformly random balanced partition)
is the same as `random_partition`'s, and the page states that the paired cells and the PD
calibration cells draw their folds from R.

**Pairing rule (rev3.4).** Point estimates pair with `drtmle::adaptive_iptw` for every key the D2a
gate admits. Standard errors, covariances and intervals pair only for H2 keys, where the runner
passes the **known** `g` to R as `gn=`. For an estimated key, drtmle's `cov.t` is the same
Theorem 1 curve, so pairing it would prove nothing (verification, section 1); the runner still
records the drtmle SE as a diagnostic beside cleverly's `plugin_std_error`, and no verdict
reads it.

**Recode pairing (rev3.1, Q15; rev3.4).** S9 and S10 are Theorem 1 on a recoded binary
treatment, so `drtmle::adaptive_iptw` estimates the same quantity when it is given that
treatment. drtmle's mean is `mean(1{A' = a_0} Y/gn)` with indicator-only bookkeeping
(`adaptive_iptw.R:161-168`), and its tilt and curves are the X21 formulas with `A'` in place of
`I_k`. With `gn` supplied, drtmle fits no mechanism, so the only nuisance it fits is the initial
`Qr`, by `stats::glm(..., family = family)` at the default `glm.control` (`estimate.R:1160-1180`).
Every row states `family` explicitly (n6), because drtmle's default becomes `gaussian()` whenever
`Y` holds `NA` (`adaptive_iptw.R:109`).

| key | R call | `family` | pairs |
| --- | --- | --- | --- |
| PD known arms (H2, cross-fitted) | the original `A`, `a_0 = c(0, 1)`, `gn` = the known `g`, `cvFolds = 10` with the phase-0 R folds | `binomial()` | point, SE, covariance |
| PD known regime `d` (H2) | `A' = 1{A = d(W)}`, `a_0 = 1`, `gn = g_d` from the known `g`, the same folds | `binomial()` | point, SE |
| PD known `never` (H2) | the original `A`, `a_0 = 0`, `gn = g(0 \| W)` known, the same folds (two overlapping indicators cannot share one `A`) | `binomial()` | point, SE |
| PD known S11 arm keys (H2) | one call per arm `a`: the original `A`, `a_0 = a`, `Y' = g*(a \| W) Y`, `gn = g(a \| W)` known, `glm_Qr` the declared cubic least-squares formula | `gaussian()` | point, SE (the runner sums the rebuilt arm curves for `ey_regime[s]` and `ate_regime[s]`) |
| ST known (H2), per stratum | the rev2 per-stratum subset call, `gn` known | `binomial()` | point, SE |
| PD estimated keys (`rate_scaled`): `d`, `never`, S11 arms | as the three PD known rows, with Python's out-of-fold `g` as `gn` | as above | point only |
| CN `ey_obs` (S10, cross-fitted) | `A' = Delta`, `W' = (A, W)`, `Y` with `NA` where `Delta = 0`, `a_0 = 1`, `gn = pi` (out of fold), `cvFolds = 10` with the phase-0 R folds. `DeltaY` defaults to `!is.na(Y) = Delta`, so the indicator is `Delta`, and with `gn` supplied no response model is fitted | `binomial()` | point only |
| CN `ey0` (S3, cross-fitted) | the standard composite call: `A`, `Y` with `NA`, `a_0 = 0`, `gn` = Python's composite `g(0 \| W) pi(0, W)` | `binomial()` | point only |
| RM `d` (S9 x S3, in sample) | `A' = 1{A = d(W)}`, `Y` with `NA` where `Delta = 0`, `a_0 = 1`, `gn` = Python's composite `g_d pi(d(W), W)`, `cvFolds = 1` | `binomial()` | point only |
| RM S11 arm keys (in sample) | one call per arm, `Y' = g*(a \| W) Y` with `NA` where `Delta = 0`, `gn` = the arm composite, `glm_Qr` the declared quadratic least-squares formula | `gaussian()` | point only |
| MA arms (S3 with missing `A`), in sample and cross-fitted | the standard composite call: `A` with `NA` where `Delta_A = 0`, `Y` with `NA`, `a_0 = c(0, 1)`, `gn` = Python's composite (out of fold when cross-fitted), `cvFolds = 1`, or `cvFolds = 10` with the phase-0 R folds | `binomial()` | point only |
| MA regime `d` (n5, in sample) | `A' = 1{A = d(W)}` (`NA` where `Delta_A = 0`), `Y` with `NA`, `a_0 = 1`, `gn` = Python's composite at the regime arm, `cvFolds = 1` | `binomial()` | point only |
| P, M, C (rev2 paired cells) | as rev2, with Python's `g` | `binomial()` | point only |
| VL1, VL0 | none: no paired verdict is needed for the condition cells | n/a | n/a |

Every call passes `glm_Qr` as the declared basis formula of its law (laws table), with
`tolIC = 1e-8` and `maxIter = 100` (D3). drtmle returns covariances, not curves. So the runner
rebuilds each key's curve from `iptw_tmle_nuisance` (`gn` star and `QrnStar`) and
`iptw_os_nuisance`, and it computes the SEs of `ate_regime`, `par` and `paf` from the stacked
rebuilt curves. The page declares those SEs a runner computation, not drtmle output. The runner
asserts that each rebuilt single-key variance equals drtmle's `cov` to 1e-10 before it uses the
curves.

Nuisance gate (the orchestrator's 1e-8 rule). The metric is the maximum absolute difference
between Python's initial out-of-fold `Qr` and `iptw_os_nuisance$Qrn`, on the same rows and folds.
The threshold is 1e-8, fixed now, before D3. It runs in the C2 fixtures (W9, one per call kind of
the table, n6) and in the pre-declaration R probe D2a, on the D2 smoke draws (20 per paired cell).
A key whose maximum exceeds 1e-8 in either place is not paired, and the declaration commit records
which keys are paired and why any key is not, before D3. Rev3.4 (n6): D4 records the metric on
every paired replicate. A replicate above 1e-8 in D4 is excluded from the paired verdict and
counted in `fit-exits.csv`. If more than 1% of a cell's replicates are excluded, the paired cell
is red and gets an owner row. The rule is declared before D3.

Laws:

| id | law | `Q_0 = Qr_0` (H1)? | mechanism learners | `Qr` learner (both implementations) |
| --- | --- | --- | --- | --- |
| P | Benkeser et al. (2017) paper law (`canonical_drtmle` law: `W1 ~ U(-2, 2)`, `W2 ~ Bern(0.5)`, `logit g = -W1 + 2 W1 W2`, `logit Q = 0.2 A - W1 + 2 W1 W2`). Truth from the existing quadrature `truth()` | **yes** for both arms | `correct`: logistic GLM with W1:W2. `rate`: the same plus `2 n^(-1/3) (1 + W2)` on the logit. `wrong`: main-terms GLM (control). `flexible`: `HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_leaf_nodes=8, min_samples_leaf=40, early_stopping=False, l2_regularization=0.0)`, `gn` clipped to `[0.01, 0.99]` | logistic GLM on `logit(g)`, exact on this law |
| M | `multi_arm_common.law()` | **no** (rev3.4 audit: `g_a` is a scalar function of `(w0, w1)`, and `Q` loads on `(w0, w1, w2)` in other directions; `_x21_rev34_lawm_probe.log`: Theorem 1 SD / true SD 1.033, 1.005, 1.007 under the correct GLM) | `correct`: `LogisticRegression(C=1e6)` multinomial. `rate` (rev3.9, B1): each arm probability shrunk to uniform, `(1 - e) p + e / K` with `e = 2 n^(-1/3)`, a function of the true `g_a` alone, so the level sets survive | logistic GLM on `logit(g)`, `logit(g)^2`, `logit(g)^3` |
| C | `mar_arm_indexed_laws` l1 (binary) and l3 (three arms), both with a missing `Y` only (finding 18) | yes (finite support, composite injective; asserted) | the laws' oracle mechanisms, declared as estimated (no API supplies a known response), so the status is non-inferential | the cubic basis; on at most 4 points per arm it may be exact, and the design test says so |
| WT | `weighted_point_common`, fixed known weights | yes (`G = (0.30, 0.60, 0.40)` injective) | `known`: X15's known `G` (H2). `estimated`: its correct GLM | the cubic basis |
| CL | `clustered_unequal_laws`, unequal sizes, about 200 clusters | **no** (`g = expit(0.3 w1 + 0.6 w2)`; `Q` loads on `w1`, `w2`, `w3` and size) | `known`: X15's known `g` (H2). `estimated`: its correct GLM | the cubic basis |
| ST | `stratified_law`, its declared strata | yes within each stratum (`g` monotone in scalar `w`) | `known` (H2) and `estimated` (correct GLM) | logistic GLM on `logit(g)` per stratum |
| PD | law P's covariates and mechanism with the effect-modified outcome `logit Q(a, W) = -W1 + 2 W1 W2 + a (0.2 + W1)`. Regimes `[Static(0) "never", Rule d(W) = 1{W1 > 0}, Stochastic s(1 \| W) = expit(W1)]`, and an arm fit. Truths by quadrature: `E Y(0) = 0.500000`, `E Y(1) = 0.536965`, `E Y(d) = 0.601005`, `E Y(s) = 0.562007` (review Part A) | **no** for arm 1, `d` and `s`; yes for arm 0 | `known`: X15's known `g` (H2; the calibration cells). `rate_scaled`: the correct GLM with `logit g1_n = (1 + 2 n^(-1/3)) logit g1` (estimated; bias cells) | the cubic basis on `logit(g_k)`, logistic for indicator keys and least squares for S11 keys |
| CN | law C l1, joint `ey_obs`, `ey0`, `par`, `paf`. Truths (exact): 0.494, 0.380, 0.114, 0.230769 | yes (`pi` injective over six cells; `ey0` composite over three) | `rate_response`: a saturated logistic on the six `(W, A)` cells plus `2 n^(-1/3) (1 + A)` on the logit of `pi`; treatment: a saturated logistic on the three `W` cells | degree 5 in `logit(pi)` for `ey_obs`, degree 2 for `ey0`, unpenalized logistic; R gets the same `glm_Qr` |
| RM | law C l1, `d(W) = 1{W != 0}` (S9 x S3) and `s(1 \| W) = (0.2, 0.8, 0.8)` (S11 x S3), in sample. Truths (exact): 0.390, 0.428, `ate_regime[s]` 0.038 | yes (three distinct composites per key) | treatment: saturated `W`-cell logistic plus `2 n^(-1/3) (2 d(W) - 1)` on the logit of `g_1`; response: saturated `(W, A)`-cell logistic | degree 2 in `logit` of the composite, logistic for `d`, least squares for S11 |
| MA | `discrete_law_composite.TWO` (binary; missing `Y` and `A`; `pi_A` depends on `A`). Arm fit (`ey0`, `ey1`, `ate`) in sample and cross-fitted, and an in-sample regime fit with the known rule `d(W) = 1{W != 0}` on its three `W` cells (n5). Truths: `TWO.truth(name)` for arms; `sum_w P_W(w) Q(d(w), w)` from `TWO`'s tables for the regime | yes (verification step 5: composites arm 0 0.234, 0.094, 0.063; arm 1 0.211, 0.141, 0.125; the regime composite is asserted injective) | in sample: the oracle factor learners of the `drtmle_composite` study (A1 names them). Cross-fitted: saturated logistic fits of `P(Delta_A = 1 \| W)` and `P(A = a \| Delta_A = 1, W)` on the `W` cells and of `pi(a, W)` on the **`(W, A)` cells** (N5) | degree 2 in `logit` of each composite (saturated) |
| VL1 (rev3.4) | the verifier's law L1 (`_x21_validity_sim.py`): `W1, W2 ~ N(0, 1)` iid, `g_0 = expit(0.6 W1 + 0.3 W2)`, `Q(1, W) = expit(-0.2 - 1.0 W1 + 2.0 W2)`, binary `A` and `Y`. Truth `E Y(1)` by Gauss-Hermite quadrature, in the runner module | **no** (`L2(Q - Qr) = 0.329`) | `glm`: correct logistic GLM on `(1, W1, W2)`. `lsb`: the same plus `n^(-1/3) W2` on the logit (level-set breaking) | logistic GLM on `logit(g)`, `logit(g)^2`, `logit(g)^3` (the verifier's basis) |
| VL0 (rev3.4) | the verifier's law L0: as VL1 with `Q(1, W) = expit(0.1 + 1.5 (0.6 W1 + 0.3 W2))` | **yes** | `lsb` | as VL1 |

Cells. Every fit publishes both forms and the untargeted estimate. The property families reuse
the shipped verdict functions and the shipped `Margins()` defaults unless a row says otherwise.
Every cell is cross-fitted (`cross_fit=True`, `n_folds=10`; 5 on M) unless its name starts with
`insample_`. Rev3.4: **calibration** cells exist only for H2 keys. Every estimated-mechanism cell
reads **bias** only (`bias_equivalent`, the shipped rule: the 99% interval of the standardized
bias inside `[-0.25, 0.25]`), against the truth. `R_CAL`, `R_BIAS`, `R_LADDER`, `R_VL` and each `N_` are set
by the design test (items 4 and 1) before D3. Planning values: `R_CAL = 2,000`, `R_BIAS = 400`,
`R_LADDER = 400`, `R_VL = 1,200`.

| family / cell | role | law, learner, n, R | rule |
| --- | --- | --- | --- |
| `interval_calibration/known_arms` and `/one_step_known_arms` | positive | PD `known`, arm fit (`ey0`, `ey1`, `ate`; rev3.8 Q29: plus `rr` and `or` read on the same draws, zero extra fits, covered by design item 4), n = 2,000, `R_CAL` | shipped bands (SE ratio [0.93, 1.07], coverage [0.92, 0.98]). The H2 case with `Q_0 != Qr_0` (arm 1): the interval is valid because the validity term is identically 0 |
| `interval_calibration/known_regimes` and `/one_step_known_regimes` | positive | PD `known`, regime fit on the same draws: `ey_regime[never, d, s]`, `ate_regime[d, s]` | the same bands. Covers S9 and S11 intervals |
| `simultaneous_coverage/known_band` | positive | the `known_arms` draws | the shipped simultaneous-band rule over `ey0`, `ey1`, `ate` |
| `interval_calibration/known_weighted`, `/known_clustered`, `/known_stratified` | positive | WT, CL, ST `known`, `R_CAL` each | the same bands. S6-S8 intervals (H2) |
| `bias/correct`, `bias/rate`, `bias/insample_correct` | positive | P `correct`, `rate` (n = 3,000), in-sample `correct`, `R_BIAS` | `bias_equivalent` for `ey0`, `ey1`, `ate` (points; law P is H1) |
| `bias/wrong_mechanism` | control | P `wrong`, `R_BIAS` | must fail `bias_equivalent` (probe: about 10 SD) |
| `bias/flexible` | reporting, **pre-routed** | P `flexible`, `R_BIAS` | `bias_equivalent`. Declared reading (rev3.4, replaces the rev2 rate reading per N2): "law P is H1, so the validity term vanishes for this learner; the gradient-boosting learner's rate is not shown, so a red cell reads as the first or third C3 term" |
| `root_n_points` (`n_500`, `n_1500`, `n_4500`; rev3.5, X3; rev3.6, N4) | positive per size by item 2's role rule | P `rate`, `R_LADDER` per size | a study-local points-only family, bias-gated in `test_method_evidence.py`: `bias_equivalent` per size, and the shipped `fitted_rate_row` on `statistic="spread"`, published as `property_name="root_n_rate"`, cell `empirical_sd`, with the shipped `_rate_row` lambda, so the description key `("root_n_rate", "empirical_sd")` applies. No `reported_se` row and no coverage or SE-ratio read. The new family name avoids the shipped `property_role` rule that makes the smallest `root_n_and_efficiency` rung a control. Item 4 covers the slope row (P(pass) about 1 at R = 400) |
| `targeting_necessity` (`ey0`, `ey1`, `ate`) | positive and control | the `bias/rate` draws, paired by replicate | `necessity_verdicts` with the declared displacement threshold of 1.0 |
| `bias/three_arm`, `bias/rate_reduced` | positive (rev3.9: `rate_reduced` is level-set preserving, `b` below 1e-3, `R_BIAS`) | M `correct`, M `rate`, n = 2,000, `R_BIAS` | `bias_equivalent` |
| `bias/composite_l1`, `/composite_l3`, `/insample_composite_l1`, `/insample_composite_l3` | positive | C, `R_BIAS` | `bias_equivalent` |
| `bias/weighted`, `/clustered`, `/stratified` | positive | WT, CL, ST `estimated`, on the first `R_BIAS` draws of the known cells | `bias_equivalent` |
| `bias/regime` (with `targeting_necessity` rows for `d` and `s`) | positive | PD `rate_scaled`, regime fit, n = 2,000, `R_BIAS` | `bias_equivalent` for `ey_regime[never, d, s]` and `ate_regime[d, s]` |
| `bias/natural_course` (with a necessity row for `ey_obs`) | positive | CN, n = 2,000, `R_BIAS` | `bias_equivalent` for `ey_obs`, `ey0`, `par`, `paf` (S10 x S2) |
| `bias/insample_regime_missing` (with a necessity row for `d`) | positive | RM, n = 3,000, `R_BIAS` | `bias_equivalent` for `ey_regime[d, s]`, `ate_regime[s]` |
| `bias/insample_missing_treatment` and `bias/insample_regime_missing_treatment` (n5) | positive | MA in sample, arm and regime fits on the same draws, n = 2,000, `R_BIAS` | `bias_equivalent` |
| `bias/missing_treatment_crossfit` | positive | MA cross-fitted, n = `N_MA_CF` (planning 7,000; N5, m3, rev3.6 N5), `R_BIAS` | `bias_equivalent` |
| `bias/level_set_breaking` (rev3.4, the condition cell) | control | VL1 `lsb`, n = 2,000, `R_VL` | must **fail** `bias_equivalent`. Predicted `b` (item 2) -0.697 at n = 2,000 (review probe, full fixed point; first-order cross-check -0.735; verifier simulated -0.608 at 1,000). Disclosure: `lsb` is a synthetic learner with an adversarial direction (`Q` loads +2.0 on W2, `g` +0.3), so the cell shows that the condition can fail, not the size of a failure under a real learner |
| `bias/level_set_breaking_h1` (rev3.4) | positive | VL0 `lsb`, n = 2,000, `R_BIAS` | must pass `bias_equivalent`. Predicted `b` +0.045 (review probe; P(pass) about 0.93 at R = 400) |
| `spread/parametric_q_ne_qr` (rev3.4, rev3.5) | reporting, **pre-routed** | VL1 `glm`, the `bias/level_set_breaking` draws, `R_VL` | reports `plugin_std_error` over the empirical SD, with its 99% interval (predicted about 1.09 at n = 2,000 from the verifier's 1.084 at 1,000 and 1.093 at 4,000; 1.1145 asymptotically) and the coverage of `plugin_interval` (verifier: 0.96 to 0.97). Rev3.6 (N4): `spread` is a diagnostic family in `test_method_evidence.py` (role `diagnostic`, `passed` true, a coverage interval on every row); its `bias_equivalent` companion is `bias/parametric_q_ne_qr`, positive, in the bias-gated family, on the same draws. Declared reading: "the Theorem 1 curve is conservative under a fitted parametric mechanism when `Q_0 != Qr_0` (the projection of 1.2); this is why AdaptiveIPTW withholds the interval". No interval is published from it |
| paired equivalence (rev3.7: follow-up, 3.6) | n/a | the keys of the pairing table, on the pairing study's own scenarios (rev3.8: no gate draw is reused; R per 3.6) | the shipped paired-difference rule (`paired_difference_margin_sd` 0.15) on the `iptw_tmle` and `iptw_os` estimates, and on the SEs for H2 keys only |

Rev3.5 (X3), corrected in rev3.6 (N1): replicate rows keep the shared
`schema.REPLICATE_COLUMNS` (`std_error`, `ci_lower`, `ci_upper`, `covered`). On a non-inferential
status `reported_inference` fills them from `plugin_std_error` and `plugin_interval`, so they
hold the plug-in diagnostic, as the selector rows do; the row schema does not move. The evidence
page states this for every estimated-mechanism row. No verdict outside
`spread/parametric_q_ne_qr` reads `std_error`, `covered`, or the summary's coverage and SE-ratio
columns.

Framework roles (rev3.6, N4). `bias` and `root_n_points` join `BIAS_GATED_PROPERTIES` and
`spread` joins `DIAGNOSTIC_PROPERTIES` in `tests/unit/test_method_evidence.py`. Item 2's
"reporting" role maps to a positive row whose red is pre-routed to reporting before D3, with
the reading recorded in the declaration. Every new family and cell gets a `descriptions.py`
entry.

Necessity rows (n8): one per new key kind with a passing design item 1 (`d` and `s` on PD,
`ey_obs` on CN, `d` on RM), plus the rev2 arm rows on P `rate`. Arm keys on other laws are
covered by the rev2 rows. RM's S11 key has no row (design item 1 fails), and the scope text says
so.

**Pre-declared routing (Q5, rev3.4).** Only `bias/flexible` and `spread/parametric_q_ne_qr` may
be read as reporting without a new diagnostic, with the readings above. Every other red cell,
calibration or bias, gets an owner row and a diagnostic reading **after** the run under the
"Red-cell owners" rules. No budget, margin, law, learner or size changes after a verdict. The
rev2 one-step rate pre-routes are withdrawn, because those cells no longer exist.

Design test `tests/unit/test_adaptive_iptw_study_design.py` (before the declaration commit; it
does not fit):

1. **Necessity power**, for each necessity row: the untargeted displacement `sqrt(n) bias_n / sd`
   (exact first-order bias under the declared perturbation, `sd` the estimator's true SD at the
   learner's limit). A necessity row sits on its cell's draws, so its R is the cell's R; assert
   `P(displacement >= 1.0) >= 0.95` at that R, and raise that cell's R if it fails. Probe values:
   PD `d` 2.08 and `s` 1.98 (n = 2,000), CN `ey_obs` 3.31, RM `d` 1.11 (n = 3,000), P arms 3.1 to
   4.2 (n = 3,000).
2. **Predicted bias and role** (rev3.5, X4), for **every** cell or row that reads
   `bias_equivalent`: the bias cells, the positive arms of the necessity rows (including P
   `rate`), each `root_n_points` size, and the spread cell's companion. `b` is the targeted
   estimator's population fixed point at the declared learner's limit and n, minus the truth,
   divided by the estimator's **true** SD at that limit (on an H1 law it equals the Theorem 1 SD;
   on VL1 it is the projected SD, 0.6722). The first-order term `-P_0[(Q_0 - Qr_0)(g_n - g_0)/g_0]`
   is a cross-check only and is not added (the rev3.4 text double-counted). Declared role rule:
   `|b| <= 0.05` positive; `|b| >= 0.5` control (must fail); otherwise (rev3.9, M1) positive only
   when some declared `R` of at most 1,600 passes it with probability 0.90 and `|b(4n)| < |b(n)|`
   (a second-order remainder), else reporting, pre-routed in code (`DESIGN_ROUTED`).
   A necessity row whose positive arm is routed to reporting keeps its control arm (the
   untargeted displacement) as a verdict, and reports its positive arm. Probe values: PD keys at
   most 0.006 (review Part B); CN, RM, MA about 1e-14; VL1 `lsb` -0.697; VL0 `lsb` +0.045. P
   `rate` (n = 3,000; `_x21_sim_probe.log` -0.04 to -0.07 and +0.03 to +0.06) and M `rate` are
   computed here, so their roles are settled before D3.
3. **Bounds.** No key's mechanism meets `g_bounds` or the response bound under its learner.
4. **Pass probability** (AGENT-BRIEF rule, N1), for every verdict row. Positive calibration cells:
   simulate the shipped calibration rule at the predicted SE ratio (1.0 under H2), and set `R_CAL`
   as the smallest multiple of 200 with `P(pass) >= 0.90`. Planning probe
   (`_x21_rev34_band_probe.log`): 0.90 at 1,800, 0.93 at 2,000, 0.96 at 2,200 (review, analytic:
   0.94 at 2,000); planning `R_CAL = 2,000`. Every positive `bias_equivalent` reader:
   `P(pass) >= 0.90` at its `b` (0.984 at `b = 0`, 0.921 at `|b| = 0.05`, both at R = 400);
   every control: `P(fail) >= 0.90`. Planning `R_BIAS = 400` and `R_LADDER = 400` (the ladder's
   own R, split from the necessity rows, X4). The spread cell: `P(99% interval of the spread
   ratio excludes 1) >= 0.95` at the finite-n ratio of about 1.09; review: 0.49 at R = 400, 0.97
   to 1.00 at 1,200; planning `R_VL = 1,200` (X5).
   Declared reading for chance reds (o1; rev3.6, N2, confirmed by the orchestrator): a red
   calibration row reads as a finite-sample red only when three things hold: the 99% interval
   of its SE ratio contains 1, its coverage interval contains 0.95 or lies inside
   [0.92, 0.98], and the diagnosis finds no defect. It then goes to `reporting` with an owner.
   At `R_CAL = 2,000` the first condition is a point ratio within about 0.041 of 1; the design
   test computes the band from the declared `R_CAL`. Every other red row is a defect suspect:
   diagnose it, fix a defect and re-run under a fresh declaration that records what changed,
   and report it only when the diagnosis finds no defect. An unfixed defect never ends as an
   owner row. No size or margin changes after a verdict.
5. **Identifiability of the saturated bases** (N5). The distinct-value counts of the laws table.
   The fold-to-fold SD is defined as the within-draw standard deviation, across the 10 folds, of
   a cell's out-of-fold fitted logit, averaged over 200 draws at the declared n. Assert that the
   smallest logit gap between clusters is at least 5 times the larger fold-to-fold SD of the pair.
   Review Part E under this definition: CN `pi` 1.34 and `ey0` 1.93 at n = 2,000 (pass); MA arm 1
   0.58 at 2,000 and 0.71 at 3,000 (fail). The SD scales as `n^(-1/2)`, so MA arm 1 needs
   `n >= 2,000 (0.047/0.0272)^2`, about 5,970. Review Part C reproduces 1.00 at 6,000 and 1.04
   at 6,500 (below the 1.05 threshold) and about 1.08 at 7,000, so rev3.6 (N5) declares
   `N_MA_CF = 7,000`, the smallest multiple of 500 with a ratio of at least 1.05, checked by the
   item. The in-sample MA cells use oracle factors and need no gap.
6. **Regime separation** (n3, in the unit of the rule that resolves it). For each pair of regime
   truths in a cell, the gap in per-replicate SD units must be at least `0.25 + 2.576/sqrt(R)` in
   a bias cell (0.38 at R = 400), and at least 0.6 in a calibration cell (a shift of 0.6 SD moves
   the coverage of a 95% interval to about 0.91, outside [0.92, 0.98]). Review Part A, PD at
   n = 2,000: 1.39 to 5.61 (pass). RM `d`-`never` 0.50 (pass in a bias cell). MA regime: computed
   here.
7. `L2(Q_0 - Qr_0)` and the declared-basis L2 error, per law and key, published before the run.
8. The probability that a binary arm mean leaves `(0, 1)` at each declared n (negligible).

Planning and review probes (not evidence): `_x21_sim_probe.py`, `_x21_review_probe.py`,
`_x21_rev31_design_probe.py`, `_x21_rev32_design_probe.py`, `_x21_rev33_review_probe.py`,
`_x21_rev34_lawm_probe.py`, `_x21_rev34_band_probe.py`, and the verifier's `_x21_validity_sim.py`.
The rev2 probe table of SE ratios and coverage under estimated learners is historical: those
intervals are no longer published.

Budget (rev3.5 re-estimate, including the R calls; the cap is 30 CPU-hours):

| part | Python fits | R calls |
| --- | --- | --- |
| calibration (H2): PD arms and regimes (2 x 2,000 on shared draws), WT, CL, ST (3 x 2,000) | 10,000 (known `g`: no mechanism learner) | PD arms 800, PD regimes 4 x 800, ST per stratum 3 x 800 (m6): 6,400 |
| bias: P `correct`, `rate`, `insample_correct`, `wrong`, `flexible` | 2,000 | 2,000 |
| bias: `root_n_points` (3 x `R_LADDER` = 400) | 1,200 | 0 |
| bias: M (2 x 400), C (4 x 400), WT/CL/ST estimated (3 x 400) | 3,600 | M 800, C 1,600, ST 3 x 400: 3,600 |
| bias: PD `rate_scaled`, CN, RM | 1,200 | PD 4 x 400, CN 2 x 400, RM 3 x 400: 3,600 |
| bias: MA in sample (2 fits x 400), MA cross-fitted (400 at n = 7,000, about 3.5 times the cost) | 2,200 (fit-equivalents) | 3 x 400: 1,200 |
| bias and spread: VL1 (2 fits x `R_VL` = 1,200), VL0 (400) | 2,800 | 0 |
| D2a probe | 0 (reuses D2) | about 300 |
| total | about 23,000 | about 17,100 |

At an estimated 0.3 to 1.5 s per Python fit, the Python side is 1.9 to 9.6 CPU-hours (the
known-`g` fits cost less). At an estimated 0.5 to 2 s per R call, the R side is 2.4 to 9.5
CPU-hours. The total is an estimated 4 to 19 CPU-hours, under the 30 CPU-hour cap, so no cell is
cut. If the design test raises `R_CAL` to 2,200, the total stays under 21. The smoke run measures
it. If the measurement is above 1.5 times the upper figure, report it before the declaration. The
phases run one at a time, with nothing else heavy on the machine.

### 3.6 Python gate and the `adaptive-iptw-pairing` follow-up (rev3.7; rev3.8 M2)

Eric's rule (2026-10-14): Python studies gate the merge, and R studies follow. The X21 merge
needs every Python verdict of the study `adaptive-iptw`. The drtmle pairing is a separate
registered study, `adaptive-iptw-pairing`, which changes no gate verdict.

Rev3.8 (M2). A follow-up cannot add the comparator to the gate study and regenerate only its
columns: `--reuse-subject` needs `reference is None` (`tests/canonical/regenerate.py:835-843,
1413-1416`), the documented step "regenerate the study with its reference"
(`docs/development/method-benchmarking.md:274-277, 496-513`) reruns the Python phase, and
`replicate_seed` reads `scenarios.index(owner)` (`tests/studies/evidence/seeds.py:26-37`), so a new
scenario can move gate seeds. A separate slug avoids all three. The gate study keeps its
scenarios, seeds and artifacts, and nobody reruns its Python phase.

The gate study `adaptive-iptw`:

- registers `pending_reference="drtmle"`, `pending_reason` "the drtmle pairing runs in the study
  adaptive-iptw-pairing", `comparison` set, and `reference=None`, so the driver runs no R process.
  Its `reference_sha256` stays empty (pending manifest). Rev3.9 (M3): `regenerate.py` uses the
  declared-run form with `reference=REFERENCE` (the pinned drtmle image and runner, a placeholder
  until the pairing study lands, which also clears `comparison`).
- draws its folds through the package's own random partition (`random_state` from
  `stream_seed`), not from R.
- runs through `replication.fit_replicates` and returns a `PhaseResult`, with
  `failure_bound={"adaptive_iptw": 0.01}` (a per-implementation mapping; nit 1).
- lists every module it imports in `modules=`, which `tests/unit/test_study_provenance.py` checks.

When `adaptive-iptw-pairing` lands, the follow-up edits only the gate record's
`pending_reference` and `pending_reason` (to `None`), so its label becomes "Python property
evidence" and the support rows cite the pairing slug for the comparison. If the manifest records
the pending field, the follow-up declares the edit in `tests/canonical/provenance-revisions.md`
as result-neutral and does not rerun.

| part | gate (`adaptive-iptw`) | follow-up (`adaptive-iptw-pairing`) |
| --- | --- | --- |
| calibration cells (H2), `simultaneous_coverage/known_band` | yes | none |
| bias cells, `root_n_points`, `targeting_necessity` rows | yes | none |
| controls (`bias/wrong_mechanism`, `bias/level_set_breaking`) | yes | none |
| pre-routed cells (`bias/flexible`, `spread/parametric_q_ne_qr`) | yes, with their declared readings | none |
| design test items 1-8 | yes | none |
| C3 mutations with the gate witnesses (3.3) | yes | the W9 column |
| paired equivalence | no | yes, on its own scenarios |
| C2 W9 fixtures | ship pending, in the `tests/canonical/option_fixtures/registry.py` pattern | printed from the pinned image |
| D2a nuisance gate (1e-8) | no | yes, before its declaration |
| `draw_folds.R`, `run_study.R`, `print_fixtures.R` | written, not run | run |

The pairing study:

- `reference="drtmle"`, its own seed, the image `cleverly-drtmle-reference:538a3a2` unchanged,
  `reference_sha256` filled with the runner hashes at its declaration, and the R runners sourcing
  `tests/canonical/study_harness.R` and wrapping each call in `study_stage`.
- one scenario per row of the 3.5 pairing table, on the 3.5 laws and learners. Cross-fitted
  scenarios take R-drawn folds (phase 0, `draw_folds.R`, the 3.5 "Cross-fit pairing" procedure).
  In-sample scenarios use `cvFolds = 1`. It reuses no gate draw.
- the D2a gate, the per-replicate `Qr` metric and the exclusion rule of 3.5, then the shipped
  paired-difference rule (`paired_difference_margin_sd` 0.15) on `iptw_tmle` and `iptw_os`, and
  on the SEs for H2 keys only.
- R per scenario: 800 for H2 scenarios (PD known, ST known), which pair SEs, and 400 for
  point-only scenarios, sized by the design test of that study to `P(pass) >= 0.90` at a true
  paired difference of 0.

Pairing-study budget (its own; the cap is 30 CPU-hours):

| part | Python fits | R calls |
| --- | --- | --- |
| PD known: arm and regime fits, 800 draws | 1,600 | arms 800, regimes 4 x 800: 4,000 |
| ST known, 800 draws | 800 | 3 x 800: 2,400 |
| PD estimated, 400 draws | 800 | 4 x 400: 1,600 |
| CN, RM, 400 draws each | 800 | 800 + 1,200: 2,000 |
| MA in sample (arm and regime fits), MA cross-fitted at n = 7,000 (about 3.5 times the cost) | 800 + 1,400 | 800 + 400: 1,200 |
| P (3 cells), M (2), C (4), 400 draws each | 3,600 | 3,600 |
| D2a probe | 0 | about 300 |
| total | about 9,800 | about 15,100 |

At 0.3 to 1.5 s per Python fit and 0.5 to 2 s per R call, that is an estimated 3 to 12.5
CPU-hours. The gate study keeps its 3.5 Python budget: about 23,000 fit-equivalents, an
estimated 1.9 to 9.6 CPU-hours, with no R.

Replay. A2 and B4 use `python -m tests.canonical.replay_committed replay --all --replicates 20
--jobs 4 --write <dir>`, then `compare --rtol 0`.

---

## 4. Ordered checklist

- **A0** Wait until X33 merges. Then `git fetch` and `git merge origin/main` into `agent/beta-x21`.
  Refresh the worktree venv (`uv pip install -e ".[dev,docs]"`).
- **A1** (done 2026-10-21, rev3.7) Re-read every cited site after the merge: `fit_nuisances`, `reduced.py`
  (`_reduced_column`, `_stratified_column`, `_pooled_column`), `fluctuation/mechanism.py`,
  `composite.py` (`composite_mechanism`, `composite_bounds`, `missing_data_route`),
  `influence.py` (`make_estimate`), `_strata.py`, the X15 carrier, the X22 `Targeting` fields
  and `treatment_adjustment`, the X20 contrasts, `study.py` `available_methods`, `methods.py`,
  `assessment.py`, the status table, the E-value code, and `targeting.md`. Rev3 sites:
  `RegimeSet` and `refuse_regime_densities` (`interventions/base.py`), the regime-axis estimand
  resolution and reference assembly in `tmle.py`, `missingness_at_realised_arm`, the
  natural-course predicates (`_is_natural_course`, `_is_joint_natural_course`, the `droppable`
  rule), `missing_treatment_refusal`, and the three `assessment.py` natural-course readers.
  Rev3.4 sites: `_inference_status.py` (`InferenceStatus`, `NON_INFERENTIAL` and its order,
  `StatusRecord` fields, `precedent_status`), `test_inference_status_registry.py`, how
  `ScoreCheck` and the E-value treat a non-inferential status, `_message`
  (`composite.py:418-425`), and the verifier's `_x21_validity_sim.py` laws L1 and L0.
  Rev3.1 sites: `missing_treatment_refusal` and `missing_treatment_design_refusal`
  (`composite.py:428-565`), the `Stochastic` signature and `density_kind`
  (`interventions/base.py:351-425`), the regime targets (`targets/builtin.py:705-724`), the
  shipped observation tilt's bound (`targeting.py:2530-2545`), `KINDS`
  (`tests/unit/_capability_sweep_support.py`), the `paf` definition, the oracle factor
  learners of the `drtmle_composite` study, and roadmap F21. Add the `"missing_outcome"` and
  `"composite"` natural-course route records to the reader dispositions (finding 16). Run
  the 2.7 grep and write a disposition for every hit. Update the file:line map in `X21-progress.md`.
- **A2** Baseline: run the fast suite. Record an A/B replay baseline of 20 draws each from
  canonical-drtmle, multi-arm DR-TMLE, composite DR-TMLE, canonical TMLE, and one weighted, one
  clustered and one stratified DRTMLE fit (rev3.7: `tests.canonical.replay_committed`, 3.6).
- **B1** `fit_nuisances(fit_outcome=False)` and `UnfittedOutcome`.
- **B2** `estimators/iptw.py`: `AdaptiveIPTW`, `AdaptiveIPTWFit`, `iptw_missing_data_route`,
  the D7 branch, the loop (2.3) with the per-key binary solver, weights, clusters and strata, the
  regime, stochastic-regime and natural-course keys (2.8) with the route rule by evaluated
  density, the range rule, the curves, `serialize.py` registration and the exports. Add
  `"adaptive_iptw"` to the method tuple of `missing_treatment_refusal`, its `cross_fit`
  exemption and the method-aware preamble (2.2). Rev3.7: no R20 branch (A5). Add the
  `estimated_mechanism_plugin` member, record and per-key rule (2.5).
- **B3** `AdaptiveIPTWMethod` (rev3.7: no `SHORTCUTS` entry; the two ClassVars), the top-level export, `available_methods` with the
  doctest update (the arm axis; the regime axis with `ey_regime` and `ate_regime`; and `ey_obs`,
  `par` and `paf` beside `delta=`), the constructor map, dispatch, and the per-operation
  capability tuples (2.7). Also the refusals R1, R2b, R3, R4, R8-R13, R16, R17, R19 and R20
  and the shipped gates in one `_check_iptw`, before any learner. Add the `KINDS` entries of
  3.4 (finding 15, n4). Rev3.7: the refusal codes of 2.6, `_check_iptw` first in the
  overridden preflight, the `_resolve_estimands_for_data` override, and the support rows,
  `RowCase`s and `OPTION_ALLOWLIST` entry of 2.9. Rev3.8: `IPW_POINT_REFUSAL` (Q30), the
  `_variant_roadmap` entry, and the refusals inside each operation function (2.7).
- **B4** Replay: the A2 draws are bit-identical locally, or equal to 1e-12 in CI.
- **C1** W1-W8, W10-W19, and the refusal, status, keyword, surface and API tests (3.2, 3.4), including
  the per-key solver equivalence test over every case of finding 14, the scalar-joint `ey_obs`
  bit-identity test, and the gate tuple test.
- **C2** (rev3.7: follow-up; the fixtures ship pending) `print_fixtures.R` in the pinned image, then the W9 tests, including one fixture per
  call kind of the 3.5 pairing table (n6). Record each fixture's nuisance metric (3.5) in `X21-progress.md`.
- **C3** Mutations M1-M21, one at a time, from a hash-verified backup. Record each result and the
  assertion that failed (3.3).
- **D1** The study modules (rev3.8: `failure_bound={"adaptive_iptw": 0.01}` and the `modules=` provenance list; rev3.7: `fit_replicates`, `PhaseResult`, `failure_bound=0.01`, `pending_reference="drtmle"`), `regenerate.py`, the `StudyRecord`
  (with the rev3.4 laws and `property_cells` of 3.5), the PD, CN, RM, MA, VL1 and VL0 truths in
  the runner module, the pairing calls of 3.5 in `run_study.R`, the `descriptions.py` keys of
  every new family and cell, the family classification in `tests/unit/test_method_evidence.py`
  (`bias` and `root_n_points` bias-gated, `spread` diagnostic; N4), and the design test (3.5). Run the design test, and write `R_CAL`, `R_BIAS`, `R_LADDER`, `R_VL`, each
  `N_`, each bias cell's role (item 2) and the list of necessity rows into the record before
  D3.
- **D2** Disposable smoke run (R = 20 per cell, the Python phase only; rev3.8). Measure the
  budget, check the schema, and report against 3.5.
- **D2a** (rev3.1, Q15; rev3.7: follow-up) Pre-declaration R probe on the D2 smoke draws: for each paired rev3.1
  key, compute the nuisance metric of 3.5 (max absolute difference of the initial `Qr`) and
  the rebuilt-curve variance check. Keys at or below 1e-8 here and in C2 are paired (points,
  and SEs for H2 keys). The others are not paired. Record the per-key result in `X21-progress.md` and in the D3 commit message.
- **D3** Declaration commit: record (with `pending_reference`, `failure_bound` and `modules=`),
  margins, policy, routing text, sizes, seeds, and the necessity rows from D1 (rev3.8: the paired
  keys belong to the pairing study's declaration). Push
  `agent/beta-x21`, because the run guard needs a pushed upstream.
- **D4** (rev3.7: the Python phases only; the R phases run in the follow-up) One run of `python -m tests.canonical.adaptive_iptw.regenerate`, at full cores, alone on
  the machine (rev3.8: no R; the `Qr` metric and exclusion rule run in the pairing study).
- **D6** (rev3.8, follow-up) `adaptive-iptw-pairing`: C2, D2a, its design test, declaration,
  one run with R, then clear the gate record's `pending_reference` and add the slug to the 2.9
  rows (3.6).
- **D5** Read the verdicts. Add owner rows by the routing rule. Commit the artifacts with LF line
  endings, and verify the hashes.
- **E1** Docs:
  - `docs/technical-reference/adaptive-iptw.md`, with contract 1.2, design 2.2-2.5, the result
    surface, the S5 status quote and the instrument scope. Rev3.4: a section "When an interval
    is reported" states the validity condition with the verifier's derivation (1.2), the H2
    rule, the per-fit status and the sentence "A user who wants the intervals of the
    known-mechanism keys fits those keys on their own", the status text, that the plug-in
    fields are not valid inference here, the three WP302 defects, and the sentence "The
    journal version of WP302 was not available to this project; this page cites the working
    paper only." (rev3.5, m2: no citation of the article).
  - `docs/technical-reference/inference.md` (rev3.5, B2 c): a row for
    `"estimated_mechanism_plugin"` after `"generated_design_plugin"` (precedence order),
    "declared by: an `AdaptiveIPTW` fit in which any reported key has an estimated treatment or
    missingness mechanism", the accessors "raise `CapabilityError` with the reason of the
    status", the column `` `estimated-mechanism se` ``, and `[X36](../roadmap.md#x36-...)`. The
    `"estimated_weight_plugin"` row names a known-`g` AdaptiveIPTW fit beside DRTMLE (m1), and
    the `"few_cluster_plugin"` row names AdaptiveIPTW beside TMLE and DRTMLE (N7).
  - `src/cleverly/data/weighting.py` (rev3.6, N7; rev3.7, A19): the texts at l. 122-130 and
    655-670 state that the `estimated_weight_plugin` interval is shown under the experimental
    label, and name AdaptiveIPTW.
  - Rev3.7 (A18): the `inference.md` row uses the columns status, declared by, accessors,
    label, reopen. `scope-and-refusals.md` rows carry the code column.
  - `method-evidence/adaptive-propensity-iptw.md`, with measured values through `claims.py` and
    generated tables.
  - Rows in `validation-grid.md`, `evidence.md` "Estimator variants" (with its blind spots), the
    implementation matrix in `technical-reference/index.md`, `scope-and-refusals.md` (R1, R2b,
    R3, R4, R8-R13, R16, R17, R19, R20, the range rule, and the `estimated_mechanism_plugin`
    status), and `natural-extension-verdicts.md` (S1-S11, S3 x S5 with a missing outcome and
    with a missing treatment, S9 x S3 and S11 x S3 in sample, S9 x S5, S10 x S5, S11 x S5,
    S10 x S2, one-step; each states "point estimate everywhere, interval under H2").
  - Rev3 to rev3.4: the contract page gains a section for S9-S11 (the 2.8 table), the R17
    in-sample limit for regimes with missing data, and the cross-fitted missing-treatment
    support. The method-evidence page reports the regime, stochastic-regime,
    natural-course, RM and MA cells, the recode pairing and its gate results, the rebuilt-curve
    SEs, and the scope text of 3.5 (the `never` key's untargeted bias, PD's near-zero
    remainder, the saturated bases' zero remainder; finding 9). Rev3.2: the regime separations
    of design item 6, the withdrawn PD offsets and why, and "witness-covered, no dedicated
    cell" for regime and natural-course keys under weights, clusters and strata (Q18).
    Rev3.4: the method-evidence page separates calibration (H2) from bias cells, shows the VL1
    condition cells beside VL0, and states the blind spots of 3.4.
  - `references.md`: WP302 with its locators (the Theorem 1 display p. 6, the negligibility
    displays pp. 5-6, Section 2.1 p. 7, the preamble p. 26, Lemma 1 p. 27, Lemma 2 pp. 27-28).
    Record the sign correction and the two other defects on the WP302 entry. On both van der
    Laan (2014) entries, state only that the article is unread (rev3.5, m2). Add Williamson,
    Forbes and White (2014),
    Ertefaie, Hejazi and van der Laan (arXiv:2005.11303v2) and Benkeser, Cai and van der Laan
    (arXiv:1901.05056v1) with the locators of 1.2. Cite the drtmle vignette as the source
    of the one-step form, with lines, and pin `adaptive_iptw`.
  - User guide: `methods-learners.md` and a `capabilities.md` row.
  - The `AdaptiveIPTWMethod` docstring example, and the `study.py:2664` doctest.
- **E2** Roadmap edits:
  - Delete the X21 row and section. Rev3: no X34 row is added.
  - Rev3.8 (M3): F21 holds DRTMLE only, on the open pooled term [B]. Add one sentence under
    F21: "AdaptiveIPTW cross-fits the composite with the same pooled reduced regression, so it
    shares term [B]; it reports point estimates only there, and point consistency does not
    need term [B] to vanish at the root-n rate." Cite X53 (c) for the composite mechanism only.
    Delete the BP row (`roadmap.md:129`) and the section (611-627). The rev3.4-rev3.7 F21 text
    is withdrawn.
  - Rev3.8 (Q26): add X61 part (d) (fold targeting and fold evaluation for AdaptiveIPTW; R8,
    R9), X55 part (d) (a bootstrap of AdaptiveIPTW under a known mechanism; R10), X67 part (f)
    (a refutation adapter for AdaptiveIPTW), and the new headed item `X81`, "AdaptiveIPTW
    follow-ups" (Q32), with parts (a) `repeats` (R16), (b) a cross-fitted regime with missing
    data (R17) and (c) `truncation_curve`. X66 (e) already covers `simulated_confounding`.
    Each part states its base result, as the roadmap's parts do.
  - One triage sentence for the orchestrator under F21: whether the reduction could reopen
    DRTMLE's or TMLE's cross-fitted missing-data refusals.
  - Rev3.4 (user decision): add post-beta row X36 under the heading
    `### X36. Projected variance for AdaptiveIPTW with a declared parametric mechanism` (the
    registry test matches `^#{2,4} X36\. `). Content: the influence curve
    `IC_Th1 - Pi(IC_Th1 | T_g)` (stacked M-estimation of the GLM score and the IPTW equation)
    for a declared fixed-design parametric `g`, in sample; base result the projection theorem
    for an estimating function unbiased over a parametric nuisance model, as WP302 Section 2.1
    states it for the untargeted IPTW; the verifier's simulation (projected SE ratio 0.97 to
    1.00, coverage 0.942 to 0.949); acceptance: a contract row, a witness, a `Qr`-basis
    misspecification term or a full stacked sandwich, and its own calibration cells. It does
    not cover super learners or cross-fitting. Readiness: post-beta. The
    `estimated_mechanism_plugin` record names it as `reopened_by`. Rev3.8 (Q28): X36 also records
    the per-parameter status form (`PARAMETER_STATUSES`) as an option.
  - Grep for `#x21-adaptive-propensity-iptw` and update every cross-reference.
- **E3** Run `python -m tests.prose`, review each finding, then run `--update` and judge each
  finding in `tests/prose-report.md`. Run `nox -s docs` (`-W`).
- **E4** Run `ruff format .`, `ruff check .`, mypy, and the fast suite
  (`pytest -q -n auto --dist loadgroup`). Do not run the fast suite beside a study.
- **F1** `git merge origin/main` again, and confirm that `gh pr view --json mergeable` is
  `MERGEABLE`. Hand off to the implementation review.

---

## 5. Risks and open questions

| id | item | decision |
| --- | --- | --- |
| Q1 | weights, clusters, strata | **decided**: in X21 (S6-S8), with cells WT, CL and ST. The reservation of X34 in this decision is **superseded** by the roadmap consolidation, which folds X34 into X21 (S9, S10). The orchestrator **confirmed** this (rev3 decisions). The S6-S8 part of Q1 stands |
| Q2 | the journal version cannot be read | cite WP302 with its locators, plus the numbering evidence. If the user supplies the journal PDF, confirm Theorem 1's number and both sign locations before E1 |
| Q3 | the sign | minus (1.2). Record both printed locations |
| Q4 | the default reduced learner | the fit's outcome learner, as DRTMLE does. The page discloses (E) and (S) and the cost (finding 14) |
| Q5 | one-step under-coverage | **decided** (rev2): finite-sample. Rev3.4 removed the estimated-mechanism calibration cells, so only `bias/flexible` and `spread/parametric_q_ne_qr` are pre-routed (3.5) |
| Q6 | a flexible learner | **decided**: the HGB cell specified in 3.5, reporting and pre-routed |
| Q7 | the cubic `Qr` basis on M, C, WT and CL | accept it. The design test publishes its error and the predicted bias (item 2). Rev3.1 exception (finding 2): CN, RM and MA use saturated bases (degree 5 or 2) |
| Q8 | merge drift (nine rows land first) | A1 re-reads every site and runs the grep. Pins come after the merge |
| Q9 | Windows fixtures against Linux CI | rtol 1e-12 internally and 1e-6 for the R fixtures in CI. Bit-exact checks run locally only |
| Q10 | memory and contention | probes at n <= 8,000 and < 4 GB. The study runs alone |
| Q11 | targeting moves a known mechanism | intended, as with drtmle `gn=` and X15 C5. The docs say so |
| Q12 | `sensitivity.evalue` | **closed** (rev3.5, m8): supported on H2 fits; refused fit-wide on a non-inferential fit by the shipped `_evalue_selection` |
| Q13 | R's fold redraw depends on the generator state | the runner reasserts the draw, and it rebuilds `Qr` by hand on every replicate. Any mismatch stops the run, so a silent fold mismatch is impossible |
| Q14 | DRTMLE's cross-fitted composite refusal | rev3.8 (M3): F21 holds DRTMLE on the open term [B], which AdaptiveIPTW's cross-fitted keys share; they report points only. Outside X21. Its reason is DRTMLE's own (`drtmle.py:1259-1264`), not `gr` (N3). E2 adds one triage sentence under F21 |
| Q15 | a comparator for S9 and S10 | **decided** (orchestrator, rev3 and rev3.1): pair by the binary recode wherever it reproduces cleverly's nuisance to 1e-8. Folded into 3.5 "Recode pairing": PD `d` and `never`, CN `ey_obs` and `ey0`, RM `d`, MA arms. The gate runs in C2 and D2a, not in the design test. A key that misses stays truth-only, recorded before D3 |
| Q16 | a regime with missing data, and `par`/`paf` with `delta=` | **decided** (orchestrator): each supported composition has a truth cell. RM (`insample_regime_missing`) covers S9 x S3 and S11 x S3 in sample, CN joint covers S10 x S2, and MA covers a missing treatment |
| Q17 | the per-key binary solver in place of the armwise wrapper | **decided** (orchestrator): accepted, with the bit-identity pin over the cases and fields of finding 14 |
| Q18 | regime and natural-course keys under `weights=`, `id=` or `strata=` | **decided** (orchestrator, rev3.2): supported, not refused. Each is a standard step applied to a key that a study cell validates, and the same step is validated on arm keys (WT, CL, ST). W10 carries the composition. The evidence page states "witness-covered, no dedicated cell" |
| Q19 | a known mechanism with a missing treatment | **decided** (rev3.2, by the orchestrator's rule): refused by R20, an explicit `adaptive_iptw` gate branch, because admitting it needs a new identification result (2.2). Rev2's S4 x S3 claim was wrong for a missing treatment: the known `g(a \| W)` is not a factor of the identified composite mechanism. Missing outcomes alone stay supported |
| Q20 | a comparator for S11 | **decided** (orchestrator, rev3.2): one drtmle call per S11 arm key with `Y' = g*(a \| W) Y` and `family = gaussian()`, under the 1e-8 nuisance gate. A key that misses stays truth-only |
| Q21 | cross-fitted keys with missing data | **decided** (orchestrator, rev3.2 and rev3.3; corrected rev3.4, N3): supported for arm and natural-course keys and a missing treatment, as point estimates (estimated mechanism). F21's DRTMLE and TMLE reasons are their own (2.2). Regimes with missing data stay in sample (R17, N4). Rev3.8 (M3): these keys share F21's open term [B] and report points only; X53 (c) is cited for the composite mechanism only |
| Q22 (rev3.4) | the id of the post-beta projected-variance row | X36 is proposed (X35 is reserved by X15). The orchestrator reserves it in TRACKER before E2 |
| Q23 (rev3.4) | the verifier's collateral finding on shipped DRTMLE (`R_{3,n}` in `dr-tmle/theorem.md:228-235`) | outside X21. Recorded here for the orchestrator; X21 neither edits nor relies on the DRTMLE contract |
| Q24 (rev3.4) | the role of `bias/rate_reduced` (law M, level-set-breaking offset) | set by design item 2 before D3: positive, control or reporting by the declared rule. No probe computed it |
| Q25 | `ScoreCheck` and the E-value on non-inferential fits | **closed** (rev3.5, m8): `score_check` reads `plugin_std_error` under `spread_name`; the E-value refuses fit-wide (2.7) |
| Q26 (rev3.7; rev3.8 decided) | roadmap owners | **decided** (row owner, 2026-10-21): R8, R9 to X61 part (d); R10 to X55 part (d); `refute` to X67 part (f); `simulated_confounding` to X66 (e); the omitted-variable surfaces, `missingness` and `tipping_gamma` redirect to TMLE (`API_REDIRECTION`), because each needs an outcome regression; R16, R17 and `truncation_curve` to a new headed item (Q32). E2 adds the parts |
| Q27 (rev3.7; rev3.8 decided) | R17 under the RM42 policy | **decided**: R17 stays refused. Recorded note: main's RM42 rule (`scope-and-refusals.md:243-247`, "Experimental compositions") would run a computed study gap as experimental; if the owner reopens it, lift R16 and R17 to labels |
| Q28 (rev3.7; rev3.8 decided) | per-key status | **decided**: per fit. The per-parameter form (`PARAMETER_STATUSES`) is recorded as an X36 option in E2 |
| Q29 (rev3.7; rev3.8 decided) | `rr` and `or` in the `known_arms` cells | **decided**: adopted on the same draws (zero extra fits); design item 4 covers the added rows; the row licenses P2 and `derived` |
| Q30 (rev3.7; rev3.8 decided) | point refusals that name alternatives | **decided**: split the `ipw` request out of `BASELINE_POINT_REFUSAL` into `IPW_POINT_REFUSAL`, whose alternative adds "adaptive_iptw is the point-treatment IPW estimate". `SDR_POINT_REFUSAL` and the `gcomp`/`parametric_gformula` text stay. The call sites (`methods.py:1643`, `study.py:4279, 4301`) pick by method |
| Q31 (rev3.7; rev3.8 decided) | learners in the support rows | **decided**: no learner in the key; the row limits of 2.9, including a selecting `Qr` learner under `cross_fit` being outside (E)/(S) and no cell with the default super learner `Qr` |
| Q32 (rev3.8) | the id of "AdaptiveIPTW follow-ups" (R16, R17, `truncation_curve`) | open: the orchestrator reserves an id in TRACKER before E2. The plan writes it as `X81` until then |
---

## 6. Review disposition (`X21-plan-review.md`)

| # | finding | disposition |
| --- | --- | --- |
| 1 | the one-step under-coverage is a slow-rate variance effect; the pre-route was too broad | adopted. Only the one-step rate cells and the flexible cells are pre-routed (orchestrator decision). Every other one-step cell is a positive cell. The design test predicts the one-step SE ratio. The probe table now includes it. The vignette quote is corrected, and the "not recommended" phrase is attributed to `confint.R` |
| 2 | the R runner cannot take supplied folds | adopted, but with a different mechanism from the review's `body()` substitution. R draws the folds under a recorded seed, Python fits on them, and the runner redraws, reasserts and rebuilds `Qr` by hand. This leaves the package unpatched, which meets the orchestrator's honesty requirement. The in-sample pairing is kept as well |
| 3 | result surface | adopted (2.7, and the sweep test in 3.4) |
| 4 | missing data with cross-fitting | adopted: own route function, supported, S3 x S5 verdict, cell `composite_l1_crossfit`. DRTMLE's refusal goes to the orchestrator (Q14) |
| 5 | W1 | adopted: shipped paths, a saturated `Qr`, the population fixed point, ties that differ in `g_0` and `Q_0`, the W4 one-step identity, and M9 |
| 6 | weights, clusters, strata | adopted (orchestrator decision Q1). R5-R7 are deleted, and cells WT, CL and ST are added. `_reduced_column` is used. Rev3: "X34 is not opened for them" still holds, and X34 is not opened at all |
| 7 | over-stated refusals | adopted: `ey_obs`, `par`, `paf` and `treatment_adjustment=` are supported. R2 is split into the X34 text (deterministic regimes, natural course) and R2b. R3 is reworded. Rev3: R2 is deleted and both reductions are supported in X21 (S9, S10, 2.8). This goes beyond the finding, which asked only for the refusal to name them as indicator reductions |
| 8 | keywords, default estimands, `q_bounds` | adopted: the mean-group default, the `_outcome_scale_refusal` override, and the full inventory. `repeats` is refused (R16) |
| 9 | the HT mean outside `(0, 1)` | adopted: the `DataError` range rule, W12, and a design-test probability |
| 10 | the study cannot tell `Qr` from `Q` | adopted: law M rate cell, the per-law `L2(Q_0 - Qr_0)`, and the named blind spot |
| 11 | study underspecified | adopted: every positive calibration cell is cross-fitted, the instrument's scope is written down, the design test computes the exact remainder, and the HGB cell is specified |
| 12 | constant `g` | adopted: the explicit branch, D7 now reads "no difference", and W11 and M12 |
| 13 | locators, one-step source | adopted |
| 14 | S5 inherits an open condition | adopted: quoted on the page, and Q4 states the disclosure |
| 15 | implementation details | adopted: `H` is built directly, the `(n, 2)` wording is corrected, the doctest is listed, W9 passes the composite `g`, and A2 is extended |
| 16 | budget | adopted: re-estimated at 3 to 12 CPU-hours, with the 1.5x reporting rule. Historical: rev3.1 re-estimates it at 4 to 16 CPU-hours (3.5) |

Additional changes not raised by the review:

- `simultaneous_coverage/arms_band` is added, because the default fit reports a band (RM36 rule).
- The flexible targeted cell is pre-routed with its own reading, as the orchestrator instructed.
- The surface table lists every refusal text.

The rev3 review (`X21-plan-review-rev3.md`) disposition is the Rev3.1 table at the top of
this file.

## Orchestrator decisions (rev3, 2026-10-07)

- Q1 (rev3 conflict): confirmed superseded. The roadmap consolidation folded X34 into X21
  (ROADMAP-MERGE-map.md); the weights, clusters and strata part of Q1 stands.
- Q17: accept the per-key binary `solve_bounded_mechanism` call, subject to the plan review. The
  bit-identity pin against the old armwise wrapper on complete-data arms is required.
- Q15: pair `drtmle::adaptive_iptw` (pinned drtmle 1.1.2) with a reduction only where the binary
  recode reproduces cleverly's own nuisance fit. The design test must show that to 1e-8 before
  declaration. Where it does not, the cell stays truth-only and the plan records why. Parity is
  preferred wherever it holds.
- Q16: add a truth-calibrated cell for a regime with missing outcomes, sized by the same design
  test. A supported composition ships with study evidence, not a witness alone.

## Orchestrator decisions (rev3 review, 2026-10-07)

- Blocker 1 (missing treatment and cross-fitting): keep these fits in sample. Roadmap F21 is a
  recorded objection that cross-fitted fits with a missing treatment, and cross-fitted regimes with
  missing outcomes, need their own result. Add "adaptive_iptw" to `missing_treatment_refusal`'s
  methods for the in-sample path. Refuse `cross_fit=True` with `treatment_delta=`, and refuse a
  cross-fitted regime with missing outcomes. Each refusal cites F21 and names `cross_fit=False` as
  the supported route. Edit F21 so it names AdaptiveIPTW.
- Major 6 (known stochastic regime): support it. It reduces to arm keys with outcome g*(a|W)Y,
  which uses only standard steps. Give it a nonzero witness, a mutation control and a truth cell.
  It may share law P with the deterministic regime cell.
- Majors 2, 3, 4, 5 and 7, and all 11 minors: remediate as the review proposes. For Q15, run the
  1e-8 nuisance check in a pre-declaration R probe, not in the design test. For Q16 and par/paf
  with delta=, choose the cheapest option the review offers that still gives a truth cell for each
  supported composition. One law may serve two cells. Add a cell that exercises a missing A.

## Orchestrator decisions (rev3.1 questions, 2026-10-07)

- Q18: keep regime and natural-course keys under weights, clusters and strata supported. Do not
  refuse them. Each is a standard step (a weight, a cluster as the unit, a finite partition)
  applied to a key that a study cell validates, and the same step is validated on arm keys. The
  witnesses carry the composition. Disclose it on the evidence page as "witness-covered, no
  dedicated cell".
- Q19: do not narrow rev2's support without cause. If a known treatment mechanism with a missing
  treatment, in sample, needs no new result, admit it through an explicit gate branch. If it does
  need one, keep the refusal, state the missing result, and cite it. The plan states which case
  holds, with the argument.
- Q20: add the transformed-outcome pairing (`family = gaussian()`) for the stochastic-regime keys,
  subject to the same pre-declaration 1e-8 nuisance check. A key that misses stays truth-only.
- Q21: keep cross-fitted arm and natural-course keys with missing outcomes, unless F21's recorded
  reason for DRTMLE applies to AdaptiveIPTW. The plan states why it does not apply, and the
  re-review checks that.
- Law P regime blind spot: fix it, do not only disclose it. Choose the regime rule, or a
  perturbation of law P, so that each regime cell's truth differs from the static-arm truths and
  from the other regimes by a margin the cell can resolve, at least 3 Monte Carlo SE at the planned
  n. Keep the witnesses.

## Orchestrator decision (rev3.2 question, 2026-10-07)

- Cross-fitted AdaptiveIPTW with a missing treatment: lift the refusal in X21. The Q21 argument
  covers it: each key reduces to binary-treatment data, and the only reduced regression is the `qr`
  family that S5 covers. Add a cross-fitted cell on law MA, sized by the design test, with a
  witness and a mutation control. Narrow F21 to the estimators the argument does not cover,
  DRTMLE with its `gr` regression among them. Fold the change into the plan as rev3.3. The focused
  re-review checks this argument with the rest.

## Orchestrator decisions (rev3.3 re-review, 2026-10-07)

- N2 (blocker, validity of the Theorem 1 curve): an interval ships only where the cited theorem's
  conditions hold for that key and law. Do not build new theory.
  1. State the exact condition from the source, citing page and equation.
  2. Audit every planned key and cell against it. The audit covers arm keys on law M and the
     WT/CL/ST cells as well as the regime, stochastic and natural-course keys. It checks the
     shipped arm design too.
  3. Where the condition fails, choose one of two routes. (i) Change the key's mechanism estimator
     so the condition holds, but only if the source supports that as a standard step, for example
     the outcome-adaptive propensity the source defines. (ii) Otherwise withhold the interval
     through an inference status with a stated reason, keep the point estimate, and give it a
     truth cell for bias only.
  4. Never publish conservative intervals as calibrated.

  The scaled-logit perturbation stays only with the property disclosed. If the audit finds that
  the shipped arm design is affected, stop and report before any further revision.
- N4 (R17): follow N2. If regime keys keep intervals, lift R17 and add a cross-fitted RM twin. If
  regime intervals are withheld, keep R17 with an honest reason that does not cite F21.
- N1 (R = 800): size R for each positive calibration cell so that a perfectly calibrated cell
  passes the shipped SE-ratio rule with probability of at least 0.90, computed in the design
  test before D3. Re-estimate the budget. If the budget exceeds 30 CPU-hours, cut cells before
  cutting R, and record which.
- N3: correct E2's reasons for F21. DRTMLE stays refused because its missing-outcome theorem has
  no cross-validated extension (drtmle.py:1259). TMLE's cross-fitting rests on CV-TMLE. Remove the
  self-contradiction across 2.2, Q14, Q21 and E2.
- N5: the response-factor learner uses the (W, A) cells. Define the fold-to-fold SD, then re-size
  the cross-fitted MA cell and re-check CN under the same definition.
- N6 and n1-n9: fix them all.

## User decision (2026-10-08): X21 scope after the validity verification

The independent verification (X21-validity-verification.md) confirmed N2: WP302's conditioning
remainder is linear in g_n - g_0. The user chose "points everywhere; intervals only with a known
mechanism":

- Every key reports its point estimate, paired with drtmle where the recode check holds.
- Intervals ship only where the key's whole mechanism is known (H2): S4 on complete data, and the
  S9 and S11 keys with a known g. Those pair with drtmle through `gn=`. A known g multiplied by an
  estimated response factor is not H2.
- Every key with an estimated mechanism gets a non-inferential status that names the WP302
  condition, through `_inference_status.py`. It gets truth cells for bias only, including laws
  where Q is not a function of g.
- Rejected: intervals labelled conservative, Benkeser-style extra targeting, and dropping
  intervals entirely.
- The projected (M-estimation) SE for a declared parametric g becomes a post-beta roadmap row,
  added by X21's roadmap edit.
- Cite WP302 for the estimator, and state the corrected condition with the verifier's derivation.
  The published IJB 2014 version is paywalled and unread; the docs say so and do not cite its
  locators.

## Orchestrator decisions (rev3.4 questions, 2026-10-08)

- Q22: reserve X36 for the post-beta projected-variance row.
- Q23: a separate investigation covers shipped DRTMLE (DRTMLE-dr-validity.md). It is outside
  X21.
- Q24 and Q25: settle them as the plan states, the law M rate cell's role in the design test before
  declaration and the status handling in step A1. Record both outcomes in the progress file.

## User decision (2026-10-08): plug-in diagnostics under `estimated_mechanism_plugin`

Keep the package-wide behaviour. The diagnostic `plugin_std_error` and `plugin_interval` stay, as
for every other non-inferential status. The reason text and the assessment note say plainly that
they are not valid inference here: too wide under a parametric g, and biased at first order under a
level-set-breaking learner. Drop the separate "curve spread" label; the plug-in fields are the one
place this number appears.

## Orchestrator decisions (rev3.4 review, 2026-10-08)

- B1: decide the status per fit. If any reported key has an estimated mechanism, every estimate in
  the fit takes `estimated_mechanism_plugin`. A user who wants the H2 intervals fits those keys on
  their own. State this in the docs and give it a witness.
- B2: meet `test_inference_status_registry.py` exactly: the required reason strings, the X36
  pointers in the reason and the assessment note, the row in `inference.md`, and the `### X36. `
  heading form. `std_error`, `ci` and `pvalue` raise `CapabilityError`, as on main. Fix 2.5 and
  W18 (b) to match.
- X3: no estimated-mechanism cell gates on coverage, the SE ratio or a `reported_se` row. Give
  root_n_and_efficiency a points-only form for those keys, or drop it for them. The bias-cell rows
  may carry the plug-in fields only under the plug-in names. `AdaptiveIPTWFit` labels its stored
  spread as the plug-in field.
- X4: give every cell that reads `bias_equivalent` the role and power rule. Settle the P `rate`
  cell's role in the design test. Name the SD that standardizes the bias, fix the double-count, and
  split the two meanings of `R_NEC`.
- X5: the spread reporting cell takes R = 1,200 or more, so that its interval excludes 1 with
  probability of at least 0.95.
- Minors: fix them all. MA moves to n = 6,500. Drop every citation of the unread 2014 article,
  including in R2b and the references edit. Make the `estimated_weight_plugin` reason generic, or
  leave it untouched, whichever the code needs. "Treatment mechanism" becomes "mechanism". Add W18's
  three cases, the ST stratum count of 3, and declare before the run how chance reds in the
  calibration rows are read.

## Orchestrator decisions (rev3.5 review, 2026-10-08)

- N2: confirmed. A red calibration row reads as a finite-sample red only when three things hold:
  the 99% interval of its SE ratio contains 1, its coverage is consistent with 0.95, and the
  diagnosis finds no defect. It then goes to reporting with an owner. Any other red row is a
  defect suspect: diagnose it, fix a defect and re-run under a fresh declaration, and report it
  only when the diagnosis finds no defect. An unfixed defect never ends as an owner row. Declare
  this before D3.
- N1, N3-N7: fold them in as the review proposes.
  - N1: keep the shared columns, and say on the evidence page that they hold the plug-in
    diagnostic.
  - N3: the registry test gains the new member in third place.
  - N4: classify `bias`, `spread` and `root_n_points` in test_method_evidence.py, and give the
    spread cell's gated companion its own family.
  - N5: MA cross-fitted moves to n = 7,000.
  - N6: correct the reason-text overclaim and name the diagnostic.
  - N7: remove `guard=()` from the AdaptiveIPTW advice, and update the weighting note and the
    `few_cluster_plugin` row.
- State the rule for an `ey_obs`-only fit with weights declared estimated. The hook reads
  `data.declares_estimated_weights`.
- After rev3.6 the plan is READY. The implementation review checks the folded text.

## Rev4.0: fold-wise reduced regression (run-1 diagnosis)

Source: `X21-red-cell-diagnosis.md`. Run 1 had 26 red rows. The diagnosis traced them to the
pooled cross-fitted reduced regression: fold `k`'s `Qr_k` trained at a row of fold `m` on
`g^(-m)(W)`, a model that saw fold `k`, so fold `k`'s own rows reached `Qr_k` through the
generated design (term [B] of `dr-tmle/targeting.md`). On law WT at n = 2,000 that leak was a
standardized bias of about 0.4.

| item | rev4.0 |
| --- | --- |
| construction (S5) | Fold `k` fits `Qr_k` on its training rows. At a row of fold `m != k` the design is `g^(-k,-m)(W)`, from a mechanism model fitted without folds `k` and `m`; at fold `k`'s rows it is the production `g^(-k)(W)`. In-sample fits and known mechanisms are unchanged (every slab entry is `g`). |
| targeting | One pooled `epsilon`, solved at each row's own fold. The step moves fold `k`'s slab along fold `k`'s own covariate `Qr_k / g_k`, from the first step. Basis: CV-TMLE, fold-specific initial fits with one pooled fluctuation (Zheng and van der Laan (2011), Sections 2 and 2.1). |
| open condition | After the first step, fold `k` reaches `Qr_k` only through the step history. The interval argument needs the reduced fit continuous in `epsilon` for a fixed training set: condition (S) of the DR-TMLE page on the finite-dimensional step path: fold `k` reaches `Qr_k` through the steps `epsilon_1..epsilon_r`, at most `max_iter` of them (rev4.0 review 3, m2). Not proven; stated open on the contract page and in verdict part (ak). Intervals stay H2-only, so no shipped interval rests on it except known-mechanism cross-fitted fits. |
| cost | `K(K-1)` further fits of each estimated mechanism factor per fit (90 at the default `n_folds=10`). |
| refusal R21 | `cross_fit=True` with `n_folds < 3` raises `MethodConfigurationError` (`invalid_declaration`). |
| code | `cleverly.estimators._nuisance`: `FoldMechanisms`, `fit_fold_mechanisms`, `NuisanceEstimates.at_fold`. `cleverly.estimators.reduced`: `_reduced_column(fold_designs=...)`, `_foldwise_column`. `cleverly.estimators.iptw`: `_tilt_fold_slab`, `_solve_key(fold_mechanism=...)`. TMLE and DR-TMLE are untouched; `_nested_column` is not edited (X83 owns it). |
| witnesses | `tests/unit/test_adaptive_iptw_foldwise.py`: fold 0's round-0 regression ignores fold 0's A and Y; it equals a test-side fold-wise lstsq; the shipped loop equals a test-side fold-wise loop; with the epsilon history replayed, fold 0's reduced function on a fixed design grid ignores fold 0's A and Y in every round; a KNN mechanism trains on leave-two-out, not in-sample, designs. W17 checks the composite. Mutations: pooled design 9 failures, production-covariate tilt 5 failures. |
| study | Rows record `rounds` and `converged`; the summary reports `nonconverged_fits` and `max_rounds` per cell (reported, no verdict). `DesignBasisGLM` is saturated in sample and for a known mechanism only; under cross-fitting with an estimated mechanism each fold trains on up to `(K-1) m` values. Seeds, R, n, margins, laws and learners are unchanged. |
| verification (planning, not repo evidence) | Shipped code, R = 400 unless stated, declared learners: WT estimated std. bias ey0 0.012, ey1 0.068, ate 0.051 (was 0.40, 0.35); CN ey_obs -0.049, ey0 -0.018, par -0.027, paf -0.005; MA cross-fitted ey0 -0.072, ey1 -0.071, ate 0.011; WT known R = 2,000 SE ratio 0.976 / 1.002 / 0.986 with 99% bootstrap intervals inside [0.93, 1.07]. All green. |
