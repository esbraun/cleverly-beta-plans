# X21 plan review, rev3.4 (delta review)

Reviewer: opus, 2026-10-08. Scope: the Rev3.4 changelog, "User decision (2026-10-08)", every
"Orchestrator decisions" block, and each rev3.4 hunk against `_x21_plan_rev33.md`. The repo was
read at `origin/main` `572501b8`:

- `src/cleverly/_inference_status.py` (whole file);
- `inference/influence.py:120-180, 560-1000`, `inference/results.py:103-150`;
- `estimators/base.py:815-935`, `estimators/tmle.py:1584-1600, 3505-3515`, `estimators/drtmle.py:579-608, 1257-1264`;
- `composite.py:410-500`, `sensitivity/evalue.py:405-440`, `data/weighting.py:110-130`;
- `tests/unit/test_inference_status_registry.py`;
- `tests/studies/evidence/{property_verdicts,schema,inference}.py`;
- `docs/technical-reference/inference.md:85-125`;
- the WT, ST, CL and `discrete_law_composite` laws.

Review probe (not evidence; single process, under 1 GB, about 1 minute):
`_x21_rev34_review_probe.py`, log `_x21_rev34_review_probe.log`.

- Part A: the VL1 and VL0 population fixed point under `lsb`, by Gauss-Hermite quadrature.
- Part B: analytic pass probabilities.
- Part C: the MA cross-fitted cluster gap at n = 6,000 and 6,500, using the rev3.3 Part E code.

## Verdict

**Not ready for implementation.** Two blockers, four majors and eight minors. The blockers
are plan edits. One of them needs an orchestrator or user decision first.

Rev3.4 follows the user's decision in substance:

- Every key reports a point estimate.
- Intervals ship only under H2.
- Each estimated key takes a status that names the WP302 condition and gets bias cells only.
- No interval is labelled conservative.
- X36 is added and reserved in TRACKER.

The H2 audit is correct. The verifier's condition is stated correctly. N3 and N4 are resolved,
and so are n1 to n9.

The plan designs the new status against an architecture that main does not have. On main, a fit
has one status. Every non-inferential status also keeps a plug-in standard error and a plug-in
Wald interval as a diagnostic, and the registry test enforces that in the reason text.

## 1. Rev3.3 items

| item | status |
| --- | --- |
| N1 (R = 800) | resolved for calibration cells (`R_CAL` 2,000; analytic P(pass) 0.94, probe 0.93). Gaps in item 2 and item 4 coverage for cells that read `bias_equivalent` outside "bias cells" (X4) |
| N2 | resolved by the user decision. The audit is correct (section 3) |
| N3 | resolved. 2.2, Q14, Q21 and E2 now give DRTMLE's own reason (`drtmle.py:1259-1264`, quote verified) and the CV-TMLE reason for TMLE. The `gr` claim is withdrawn |
| N4 | resolved. R17's text cites no F21, E2 says "F21 does not mention R17", and the self-reference is gone |
| N5 | resolved, with one residue: n = 6,000 sits exactly on item 5's boundary (m3) |
| N6 | resolved, apart from residues in m7 |
| n1-n9 | resolved. The n9 list omits R14 and R15, which rev2 deleted (nit) |

## 2. Status, precedence, ScoreCheck, E-value, serialization, capability rows

| check | result |
| --- | --- |
| precedence after `generated_design_plugin`, before `estimated_weight_plugin` | sound. AdaptiveIPTW never takes the two C-TMLE statuses, so only the order against `estimated_weight_plugin` and `few_cluster_plugin` matters. The mechanism reason first is the right choice. TMLE, DRTMLE and C-TMLE never emit the new member, so no shipped status moves |
| reason and record texts | **fail the shipped registry test** (B2) |
| ScoreCheck (Q25) | settled by reading main. `score_check` reads `plugin_std_error` and names its unit "plug-in standard errors" through `spread_name` (`validation/score.py:354, 413`). It does not use "curve spread", as 2.7 says. No hidden SE. Close Q25's ScoreCheck half now |
| E-value (Q12, Q25) | settled. `_evalue_selection` refuses fit-wide when the source estimate supplies no inference (`sensitivity/evalue.py:420-430`). On H2 estimates it reads `ci` or the reference arm's `std_error`. Close Q12 and Q25 now |
| serialization | no issue. The status is a plain string with no allowlist in `serialize.py`, and saved artifacts need no compatibility handling. But `AdaptiveIPTWFit` stores "estimate and SE" per key (X3 c) |
| capability rows and `KINDS` | consistent. 2.7 and 3.4 both list nine kinds, including one known-`g` kind, so the sweep sees both statuses. `capabilities()` reads `ci`, `pvalue` and bands off the status. That holds once B1 makes the status per fit |

## 3. H2 audit (N2 table, laws table l. 849-862)

| law | plan | check |
| --- | --- | --- |
| P | H1 | correct. `Q(1, W) = expit(0.2 + logit g1)`, and `Q(0, W) = g1` is a function of `g(0 \| W)` |
| M | not H1 | correct. The probe gives 1.033, 1.005 and 1.007 |
| C | H1 (injective composites; oracle mechanism declared estimated) | correct. The changelog's N2 list omits C |
| WT | H1 | correct. `G = (0.30, 0.60, 0.40)` over 3 levels, and arm 0 `(0.70, 0.40, 0.60)` is injective too |
| CL | not H1 | correct (`g = expit(0.3 w1 + 0.6 w2)`; `Q` reads `w3` and size) |
| ST | H1 within stratum | correct. `g(w, v) = expit(-0.3 + 0.5 w - 0.4 v)` is monotone in `w` for each `v` |
| PD | not H1 for arm 1, `d` and `s`; H1 for arm 0 | correct. Both S11 arm components are non-H1, because `s(0 \| W) Q(0, W) = (1 - expit(W1)) g1` is not a function of `g`. "Yes for arm 0" means the `never` key only. Say so |
| CN, RM, MA | H1 by injectivity | correct. The table does not call the saturated or oracle fits H2 |
| VL1, VL0 | not H1, H1 | correct. The probe reproduces `L2(Q - Qr)` 0.329, Theorem 1 SD 0.7492, true SD 0.6722 and ratio 1.1145 |
| H2 scope | S4 on complete data; S9 and S11 with a known `g` | correct. 1.1, 2.5, W18 (c) and M21 all hold a known `g` times an estimated response as not H2. 1.2 says a saturated fit is not H2. A clipped known `g` and its `g*` stay functions of `g_0`, also fold by fold |

## 4. Study

| item | result |
| --- | --- |
| `R_CAL` = 2,000 | P(pass) 0.94 analytically, which agrees with the planner's 0.93. It meets the brief. It is sensitive to a small finite-sample ratio: 0.88 at a true ratio of 0.99 and 0.72 at 0.98. The verifier's known-`g` ratios were 0.975, 0.978 and 1.009 (within Monte Carlo error). There are about 25 to 35 positive calibration rows, judged one row each, so about 2 chance reds are expected. Declare now that a red with a point ratio in [0.97, 1.03] and no defect goes to reporting, so that nobody re-sizes after the verdict (o1) |
| `R_BIAS` = 400 | right for a cell with \|b\| <= 0.05: P(pass) is 0.984 at b = 0 and 0.921 at b = 0.05. Controls have P(fail) about 1. Not every cell that reads `bias_equivalent` is covered (X4) |
| VL1 control | well designed, not tuned. The learner and its offset are the verifier's, fixed before the plan, and the prediction follows from the stated formula. The probe's full fixed point gives **-0.697** at n = 2,000 (first-order term -0.735, the plan's -0.74). At n = 1,000 it gives -0.609, against the verifier's simulated -0.608. P(fail) is about 1 at R = 400. Two disclosures are missing. `n^(-1/3) W2` is a synthetic learner. Its direction is adversarial: `Q` loads +2.0 on W2 and `g` only +0.3. So the cell shows that the condition can fail. It does not show the size of the failure under a real learner |
| VL0 twin | must pass. The probe gives **+0.045** at n = 2,000, not the plan's +0.03. That is 0.005 inside the 0.05 role boundary, with P(pass) about 0.93. Correct the planning value |
| spread cell (about 1.11) | under-sized (X5) |
| budget 4 to 18 CPU-hours | the arithmetic reproduces: 22,400 x 0.3-1.5 s plus 15,900 x 0.5-2 s gives 4.1 to 18.2. `stratified_law.STRATA` has 3 strata, but the ST rows count 2 calls per replicate, which adds about 1,200 R calls (m6). With X5 and m3 the total stays under 20 |

## 5. Findings

| # | severity | location | finding | remediation |
| --- | --- | --- | --- | --- |
| B1 | **blocker** | 1.1 l. 157; 2.5 "Per key" (l. 500-506); W18 (d) | **Main has one status per fit, and the plan mixes statuses inside a fit.** `TMLEResult.inference_status` calls `reported_status`, which raises `ValueError` on a mix (`inference/results.py:103-150`; `base.py:821-829`: "One status per fit"). `inference.md` says "A fit has one status. ... It reads no fitted quantity". The fit itself reads `result.inference_status` when `simultaneous` (default `True`) and more than one estimate are present (`tmle.py:1591-1595`). So the W18 (d) fit (complete-data `ey_obs` as `influence_curve`, beside `ey0` and `par` as `estimated_mechanism_plugin`) raises during `fit`. `contrast()` also refuses mixed statuses | Make the rule fit-level, decided from the configuration and the prepared data. The status is `estimated_mechanism_plugin` when any reported key has an estimated mechanism; otherwise it is `influence_curve`. Then resolve with `estimated_weight_plugin` and `few_cluster_plugin` through `precedent_status`. Complete-data `ey_obs` in such a fit loses its interval. An `ey_obs`-only fit keeps it. Rewrite 1.1 l. 157, 2.5 "Per key", W18 (d) and the sentence "an estimate built from several keys takes `precedent_status`" |
| B2 | **blocker** (needs an orchestrator decision on e) | 2.5 record texts and "What a non-inferential estimate carries"; W18 (b); E1; E2 | **The record fails the shipped registry test, and the plan misstates the non-inferential surface.** (a) `test_the_reason_withholds_all_three_accessors` requires the strings "no confidence interval, no p-value and no standard error" and "plugin_std_error and plugin_interval" in the reason. The plan's reason has neither. (b) `test_the_reason_names_its_roadmap_item...` requires "X36 in docs/roadmap.md" in the reason, "X36 in the roadmap" in `assessment_note`, and a roadmap heading matching `^#{2,4} X36\. `. The plan's texts say "Roadmap X36 holds ..." and give no roadmap pointer. (c) `TestTheDocumentedTable` requires a row in `docs/technical-reference/inference.md#inference-status`, in precedence order, with `` `curve spread` `` and `[X36](...)`. E1 does not list `inference.md`. (d) 2.5 and W18 (b) say `std_error`, `ci` and `pvalue` "are `None`". On main they raise `CapabilityError` with the reason (`influence.py:796-860`), as 2.6's status row already says. (e) On main, every non-inferential estimate keeps `plugin_std_error` and `plugin_interval`, a Wald interval of the reported curve (`inference.md:94-96`). `__repr__` prints "curve spread X, plug-in interval [a, b]; a diagnostic". `to_dict` and `to_frame` publish `plugin_std_err`, `plugin_interval_lower` and `plugin_interval_upper`. `covariance()` returns the plug-in covariance, and every study row records them (`schema.reported_inference`). So under rev3.4, every estimated-mechanism key ships an interval of the Theorem 1 curve, labelled as a diagnostic. That interval is conservative under a parametric `g` and biased under a slow level-set-breaking learner. The plan neither suppresses it nor discloses it | Decide (e) first. (i) Keep the package convention. The reason then states the plug-in sentence of its siblings and adds that "its coverage can be above or below the nominal level". Confirm with the user that a diagnostic plug-in interval is not the rejected "interval labelled conservative". (ii) Or withhold `plugin_interval` for this status. That needs a table field (consumers must not branch on status names) and touches `spread_columns`, `to_dict`, `__repr__`, both summaries and the study schema. I recommend (i), but it is the user's call. Then rewrite the record so that (a)-(c) pass. Add the `inference.md` row and the `### X36. ` heading form to E1 and E2. Correct 2.5 and W18 (b) to "raise `CapabilityError` with the reason" |
| X3 | major | 3.5 root-n row (l. 881); cells; 2.1 `AdaptiveIPTWFit` (l. 299-301) | **Leftover SE and coverage reads on estimated keys.** (a) The shipped `root_n_and_efficiency` positive verdict requires `coverage_ci_lower >= coverage_floor` and an `se_ratio` sanity band (`property_verdicts.py:296-302`). `apply_shared_verdicts` always emits both an `empirical_sd` and a `reported_se` rate row (l. 367-378). On P `rate` (estimated `g`) both read the Theorem 1 curve. The plan says "the reported SE is not read" and "`empirical_sd` only", and the shipped family does neither. (b) Every bias cell's rows record the plug-in SE, interval and `covered`, and `summarize_cells` publishes coverage and SE-ratio columns for them. (c) `AdaptiveIPTWFit.targeted` and `.one_step` hold "estimate and SE" per key. That is an unlabelled SE for estimated keys, including the form the fit does not report | (a) Declare a study-local rule now: `bias_equivalent` per size and a `fitted_rate_row` on the spread only, with no `reported_se` row. (b) State that the evidence page labels those columns as the Theorem 1 diagnostic, as the selector rows do, or drops them, except in the spread cell. (c) Rename the stored field to the curve spread, or store the SE only for H2 keys |
| X4 | major | 3.5 design items 1, 2 and 4 | **The role and power rules do not cover every cell that reads `bias_equivalent`, and item 2 is ambiguous.** (a) The positive arms of the necessity rows (P `rate`, n = 3,000) and the root-n ladder sizes also read `bias_equivalent`. `_x21_sim_probe.log` shows P `rate` targeted bias/SD of -0.04 to -0.07 (arm 0) and +0.03 to +0.06 (arm 1). That straddles the 0.05 role boundary, and at \|b\| = 0.065 P(pass) is 0.87 at R = 400. At n = 500 the ladder's offset is 0.25 on the logit, so its second-order term is larger. (b) "The population fixed-point remainder **plus** the first-order term" double counts when the fixed point is taken at the perturbed learner's limit. For VL1 that is -0.697 + -0.735. (c) The SD that standardizes `b` is not named. For VL1 the Theorem 1 SD gives -0.62 and the true SD gives -0.70. (d) `R_NEC` sizes the necessity rows in item 1, but those rows sit on the `R_BIAS` draws, and the budget uses `R_NEC` for the ladder | Apply items 2 and 4 to every cell that reads `bias_equivalent`, including the ladder sizes and the necessity positive arms. State what a necessity row does when its positive arm is routed to reporting. Define `b` as the population fixed point at the learner's limit, standardized by the estimator's true SD, with the first-order term as a cross-check. Split `R_NEC` (ladder) from the necessity rows' R |
| X5 | major | `spread/parametric_q_ne_qr` (l. 893) | **The reporting cell cannot show what its reading claims.** At R = 400, the 99% interval of the spread ratio excludes 1 with probability **0.49** at the verifier's finite-n ratio (about 1.09; 1.084 at n = 1,000, 1.093 at 4,000) and 0.75 at the asymptotic 1.1145. This cell is the only published evidence for "conservative under a parametric `g`" | Give the VL draws their own R. At R = 1,200 the probability is 0.97 to 1.00, at about 2,400 extra GLM fits. Quote the finite-n prediction (about 1.09), not only 1.1145 |
| B2-f | minor (tied to B2) | 2.5 `summary_label` | "curve spread" passes the registry's distinctness and no-"se" checks. But the column holds `sd(curve)/sqrt(n)`, a number on the SE scale, under a label that does not state that scale. `__repr__` prints it beside a "plug-in interval". `summary_note` says the column is "that diagnostic", and the plan's reason never names a diagnostic, so the reference dangles | After B2 (e), make the reason name the column ("the spread of the Theorem 1 curve over sqrt(n), not a standard error"). Consider a label that states the scale |
| m1 | minor | `estimated_weight_plugin` row of 2.5 and 1.1 | That record's reason begins "A DR-TMLE fit with a guard and weights declared estimated". The `inference.md` row names DRTMLE only. A known-`g` AdaptiveIPTW fit with `weights_estimated=True` would print a false reason. TMLE keeps its interval under declared-estimated weights | Either keep `influence_curve`, as TMLE does, with the argument, or generalize the record and the doc row. Add a W18 case |
| m2 | minor | R2b message; E1 `references.md` | R2b cites "van der Laan (2014) Theorem 1", against the user decision to cite WP302 only. E1 attaches "the sign correction, the two other defects" to the 2014 entries, which asserts content of an unread article that the verifier says may differ | Cite WP302 in R2b. Record the defects on the WP302 entry. On the 2014 entries, state only that the article is unread |
| m3 | minor | design item 5; `N_MA_CF` | Reproduced: gap/(5 SD) = **1.00** at n = 6,000 and 1.04 at 6,500 (200 draws). The design test passes or fails at 6,000 by Monte Carlo noise, and no fallback is declared | Declare 6,500, or "the smallest multiple of 500 with a ratio of at least 1.05", before D1 |
| m4 | minor | reason text | "its treatment mechanism is estimated" is wrong for the S10 key and the composites, whose estimated part is a missingness factor. The remedy "pass the known treatment probabilities" does not apply to `ey_obs` with `delta=` | Say "treatment or missingness mechanism". Scope the remedy to complete data |
| m5 | minor | W18 | No case for `treatment_adjustment=` (estimated by rule), for a known `g` with `delta=` and `ey_obs`, or for known `g` with `weights_estimated=True` (m1) | Add them |
| m6 | minor | budget | ST has 3 strata, but the rows count 2 calls per replicate (5,600 and 3,200) | Recount. The total stays under 20 CPU-hours |
| m7 | minor | stale text | 2.2 l. 359 still opens "The orchestrator keeps two forms in sample". Q5 (l. 1124) pre-routes one-step rate cells that no longer exist. The changelog's N2 list omits law C. The band-probe docstring says R = 800, 1,600 and 2,400. 2.7 says ScoreCheck reads "curve spread" (section 2) | Edit |
| m8 | minor | 2.7 `sensitivity.evalue`; Q12; Q25 | Settled now by main (section 2), so A1 need not decide them | Record the outcome and drop the conditional |

Observation o1: see the `R_CAL` row of section 4. Declare the finite-sample reading for chance
calibration reds before D3.

## 6. Consistency sweep

| item | result |
| --- | --- |
| refusal ids | consistent across 2.6, 3.4, B3 and E1: R1, R2b, R3, R4, R8-R13, R16, R17, R19, R20 and the range rule. R8-R13 is a range of ids that all exist |
| status ids | `estimated_mechanism_plugin` appears consistently in 1.1-1.3, 2.4 D8, 2.5, 2.6, 2.8, W17, W18, M20, M21 and E1 |
| steps | S1-S11 and the composition verdict list agree across 1.2, 2.8 and E1. R17 limits S9 x S3 and S11 x S3 to in sample everywhere |
| acceptance (1.3) | consistent. B2 adds the `inference.md` row |
| E1, E2 | the F21 edit is correct. X36 is reserved (TRACKER l. 72). Its heading must match `### X36. ` (B2) |
| `KINDS` | nine kinds, the same in 2.7 and 3.4 |

## 7. Summary for the orchestrator

- B1: main has one status per fit. Make the H2 rule fit-level. Complete-data `ey_obs` beside
  estimated keys loses its interval.
- B2: the record fails `test_inference_status_registry.py`. It lacks the three-accessor
  sentence, the plug-in sentence and the X36 pointers, and E1 lacks the `inference.md` row.
  **Decision needed:** every non-inferential status on main keeps `plugin_interval`, so each
  estimated key would publish a diagnostic Wald interval of the Theorem 1 curve. Keep it with
  an explicit text (recommended), or suppress it (a cross-cutting change). The user should
  confirm.
- X3-X5: leftover SE and coverage reads in the root-n family and the bias rows, an unlabelled
  SE in `AdaptiveIPTWFit`, role and power rules that miss the necessity and ladder cells, and an
  under-sized spread cell (R = 400 gives about a coin flip; use about 1,200).
- Confirmed:
  - the H2 audit and the VL1 control (full fixed point -0.697, P(fail) about 1), with VL0 at
    +0.045;
  - `R_CAL` = 2,000 (P = 0.94) and `R_BIAS` = 400 for \|b\| <= 0.05;
  - the budget (4.1 to 18.2 hours);
  - N3, N4, N6 and n1-n9.
- MA n = 6,000 is exactly on the boundary (m3).
