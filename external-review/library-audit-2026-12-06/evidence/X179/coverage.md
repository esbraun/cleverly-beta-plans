# X179 coverage

Verdict for every checklist item (plan sections 2 and 3, T12 and C1 to C7) over the X179 surface:
`learners()` and `LearnerAssessment` (X130), inverse-weight calibration (X132), censored PIT and
risk calibration (X131), and the density checks, at cleverly-tmle `87a787f8` (probes ran at
`90ae450c`; the audited modules are identical). Probes are in `probes/`, their outputs in
`results/`, findings in the plan's `findings/` folder. "Repo witness" names an existing
cleverly-tmle test relied on instead of re-deriving.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| Promises listed with a check each | pass: [promises.md](promises.md), P1 to P26 |
| Tutorials | not applicable: the roster assigns X179 no tutorial |
| UG examples run as written | pass: the `learners()` and dose-check examples run (p02, p06; repo witness `test_documentation_runtime.py`) |

## C2 Correctness

| item | verdict |
| --- | --- |
| Calibration slope recomputed by hand (logistic regression of A on logit g with one intercept per fold) | pass: slope equal to 1e-10 (p09). The reported SE is 0.16% below the expected-information SE (0.07096 vs 0.07107): a variance-estimator choice, inside rounding of the Bonferroni interval, not a finding |
| `plan_only` refits equal the run's (P3) | pass for overfit_gap, swaps, calibration, history, ratio_balance; drift runs 20 to 50 of its planned 80, as its stopping rule says (p02, p03) |
| Default checks per fit type (P1) | pass: point ATE adds history; point MTP adds ratio_balance; density route adds density and ratio_balance; classifier route refuses density with the reason (p02, p06) |
| Swap set without `alternatives=` (P4) | pass as documented; its cost is **X179-F1** (major); its GLM member cannot fit the classifier route, **X179-F2** (minor) |
| Fail-only outputs (P5, P13, P21, P22) | inverse-weight `passed` never True: pass (p04, at 2k and 100k). Censored PIT `passed=True` and learner `flagged=False`: **X179-F3** (major; the PIT half fixed by X131 on `claude/x131c-on21` 39c185dd) |
| Each check states measured, would-show, cannot-show (P7) | pass on every check run (p02) |
| `random_state` reproduces readings (P9) | pass, bit for bit (p02) |
| Save/load round trip gives identical learners() readings | pass (p09) |
| `inverse_weight_calibration` default equals `nuisance_models()` (P12) | pass, identical p-values at 2k and 100k (p04) |
| `draws` refusals (P16) | pass: 5 and -1 refused with the documented text; 0 gives statistics without p-values (p04). Clustered `draws > 0`: repo witness `test_weight_calibration.py` |
| Member-order independence (P17), forced 0/1 rows (P14), omission codes (P18) | repo witnesses `test_weight_calibration.py`, `test_inverse_weight_calibration_design.py` (not re-derived) |
| Redraw cap and chi-square fallback (P15) | pass at R0 (redraw reference, 2,000 draws, 5 s); the cap itself is repo witness `test_weight_calibration.py` |
| History statistic S | repo witnesses `test_learner_assessment_point_design.py`, `test_learner_assessment_longitudinal.py` (exact enumeration); not re-derived by X179 |
| Censored PIT and risk calibration (P19 to P21) | run on the repo's law CS fit at n = 2,000 (p10): both curves read; a configuration outside the registered scope and a 7-bin reading both give `passed=None` with the reason (P20 pass); statistic: repo witness `test_censored_pit.py` (exact to 1e-12); verdict field is F3 |
| Other families: CTMLE, DR-TMLE (point) | pass: default checks run, plan equals run apart from drift's stopping rule (p10). DR-TMLE's reduced-learner refusals point at a keyword the study API refuses for `method="drtmle"`; passed to the coordinator as a lead for the DR-TMLE row, not filed here |
| Continuous-time survival | `learners()` runs (p10), against the TR sentence that it refuses: **X179-F6** (minor, docs) |
| Path agreement `n_jobs` 1 against 2 | pass, identical estimate and check readings (p10) |
| Density and balance checks (P23, P24) | run and flag as documented on a binned density (p06, p08); statistics: repo witnesses `test_learner_assessment_dose.py`, `test_learner_assessment_dose_design.py` |
| Reassignment scope (P11) | pass: an in-sample fit runs the 400 refits and gives readings with no verdict, as the TR says (p07) |
| Monte Carlo smoke | not applicable: the checks' error rates are registered studies (X130, X132, X131); X179 reruns none |

Not covered (recorded so the review can judge): deliberate-mutation controls for the history and
inverse-weight tests (the repo's design tests hold the witnesses: `test_learner_assessment_families.py`
`test_t4d_point_witness_flags_a_propensity_missing_a_square`,
`test_t4c_mediation_witness_h_without_m1_is_flagged`); `keep_learners` and `max_memory_bytes`
path agreement (the checks refit through the fit's own estimator, X148's and X136's surface);
mediation and ATMLE fits beyond the repo's end-to-end tests.

## C3 Input edge cases

| item | verdict |
| --- | --- |
| 1% treated, n = 60, a constant covariate | pass: every default check runs and reports (p09) |
| Data-level edge cases (NaN, dtypes, polars) | not applicable: the checks read a fitted result; data validation is X182's surface |
| Check-specific edges: weighted fit (history refused), in-sample fit (history omitted) | repo witnesses `test_r_d10_a_weighted_point_fit_refuses_the_history_test`, `test_r_d12_an_in_sample_point_fit_omits_the_history_test` |
| Clusters, multi-arm categorical history, missing outcomes, a level absent from a drift half-sample | not probed by X179 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| Non-TMLE fit refused with the TMLE redirection (P6) | pass (p09); wording **X179-F5** (minor) |
| Continuous-time survival refused by `learners()` with the route to `nuisance_models()` | repo witness `test_learner_assessment_families.py` |
| Density check on the classifier route | pass: refused with its reason, no refit (p06) |
| Default GLM swap on the classifier route | **X179-F2**: fails at refit time, not refused up front |

## C5 Support-label honesty

Not applicable: the checks attach no support label. The reassignment verdict's scope (cross-fitted
ATE only) is checked under C2.

## C6 Scale (R0: 100k x 100, logistic nuisances, 4 cores, informal timings; harness cells below)

| call | time | peak memory above the fit |
| --- | --- | --- |
| fit | 4.3 s | |
| `nuisance_models()`, `inverse_weight_calibration()` | 4 to 5 s | +0 |
| calibration | 3.8 s | +0 |
| overfit_gap | 1.3 s | |
| drift (20 refits) | 63.5 s | |
| swaps with `alternatives={"glm": GLM()}` (6 refits) | 159 s | |
| swaps with the default set | **X179-F1**: 439 s at n = 500 against a 0.4 s fit; more than 49 min at n = 3,000 (X156) | |
| history | 10.4 s | **X179-F4**: +1.15 GB (about 14 copies of X), linear in n and p |
| `plan_only=True` | 8.6 s | +1.15 GB (runs the history test) |
| density / ratio_balance on the density route (density_bins=40) | 28 s / 1.4 s | under the fit's own 6 GB peak |

Harness cells (route `probes/scale/learners_route.py`, specs in `scale/specs/`, brief
`scale/brief.md`, cleverly-tmle 5535a74b, 4 cloud cores, none `LOADED`; records in `scale/a/`
and `scale/b/`):

| cell | fit (build) | `learners()` cold call | learner fits | peak RSS |
| --- | --- | --- | --- | --- |
| R1-default (CatBoost fit, default checks and swaps) | 187 s | **did not finish in 17,783 s** (cell killed at its 5 h budget): X179-F1 at scale, past the 4 h usability line with no cost stated | not counted (censored) | 3.11 GB (plan stage) |
| R1-glm (CatBoost fit, default checks, `alternatives={"glm": GLM()}`) | 155 s | 8,853 s (2.46 h, 57 times the fit; 87 refits, about 102 s each, under 1.3 times the fit) | 1,662 | 3.06 GB |
| R0-glm (logistic fit, the same call) | | 1,137 s | 262 | 2.77 GB |
| R1-history (CatBoost fit, history test only) | 167 s | 23.6 s | 0 | 3.11 GB |

R1-glm stays under the 4 h line and each refit under the refit rule, so drift's 80 refits at R1
are its normal cost; the F1 fix states that cost on the plan (default-library fits counted,
time where X138's cost model prices it). R1 calibration flags the CatBoost propensity (slope
0.846, interval 0.819 to 0.874) and outcome (0.919, 0.898 to 0.940): a reading at n = 100k,
not a tool defect.

LTMLE history at R0 (route `probes/scale/ltmle_learners_route.py`, 5 nodes, p = 100, L0): 566 s
unloaded against a 133 s fit (`scale/local/R0-ltmle-history/record.json`): X179-F7. The default
density route refuses at 100k x 100 through its memory guard with a named remedy
(`density_bins=44` or fewer): a fit-side guard, X156/X158's surface, not filed here.

## C7 API consistency

| item | verdict |
| --- | --- |
| No global state changes (NumPy RNG, warning filters, thread pools) | pass (p02) |
| Signatures: `learners(**kwargs)` documents every keyword in its docstring; `inverse_weight_calibration(result, random_state, draws)`; `censored_pit(result, *, bins)` | pass: `draws` (redraws of a reference) and `n_replicates` (refit draws of the reassignment plasmode) name different things, as in `refute()` (p10) |
| `LearnerAssessment.plot()` leaves its figure registered with pyplot | already filed: X180-F3 (minor, docs), "also seen" in X181 for learners; not refiled |
| `summary()`, `to_frame()`, `report["check"]` | pass (p02, UG example) |
