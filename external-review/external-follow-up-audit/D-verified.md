# D · Support scope verified against the committed cells

- Audit pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, 2026-12-19. The GCP evidence worker used Linux 6.1.0-58-cloud-amd64, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1 and scikit-learn 1.9.1.
- Run the short Python examples from the pinned library root in its editable environment. Run the retained scripts from `external-review/external-follow-up-audit` with `LIB` set to the absolute library root. Their commands and output files appear in each entry.
- Confidence refers to the support decision or provenance. No one-fit difference measures bias or coverage. Replication counts below describe the existing study artifacts. S1 follows the explicit unmeasured-configuration rule of §9.
- D-003 supersedes the combined T21 entry in D-reconciliation.md. D-007 separates the bin-count cause. D-004 and D-006 are already EFA-028 and EFA-029. They concern attribution of numerical caveats and are excluded here.

## Findings

### D-003: T21 presents a larger capped dose shift as checked by the smaller-shift study

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** In-sample point TMLE with an additive shift and a known treatment density
- **Location:** `src/cleverly/_support_rows.py:695–705,3270–3288,3318–3323` (`cells=["continuous_modified_policy"]`), `src/cleverly/_support.py:4319–4320` (`if isinstance(policy, Shift) or is_identity_policy(policy): return "shift"`).

**What is wrong.** On the study's own dose scale, doubling the positive shift from 0.5 to 1 at the same upper cap of 3 leaves both the shifted mean and its contrast with the natural course supported. The limit discusses the type of map and says any cap keeps the label. It omits the tested shift sizes.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) describes simulation checks for the analyst's question. The [shift study's primary table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/continuous-modified-treatment-policies.md#L15-L26) measures natural course, +0.25 uncapped and +0.5 capped at 3. The committed contrast at +0.5 has coverage 0.96625 across 800 draws at n=2,000 (reported Monte Carlo SE 0.00638, `tests/canonical/lmtp_shift/summary.csv:3`). The property adapter targets +0.5 and its cap-removal control, with the same list of shifts (`tests/studies/canonical_shift_policies.py:32–51,133–137,221–235` and `tests/studies/shift_policy_properties.py:60,86–115`). Changing the shift changes which doses cross the cap and which outcome predictions enter the contrast. The +1 study for a learned density used cross-fitting, bounded outcomes and 40 bins on another row (`_support_rows.py:719–742`). The [map rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3062-L3070) explains which transformations are admitted. It gives no calibration range for T21.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, first two settings of `shifts()`. The model uses the study's own bin probabilities and quadratic outcome regression.

~~~python
from tests.studies import canonical_shift_policies as s
f, _ = s.draw_from_seed(s.SCENARIO, 2000, 191221)
law = s.shift_dgp(curvature=s.PRIMARY_CURVATURE)
edges = tuple(s.bin_edges(f.A.to_numpy(), 320))
for d in (0.5, 1.0):
    r = s.TMLE(policies=(*s.shifts()[:2], s.Shift(d, cap=3., name="capped")),
        density_bins=320, ratio="density", cross_fit=False, simultaneous=False,
        treatment_learner=s.OracleShiftDensity(law, edges),
        outcome_learner=s.QuadraticShiftOutcome(), max_iter=100, tol=1e-10,
        random_state=0).fit(f, outcome="Y", treatment="A",
                            covariates=list(law.covariate_names)).single()
    for k in ("ey_policy[capped]", "ate_policy[capped vs natural course]"):
        print(k, r[k].ci, r[k].support)
~~~

Expected a qualification or experimental label at +1. Observed T21 supported with influence-curve inference throughout. At +0.5 the contrast was 0.303217 [0.279587, 0.326608]. At +1 it was 0.454578 [0.417234, 0.491658] and the mean was 3.261205 [3.160422, 3.362351]. The warning concerned the separate uncapped +0.25 policy (`runs/evidence/independent.jsonl`). In `python -B probes/D/resolve_options.py "$LIB"`, removing that additional policy and drawing seed 712 left +1 and +2 supported without warnings. A scale map correctly read experimental (`runs/evidence/options.jsonl`).

**Impact.** An analyst deciding how far to increase a dose can mistake validation for the smaller intervention for validation of a larger one.

**Suggested fix.** State the tested policy grid at use and qualify departures unless a validated range accounts for treatment scale and support.

**Related.** X156-F8 closed a gap for non-shift maps and mentioned a negative learned-density shift. That map restriction works. This witness changes positive magnitude at fixed cap on the known-density row. D-007 holds the shift fixed.

---

### D-005: Per-arm outcome fits label unmeasured risk and odds ratio intervals supported

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE with `outcome_by_arm=True`, T53.in_sample.binary and T53.stacked.binary
- **Location:** `src/cleverly/_support_rows.py:4479–4525` (`families = ("P1", "P2")`), `src/cleverly/_support.py:1903–1915` (`"rr": "P2"` and `"or": "P2"`).

**What is wrong.** Direct risk-ratio and odds-ratio requests both receive supported intervals with the sole evidence `option-outcome-by-arm`. That study never evaluated either ratio interval.

**Why it is wrong.** [Per-arm outcome regression, Evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L1258-L1268) explicitly includes “the risk ratio and the odds ratio.” The [study's limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/option-outcome-by-arm.md#limitations) also include ratios. The declaration is `ESTIMANDS = ("ey1", "ey0", "ate")` (`tests/studies/_option_by_arm_law.py:75,342–363`). The three primary rows are those means and their difference (`tests/canonical/option_outcome_by_arm/summary.csv:2–4`). The calibration target is the ATE (`tests/studies/option_outcome_by_arm_properties.py:76,229`). The binary in-sample and stacked positives used 6,400 draws each at n=2,000 (`properties.csv:4,10` in that same folder). The exact-law witness that per-arm fitting actually occurs and the caveat about the pooled fit address model fitting. Neither would detect an error confined to a ratio interval.

**Reproduction.** `python -B probes/D/point_scope.py "$LIB"`, with each target requested separately.

~~~python
from tests.studies import _option_by_arm_law as law
for setting in ("binary_in_sample", "binary_stacked"):
    for target in ("ate", "rr", "or", "att"):
        model = law.estimator(law.SETTINGS[setting], estimands=(target,),
                              random_state=712, n_jobs=1)
        e = model.fit(law.draw("LB", 2000, 712), outcome="Y", treatment="A",
                      covariates=list(law.COVARIATES)).single()[target]
        print(setting, target, e.ci, e.support)
~~~

Expected supported ATE, experimental RR, OR and ATT unless the study measured them. ATE and ATT behaved as expected. Both ratios were supported without warnings. In sample RR was 1.182598 [1.065208, 1.312925] and OR was 1.331633 [1.114930, 1.590455]. Stacked RR was 1.179776 [1.062159, 1.310416] and OR was 1.326210 [1.109479, 1.585280] (`runs/evidence/point-scope.jsonl`). An independent joint request at seed 191253 confirmed the same labels and available intervals for both splits (`python -B reviews/D2.py "$LIB"`, `runs/evidence/independent.jsonl`).

**Impact.** A user fitting separate response models can cite a per-arm simulation as evidence for relative-effect coverage. The label does not disclose that extrapolation.

**Suggested fix.** Remove P2 from these per-arm rows pending direct ratio calibration and update the evidence statement.

**Related.** D-008 concerns a separate option and study. X149-F3 involved replicate weights. This check uses independent unweighted rows and requests ratios at fit time.

---

### D-007: A three-bin density approximation keeps T21's calibration label

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** In-sample density-ratio point TMLE, `density_bins` with known bin probabilities
- **Location:** `src/cleverly/_support.py:2254–2275` (`options["density_bins"] = density_bins_reading(estimator)` appears only in the out-of-fold branch), `src/cleverly/_support_rows.py:697–704` (`"density_learner_family": "known"`).

**What is wrong.** At fixed policy, sample, learner and law, reducing the density resolution to three core bins changes the reported interval. T21 still reports supported with a limit concerned only with policy maps.

**Why it is wrong.** The [study limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/continuous-modified-treatment-policies.md#limits) specify 320 bins in the primary comparison and 20 or 320 in property fits. See `tests/studies/canonical_shift_policies.py:49–84,221–235` and `tests/studies/shift_policy_properties.py:92–110`. The oracle gives exact conditional probabilities for the specified bins. The estimator still reconstructs a density within them. The [density-route description](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3144-L3159) warns how coarse bins affect the ratio. That general caution and the separate study page leave the user with an unqualified statement that the reported configuration is covered. This setting belongs to the estimator and can be changed without replacing the oracle.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, first and third settings of `shifts()`.

~~~python
from tests.studies import canonical_shift_policies as s
f, _ = s.draw_from_seed(s.SCENARIO, 2000, 191221)
law = s.shift_dgp(curvature=s.PRIMARY_CURVATURE)
policies = (*s.shifts()[:2], s.Shift(.5, cap=3., name="capped"))
for bins in (320, 3):
    edges = tuple(s.bin_edges(f.A.to_numpy(), bins))
    r = s.TMLE(policies=policies, density_bins=bins, ratio="density",
        treatment_learner=s.OracleShiftDensity(law, edges),
        outcome_learner=s.QuadraticShiftOutcome(), cross_fit=False,
        simultaneous=False, max_iter=100, tol=1e-10, random_state=0).fit(
            f, outcome="Y", treatment="A", covariates=list(law.covariate_names)).single()
    e = r["ate_policy[capped vs natural course]"]
    print(bins, e.psi, e.ci, e.support)
~~~

Expected an explicit scope limit or experimental label at three bins. Both read supported, with contrast 0.303217 [0.279587, 0.326608] at 320 bins and 0.300653 [0.276739, 0.324307] at three. The capped mean also read supported. The only warning concerned the uncapped +0.25 policy. See `runs/evidence/independent.jsonl`. Seed 712 with just the natural course and capped policy at four bins gave 0.334402 [0.311261, 0.357336], supported without warnings (`probes/D/resolve_options.py`, `runs/evidence/options.jsonl`).

**Impact.** An analyst coarsening the density grid to fit a memory budget sees no indication on the result that the cited study used substantially finer approximations.

**Suggested fix.** Include core bin resolution in the in-sample decision and disclose which resolutions the relevant interval study evaluated.

**Related.** D-003 concerns shift magnitude. X156-F8 addressed the map type on shift-only rows. The learned-density row already keys bin count, and this example does not rely on that route.


---

### D-008: Restricting treatment covariates leaves unmeasured ratio intervals labelled supported

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE with `treatment_adjustment`, T54.in_sample and T54.stacked
- **Location:** `src/cleverly/_support_rows.py:4558–4599` (`declared = {"treatment_adjustment": True}` and `families = ("P1", "P2")`), `src/cleverly/_support.py:1903–1915` (`"rr": "P2"` and `"or": "P2"`).

**What is wrong.** When the treatment model uses fewer covariates than the outcome model, both directly requested risk and odds ratios receive supported intervals. The sole cited study tested the arm means and ATE, including on the law where the covariate restriction is correct.

**Why it is wrong.** [Treatment-mechanism covariates, Evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L1427-L1433) names “the risk ratio and the odds ratio.” The [study's limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/option-treatment-adjustment.md#limitations) likewise include ratios. Yet `tests/studies/_option_adjustment_laws.py:69,323–355` declares `ESTIMANDS = ("ey1", "ey0", "ate")`, and `tests/canonical/option_treatment_adjustment/summary.csv:2–4` records only those three. `tests/studies/option_treatment_adjustment_properties.py:87,255` gives `TARGET = "ate"`. The two positive calibration cells at n=2,000 used 6,800 draws each (`tests/canonical/option_treatment_adjustment/properties.csv:12,15`). Computing a ratio from the same means does not check coverage of its interval. These cells would miss a change confined to ratio limits.

**Reproduction.** `python -B probes/D/point_scope.py "$LIB"`. On the study's LDA law the treatment mechanism uses W1 and W2 only. The outcome regression also reads Z. The following uses the low-level equivalent of the study's `treatment_adjustment`.

~~~python
from tests.studies import _option_adjustment_laws as law
for setting in ("lda_in_sample", "lda_stacked"):
    for target in ("ate", "rr", "or", "att"):
        model = law.estimator(law.SETTINGS[setting], 2000, estimands=(target,),
                              random_state=712, n_jobs=1)
        e = model.fit(law.draw("LDA", 2000, 712), outcome="Y", treatment="A",
            covariates=list(law.COVARIATES),
            treatment_covariates=list(law.SUBSET)).single()[target]
        print(setting, target, e.ci, e.support)
~~~

Expected an experimental label or scope qualification for the ratios. Observed supported in-sample RR 1.217985 [1.117927, 1.326998] and OR 1.473671 [1.245757, 1.743283]. Stacked RR was 1.216546 [1.115807, 1.326380] and OR was 1.469555 [1.240749, 1.740556], again supported. Both ATE controls read supported and both ATT controls experimental. No warnings. The limits explain the risks when the restriction is false. They do not address the absence of ratio calibration (`runs/evidence/point-scope.jsonl`). Joint requests at seed 191254 confirmed the labels and available influence-curve intervals (`python -B reviews/D2.py "$LIB"`, `runs/evidence/independent.jsonl`).

**Impact.** An analyst who correctly restricts the treatment model can treat the resulting relative risks or odds ratios as having passed an interval study on that restricted model.

**Suggested fix.** Limit these two rows to P1 until the study measures ratio intervals directly, and narrow the evidence pages accordingly.

**Related.** D-005 concerns a different option. X147-F1 concerned a duplicate treatment covariate. Neither a duplicate nor a false restriction is used here.

---

### D-009: A visit-5 RMST check also licenses the visit-4 difference

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Held baseline treatment, in-sample iterated-mean LTMLE, `result.rmst(..., versus=...)`, G14.survival
- **Location:** `src/cleverly/_support_rows.py:5545–5553` (`cells=["survival_t5", "rmst_5"]`), `src/cleverly/longitudinal/estimator.py:3195–3225` (`support_kind="restricted_mean" if key[1] is None else "restricted_mean_difference"`), `src/cleverly/_support.py:291–310` (`if kind not in row.kinds`).

**What is wrong.** On a fixed five-visit analysis, asking for the difference in restricted mean survival time through visit 4 keeps the support of the difference through visit 5. The calculation uses the requested horizon. The support decision only distinguishes a single arm's restricted mean from a difference.

**Why it is wrong.** The [point-treatment survival study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L203-L208) says `rmst_5` is the only licensing cell. It explicitly calls `result.rmst("arm1", 5, versus="arm0")` (`tests/studies/point_survival_properties.py:125–134,301–305,519–529`). The committed positive at n=2,000 covers 0.94896 across 9,600 draws (`tests/canonical/point_survival/properties.csv:17`). The primary outcomes are risks and risk differences, and the simultaneous-band check uses the risks and contrasts in the fit. Neither evaluates the visit-4 restricted mean difference.

The [restricted-mean table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L2331-L2357) explains the linear combination and lists support by design. On the unit grid the visit-5 difference sums the signed risk differences from visits 1–4. The visit-4 difference sums visits 1–3 (`longitudinal/estimator.py:3125–3136,3227–3241`). Equal and opposite errors at visits 3 and 4 cancel in the former sum and survive in the latter. The linear identity explains the calculation. It does not measure finite-sample coverage at the shorter horizon.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, unweighted branch of `held()`.

~~~python
from tests.studies import point_survival_properties as s
f = s.draw("survival_t5", 2000, 191214)
r = s.fit_label("survival_t5", f)
for e in (r.rmst("arm1", 5, versus="arm0"),
          r.rmst("arm1", 4, versus="arm0"), r.rmst("arm1", 5)):
    print(e.name, e.psi, e.ci, e.inference, e.supplies_inference, e.support)
~~~

Expected supported for the visit-5 difference and experimental for the unmeasured visit-4 difference and visit-5 level. The measured difference was 0.261188 [0.127541, 0.394835], supported. The visit-4 difference was 0.151706 [0.055151, 0.248261], also supported by G14.survival. The level was 4.037767 [3.943129, 4.132404], experimental as expected. The probe recorded usable influence-curve intervals and no warnings (`runs/evidence/independent.jsonl`). The row's numerical caveat concerns another weighting configuration and gives no restriction-horizon qualification.

**Impact.** A clinician selecting a shorter follow-up window after fitting the full survival curve can report the shorter RMST contrast as validated at that time.

**Suggested fix.** Include the restriction horizon when resolving support for a restricted-mean difference and qualify horizons beyond those measured, for both stored and post-fit estimates.

**Related.** EFA-028 concerns the wrong numerical caveat on this row. X182-F15 concerned decision count and known mechanisms. The analysis here always has the same five visits and treatment assignment.

---

### D-010: A weighted risk-difference study licenses a single arm's absolute risk

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Held baseline treatment, fixed weights, five-visit iterated-mean LTMLE, G15
- **Location:** `src/cleverly/_support_rows.py:5033,5134,5590–5599` (`weighting="fixed"` and `cells=["weighted_t5"]`), `src/cleverly/longitudinal/estimator.py:5927–5941` (`support_for(classification, status, reference_df, policy=policy)`).

**What is wrong.** The arm-0 risk at visit 5 is labelled supported by G15. Its one cited weighted cell evaluates only the difference between arm risks at that visit. G15 does state a finite-sample shortfall, but never says the arm-level interval was unmeasured.

**Why it is wrong.** The [calibration table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L176-L201) specifies a single estimand per label. `tests/studies/point_survival_properties.py:164–177,276–286,301–305,519–529` uses `common.contrast_name("arm1", "arm0", 5)` for `weighted_t5`. It weights by 1 + W1 / 2 and records just the selected estimate. Its joint calibration branch operates only for unweighted `survival_t5`. The primary arm risks are unweighted, and `clustered_t5` measures a different design. Even though both arms are fitted, an equal error in the two weighted risks cancels in their difference. Coverage of that difference cannot check either absolute-risk interval on its own.

The positive weighted contrast recorded coverage 0.956875 over 1,600 draws at n=2,000, with the upper SE-ratio confidence limit 1.07625 exceeding the 1.07 band (`tests/canonical/point_survival/properties.csv:26`). The study reports that outcome and a follow-up diagnostic. This finding makes no claim of undercoverage or a missing warning about that failed test. It concerns the different question answered by the reported arm risk.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, weighted branch of `held()`. The study helper assigns its fixed weights internally.

~~~python
from tests.studies import point_survival_properties as s
f = s.draw("survival_t5", 2000, 191214)
r = s.fit_label("weighted_t5", f)
for e in (s.estimate_of(r, "weighted_t5"), r["risk_regimen[arm0 @ t=5]"]):
    print(e.name, e.psi, e.ci, e.inference, e.supplies_inference, e.support)
~~~

Expected the stated-limit disposition for the measured contrast and experimental or an explicit lack-of-evidence qualification for the arm risk. Observed the weighted difference −0.125839 [−0.174370, −0.076437] and arm-0 risk 0.571438 [0.536480, 0.605698] both supported, both with influence-curve inference and no warning (`runs/evidence/independent.jsonl`). G15's recorded limit reads “The fixed-weight cell reads a finite-sample shortfall.” See `runs/D/grid_rows.jsonl` and `runs/evidence/aliases.jsonl`.

**Impact.** An analyst using population weights to quote absolute event risk can cite the validation of a between-arm difference as assurance for that population's baseline risk.

**Suggested fix.** Check weighted support at the individual estimand and visit before applying the contrast's label to other estimates, or validate the weighted arm risks separately.

**Related.** EFA-028 concerns placement of the contrast's numerical shortfall. Moving it will leave the arm-level evidence gap. D-009 concerns a different functional of an unweighted curve.

