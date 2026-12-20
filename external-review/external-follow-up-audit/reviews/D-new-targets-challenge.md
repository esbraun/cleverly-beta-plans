# Independent challenge of D-017, D-018 and the G31 extension

**Retain both S1 support findings and extend EFA-038.** The source and original records support 42 examples of affirmative interval labels beyond the scored targets. These are repeated outputs from fixed samples. They establish no bias, undercoverage, failure of a score equation or simultaneous-band defect. Independent runtime replay under §2.3 is pending.

I reviewed [the submission](../D-new-targets-results.md), [brief](../briefs/D-new-targets.md), [probe](../probes/D/new_targets.py), [records](../runs/evidence/new-targets.jsonl) and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` on 2026-12-19. I made no fits and launched no jobs. The probe blob matches plans `555cbe520fe414cb2f58984e2f290a987a2dcfa8` and the records match deposit `8947793246acd38b9b8b120ae5a4420f792dcf61`. The [original worker](../runs/wave-support-new-targets.txt) used Debian 12, 8 CPUs, 31 GiB, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1 and one native thread. Exit 0, empty stderr, 16.91 seconds.

## Independent count and decision

I read all 33 records and counted by estimator and output name against the scoring code. The 31 fits returned their expected names and 79 finite issued 95% intervals. Two classifier checks add no fits. No record reports a warning. Of 71 influence-curve intervals, 70 read supported. The remaining influence-curve interval and all eight sparse-arm intervals read experimental.

| Record numbers | Tested setting | Supported outputs | Supported outside the scored set |
| --- | --- | ---: | ---: |
| Odd 1–9 | Ordinary composite, binary | 5 | 4 |
| Odd 11–17 | Ordinary composite, three arms | 9 | 8 |
| Even 2–18 and 19 | Guarded composite, three laws | 19 | 0 |
| 20 and 21 | Weighted hazard, two algorithms | 30 | 28 |
| 22 | Randomized MAR | 3 | 0 |
| 25–29 | Independent case-control, including one estimated-prevalence control | 4 | 2 |
| 30–33 | Matched case-control and case-cohort | 0 | 0 |

The strongest general objection is that the guide promises a setup “like your fit” and the studies exercise the underlying arm regressions. But [Reading output](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L265) includes the question and expressly describes validation of the interval or ratio being read. Audit §§3, 6 and 9 require that configuration to have evidence. The supported reason at `src/cleverly/_support.py:3503–3511` affirmatively says the row covers this configuration. Its learner-rate condition cannot qualify an untested question. All three examples involve direct requests or native curve outputs. No derived-result claim is needed.

### D-017 · Ordinary composite TMLE

**Retain S1.** The complete list in the primary table is the main apparent counterexample. In `tests/studies/canonical_composite_drtmle.py:92–100,229–275,304–336`, the default fits DR-TMLE. Only `guard=()` builds TMLE. The latter scores `estimands=(source,)`, specifically the binary ATE and mid versus high ATE. Lines 7 and 22 of `tests/canonical/drtmle_composite/performance-tests.csv` give those two passing ordinary rows. On the same three-arm ATE request, record 13 returns both mid versus high and low versus high as supported. The latter was scored only with the guard.

I checked other ways the missing evidence could enter. In `tests/studies/composite_drtmle_properties.py:108–118,211–224,367–431`, corrected inference for low versus high and joint inference use the guard. The other ordinary checks cover a W-dependent rule and MSM, alongside the same two ATEs (`properties.csv:23–26`). The high-arm diagnostic in `small_sample_wald.py:364–365,494–496` uses the default guard. The unguarded rows at `src/cleverly/_support_rows.py:2248–2261` allow both P1 and P2. The mapping in `_support.py:1902–1909,1968–1976` loses levels versus differences and RR versus OR. Removing P2 alone still leaves the extra ATE and five levels. Limits are empty. Keep the twelve examples separate from X152-F4 (no outcomes observed in an arm) and EFA-052/053 (guarded evidence attribution).

### D-018 · Design I case-control

**Retain S1 with the visible limit quoted.** Records 26 and 29 issue supported direct ORs of 3.17936 and 2.96585 at exactly declared prevalence 0.10, 2,000 cases and respectively one and three controls per case. The limit accurately lists arm means, ATE and RR. That list lets a careful reader infer the omission. It never identifies the requested OR as unmeasured, whereas it explicitly excludes estimated prevalence. Record 27 correctly loses support when prevalence SE becomes 0.01. The probe bypasses the study wrapper's positivity-warning filter (`tests/studies/_case_control_known_prevalence_law.py:290–300`).

The signed-off row and its implementation both use P2 (`tests/studies/case_control_known_prevalence.py:265–291`, `src/cleverly/_support_rows.py:4880–4919`). The actual target list, truth, request and calibration loop stop at RR (`_case_control_known_prevalence_law.py:64–70,154–157,258–279`, `case_control_known_prevalence_properties.py:142–160`). The primary and calibration RR rows pass at `tests/canonical/case_control_known_prevalence/performance-tests.csv:5,9` and `properties.csv:23,35`. No OR row exists. The 500-case record licenses nothing (`_support_rows.py:9111–9116`). Even the [exact-law inventory](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/evidence.md#L57-L58) expressly separates log-scale OR interval coverage from identities. The RR check would miss an error confined to the complements of the two risks. EFA-034 and EFA-036 concern different option rows.

### G31 · Weighted hazard

**Extend EFA-038 at S1.** Both weighted cells pass (`tests/canonical/point_survival_curve/properties.csv:17–18`). Their only scored target is the visit-5 difference. `tests/studies/point_survival_curve_properties.py:223–230,275–279,304–327,662–720` selects `result[ESTIMAND[label]]`, with both labels reading the contrast at `point_survival_properties.py:164–170`. Joint checks run only for unweighted survival. The 15-name primary at `canonical_point_survival_curve.py:99–116,233–246` omits weights. Neither supplies weighted interval checks on ten levels or four earlier differences per algorithm.

Both hazard rows have empty limits. They share G15's support assignment at `src/cleverly/longitudinal/estimator.py:5620,5692,5927–5941`, which receives neither arm nor visit. Keep G15's finite-sample caveat confined to G15. EFA-037 concerns RMST, EFA-040 concerns G30's citation and X182-F15 concerns declared treatment and censoring probabilities over multiple decisions.

## Boundaries and collateral discrepancies for separate review

Records 22–24 preserve EFA-051's distinction between a fit and two synthetic classifications. Record 19's misplaced 0.9225 and record 12's qualitative high-arm limit corroborate EFA-052. The actual guarded high-arm result is 741/800. Records 30–33 have matched rows but experimental F44 intervals below the 160 effective-row floor. Neither a supported OR in design II nor supported case-cohort arm means were observed. X151-F5/F18, X151-F12 and X182-F13/F14 concern sparse support, extra weights and cluster conditions. Leave behavior above the floor open.

Two further documentation discrepancies surfaced when checking possible counterevidence. These need separate adjudication. Neither changes D-018.

* **Design II verdicts.** [Case-control study, Result](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/case-control-known-prevalence.md#L137-L150) says every calibration passed. [Evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/evidence.md#L105-L108) repeats the all-pass assertion. The primary passes, but three positive calibration cells have `passed=False` at `tests/canonical/case_control_known_prevalence/properties.csv:38,44,47` (ATE, ey1, RR). The same study page at lines 203–204 gives SE ratios 1.0393–1.0481 against 1.0026–1.0126 in its summary. The ledger at `docs/technical-reference/method-evidence/red-cells.md:1261–1263` discloses the three failures under X151-F5. This is stale reporting of known measurements. It does not show undercoverage.
* **Weights.** The [study introduction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/case-control-known-prevalence.md#L3-L8) gives Design I control weight `q0/((1-q0)J)` and omits division by J in Design II. Compare `docs/technical-reference/point-treatment-tmle.md:746–749,765–768` and `src/cleverly/estimators/two_phase.py:594–600,617–628`. With unit case weight, the implemented control-to-case ratios are `(1-q0)/(q0 J)` and `(1-q(m))/(q(m) J)`. With case weight q0, multiply both by q0. At q0 = 0.10 and J = 1 the Design I implemented ratio is 9. The study introduction gives 1/9 for a control and omits the reference case weight. Explain the normalization explicitly. This comparison concerns documentation and implementation agreement only.

I found no prior report of either specific text discrepancy in the deep-review, scaling, X145–X183 findings or consolidated follow-up findings. X151-F5 names the measured problem. X151-F12 concerns user weighting and X172-F2 concerns a placebo permutation. EFA-053 has a similar stale summary for a different study.

## Independent replay assignment

Use a fresh expiring GCP worker at the coordinator's full plans SHA in `REV` and the library pin above. Follow [the worker instructions](../../../guide/study-vm.md) and [original fixed comparisons](../briefs/D-new-targets.md). From the audit directory run once

~~~bash
bash briefs/short.sh support-review-targets "$REV"
~~~

The dispatcher must use the unchanged probe in a fresh destination.

~~~bash
one review-targets runs/review-D-new-targets/targets 600 probes/D/new_targets.py "$root"
~~~

Use a fresh snapshot prefix and `runs/wave-support-review-targets.txt`. Preserve the original deposit. Keep one native thread, the 3 GiB guard and seed 712. Remain active with foreground polling through completion. Save and push checkpoints through the coordinator as they arrive, including partial or failed output. Reconcile snapshots after any restart and resume only an unstarted part. Verify the clean library and remove the worker and disk. Return environment, JSONL, status, stderr and timing. Compare each record by tag and classifier cell, every name, issued status, point and endpoints, warnings, label, evidence, limits and reason. Investigate any discrepancy before sign-off. No seed search or registered simulation is needed.

## Final verdict after independent replay

**§2.3 replay complete. Confirm D-017 and D-018 as S1 and extend EFA-038 at S1 to both G31 weighted hazard rows.** The [fresh GCP worker](../runs/wave-support-review-targets.txt) used the same library pin, package versions, thread limits and probe blob at plans `c6250c8d31fd4241bd2e39508ba012fd98c6d221`. Deposit `cddcbc29f9703c24df41d78502685e924d1f1efd` records [exit 0](../runs/review-D-new-targets/targets.status), empty stderr and [17.42 seconds](../runs/review-D-new-targets/targets.time). I compared the [replay](../runs/review-D-new-targets/targets.jsonl) with the original. The files are byte-identical, SHA-256 `0dab40ef37ede6e88c89e6a3d5685d62bd531fd0eecc45ad43d1caf0142e0a9c`.

I independently recounted the replay by support row and estimate name. All 33 distinct records agree, including two classifiers. The 31 fits issued 79 finite intervals, 70 supported and nine experimental, with no captured warnings or missing or extra names. The same 42 supported outputs lack matching measurements. D-017 contributes four binary and eight three-arm outputs, D-018 contributes two Design I odds ratios with the stated target-list limit, and each G31 route contributes 14 outputs. The measured contrasts and risk ratios retained support. The estimated-prevalence control, Design II and both case-cohort routes stayed experimental. This confirms reproducibility of the label defects on seed 712. It adds no independent sample for judging coverage. No scope or severity change is needed.
