# D · Public arm requests and hazard targeting

Provisional findings for adjudication. The [arm brief](briefs/D-arm-scope.md) fixed 17 requests and the [guard brief](briefs/D-guard-scope.md) fixed nine. The single-draw probes check the label on each **issued** interval. They do not estimate coverage. All sampling summaries below are existing registered evidence. No cells were regenerated or regraded. The measurements here are from the fixed probes. The lead relayed the independent guard classification after the initial reading.

| Candidate | Disposition and scope |
|---|---|
| D-027 | S1. C10 grants levels across five designs and direct ratios in one. The measured ATE is a positive control. |
| D-028 | S1. T04 grants levels for targeting within each fold. The RR request is refused. |
| D-029 | S3. T11 sends readers to an ATE study for levels. Two secondary studies directly measured both levels, refuting an unmeasured-interval claim. |
| D-030 | S1 on estimated mechanisms. Empty guard grants the corrected engine's validation to two unmeasured hazard level intervals. The ordinary hazard difference has separate evidence. |
| D-031 | Map to EFA-038 / X221. Native iterative G32 grants the two arm risks through the existing arm-insensitive assignment. No new finding number. |
| T16, T13, T14 | No new finding from the specified controls. |

## Reproduction conditions

[Wave log](runs/wave-support-full.txt) at plans `17bcf91ce17d1663dcf62d0f80755703b774a18b`, evidence packet `494d0b2b986`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Locked Debian 12 x86-64 worker, eight cores, 31 GiB usable, one thread per pool, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1. The audit-directory command was `bash briefs/short.sh support-full "$REV"`. Its two fixed invocations were

~~~sh
python -u -B -I probes/D/arm_scope.py "$root"
python -u -B -I probes/D/guard_scope.py "$root"
~~~

Here `root` is the library checkout. Both exited zero with empty stderr, including the intentionally caught refusals. The [arm script](probes/D/arm_scope.py) uses data seed 78021 and the [guard script](probes/D/guard_scope.py) uses 78022. The fixed estimator seed is 0. Short extracts below use the corresponding script's imports and helpers. All reported intervals are 95%. The supported estimates issue influence-curve intervals. F44 also issues intervals here, with `sparse_arm_plugin` and an experimental label. The normal supported reason says the row covers the configuration and conditions inference on learner convergence.

The common promise is [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L248). It includes the question in the setup and asks whether a study checked coverage of “this kind of interval for this kind of fit”. It says “The label names the study”. Each disposition below checks the target, the algorithm and the possibility of independent evidence for the actual interval.

### D-027: Derivative C-TMLE grants ATE evidence to arm means and direct ratios

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** `CTMLE(strategy="derivative")`, C10.in_sample, C10.stacked, C10.multi_arm, C10.missing_outcome and C10.clustered
- **Location:** `src/cleverly/_support_rows.py:2552–2598` grants `families=("P1", "P2")` on the three-arm row and `families=("P1",)` on the other four. `src/cleverly/_support.py:1903–1915,1968–1985` puts `"ey": "P1"` with ATE and `"rr": "P2"` with OR.

**What is wrong.** Twelve supported intervals cite only `ctmle-derivative` outside its scored targets. These are ten arm means and the direct RR and OR for arm 1 versus 0. The label omits any target restriction.

**Why it is wrong.** The [derivative adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/ctmle_derivative_properties.py#L180-L181) selects `"ate[1.0 vs 0.0]" if self.law.k > 2 else "ate"`. Lines 326, 340–358 and 392–394 assign and read that estimand. The [primary constructor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/canonical_ctmle_derivative.py#L278-L295) asks for `estimands=("ate",)` as well. The declared pair and pipeline comparisons are binary in-sample ATE comparisons. The [property rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/ctmle_derivative/properties.csv#L2-L13) include the five corresponding designs at n = 2,000, R = 2,400. The multi-arm difference has coverage 0.949583 and SE ratio 0.999049. No second derivative study was located for these levels or ratios.

An error shared by both risks can cancel in the difference while changing both levels, their ratio and the ratio of their odds. Fitting the constituent means and checking the difference cannot establish that the [promised coverage check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L240) occurred for those other questions.

**Reproduction.** Arm command above, [records 1–7](runs/evidence/arm-scope.jsonl#L1-L7). The script reuses the property laws, design, learners, bounds, internal lasso selection and split settings. The target request varies.

~~~python
cells = {c.cell: c for c in props.cells()
         if c.family in ("interval_calibration", "clustered_inference")}
for request in [("ate", "ey"), ("rr",), ("or",)]:
    r = check_derivative(cells["multi_arm"], request)
    for name, e in r.estimates.items():
        print(name, e.psi, e.ci, e.support)
~~~

Expected support for the measured ATE and experimental labels or an explicit lack-of-measurement qualification for the other targets. Observed all five entries below supported with empty limits.

| Three-arm estimate | Estimate [interval] |
|---|---|
| ATE 1 vs 0 | 0.160982 [0.104841, 0.215664] |
| EY0 | 0.414473 [0.377868, 0.452047] |
| EY1 | 0.575455 [0.532187, 0.617597] |
| RR 1 vs 0 | 1.388402 [1.238520, 1.556422] |
| OR 1 vs 0 | 1.914866 [1.524553, 2.405106] |

The four outputs reading arm 2 (its mean and ATE, RR, OR versus 0) are experimental under F44, about 89 effective rows against a 160 floor. No unsupported assurance was observed on those targets. Records 4–7 all issued supported intervals for the following estimates.

| Binary design | ATE | EY0 | EY1 |
|---|---:|---:|---:|
| In sample | 0.151016 | 0.413221 | 0.564238 |
| Stacked | 0.151797 | 0.412321 | 0.564118 |
| Missing outcome | 0.160476 | 0.393439 | 0.553915 |
| Clustered | 0.112545 | 0.451042 | 0.563587 |

**Plausibility and limits.** All seven fits warn about the internal L1 propensity procedure superseding the supplied learner. The existing in-sample and cluster qualifications concern other features. None describes the target gap. These are direct public requests on the calibration laws, without any custom function, post-fit contrast, changed penalty pair or hypothetical third-arm overlap. The finding is about the stated scope of validation. The probes establish no numerical failure.

**Impact.** Users can report an absolute risk, risk ratio or odds ratio as coverage-checked by the derivative study, including on its own three-arm design.

**Suggested fix.** Limit C10 to the measured contrast for each design until direct evidence is registered for each additional target.

**Related.** EFA-088 concerns arbitrary functions passed to `TMLEResult.contrast()` and the `derived` grant on T02.binary. Here the constructor requests `rr` or `or` alone and C10.multi_arm expressly grants P2. Restricting the custom-contrast route would leave these requests. EFA-034 and EFA-036 concern different ordinary TMLE options. EFA-076 concerns a stale historical reading for C10.in_sample.

---

### D-028: Fold-targeted CV-TMLE grants both arm means the ATE study's support

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** T04, two-fold point TMLE with fold targeting and fold evaluation
- **Location:** `src/cleverly/_support_rows.py:393–401`, `families=("P1",)`, `splitting=("fold_targeted_evaluated",)`. `src/cleverly/_support.py:1903–1915,1968–1985` maps both level and difference requests to P1.

**What is wrong.** Both EY0 and EY1 name `fold-targeted-cvtmle` as their sole support. This study scores the ATE.

**Why it is wrong.** The [primary study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/fold_targeted_cvtmle.py#L37-L56) declares `SUPPORTED = ("ate",)`. Its [committed summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/zepid_cvtmle/summary.csv#L1-L3) reports Python ATE coverage 0.958125 at n = 1,000 over 1,600 paired draws. The generated-fold property tests use `fold_targeted_cvtmle_properties.py:28–33,45–57`, `cvtmle_properties.py:41–101` and `evidence/properties.py:255` under `tests/studies/`. They use the ATE default, including on the bounded-law and overfitting cells. The other explicit fold-targeting study, `learned_rule_compositions`, reads `ey_learned_rule[learned rule]` through `_learned_rule_compositions_law.py` and `_learned_rule_law.py`. That is a different intervention. A pooled targeting study changes the update. Neither supplies the two fixed-arm checks promised for this fit.

**Reproduction.** Arm command, [records 8–9](runs/evidence/arm-scope.jsonl#L8-L9), n = 1,000.

~~~python
settings = dict(cross_fit=True, cv_evaluation=True, n_folds=2, targeting_scheme="fold")
r = simple(("ate", "ey"), **settings)
for name, e in r.estimates.items():
    print(name, e.psi, e.ci, e.support)
simple(("rr",), **settings)
~~~

Expected support for ATE only or an explicit qualification on the levels. ATE 0.032461 [−0.028580, 0.093501], EY0 0.522077 [0.478499, 0.565323] and EY1 0.554538 [0.510626, 0.597615] all returned supported with empty limits. No warnings. RR raises `CapabilityError` X61 because the nonlinear averaged score is unsolved. That boundary works.

**Plausibility and limits.** The fixture checks the public split and target routing. It does not recreate the zEpid-supplied partition or its law. The ATE can conceal common arm errors. The two estimated levels can be sensible while their separate calibration remains untested.

**Impact.** A two-fold CV-TMLE analyst can cite an ATE comparison as the validation of either treatment's absolute event risk.

**Suggested fix.** Restrict T04 support by estimand or supply and cite separate fold-targeted arm-mean checks.

**Related.** EFA-049 addresses a pooled result citing a fold-targeted study. Here targeting and evaluation are both within fold and the study's target is the problem. D-027 shares the P1 grouping but has separate rows, estimators and study contracts.

---

### D-029: T11 points arm-mean users to a study of the difference

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** T11.in_sample, T11.stacked, T11.fold_evaluated arm-mean citations
- **Location:** `src/cleverly/_support_rows.py:483–505` assigns `["clustered-few-cluster-tmle"]` to P1. Lines 8831–8849 describe separate floor-setting studies and say each “licenses none and moves no label”.

**What is wrong.** Five supported level intervals give a reader only the clustered contrast study in `evidence`. The two studies that directly check the arm means in these families are missing from their explanation.

**Why it is wrong.** The [cited adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/clustered_few_cluster_properties.py#L114-L119) selects ATE on all three point paths. Lines 181 and 220–233 read only that estimate. The [support guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L240) promises to name the study checking the user's kind of interval. The contrasts do not answer a level question. There is substantial positive evidence elsewhere.

| Estimated propensity, equal10_arms, J = 30 | [few_cluster_arm_means/properties.csv](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/few_cluster_arm_means/properties.csv), R = 6,000, EY0 / EY1 | [few_cluster_point_estimands/properties.csv](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/few_cluster_point_estimands/properties.csv), R = 8,000, EY0 / EY1 |
|---|---|---|
| In sample | 2021, 2201 · 0.95950 / 0.96233 | 23654, 23969 · 0.95925 / 0.95988 |
| Stacked | 3811, 4031 · 0.96517 / 0.96767 | 73244, 73559 · 0.96413 / 0.96463 |
| Fold evaluated | 1482, 1552 · 0.96550 / 0.96733 | 5845, 5985 · 0.96363 / 0.96350 |

Entries give line numbers and committed coverages. All twelve positive `t_reference` cells passed at n = 300, with five folds where split. Both arms carry the cluster effect in this law. For example, line 4028 of the first file gives coverage 0.73167 on the stacked EY1 IID control against 0.96767 on its clustered positive. The [arm study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/few_cluster_arm_means.py#L11-L40) describes the laws and counts. The [property adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/few_cluster_arm_means_properties.py#L10-L22) explains the gates. The [registry rationale](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L8831-L8849) distinguishes setting `POINT_ESTIMAND_FLOORS` from licensing a support row.

**Reproduction.** Arm command, [records 10–12](runs/evidence/arm-scope.jsonl#L10-L12), 30 clusters of ten.

~~~python
for cross, cv in [(False, False), (True, False), (True, True)]:
    r = simple(("ate", "ey"), clustered=True, cross_fit=cross,
               cv_evaluation=cv, n_folds=5)
    for name, e in r.estimates.items():
        print(name, e.psi, e.ci, e.support)
~~~

Expected level-specific evidence or an explanation of which study sets each floor. All supported levels cite only `clustered-few-cluster-tmle`. No warnings.

| Path | EY0 [interval] | EY1 [interval] | ATE control |
|---|---|---|---|
| In sample | 0.506981 [0.412194, 0.601768] | 0.636425 experimental F44 | 0.129444 experimental F44 |
| Stacked | 0.505449 [0.411312, 0.599586] | 0.637206 [0.551992, 0.722419] | 0.131757 supported |
| Fold evaluated | 0.505449 [0.407047, 0.603851] | 0.637206 [0.546037, 0.728374] | 0.131757 supported |

**Plausibility and limits.** The public fixture tests routing on equal clusters. It does not replay the latent law. The in-sample F44 reason reports about 132 effective rows against 160. The limits do warn that the cited study predates the leverage adjustments and awaits rerun, and describe cluster sizes and imbalance. The stacked limits mention the adaptive learner study. These qualifications leave out the source of the arm-mean evidence. Direct registered checks refute S1 for unmeasured levels on the challenged designs. They do not independently authorize changing the support label or extending it to smaller J.

**Impact.** An analyst trying to verify the supported arm means can find only contrast measurements in the named study, and may miss both the measured levels and the basis of the floors.

**Suggested fix.** Explain the arm-mean floor evidence alongside the row's existing citation, separately identifying its role and the pending rerun.

**Related.** X54 parts (k) and (l) supply the counterevidence. EFA-055 concerns coverage under concentrated treatment benefit, a different question.

---

### D-030: Empty survival guard gives ordinary hazard risks the corrected engine's validation

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** `SurvivalDRTMLE(guard=())` with estimated mechanisms, G51.estimated
- **Location:** `src/cleverly/longitudinal/drift.py:1588–1589,1663,1931–1935,2001–2005` fixes `_support_engine` at `("drtmle", "univariate")` even on `return super()._hazard_block(`. `src/cleverly/_support_rows.py:7852–7908` assigns the drift study by engine.

**What is wrong.** Disabling the drift correction leaves both issued ordinary hazard risk intervals supported by the drift-corrected study's coverage, calibration and iteration-limit frequencies. The corrected study directly checks both risks and their difference for its own algorithm. The two uncorrected risk intervals have no corresponding calibration. The difference alone has separate ordinary hazard evidence.

**Why it is wrong.** The [public argument](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/drift.py#L1588-L1589) says “`()` runs hazard `LTMLE`”. The [registered study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/survival_dr_tmle.py#L33-L36) explicitly distinguishes the reported hazard comparison. Lines 208–234 use the same learners and folds. The [primary tests](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/survival_dr_tmle/performance-tests.csv#L8-L10) score the corrected engine on all three targets over 6,000 draws per cell. The [paired table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/survival_dr_tmle/paired-difference.csv#L8-L10) includes the hazard point estimates in RMSE and paired differences. It gives no hazard interval coverage. Such point comparisons cannot justify reporting the corrected fit's calibration as the disabled algorithm's evidence.

**Reproduction.** Guard command, [records 1–3](runs/evidence/guard-scope.jsonl#L1-L3). Same L-S sample, t = 5, estimated nuisance functions, ten folds and study bounds.

~~~python
from tests.studies import survival_dr_tmle as study
data = study.draw_from_seed("both_4k", 4000, 78022)[0]
for guard in [("Q", "g"), ()]:
    panel = study.container(data, treatment=False, censoring=False)
    r = study.SurvivalDRTMLE(study.law.ARMS, guard=guard, **study.settings("both")).fit(panel)
    for e in r.estimates.values():
        print(e.psi, e.ci, e.support)
h = study.fit(data, "both_4k", study.HAZARD)
for e in h.estimates.values():
    print(e.psi, e.ci, e.support)
~~~

Expected the empty guard's evidence to describe ordinary hazard targeting. All nine estimates were supported, with no warnings.

| Fit | Risk a1 | Risk a0 | Difference [interval] | Row |
|---|---:|---:|---|---|
| Full guard | 0.644366 | 0.567095 | 0.077271 [0.053751, 0.100692] | G51.estimated |
| Empty guard | 0.643396 | 0.566395 | 0.077001 [0.053001, 0.100906] | G51.estimated |
| Ordinary hazard | 0.643396 | 0.566395 | 0.077001 [0.053001, 0.100906] | G32.survival_per_horizon |

The empty and ordinary paths agree to the recorded precision on all points and interval endpoints. Both guard settings name `survival-dr-tmle`, including coverage 0.942–0.953 and the drift loop hitting its cap in 10.7% of 1,000-row fits and 2.8% at 16,000. There is no such loop on the empty path. Ordinary hazard names `point-survival-curve-crossfit` with empty limits.

**Plausibility and limits.** G32 supplies separate t = 5 contrast evidence, so the difference has a citation defect only. The initial attribution-only reading overlooked that this defense fails for both risks. Restricting G51 to the targets it actually scored would still admit both hazard risk intervals because the corrected study scores all three names. The empty guard must select the correct engine first. D-031 traces the separate failure to distinguish targets even on the native engine. Neither the data nor the limits warn that the displayed level checks concern another algorithm. We make no claim of bad numerical inference or incorrect convergence from one draw. This probe used the respective constructors' defaults where the study supplies no explicit setting. The source branch explains the route independently of numerical equality.

[Records 4–6](runs/evidence/guard-scope.jsonl#L4-L6) repeat the comparison on `known_4k` with treatment and retention declared and W2 omitted from the hazard model. Full and empty guards cite G51.declared, which expressly states that the drift block is zero with all factors declared. Their differences are 0.061189742 and 0.061190234. The native hazard difference equals the latter and its two risks also agree with the empty path. Native hazard issues all three as experimental, with no row, citing the absent known-treatment and known-censoring qualifiers in nearest G32. The declared route has an explicit equivalence rationale and the small differences preclude claiming bitwise identity with the full guard. No separate invalidity finding follows. [Records 7–9](runs/evidence/guard-scope.jsonl#L7-L9) reject Q only, g only and the reversed pair with `CapabilityError` X62, consistent with the restriction at `drift.py:112,1832–1833`.

**Impact.** A user disabling the correction with all mechanisms estimated can cite passing checks of the corrected risks as validation of two unmeasured ordinary hazard risk intervals.

**Suggested fix.** Derive the support engine from the executed branch, retain any documented declared-factor equivalence explicitly and check each hazard target against its own evidence.

**Related.** EFA-040 concerns a different G30 secondary citation. D-031 is independently reachable without this guard option.

---

### D-031: Cross-fitted per-horizon hazard LTMLE gives absolute risks the difference's support

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** G32.survival_per_horizon, native hazard LTMLE, unweighted binary held treatment at visit 5
- **Location:** `src/cleverly/_support_rows.py:5774–5795` specifies `cells=["survival_t5_per_horizon"]` on the per-horizon row. `src/cleverly/longitudinal/estimator.py:5614–5621,5686–5693,5927–5941` uses `support_for(classification, status, reference_df, policy=policy)` for both levels and differences without their individual target.

**What is wrong.** Both separate visit-5 risk intervals cite the cross-fitted iterative calibration for the risk difference. The level intervals carry no target qualification. This assignment occurs directly in ordinary LTMLE.

**Why it is wrong.** The [method evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-survival-curve-crossfit.md#L76-L89) identifies the visit-5 difference as the per-horizon calibration target. Its cross-fitted adapter `tests/studies/point_survival_curve_crossfit_properties.py:55–62,90–133` delegates to `point_survival_curve_properties.py:223–230,304–326,662–718`. The [target map](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/point_survival_properties.py#L116-L122) selects `common.contrast_name("arm1", "arm0", 5)`. The calibration reads `result[ESTIMAND[label]]`. Only `label == "survival_t5"` enters the joint checks. The iterative [positive](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve_crossfit/properties.csv#L10) passed with coverage 0.952917 and SE ratio 1.02963 at n = 2,000, R = 4,800, five folds. The method page discloses that this particular positive has no dedicated control. The finding concerns which target it measures.

The strongest counterargument is that both arms really do appear in the [primary results](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve_crossfit/summary.csv#L7-L10), with t = 5 coverage 0.959375 and 0.948125 in 1,600 draws. That [primary fit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/canonical_point_survival_curve_crossfit.py#L47-L62) uses `ALGORITHM = "one_step"` (applied at lines 149–158), the sibling G32.survival algorithm. The dedicated iterative study `canonical_point_survival_hazard.py:211,235` uses one fold. The secondary G51 paired comparisons in D-030 retain ordinary hazard point estimates without checking coverage. The separate node-bounds study uses in-sample pooled hazards and the ratio-trim study checks a trimmed point target. None supplies the missing cross-fitted iterative level checks. A common error can cancel in the measured difference.

**Reproduction.** Guard command, [record 3](runs/evidence/guard-scope.jsonl#L3), using the study helper's native branch alone.

~~~python
from tests.studies import survival_dr_tmle as s
data = s.draw_from_seed("both_4k", 4000, 78022)[0]
h = s.fit(data, "both_4k", s.HAZARD)
for name, e in h.estimates.items():
    print(name, e.psi, e.ci, e.supplies_inference, e.support)
~~~

Expected the measured difference supported and each absolute risk experimental or explicitly qualified. Both risks, 0.643396 [0.623800, 0.662523] and 0.566395 [0.544990, 0.587556], and the difference 0.077001 [0.053001, 0.100906] issue supported intervals with only `point-survival-curve-crossfit`, no limits and no warnings.

**Plausibility and limits.** The fixture uses L-S at n = 4,000 with ten folds. The gap follows from the target selection in G32's own five-fold study, independently of transporting its law or fold count. The claim is confined to these two visit-5 levels. It neither challenges the measured difference nor assumes anything about earlier visits or observed undercoverage.

**Impact.** A user reporting absolute risk under either treatment can mistake difference calibration for validation of each arm's forecast.

**Suggested fix.** Pass the individual target to hazard support, preserving the iterative contrast and one-step evidence separately.

**Related.** Map D-031 to EFA-038 / X221 as a scope extension. The same per-estimate omission was previously shown on weighted G15 and G31, whereas G32 here is unweighted and cross-fitted. Changing the guard dispatch in D-030 alone leaves this native path. EFA-040 concerns a different G30 citation.

---

## Other fixed controls

[Arm records 13–15](runs/evidence/arm-scope.jsonl#L13-L15) use the same ten-fold MAR sample at n = 2,000. T16.natural_course supports the marginal observed mean 0.662739 [0.638782, 0.685889] and all three stratum means. `tests/studies/stratified_incremental_msm_properties.py:589–612,842–853` and `tests/canonical/npcausal_stratified_incremental/properties.csv:194,197,200,203` check those targets. The marginal PAR 0.088259 and PAF 0.133174 and their six stratum estimates retain the same row name. All eight issue experimental intervals under X53 with the reason “No audited result covers baseline strata.” Row matching alone would have misclassified this control.

[Arm records 16–17](runs/evidence/arm-scope.jsonl#L16-L17) use the same complete stratified draw at n = 2,000. Each returns ATE and both means overall and for V = 0, 1, 2. T13 supports ten, with ATE and EY1 in V = 2 experimental under F44 at about 120 effective rows. T14 supports all twelve. Both routes cite `canonical-stratified-tmle` and `band-t-reference` on supported outputs. The in-sample primary expressly includes stratum means. `tests/studies/stratified_tmle_properties.py:9–20` distinguishes separate stratum calibration, the in-sample 24-member joint check and the stacked 12-member joint check at R = 2,400. The stacked stratum ATEs have individual calibration there. Membership in a joint check alone establishes neither individual calibration nor its failure. These two fixtures are controls for routing and target membership only.
