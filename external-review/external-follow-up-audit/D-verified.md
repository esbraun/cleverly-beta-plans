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

