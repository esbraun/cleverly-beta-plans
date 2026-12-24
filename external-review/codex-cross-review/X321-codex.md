_Codex cross-review, 2026-12-23. Row X321, commits `e4fbbc29...c2a1d7be`. Model gpt-6.3-astra, medium effort, 4.2 minutes. This is a rerun after a technical stop. The text below is unedited._

**Verdict — Changes required.** The confidence-level restrictions largely work, but the evidence does not justify every positive reading, and the new study has gaps in its acceptance gates.

**3 blockers · 4 major · 1 minor**

## Findings

### 1. Blocker — The registry claims nominal one-sided coverage that the evidence contradicts

`src/cleverly/validation/_interpretation.py:2931,3271`  
`docs/technical-reference/validation-methods.md:2054-2057`

**Input.** S7, the optimal-rule value with known treatment mechanism, at `level=0.975`, `cf_y=0.3`, `cf_d=0.2`, `rho=1`, with a supported estimate.

The registry licenses this configuration and says its one-sided 97.5% limits covered at the nominal level.

The existing evidence directly contradicts that sentence. `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:162` reports a 99% interval of **0.9527–0.9687** for the upper limit's one-sided coverage. Its upper endpoint is below 0.975. The new pilot independently records 7,720 successes in 8,000 draws, or **0.965** (`tests/studies/ovb_limit_default_level_pilot.csv:47`).

The original calibration verdict concerns the two-sided interval around each endpoint. A 95% two-sided coverage probability permits unequal tail errors. For example, errors of 1% and 4% give 95% two-sided coverage and one-sided coverages of 99% and 96%.

The SG rows have an additional mismatch. Their original study constructs a symmetric normal interval at `tests/studies/ovb_limit_coverage.py:389-390`. The shipped interval can use MOVER, range-logit and leverage correction. Matching the nominal quantile does not make these the same limits.

**Confidence:** High.

**Smallest fix.** Withdraw the assertion of measured nominal one-sided coverage. Describe precisely which two-sided calibration passed and disclose the observed one-sided shortfall. Require the actual one-sided evidence before licensing that empirical claim, including for SG.

### 2. Blocker — A refused bound can retain an L2 license on the result object

`src/cleverly/sensitivity/omitted_variable.py:2122-2123,3740-3743`

**Input.** An otherwise licensed O1 response fit, narrow outcome model, `level=0.975`, `nu2_estimator="plugin"`, at the measured strength.

The plug-in branch sets `limit_refusal` because its influence calculation lacks the additional mechanism term. The confidence-limit accessors consequently refuse.

Nevertheless, construction of `SensitivityBounds` unconditionally calls `_limit_reading`. Its arguments contain the configuration, strength, level and support label, with no information about the refusal. The O1 row therefore returns `licensed=True`, `rung="L2"`.

The dictionary and summaries suppress the reading because `_limits_derived` is false. The stored object still exposes the positive reading. This also affects the general case of an absent limit curve.

The existing plug-in refusal test at `tests/unit/test_omitted_variable_part_g.py:641` checks the refusal without checking the license at a measured level.

**Confidence:** High.

**Smallest fix.** Populate both bound readings only when limits have actually been derived. Add a measured-level refusal test covering the object, saved copy, dictionary and both summaries.

### 3. Blocker — A missing low-level control can pass as perfect evidence of undercoverage

`tests/studies/ovb_limit_default_level_properties.py:192,307-310,328-337,402-404`

**State.** A measured-strength cell has missing `covered_850` values on its reported draws, while its other flags are intact.

`rows_of` permits a missing low-level flag by supplying `NaN`. `_count` uses pandas' default sum, which skips missing values. `_family` retains the full group size as the denominator.

With 20,000 missing flags, the control therefore reads zero successes in 20,000 trials. Its two-sided 99% Clopper–Pearson upper endpoint is

\[
1-0.005^{1/20000}\approx0.000265.
\]

That easily passes the required upper endpoint below 0.92. The control has established nothing about the 0.85 limit.

The synthetic tests exercise biased limits and confused levels, but do not exercise absent required flags. The failure-accounting rule also reads this same erroneous coverage.

**Confidence:** High.

**Smallest fix.** Require a complete binary flag for every requested level on every reported row before summarization. Permit absent controls only at the default strength, where they are deliberately unrequested. Add missing-column-value mutation tests.

### 4. Major — The proposed study can pass while the population being licensed fails its coverage band

`tests/studies/ovb_limit_default_level_properties.py:358-380,389-405`  
`plan.md`, section 5, “In scope”

**State.** Consider 20,000 reported draws, with 18,200 inside the registry row and 1,800 outside. Suppose all 1,800 outside draws cover and 16,720 inside draws cover at the default level.

| Quantity | Result |
|---|---:|
| In-scope share | 91.0% |
| Overall coverage | 92.6% |
| In-scope coverage | 91.87% |

The 99% lower confidence endpoint for the in-scope share is approximately 90.46%, above its 90% floor. Overall coverage has a 99% interval of approximately 92.1%–93.1%, inside the registered band. Both gates pass.

The coverage of the draws actually eligible for the license is below 92%. The code computes that quantity but assigns it no verdict.

This is a limitation of the planned design itself. The distinction matters because the event, width and support conditions can select draws according to features associated with estimation error.

**Confidence:** High.

**Smallest fix.** Gate coverage among reported, in-scope draws as well. Retain the unconditional coverage and the refusal and scope-share gates. Recompute the design probability using the resulting effective sample sizes.

### 5. Major — The design test does not establish its claimed joint pass probability

`tests/unit/test_ovb_limit_default_level_design.py:437-507`

**State.** The declared 20,000-draw property phase and 4,000-draw primary phase.

The test multiplies marginal predictive probabilities across levels, strengths, endpoints and families. Those events share draws, and several are mathematically nested. The product assumes independence without establishing it.

There are two further discrepancies.

- Coverage and paired-gain probabilities use `planned` even for S5, where refusals reduce the number of reported limits. The smaller `reported` count is calculated afterward.
- The primary probability calculation covers standardized bias. It checks the pilot SE ratio against a fixed range but does not calculate the primary coverage-gate probability or the probability of passing the SE-ratio gate. Both affect the primary verdict at `tests/studies/evidence/performance.py:233-234`.

Consequently, passing the 0.90 assertion does not demonstrate the acceptance criterion stated in the plan. This does not establish that 20,000 draws are insufficient.

**Confidence:** High.

**Smallest fix.** Use a conservative joint lower bound from all marginal failure probabilities, or a reproducible joint predictive calculation preserving shared draws. Include the actual primary gates and refusal-adjusted counts.

### 6. Major — An in-sample learned-rule width disappears from the limit explanation

`src/cleverly/validation/_interpretation.py:3884-3887,4260`  
`src/cleverly/_design_width.py:697-714,776-793`

**Input.** An in-sample learned-rule fit with a countable outcome design exceeding the learned-rule study's six-column limit, for example seven columns on 2,000 rows.

The estimate's support reason begins with “The rule was learned and evaluated on the same …”. `states_wide_design` explicitly excludes that sentence and recognizes only the ordinary outcome-model opening.

Consequently, `width_fault` returns `None`. The learned-rule configuration is already outside the registered cross-fitted rows, so the limit remains descriptive, but its reading records only the configuration fault. The bound and robustness summaries lose the width explanation.

This contradicts the width acceptance criterion and the statement at `docs/technical-reference/inference.md:689` that both limits name the width. The existing width witnesses do not cover this separate support-reason format.

**Confidence:** High.

**Smallest fix.** Recognize the learned-rule width reason separately, preserving its distinct explanation about optimism from learning and evaluating on the same observations. Add a real in-sample learned-rule witness.

### 7. Major — Study D is declared but its registration and evidence checks are incomplete

`tests/studies/ovb_limit_default_level.py:197-247`  
`tests/studies/evidence/registry.py:616`  
`tests/unit/test_verdict_settings.py:75-85`  
`tests/unit/test_sensitivity_limit_coverage_registry.py:59-62`

**State.** The reviewed checkout contains the new study runner, pilot and design tests. Its canonical directory contains only `regenerate.py`. There is no registration in `registered()`, registered result, evidence page or second-study citation on an OVB row.

The multiple-study abstraction is also incomplete. `_cells` and `_measured` in `test_verdict_settings.py` interpret flattened cell names using `row.study_ids[0]`. For example, a second citation of `default_level_coverage/O1_ate_lower__default` would be looked up using the original study's identifier. The SG and learned-rule registry tests each select their original study's record.

The new second-study test checks pending rerun text. It does not test a red, missing or misspelt cell in the second study.

Keeping the default descriptive is conservative and consistent with the plan's interim fallback. The implementation does not complete the planned empirical decision or its acceptance tests.

**Confidence:** High.

**Smallest fix.** Keep `.95` descriptive until registration. Make evidence readers iterate over `(study, cells)` records and add the three second-study mutation tests. Complete registration and derive each rule's eligible levels from its passing cells.

### 8. Minor — The documentation incorrectly describes sparse-arm intervals as withheld

`docs/technical-reference/validation-methods.md:2014-2016`  
`docs/technical-reference/method-evidence/evalue-limit-coverage.md:79-82`  
`docs/technical-reference/method-evidence/ovb-limit-coverage.md:159-162`  
`tests/studies/ovb_limit_default_level.py:27-28`

**Input.** O2 `cde_z1` or E3 `rr[V=2]` with `inference="sparse_arm_plugin"`.

The status definition explicitly sets `interval="shown"` at `src/cleverly/_inference_status.py:1757`. The interval is experimental and remains available.

The committed pilot confirms the distinction for O2 `cde_z1`: 400 draws, zero refusals and zero in-scope draws (`tests/studies/ovb_limit_default_level_pilot.csv:8-9`). The study successfully read the limits.

Removing those citations is defensible. The stated explanation for doing so is false.

**Confidence:** High.

**Smallest fix.** Describe the interval as experimental and outside the registered influence-curve configuration. Assert that the sparse-arm witness supplies inference while its sensitivity reading remains descriptive.

## Checked and found sound

- **Estimands and influence-curve signs — no finding.** The new study uses the signed endpoint adjustment, the existing fold-specific targets and the appropriate endpoint comparison direction.
- **Critical values and degrees of freedom — no finding.** A one-sided `.975` normal limit uses approximately 1.959964, and `.95` uses approximately 1.644854. The change preserves the existing interval-reference and degrees-of-freedom calculations. The `.5` boundary now refuses explicitly.
- **Strength calculations — no finding.** The measured multiplier is \(\sqrt{0.075}=0.2738613\). The default multiplier is approximately 0.0304604. The robustness-value route uses its own multiplier and treats an unreachable value as lacking a single measured strength.
- **Ordinary width propagation — no finding.** Countable wide designs, unread designs, combined E-value support, narrow plain fits and ordinary cross-fitted fits follow the intended branches.
- **Level propagation — no finding.** The three instruments receive their requested levels. The marginal grid preserves its studied gamma independently of level.
- **Weights, clusters and repeated splits — no finding.** The inspected registry restrictions and feature construction exclude unmeasured compositions. The learned-rule split-mean route retains its separate rule.
- **Stored robustness causes, summaries and plots — no finding** on the ordinary measured and descriptive paths, subject to findings 2 and 6.
- **Numerical preservation — no finding by inspection.** The production changes primarily affect licensing and explanations. I found no changed formula for an accepted estimate or limit.

## Could not check

- Runtime behavior, numerical equality against the base checkout, actual rendered figures or serialization round trips. I ran no tests or studies.
- Study D's realized coverage, refusal rates, joint pass probability or registration verdict. The reviewed checkout contains no registered results for it.
- External theorem statements or independent reproductions outside the permitted local worktrees.