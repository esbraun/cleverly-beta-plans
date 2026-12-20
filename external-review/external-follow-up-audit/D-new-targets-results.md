# D · Public labels for additional targets

At [the library pin](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) two new support findings merit independent review. **D-017** concerns ordinary composite TMLE and **D-018** concerns design I case-control odds ratios. The two weighted hazard routes extend **D-010 / EFA-038** at the same support assignment. Preserve the existing attribution findings EFA-051 and EFA-052. The design II and case-cohort checks did not reproduce a supported-label defect on these samples.

## Deposit and decision rule

The [brief](briefs/D-new-targets.md) and [probe](probes/D/new_targets.py) ran on GCP at plans commit `555cbe520fe414cb2f58984e2f290a987a2dcfa8`. The coordinator verified [the deposit](runs/evidence/new-targets.jsonl) at `8947793246a`. The [environment](runs/wave-support-new-targets.txt) records library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, Debian 12, 8 CPUs, 31 GiB RAM, Python 3.13.18, cleverly 0.2.11 and one native thread. [Exit 0](runs/evidence/new-targets.status), empty stderr, [16.91 seconds](runs/evidence/new-targets.time). This adjudication reads the deposit and pinned registrations only. The command inside the dispatcher was `python -u -B probes/D/new_targets.py "$LIB"` with the pinned checkout as `LIB`. The short reproductions below assume the checkout and its `src` on the Python path.

All 33 records are present. The 31 public fits returned exactly their requested outputs with no captured warnings, guard failures or read errors. The two classifier records are separate. All 79 estimates supplied finite 95% intervals. Of these, 70 were supported with `influence_curve`, one was experimental with `influence_curve` and eight were experimental with `sparse_arm_plugin`. The 42 supported outputs outside the scored set comprise 12 composite TMLE outputs, 28 weighted hazard outputs and two odds ratios. These are counts of reported estimates across settings. Each law or sampling design has one fixed sample, seed 712. There is no new estimate of bias or coverage, no Monte Carlo alarm and no assessment of simultaneous bands.

The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L265) includes the question in the validated setup and expressly discusses a ratio as a number needing interval evidence. Audit §§3, 6 and 9 make a supported configuration outside its measurements S1. All supported results below say the row covers the configuration and add the learner-rate condition. That condition addresses nuisance prediction. It does not tell the analyst whether this interval was tested.

### D-017: Composite TMLE inherits support for arm means and ratios measured under DR-TMLE

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Ordinary in-sample TMLE with missing outcome and treatment, D10.tmle_outcome_treatment and D10.tmle_three_arm
- **Location:** `src/cleverly/_support_rows.py:2248–2262` gives each row `families=("P1", "P2")`. `src/cleverly/_support.py:1902–1909` groups levels with ATE and puts both ratios in P2.

**What is wrong.** The two ordinary TMLE rows support every returned level, risk ratio and odds ratio, plus the low versus high difference. Both cite only `composite-missing-drtmle` and give empty limits. The study evaluated two ordinary arm contrasts across these laws. A user reading the remaining results can easily attribute the guarded estimator's evidence to the ordinary fit.

**Why it is wrong.** The [point-treatment reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L271-L289) admits the composite arm means and contrasts. The [study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/observational-missing-data-dr-tmle.md#L25-L35) distinguishes the two estimators. In `tests/studies/canonical_composite_drtmle.py:93–103,227–275,301–332`, the default guard fits DR-TMLE and scores the full set. The separate `guard=(), request=("ate",)` fit constructs TMLE and submits only `estimands=(source,)`. Its two reported names are `tmle_ate` and `tmle_ate_mid`. Getting both contrasts back from a three-arm ATE request does not put both in the study.

The [primary tests](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_composite/performance-tests.csv#L2-L22) at n = 2,000 pass those two rows at lines 7 and 22. Recorded coverage over 800 draws was 0.93875 and 0.95000. The unprefixed names belong to the guarded fit. `tests/studies/composite_drtmle_properties.py:108–109,369–425` confirms that the low contrast's corrected-inference check uses the guard. The four ordinary targeting rows in `tests/canonical/drtmle_composite/properties.csv:23–26` score the same two contrasts, a rule and an MSM. The latter two have different requests. The high-arm interval audit is attached to the guarded primary. Neither the separate adaptive IPTW nor per-arm C-TMLE study uses this ordinary estimator.

**Reproduction.** See [records 1–18](runs/evidence/new-targets.jsonl#L1-L18). Guarded and ordinary fits use the same frame, law-table learners and individual requests, with simultaneous inference off.

~~~python
from tests.studies import canonical_composite_drtmle as c
for key in (c.BINARY, c.THREE_ARM):
    frame, _ = c.draw_from_seed(key, 2000, 712)
    for target in c.laws.REQUESTS[c.LAW_KEYS[key]]:
        for guard in ((), ("Q", "g")):
            r = c.fit_cleverly(frame.copy(), c.LAWS[key], guard=guard,
                               request=(target,), simultaneous=False)
            for e in r.estimates.values():
                print(guard, e.name, e.psi, e.ci, e.inference, e.support)
~~~

| Ordinary TMLE target | Estimate and 95% interval | Corresponding guarded estimate and interval | Ordinary primary |
| --- | --- | --- | --- |
| Binary ATE | 0.16844 [0.09319, 0.24094] | 0.15827 [0.07299, 0.24017] | Scored |
| Binary arm 0 | 0.40151 [0.34870, 0.45672] | 0.41231 [0.34909, 0.47855] | Absent |
| Binary RR | 1.41950 [1.20801, 1.66802] | 1.38386 [1.15245, 1.66173] | Absent |
| Binary OR | 1.97547 [1.45518, 2.68180] | 1.89388 [1.34118, 2.67435] | Absent |
| Mid versus high ATE | −0.06863 [−0.15479, 0.02161] | −0.05911 [−0.14254, 0.02708] | Scored |
| Low versus high ATE | −0.19761 [−0.28997, −0.09952] | −0.19435 [−0.28822, −0.09527] | Absent |
| High arm | 0.62429 [0.54886, 0.69414] | 0.62456 [0.55634, 0.68817] | Absent |
| Low versus high RR | 0.68347 [0.56737, 0.82334] | 0.68882 [0.56633, 0.83780] | Absent |
| Mid versus high OR | 0.75258 [0.51865, 1.09203] | 0.78221 [0.54736, 1.11783] | Absent |

All five binary and nine indexed ordinary estimates were supported, including binary arm 1, low and mid levels, mid versus high RR and low versus high OR omitted from the table. Expect support for the two measured ordinary contrasts and an experimental label or explicit lack-of-evidence qualification elsewhere. The paired results demonstrate why a transfer requires evidence. Their numerical differences are not an accuracy test.

**Impact.** An analyst can quote a marginal treatment-specific risk or ratio as validated for the composite fluctuation when the cited check used additional drift corrections. In three arms, even the two differences in one result have different validation histories.

**Suggested fix.** Match the estimator and reported target, including the actual arm pair, or score the additional outputs on the ordinary fits. Removing P2 alone would leave the P1 levels and extra contrast.

**Related.** EFA-052 concerns a misplaced numerical limit on guarded DR-TMLE. EFA-034 and EFA-036 concern different option rows. X152-F4 concerns an arm without observed outcomes. The present comparison uses the canonical missing-data laws.

---

### D-018: Design I case-control odds ratios receive the risk ratio's validation label

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** TMLE with independent cases and controls and exactly declared prevalence, T-case-control.design-i
- **Location:** `src/cleverly/_support_rows.py:4880–4918` lists `targets = ("ey1", "ey0", "ate", "rr")` but grants `families=("P1", "P2")`. `src/cleverly/_support.py:1908–1909` assigns both RR and OR to P2.

**What is wrong.** A direct odds ratio receives `supported` and the reason “Row T-case-control.design-i covers this configuration.” The attached limit accurately lists the targets measured “for the arm means, the ATE and the risk ratio”. A careful reader can spot the omission. The limit never identifies the requested OR as unmeasured. It explicitly excludes an estimated prevalence, which this fit did not use.

**Why it is wrong.** The [sampling reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L787-L794) says the rows cover arm means and contrasts. The [output guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L253-L279) describes an experimental label for a ratio without interval evidence. It also explains where limits appear. An all-supported summary has no experimental note. The probe read the support object directly. The limitation is visible there and available in the exported table, so a claim that the package hides the measurement list would be wrong. The defect is the affirmative coverage statement for a question outside that list.

`tests/studies/_case_control_known_prevalence_law.py:64–70,155–157,258–287` defines the four targets, truths and fit. `case_control_known_prevalence.py:130–140,265–292` registers four targets per design but copies P2 into the expected support mapping. The [primary tests](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/case_control_known_prevalence/performance-tests.csv#L2-L13) pass all twelve rows at 1,200 replicates each. Design I RR is at lines 5 and 9. Its calibration rows at `properties.csv:23,35` pass at 3,600 draws per design (`case_control_known_prevalence_properties.py:144–151`). Neither set includes OR. The smaller 500-case study licenses no configuration (`_support_rows.py:9111–9115`). The log odds ratio includes the log complements of both risks as well as their log ratio. An interval error confined to those terms would leave the RR check unchanged.

**Reproduction.** See [records 25–29](runs/evidence/new-targets.jsonl#L25-L29). Each fit requests only one ratio. The study's direct estimator settings preserve the warning stream.

~~~python
from cleverly.estimators import TMLE
from tests.studies import _case_control_known_prevalence_law as c
for design in ("design_i_j1", "design_i_j3"):
    f = c.draw(design, 2000, 712)
    for target in ("rr", "or"):
        b = c.estimator(712)
        m = TMLE(outcome_learner=b.outcome_learner, treatment_learner=b.treatment_learner,
                 cross_fit=False, simultaneous=False, random_state=712, estimands=(target,))
        e = m.fit(f.copy(), **c.arguments("case_control", design)).single()[target]
        print(e.psi, e.ci, e.inference, e.support)
~~~

| Design I at 2,000 cases and prevalence 0.10 | Measured RR | Unmeasured OR |
| --- | --- | --- |
| One control per case | 2.87033 [2.45915, 3.35025] | 3.17936 [2.69001, 3.75773] |
| Three controls per case | 2.69611 [2.38546, 3.04722] | 2.96585 [2.59978, 3.38346] |

Expected the RR alone to read supported. Both ratios cited `case-control-known-prevalence` without a warning. The planted negative changed only prevalence SE to 0.01 on the first RR. It read experimental with no matching row, explicitly naming the estimated prevalence, and issued 2.87033 [2.44771, 3.36591]. This demonstrates sensitivity to the prevalence option but leaves the endpoint mismatch intact.

**Impact.** A case-control analyst reporting a marginal odds ratio can reasonably treat the stated support as validation of its interval on the study's own design, size and population.

**Suggested fix.** Restrict the design I row and its declared counterpart to the measured targets or register OR measurements using the design-specific variance.

**Related.** EFA-034 and EFA-036 involve different assignments of P2. X151-F5 concerns sparse-arm inference. X182-F13 and F14 concern cluster imbalance and count. The demonstrated design I fits are independent and both issued ordinary influence-curve intervals.

---

## Extension to D-010 / EFA-038 · Weighted hazard curves

**Severity S1, confirmed, validity, SUPPORT.** Keep the G15 iterated-mean result and add G31.weighted and G31.weighted_per_horizon to the same cause. The two hazard rows have their own passing calibration cells. Their common defect with G15 is the assignment of support to every reported target. `src/cleverly/longitudinal/estimator.py:5614–5621,5686–5693,5927–5941` calls `_support_of(classification, status, reference_df)` for both levels and differences without passing the arm or horizon. `src/cleverly/_support_rows.py:5713–5736` separates the algorithms and names `weighted_t5` and `weighted_t5_per_horizon`.

**Measurement.** The [two registered weighted cells](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-survival-curve.md#L153-L154) each evaluate the arm-1 minus arm-0 risk at visit 5 with weight 1 + W1 / 2. `tests/studies/point_survival_curve_properties.py:223–230,304–326,662–676,696–718` looks up this one name from `point_survival_properties.py:164–170`. Only the unweighted survival cell runs the joint checks. The primary study really does test all 15 names, but its fit uses `LAW.container(frame)` without weights (`canonical_point_survival_curve.py:99–115,233–246`, `tests/canonical/point_survival_curve/performance-tests.csv:2–16`). The [weighted calibration rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve/properties.csv#L17-L18) passed with coverage 0.95229 and 0.94625 over 4,800 draws each at n = 2,000. G15's separate shortfall does not apply here.

**Reproduction.** See [records 20–21](runs/evidence/new-targets.jsonl#L20-L21).

~~~python
from tests.studies import point_survival_curve_properties as c
f = c.draw("weighted_t5", 2000, 712)
for label in ("weighted_t5", "weighted_t5_per_horizon"):
    r = c.fit_label(label, f.copy())
    for name, e in r.estimates.items():
        print(name, name == c.ESTIMAND[label], e.psi, e.ci, e.inference, e.support)
~~~

| Weighted hazard fit | Measured visit-5 difference | Visit-5 arm 0 | Visit-4 difference |
| --- | --- | --- | --- |
| One step | −0.155617 [−0.203831, −0.106323] | 0.570267 [0.535364, 0.604486] | −0.113444 [−0.160047, −0.066142] |
| Iterative per horizon | −0.155617 [−0.203832, −0.106323] | 0.570267 [0.535363, 0.604487] | −0.113444 [−0.160047, −0.066142] |

All 15 outputs of each fit read supported with empty limits, `point-survival-curve` evidence and no warning. Each registered difference is a positive control. The other 14 outputs per method comprise ten levels and the four earlier differences. Even close numerical agreement between targeting methods on one dataset gives no separate interval check. A common error in the two risks can cancel in their difference, and an error at visit 4 can leave visit 5 untouched.

**Impact and disposition.** An analyst can cite validation for the weighted target population's baseline risk or an earlier treatment benefit even though the weighted study scored only the final difference. Preserve support for the measured target. Require evidence for the reported functional and visit before extending it to another output. This broadens EFA-038's component and examples. EFA-037 concerns the restriction time of an unweighted RMST, EFA-040 concerns a different targeting algorithm's citation, and X182-F15 concerns the treatment design. None adjudicates these weighted hazard outputs.

## Controls and prior findings

- **EFA-051, D08.** [Record 22](runs/evidence/new-targets.jsonl#L22) shows supported ATE 0.23192 [0.16674, 0.29424] and both levels. All cite `mar-drtmle` and `drtmle-one-wrong` with empty limits. [Records 23–24](runs/evidence/new-targets.jsonl#L23-L24) map both synthetic keys to D08 but read experimental because the default in-sample learner fails the Donsker condition. Neither synthetic record has evidence or represents a second fitted law. The [prior registration check](reviews/D-missing-citations.md) stands. `tests/canonical/drtmle_mar/performance-tests.csv:2–4` supplies three passing subject rows at n = 2,000 and 800 replicates. The other case at n = 4,000 and 1,000 replicates supplies two bias controls and a diagnostic ATE. Keep the positive citation and distinguish the other roles.
- **EFA-052, guarded D10.** [Record 19](runs/evidence/new-targets.jsonl#L19) attaches the high-arm numerical warning with coverage 0.9225 to all five binary outcome-only estimates. [Records 12, 14, 16 and 18](runs/evidence/new-targets.jsonl#L12-L18) give all nine guarded three-arm estimates the qualitative red warning only. The five guarded binary estimates with missing treatment in records 2, 4, 6, 8 and 10 have empty limits. The Python high-arm primary at `tests/canonical/drtmle_composite/performance-tests.csv:15` has 741/800 = 0.92625. The [ledger](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/red-cells.md#L207-L208) rounds this to 0.9263 and records 0.9237 for R. The failed cell has a disposition. This corroborates the attribution defect at `tests/studies/evidence/support_dispositions.py:501–509` and `_support_rows.py:2956–2958`. Keep it separate from the ordinary target gap and EFA-053's documentation issue.
- **Design II.** [Records 30–31](runs/evidence/new-targets.jsonl#L30-L31) give experimental RR 2.69372 [2.38805, 3.03851] and OR 2.96036 [2.60060, 3.36988]. They retain `T-case-control.design-ii` as the matched row but cite F44, about 79 effective rows against a floor of 160, and `sparse_arm_plugin`. Limits list the measured targets, cluster conditions and X151-F5 conservatism. The design II RR primary passes but the separate calibration row at `tests/canonical/case_control_known_prevalence/properties.csv:47` fails. Neither this red calibration nor the mere row match demonstrates a supported OR. Exclude design II from D-018. Behavior above the effective-row floor remains unresolved.
- **Two-phase case-cohort.** [Records 32–33](runs/evidence/new-targets.jsonl#L32-L33) retain the declared and fitted rows. Both ATE controls and all four means read experimental with `sparse_arm_plugin` and F44. The reported effective counts were about 3 for ATE and arm 1 on each route and 33 and 30 for arm 0, all below 160. The limits explicitly name ATE, the sampling route and the pending rerun after leverage correction. At n = 4,000 the helper requests all three names but the primary and calibration score ATE (`tests/studies/_two_phase_tmle_law.py:107,396–403`, `two_phase_tmle_properties.py:161`, `tests/canonical/two_phase_tmle/performance-tests.csv:3–4` and `properties.csv:11,17`). The tested samples do not establish any supported-label gap. No claim follows for a larger effective count, other learners or extra user weights (X151-F12).

No additional run, selective seed change or alternate threshold was used. The two serious findings and the proposed extension need independent review before inclusion in the report.
