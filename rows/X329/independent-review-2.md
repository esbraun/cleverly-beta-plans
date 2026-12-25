_Independent review, second pass, 2026-12-24. Row X329, cleverly-tmle commits `6c2842cc...d73cb5bb`. The text below is unedited._

**Verdict — Request changes.** The main count correction is sound, but the numerical evidence quoted by the new cautions does not establish their claims, and the cautions do not reliably follow the estimates they qualify.

**2 blockers · 3 major · 2 minor**

## Findings

### 1. Blocker — The coverage calculation uses the wrong interval

`evidence/coverage_by_label.py:11`, `evidence/marked_draws_read.py:5`, `src/cleverly/inference/influence.py:2413–2456`, `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:395–402`

**Failing input.** An S5 binary-outcome learned-rule value, including the draws selected for either caution.

Both evidence scripts determine coverage using an identity-scale normal interval, effectively `abs(psi - truth) <= 1.96 * se`. The library declares this target a bounded mean in `targets/builtin.py:1226–1228`, supplies its binary bounds in `estimators/tmle.py:11112–11118`, and forms its interval on the range-logit scale.

These intervals can disagree. At an estimate of 0.30 and SE of 0.02, the ordinary lower endpoint is 0.2608 and the logit lower endpoint is approximately 0.2623. A truth of 0.261 is covered by only the former.

The scripts therefore do not establish the advertised coverage of the library's intervals. This affects the 67% and 87% claims and the supporting comparison with the always-control estimate. It does not establish that the corrected percentages will differ substantially.

**Confidence:** High.

**Smallest fix.** Read the fitted estimate's actual `ci` against its draw-specific truth, including any applicable widening. Recompute the quoted figures or remove them until verified. Keep the standardized-error analysis as a separate diagnostic.

### 2. Blocker — The 46 draws combine different events and a selected sample

`evidence/labels.py:23`, `evidence/marked_draws.py:33,42–44`, `evidence/marked_draws_read.py:11–12`, `src/cleverly/_support.py:452–456`, `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:399–402`

**Failing state.** The reported S5 subgroup comprising 12 draws from the limit study and 34 from the larger study.

The 12 are selected by **zero observed treated followers** at the intermediate level. The 34 are selected by **zero treated probability under the population grid** of the fitted fold rules. The first condition permits rules that prescribe treatment to people who did not follow them. The second generally does not.

Furthermore, the larger study's reader selects from the union of a random sample and deliberately selected low-gain draws. This is also an issue for the 885-draw S4 comparison. The evidence does not establish that the selection captured every qualifying draw or preserved the conditional coverage distribution.

The arithmetic is plausible. The reported 0.588 implies 20/34, and 0.67 pooled implies another 11/12, giving 31/46 = 0.674. Even under an ordinary independent-binomial interpretation, the 99% Clopper–Pearson interval is approximately **0.474–0.837**. That interval would not account for the sampling and subgroup-selection issues. Neither the note nor the page communicates the uncertainty.

**Confidence:** High.

**Smallest fix.** Apply the production trigger to every draw of both studies, measure actual interval coverage separately, and report denominators, uncertainty and post-hoc selection. Pool only equivalent events. Until then, remove the numerical comparison from the user-facing note.

### 3. Major — Both caution texts describe assignments that the triggers do not measure

`src/cleverly/estimators/tmle.py:5525–5559`, `src/cleverly/_support.py:447–456`, `docs/technical-reference/inference.md:661–665`

**Failing inputs.**

- A rule assigns treatment to 100 people, none of whom receives it at the evaluated intermediate level. Many controls follow the rule. `one_treatment_rule` says the rule gives everyone the same treatment.
- A rule has 100 treated followers, one with inverse-probability weight 10 and 99 with weight 1. Its effective treated count is \(199^2/10099=3.92\). `one_sided_rule` says the rule assigns treatment to very few rows.
- On repeated splits, one split has only control followers and another has substantial followership in both arms. The aggregate can say that every row receives the same assignment. If another split has a small nonempty arm, the warning also suppresses the one-arm note.

The distinction matters for the explanation of selection. Low effective counts can arise from poor overlap or weighting even when the learned assignments are balanced. The implementation correctly restricts the calculation to followers, but the prose substitutes assignments for followers. The technical reference additionally asserts that the standard error is right, which the selected SE/SD comparisons cannot establish.

The optimal-rule route also uses these texts even though its target is the fixed optimal value, unlike the learned-rule value studied here.

**Confidence:** High.

**Smallest fix.** Describe the measured condition directly, using “in at least one split” where applicable. For example, “Among rows following the learned rule, one treatment has fewer than 20 effective observations.” Explain that the available selection evidence is specific to a simulation of learned-rule values. Qualify the optimal-rule message accordingly. Document the precedence when both conditions occur across splits.

### 4. Major — Supported stored copies lose the caution

`src/cleverly/estimators/tmle.py:1499–1512,5289–5290,5553–5559`, `src/cleverly/inference/influence.py:1213–1222`

**Failing input.** The supported S5 replicate 1 used in the new test, or replicate 629.

The condition is appended to the combined estimate after the individual estimates and CV reports have been built. `_carry_support` delegates to `carry_support`, which replaces a copy's support only when the reported label is experimental and the copy is supported.

Consequently, the new supported estimate carries the caution, while `result.repeats[0].estimates[name]` and the corresponding headline CV estimate retain their earlier, unqualified supported records. Copies already experimental also miss the new qualification.

This is particularly clear with one split, where the copy and reported learned-rule value represent the same estimate. The issue survives serialization because the divergent records already exist before saving.

**Confidence:** High.

**Smallest fix.** Propagate standing rule conditions independently of label demotion. For repeated fits, compute the conditions on each draw and combine them for the reported estimate. Preserve any separate experimental reasons on stored copies.

### 5. Major — Important tests cannot distinguish the intended fix from a broken implementation

`tests/unit/test_arm_leverage_compositions.py:660–694,813–817`, `tests/unit/test_learned_rule_ovb_limits_design.py:237–267`, `tests/unit/summary_fixtures/coverage.py:50–65`

**Failing mutations.**

- Remove the production call to `_validation_weights` for an unequal-fold fitted stratum. The new 6.28 test still passes because it constructs the normalized weights itself and directly calls `composition_count`. The separate parity test catches a general omission, but the boundary witness never checks the resulting label.
- Remove cluster counting from the fitted reporting path while retaining it in the helper. The cluster test still passes. It also checks inequalities rather than the derived cluster count or resulting support record.
- Remove both cautions altogether. The declared-rule negative test still passes. It checks neither `one_treatment_rule` nor a learned rule beside a known comparator.
- Replace the follower-based trigger with an assignment-based trigger that happens to agree on the three chosen S5 draws. The positive test does not distinguish these mechanisms. Its “treats none” check establishes only zero treated followers.
- Drop the caution from every stored copy or repeated aggregate. The new tests still pass. The summary fixture manually installs both conditions and exercises no trigger.

The intermediate-density test does have a useful mutation witness. It checks both orders and the divisors actually received.

**Confidence:** High.

**Smallest fix.** Add fitted boundary witnesses asserting counts, status and support together, including the unequal-fold stratum and clustered concentration. Add a case separating assigned from observed treatments, a weighted concentration case, mixed repeats, and checks of stored reports. Test the declared comparator beside a positively triggered learned value.

### 6. Minor — A truncation plot can omit a warning present elsewhere on its curve

`src/cleverly/plotting/_sensitivity.py:272–287`, `src/cleverly/sensitivity/positivity.py:1783–1793,1844–1852`

**Failing input.** A supported learned-rule truncation sweep where clipping changes an arm's effective count across 20, and the first displayed point carries no caution.

The sweep recomputes the counts and retains the condition in the appropriate rows. The plot reads only `reasons[0]` when all points are supported. With experimental points it instead uses the first experimental reason. Either choice can discard a rule condition present elsewhere.

**Confidence:** High.

**Smallest fix.** Collect distinct standing conditions across the displayed points independently of the experimental-label explanation. Identify the affected bounds where practical.

### 7. Minor — Floating-point comparison can demote an exactly-at-floor count

`src/cleverly/estimators/_arm_leverage.py:680,1060`, `src/cleverly/estimators/tmle.py:5550–5552`, `src/cleverly/inference/influence.py:1393–1403`

**Failing input.** Equal follower weights concentrated in exactly 20 equally represented clusters, or exactly 20 equally weighted followers in one arm.

The mathematical effective count is 20. The quotient of floating-point sums can evaluate just below it. For example, 40 equal weights \(1/0.45\), two per cluster, can produce `19.999999999999996` under pairwise summation. The strict comparison then demotes the estimate. The same problem can generate a spurious by-arm warning.

The underlying comparison predates this change, but the new cluster guard and caution expose additional boundary cases.

**Confidence:** Medium.

**Smallest fix.** Use a shared, narrowly tolerance-aware floor comparison for the label and caution. Add an equal-weight boundary witness and a genuinely sub-floor control.

## Checked and found sound

- **Prior finding 1 — no finding on headline normalization.** The 4/20/20/20/20 example gives \(90^2/1290=6.279\). The fold-stratum mass and marginal stratum-share factors are correct. Stacked reporting keeps the original weights. Fold-specific targeting follows the selected reporting scheme. Strata with fold-specific targeting are refused.
- **Prior finding 2 — no finding.** Each draw now reads its own intermediate density and treatment-observation divisor. The empty-scope and unreadable-count protections remain.
- **Prior finding 3 — no finding on the cluster formula.** The concentrated example gives approximately 39.21 effective rows and 3.94 effective clusters. Cluster identifiers follow the concatenated arm masks correctly. The lack of calibration of the cluster floor is disclosed.
- **Prior finding 4 — no finding.** The deterministic-on-sample stochastic case is documented in `_own_regime`. Fractional sampled densities retain the by-arm route.
- **Prior finding 5 — no finding on inclusion.** The evidence page now gives both one-sided coverage figures and the 461 reported-limit denominator.
- **Label isolation — no finding in the main fit.** The additional rule conditions leave the support label unchanged. Known-rule values and directly fitted contrasts do not acquire the learned-value trigger. Combining otherwise identical supported records preserves the label and conditions.
- **Estimation and inference — no finding in the production arithmetic.** The diff changes the support calculation and presentation. It does not change the fitted estimand, influence curve, variance, critical value or degrees of freedom. The interval discrepancy is in the supplementary evidence calculation.
- **Refits — no finding in the combined sweep calculation.** `_retarget_leverage` recomputes the count at the swept bounds. Repeated learned-rule sweeps and full-refit learned-rule bootstraps have explicit refusals.

## Could not verify

- The actual 4,000-draw S4 and S5 acceptance counts, the corrected conditional coverage percentages, or the paired default-level results. The local checkout lacks the required replicate parquet files and the evidence scripts' temporary output.
- Runtime behavior of the fitted boundary witnesses and serialization round trips. This was a read-only review with hand calculations, without running suites or studies.
- Whether the selected 34 zero-grid-share draws exhaust the corresponding subgroup of the larger study. The selection script does not demonstrate completeness.