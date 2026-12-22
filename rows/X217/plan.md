# X217 Check relative effects with per-arm outcome models
Rev 2, 2026-12-22

## 0. Sources read

Order 200, S1, [scope](scope.md). The original audit at e42b72ba6b8a is in
`external-review/external-follow-up-audit-findings.md:598–631` (EFA-034), with the
independent joint check in `external-review/external-follow-up-audit/reviews/D2.md:46–57`
and setting aliases in `runs/D-3/cases.md:292–295` under that audit. Those aliases
identify configurations. They say nothing about which interval was checked.

All code and docs locators below refer to cleverly-tmle
`e88577adc2a52c09f2b17ed45d9a70abb5c99283`. The row thread reproduced on LB,
n = 2,000, seed 712, in sample and stacked. Direct and joint RR and OR, ATE,
and post-fit ratios and contrasts read supported on T53. ATT read experimental.

- `tests/studies/_option_by_arm_law.py:75,342–363` requests ey1, ey0 and ate.
  `tests/studies/canonical_option_outcome_by_arm.py:63,123–145,175` and
  `docs/technical-reference/method-evidence/option-outcome-by-arm.md:25–49`
  establish the three primary checks on binary LB **in sample**.
- `tests/studies/option_outcome_by_arm_properties.py:76,155–163,229,253–263`
  reads ate alone. The published property results on the same page at lines 55–85
  show four calibration positives at n = 2,000, 6,400 draws apiece. Returning
  both means as intermediate outputs gives no stacked mean coverage check.
  Projection rows and replicate-weight studies use different targets or designs
  (`src/cleverly/_support_rows.py:4074,4182,4254,4717–4743`).
- `docs/technical-reference/point-treatment-tmle.md:1224–1286` describes the fit,
  product remainder and current overclaim. This is an evidence correction to
  existing estimates. It needs no new theorem or external citation.

## 1. Scope and decision

Keep point TMLE, all numerical results, inference statuses and existing refusal
paths. Correct the support on ordinary iid binary-treatment fits with
`outcome_by_arm=True`. Under otherwise eligible conditions the Wald labels are

| T53 suffix | direct ATE | direct ey1 and ey0 | direct rr and or |
| --- | --- | --- | --- |
| in_sample.binary | supported | supported by primary checks | experimental |
| in_sample.continuous | experimental, undeclared bounds | experimental, undeclared bounds | no support |
| stacked.binary | supported | experimental | experimental |
| stacked.bounded | supported | experimental | no support |

Apply this table only where the estimator admits the target. Keep ATT and ATC
experimental. No new exception or hard refusal. For an unmatched family retain
"No registered study covers this configuration." and the usual nearest-row
detail. Any request containing P2 falls outside T53 as a whole, including its
ATE component. This follows the fit-wide family contract already tested at
`tests/unit/test_support_rows.py:921–923,974–980`. Requesting ATE alone or
with just the means keeps its own eligible support. Explain that distinction
to users. No post-fit ratio or general contrast gets a T53 evidence grant,
even a difference of means computed through the general contrast API. Request
ate directly for that measured difference.

## 2. Theory and limits

Under consistency, treatment exchangeability given W and positivity, write
Q_a(W) = E[Y | A=a,W], g_a(W) = P(A=a | W), and m_a = E Q_a(W).
The arm curve is D_a = I(A=a)(Y−Q_a)/g_a + Q_a−m_a. The ATE is m_1−m_0
with curve D_1−D_0. Fitting Q separately by arm retains the ordinary
product remainder E[(g_true−g_fit)(Q_true−Q_fit)/g_fit] for each arm.
There is no reduced regression on an estimated index and no linear-remainder
case. Retain the usual rate and empirical process conditions.

For interior risks RR = m_1/m_0 and OR = odds(m_1)/odds(m_0). Their log
curves subtract the arm contributions D_a/m_a and D_a/[m_a(1−m_a)],
respectively. A common perturbation to the means can cancel in the difference
while changing either ratio. Even correct marginal standard errors cannot
establish calibration after the nonlinear transform. Neither theory nor
the training witness measures those intervals. No learner is certified.

## 3. Implementation

Paths in this section are under `src/cleverly/`.

1. In `_support_rows.py:4496–4544` narrow all four T53 rows to P1 only.
   Keep IDs, options, matching axes, point and Wald kinds. Give each row
   its own positive ATE calibration cell. Only T53.in_sample.binary also
   cites `double_robustness/treatment_correct` for ATE and the primary
   truth rows `ey1` and `ey0` for the means. LB is the study’s sole primary
   scenario (`canonical_option_outcome_by_arm.py:57–63,91`). Cite each
   mean by estimand name as the registry resolves scenario and estimand
   separately (`tests/unit/test_support_row_citations.py:27–39`).
   State the target and mode in
   limits, retaining the pooled caveat and exact witness. Preserve the
   row builder rule at lines 214–216. Removing P2 removes its automatic
   derived grant. Leave T54, pooled rows, projections and T59 alone.
2. `_support.py:612,1965–1975,2030–2038` matches the requested family set.
   P1 conflates means with ate, so the family change alone would still
   overstate stacked mean evidence. Add an optional immutable Wald estimand
   set to `SupportRow` (3038–3114), default unrestricted, and set it to
   {ate} on both stacked T53 rows. Use the row data, never learner identity,
   row-name branches or a global split of P1. The in-sample binary primary
   covers both means and ate. Preserve the existing unbounded guard.
3. Extend `_support.py:support_for` (3559–3705) with a keyword-only estimate
   name. Within the licensed Wald path accumulate a reason on restricted
   rows for a missing or unlisted name, e.g. "This study checked only the
   ATE interval for this fitting mode." Keep row and limits, with no positive
   evidence grant. Preserve every additional reason, roadmap reference and
   outcome qualification exactly once. Point-only and other kinds retain
   their own gates. Do not change fit matching or the classification cache.
   Pass the name from `inference/influence.py:1033–1056` and sparse restamping
   in `estimators/_arm_leverage.py:325–344`. Check headline, repeat, retarget
   and applicable CV reports (`estimators/tmle.py:8499–8531,9066–9091`,
   `estimators/base.py:411–453`). Trace any later restamp so a missing name
   cannot silently grant support. Cluster and replicate callbacks are outside
   this iid row.
4. Use existing kind checks in `_support.py:307–379` for both
   `estimators/base.py:1044,1154` routes through
   `inference/results.py:898,1661`. Verify experimental propagation with
   supported parents and with experimental parents. No numerical changes.

## 4. Tests

Extend `tests/unit/test_option_outcome_by_arm_witness.py:267–311`. Replace
the all-estimates expectation with an explicit setting-by-name matrix from
section 1. Keep the real study requests and check every returned estimate.
No exclusion or lower threshold.

- On the LB reproduction above, using law.estimator with random_state=712
  and n_jobs=1, run each mode with ate, rr, or, att and atc separately,
  ate+rr, ate+or and ate+rr+or. Check actual nondegenerate finite intervals,
  ordinary inference and exact labels, matched row and evidence for ATE,
  no matching row or positive evidence for the mixed and ratio requests.
  Test without suppressing sparse guards on this regular fixture. Verify
  the user-visible summary and table agree with the objects. Keep the
  direct ATE positive alongside the negative cases so a blanket downgrade fails.
- Exercise each arm alone and together with ate on binary and stacked bounded
  fits. Assert the specific stacked reason, supported ate, and unchanged
  assumptions, including in retarget and applicable repeat reports. Verify
  the missing-name fallback directly, and a shown sparse status plus the
  stacked restriction together. Keep the undeclared-bounds reason on the
  normal setting. Check point-only treatment separately.
- On fitted ey1 and ey0 in both binary modes, call ratio with each kind and
  contrast with a difference and a nonlinear ratio. Check the points against
  hand functions on unequal interior means, positive SEs and experimental
  support with no derived license. Check the original parents after each
  operation. Test assembled reasons and outcome text once. Exercise pooled
  T01 as a control. Pin all four T53 keys, exact cells, kinds and stacked
  restrictions. Require exactly `interval_calibration/in_sample_binary__correctly_specified`,
  `double_robustness/treatment_correct`, `ey1` and `ey0` on T53.in_sample.binary.
  Exclude both mean citations from the other three rows. Check that
  reconnecting P2, restoring derived alone or dropping
  the name check each fails independently.
- Keep the exact-law wrong-mechanism witness, pooled discrepancy, deliberate
  mutations and arm-training spy at lines 138–252 and the four-site training
  checks in `test_outcome_by_arm.py`. Retain the no-row mutation, pooled
  route and projection checks. Run targeted pytest on these two modules,
  `test_option_outcome_by_arm_design.py`, `test_option_support.py`,
  `test_support_rows.py`, `test_support_key.py`, `test_support_label.py`
  and `test_outcome_tail_grid.py`. Preserve all four support cases at
  `tests/studies/support_cases.py:3826–3848`. Review and list any shared
  test edits in the PR. No exemptions.

## 5. Studies

No run, 0 CPU-hours. The recorded Python checks remain valid for what they
measured. This change cannot move the fits, reported numbers or verdicts.
The study is unaffected under `docs/development/testing-strategy.md:219–235`
and `method-benchmarking.md:626–650`. No Recorded before entry, declaration,
comparator, pilot, red-cell change or artifact edit. The stratify fixture
checks training parity only. Direct target-specific evidence would be
required to broaden the label. The row delivers the correction now.

## 6. Plots and assessment

No result class, fitted method, engine, family, estimand, option or support-key
value added. No KINDS, plot matrix or exemption edits. Every existing plot,
refutation, validation and sensitivity operation retains its inputs, capability
and numerical rule. Where support is displayed or propagated, use the corrected
record. Check a public downstream summary for a fit with differing labels and
that derived operations cannot promote it.

## 7. Documentation

Update the following under `docs/` with section 1 and the distinction between
requested outputs, primary accuracy checks and ATE calibration.

- `technical-reference/point-treatment-tmle.md:1270–1286` and
  `technical-reference/method-evidence/option-outcome-by-arm.md:34–39,157–171`.
  Explain direct versus joint and post-fit labels. Keep generated tables intact.
- `technical-reference/method-evidence/validation-grid.md:205` correct both
  the target description and the P1/P2 limitation. Narrow the option wording
  at `technical-reference/evidence.md:489–510` and
  `technical-reference/scope-and-refusals.md:447`.
- `user-guide/methods-learners.md:1261–1271` separate the combined statement
  about the two options. Link treatment adjustment to its own evidence and
  coordinate with EFA-036. Do not repeat an unsupported claim for either.
  Retain user responsibility for validating nuisance choices.

X217 is a plans audit row with no entry in `docs/roadmap.md`. Nothing to
remove there. Check docs impact, prose, formatting, lint, typing and strict
site build per `docs/development/contributing.md:90–99` and CLAUDE.md.

## 8. Order and dependencies

Independent of EFA-036. Coordinate shared pages and adjacent support rows.
Review this plan on the plans branch and remediate before implementation.
Pin failing witnesses, narrow the registry and enforce the within-family
boundary, verify all routes, then reconcile docs. Push meaningful steps,
review implementation and docs, fix findings and run affected checks before
the merge-ready PR. CI runs the full suite. Update progress and tracker
through plans PRs.

## 9. Open questions

None blocking. Keep whole-fit rejection of mixed families and the per-estimate
restriction inside matched stacked P1. This preserves the existing fit contract
and gives the measured ATE its own positive check on the original study fit.
