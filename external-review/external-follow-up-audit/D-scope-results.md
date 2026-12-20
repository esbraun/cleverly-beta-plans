# D scope reconciliation at d8460910cf8

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Paths below are relative to that tree unless linked into the audit. This note interprets the [recovered deposit](runs/D-scope/checks.json) and defines the residual questions for the [read-only supplement](briefs/D-supplement.md). The supplement has no observed results in this note.

## What the checkpoint establishes

The first job failed in the synthetic size control before writing tables. The [recovery brief](briefs/D-scope.md) records the one-field repair. All 15 controls in the recovery job succeeded. Across 459 keys and 157 studies, the probe read 9,254 records and linked 3,694 distinct locations after exclusions. The latter split into 2,732 passing cells, 62 failing cells, two passing cells in failed families, 184 reported readings and 714 checks. These are counts of locations. A location can serve several rows. A green positive in one configuration does not cure a red in another.

All **72 adapter errors** have the same cause. The study property module has no `declared_cells` attribute. The probe projected that absence onto each affected positive property as zero declarations and an apparent mismatch on role, n and R. An empty comparison side cannot independently establish any of those three discrepancies. Primaries still have their separate `performance-tests.csv` joins. The 72 names and exact module paths are in the [issue array](runs/D-scope/checks.json). Each [study record](runs/D-scope/studies.jsonl) preserves the location and flags of every check, including unlinked ones. Additional causes occur outside those 72. For example, `hazard_time_varying_multinode/properties.csv` lines 15 and 18 each show 15,599 completed draws and one failed draw for 15,600 requested at n=2,000. Their recorded verdicts pass. This reconciles the count only.

The [supplement](probes/D/scope_supplement.py) retains that distinction. It inventories every one of the 72 against the subject CSV and registered family/cell multiset. It reads the study's handwritten test and criterion, and separately reconstructs specific declaration maps from the property readers. Prose alone never fills n, R, role or a target name. Each remaining check keeps its recorded verdict and the reason for uncertainty. No study replay is involved.

## Five unmatched citations

| Row | Reading of the pinned subject | Disposition |
|---|---|---|
| `D08` | Three positives in `mar-drtmle`. The other study contributes two deliberate failures of arm inference and a descriptive ATE. | S3 attribution candidate below. |
| `G30.survival` | Primary case present. Secondary `point-survival-curve` resolves to one-step targeting under an iterative key. | Existing EFA-040, [D-012](D-verified.md). |
| `T03.binary` | Five passing primary quantities in the first study. The secondary `fold-targeted-cvtmle` fit changes the targeting algorithm. | Existing EFA-049, [fold analysis](D-fold-citation.md). |
| `G46.tmle.categorical_k5_learned` | The sole cited `categorical_probability_necessity/third_arm__k5__binary_complement` cell is a control under long-horizon categorical LTMLE. | Existing EFA-039. No licensed positive recovered. |
| `G46.sdr.sdr_categorical_k5_learned` | Same control-only citation in long-horizon SDR. The known-mechanism gates belong to distinct configurations. | Same EFA-039. Count once. |

### D08 and the one-wrong study

`src/cleverly/_support_rows.py` lines 3–6, 178–182 and 2199–2206 identify licensing cells, including both `binary_mar_randomized` and `mar_q_wrong_pi_slow`. The row is a randomized, declared-treatment, missing-outcome DR-TMLE key for P1, with point and Wald kinds. Both cases in `tests/studies/support_cases.py` lines 1173–1192 instantiate matching configurations. This establishes reachability of the configuration. The second case specifies ATE, which has no positive verdict there. `src/cleverly/_support.py` lines 2966–2969 and 3504–3510 pass both study names through to a supported result. The [key](runs/D/grid_rows.jsonl) has no row limit explaining the second study's role.

- `tests/canonical/drtmle_mar/performance-tests.csv` lines 2–4 give the subject's ATE, EY0 and EY1 at n=2,000, R=800. All three pass, with coverage 0.96125, 0.96125 and 0.95375.
- `tests/studies/drtmle_one_wrong_properties.py` lines 10–29 and 97–105 explicitly make the second study a boundary example. Under Law M, declared treatment probability 1/2, wrong outcome regression and a slow observation model, the two arm cells must reveal first-order bias. `tests/canonical/drtmle_one_wrong/properties.csv` lines 2–3 give standardized biases −0.5319 and −0.5378 and coverage 0.922 and 0.926 at n=4,000, R=1,000. A successful control means it detected the intended problem. Line 21 gives the diagnostic ATE without a verdict.
- `docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md` lines 17, 30, 72–73, 91 and 117 explicitly describe these roles. The short summary on line 117 says 0.920 for arm 0, while line 186 and the canonical CSV say 0.922. This subsidiary transcription discrepancy leaves the interpretation unchanged.
- `tests/studies/evidence/support_dispositions.py` lines 1–12 address failed positive cells. The table contains no D08 or Law M attribution and its `ROW_STUDY` exception near line 1574 concerns another study. `red_cells.py` supplies no D08 attribution either. The primary source for the deliberately adverse design is the property study itself. The disposition machinery gives no reason to read these controls as positive licensing evidence.

**Impact and remedy.** A reader can count two validations of D08. The first remains genuine. Keep the positive study as licensing evidence and identify the second separately as the limit on arm inference under wrong Q and slow observation, with ATE diagnostic. Pin a regression check on both study roles for P1 point and Wald paths. This is a provenance issue. These observations alone establish no defect in the estimator or failure of the first study.

## D10 engine attribution and stale caveat

The [original index](runs/D-scope/rows.md) uses the study implementation string for these primary links. Correct its interpretation using `tests/studies/canonical_composite_drtmle.py` lines 92–99, 260–275 and 318–332. A nonempty guard selects DR-TMLE. The two extra contrasts use an empty guard and ordinary TMLE under the same subject string.

| In `tests/canonical/drtmle_composite/performance-tests.csv` | Correct ownership |
|---|---|
| Line 7, `tmle_ate`, binary missing outcome and treatment | `D10.tmle_outcome_treatment`, passing ATE, coverage 0.93875 |
| Line 22, `tmle_ate_mid`, three arms | `D10.tmle_three_arm`, passing mid vs high ATE, coverage 0.95000 |
| Line 15, `ey[high]`, three arms | `D10.three_arm`, failed coverage for the guarded DR-TMLE |

The other ordinary-targeting records in `tests/studies/composite_drtmle_properties.py` lines 393–425 read the binary or mid-vs-high ATE, a separate regime or an MSM. Do not count guarded arm means, other contrasts, RR or OR as direct ordinary TMLE measurements. Assess actual returned targets and labels separately. The P1/P2 family names alone cannot establish reachability.

**S3 attribution.** `tests/studies/evidence/support_dispositions.py` lines 501–509 assign the failed three-arm high-mean Wald record to `D10.outcome`. This is a binary, outcome-missing-only key. `src/cleverly/_support_rows.py` lines 2222–2246 and 2956–2958 repeat that numeric caveat there and give the correct three-arm key a qualitative red warning. The recorded coverage is **0.92625** (741/800), with 99% bounds 0.8991918 to 0.9480767 against a 0.90 lower-bound requirement. The caveat says 0.9225. Its bias bounds and SE ratio agree to the printed precision. The coverage failure persists. The technical reference `observational-missing-data-dr-tmle.md` gives the current result. Route the quantitative limitation to the affected DR key and check both positive and negative row membership against the actual performance record. Distinguish this routing and stale number from any independent issue with the ordinary estimator's support.

## All 77 rows without a fit or case link

Read the identifiers in [no_fit_or_case](runs/D-scope/checks.json) and the corresponding [record links](runs/D-scope/cells.jsonl). The groups below partition all 77. The rules select evidence candidates for inspection and describe what they can measure. None promotes a weak link into a row clearance.

| Group | Count | Deciding distinction |
|---|---:|---|
| T16 logit, two dose rows, natural course | 4 | Keep the property family and coefficient prefix together. The n=8,000 dose calibrations differ from the one-correct robustness arms. |
| T-point-shift-learned-density | 1 | Three contrasts of the gated cross-fitted arm. In-sample density fits are outside this key. |
| T58 stochastic | 2 | The combined fit supplies stochastic comparator columns by explicit transfer, per `learned_rule_contrast_comparators.py` lines 179–213. Separate stacked and fold-evaluated variances. The primary is fold-evaluated. |
| T47 and T48 | 2 | Learned and known rules respectively, both z levels. Distinguish the 20,000 and 10,000 draw calibration plans from the targeting control. |
| D07.estimated_g | 1 | In-sample `q_wrong_g_glm` at n=R=4,000. Conservative ATE and valid arms have different requirements. Exclude the 3,000-draw stacked suffix. |
| T35 known and strata | 2 | Keep the cited T_a contrasts and stratum. A mechanism-targeting witness alone cannot calibrate another tilt. |
| T49 and T50 subsets | 17 | Match the exact projection group, term, scale, stratum and arm. Separate identity from log risk ratio, Wald from bootstrap, and bias-only points from calibration. Reported groups and heterogeneity tests cannot supply extra intervals. |
| Two-phase and case-control | 6 | Separate declared vs fitted sampling, shift vs case-cohort, independent vs matched controls and each J. Case-cohort calibration measures ATE. Case-control targets EY0, EY1, ATE and RR. OR needs a separate applicability check. The limits name measured targets and the pending two-phase rerun. Design II already discloses red ATE, EY1 and RR calibration. |
| G31 and G32 subsets | 8 | Require the exact stem before the double underscore. Weighted T5 checks one contrast. Clustered T5 checks one arm's risk. Keep per-horizon separate and retain both rule and policy under three arms. |
| G24, G25 and G26 subsets | 8 | Distinguish horizon 2, MTP up, policy mix and both MSM links. Keep weighted n=2,000 and 2,400 separate. Check cluster counts 20 vs 200 and the t reference separately. |
| G33 and G34 subsets | 9 | Distinguish in-sample suffix, one vs five folds, dropout and survival, MSM, known and weighted cases. Preserve failed G34 competing calibration. |
| G29 | 4 | Full family and cell per cited parameter, including G2 and G5 as separate laws under one row. Preserve failed G1 treatment-mean calibration. |
| G43 subsets | 2 | Separate longitudinal dropout from complete observation. Keep the T_a contrast distinct from scenario-wide means. |
| G46 learned | 2 | Control only, discussed above. |
| G61 and G63 cross-fitted | 3 | Distinguish Gaussian contrast and risk, held contrast and risk, and multinode contrast and policy. Reconcile the two failed-draw counts above. |
| G66 | 6 | Literal coefficient labels and separate joint Wald cells. The design suffix alone can miss the marginal coefficients. |

The 77 include the two G46 rows, so the five unmatched references add only three further rows. For all 459, [options](runs/D-scope/options.jsonl) records constructor and option screens. All constructors were found and the tested key mutations were discriminated. These checks establish neither admissibility of every public option combination nor measured support for every return value. In particular a primary performance verdict cannot validate a different inference reference, bootstrap, adaptive nuisance learner or simultaneous family. Retain the failed, reported and unresolved records when interpreting any apparent coverage.
