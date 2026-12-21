# X216 Check the shift and cap for both density routes
Rev 2, 2026-12-21

## 0. Sources read

Library anchors below refer to e016075d85edac041ba9dcdfc61bcbffdf704153.
The mandate is [scope.md](scope.md), EFA-033. The independent adjudication in
`external-review/external-follow-up-audit/reviews/R-learned-shift-adjudication.md:22–39`
distinguishes primary from calibration evidence. On this library base the coordinator
reproduced T21 with n = 1,400, seed 248899 and 320 bins. Changing +0.5 capped at 3
to +1 capped at 3 or +0.5 capped at 1.5 left both outputs supported without a warning.
The issue concerns evidence labels. These fits measure no coverage failure.

I read the declarations, fit paths and published evidence below and counted verdicts in
`tests/canonical/{lmtp_shift,point_shift_learned_density}/{performance-tests,properties}.csv`.

* `tests/studies/canonical_shift_policies.py:32–51,133–136,221–246` and
  `docs/technical-reference/method-evidence/continuous-modified-treatment-policies.md:3–42,65–66`.
  On the conditional-normal law at n = 2,000 with a quadratic outcome model, known
  density on 320 bins in sample, all five Python primaries and five R lmtp 1.5.4
  primaries pass at 800 draws and the five paired comparisons conclude equivalent.
  `tests/studies/shift_policy_properties.py:59,90–112,190–200,273–279` targets the
  **capped contrast** for calibration (4,000 draws, both correct, 20 bins).
  Removing that cap is a wrong-policy control. It cannot license +0.5 uncapped.
* `tests/studies/_point_shift_learned_density_law.py:69–113,159–180`,
  `point_shift_learned_density.py:16–29,44–58,92–109,128–168` and
  `point_shift_learned_density_properties.py:58,107–114` in the same directory,
  plus `docs/technical-reference/method-evidence/point-shift-learned-density.md:95–100,145–156,256–266`.
  At n = 3,000 on shift_dgp with law-declared bounds, quadratic regression and a
  regularized booster, all seven cross-fitted primaries pass at 1,200 draws.
  The three contrast calibrations and six controls pass at 19,600 draws.
  The in-sample learned +1 contrast remains red. The oracle arm licenses nothing.

The applicable rules are CLAUDE.md, roadmap Eligibility and Definition of done,
architecture-invariants.md:33–69, development/contributing.md:90–102,
testing-strategy.md:7–22,216–224 and method-benchmarking.md:625–643 under docs,
and the plans guides on process, science, reruns and sizing. This correction
requires no new result from the literature.

## 1. Scope

Retain the matched row and restrict its pointwise assurance to the following fixed
policies in addition to the natural course. Each study measured each listed mean,
the natural mean and each listed policy minus natural course.

| Row | Uncapped | Fixed cap | Existing design gate |
| --- | --- | --- | --- |
| T21 | +0.25 | +0.5 at 3 | known density, in sample |
| T-point-shift-learned-density | +0.5, +1 | +0.5 at 5 | learned density, stacked cross-fitting, 40 core bins |

On both rows, each mean must describe the natural course or a listed active
policy. Each emitted difference must pair exactly one natural policy with one
listed active policy, in either order. Two identities or two active policies
fail this comparison check even when each mean qualifies. One violation makes
all outputs experimental. Means alone need no reference comparison.

Keep existing outcome, bounds and other conditions. The known primary resolution
and learned three folds are measured settings. Neither is a new key restriction.
Do not transfer evidence between rows, infer a range between points or certify
any law, sample size, nuisance learner or dose scale. Extending the grid requires
appropriate registered interval evidence for the added policies and outputs.

Refuse only the supported label. Example wording after the existing policy-map
opening for T21 is “The policy 'up' shifts by +1 with cap 3. T21 measured +0.25
uncapped and +0.5 with cap 3, each against the natural course. Use measured
policies and compare each shift only with the natural course. Every estimate
in this fit reads experimental.” Name the actual pair including absence of a cap,
use the learned list on that row, and identify an unmeasured comparison as such.
Preserve estimates, intervals, inference statuses and diagnostics.

## 2. Theory

From `docs/technical-reference/point-treatment-tmle.md:3026–3052,3176–3188` and
`tests/studies/_point_shift_learned_density_law.py:35–43`, d adds delta unless the
result exceeds the cap, in which case it retains A. Under consistency, conditional
exchangeability and conditional support, the mean is E[Q(d(A,W),W)].
Its curve is H(A,W)(Y − Q(A,W)) + Q(d(A,W),W) − psi with H the induced
density over the observed density, summing inverse branches. Subtract the
natural mean and its curve for the contrast. Reversal negates the estimate and
curve, preserving SE and reflecting the interval with identical coverage
(`targets/builtin.py:690–708,932–939`). Two named identities instead give a
zero contrast and zero curve. Neither study measured that degenerate interval
or differences between active shifts. Changing either parameter can change
the branch contributions, overlap and variance. No universal raw-dose cutoff
follows. The fixed-map drift pairs ratio and outcome errors via
E[(H0 − Hhat)(Qhat − Q0)]. No estimated-index linear remainder or H1/H2
withholding rule arises. No change to estimation, assumptions or inference.

## 3. Code

1. In `src/cleverly/_support_rows.py:705–759,3277–3301,3324–3338,3474–3476`
   keep STUDIED_POLICY_MAPS as the kind record. Add an immutable row-specific
   pair record for exactly the two rows. Use it for both messages and limits.
   Replace the generic “any cap” note on these rows only in _with_shortfalls.
   State the table, reference, fit-wide rule, resolutions and evidence by output
   from section 0. Preserve the learned study's declared base limits, including
   the default booster caveat, and supply cap 5 explicitly in the attached note.
   Keep the historical declaration intact.
2. In `src/cleverly/_support.py:4379–4385,4445–4464,4497–4514,4533–4594`
   check actual policies alongside map kinds in point_policy_maps after row
   selection. Use exact numeric pairs, never formatted names, sample maxima,
   tolerances or a Cartesian product. Preserve existing identity handling
   (including unit Scale and deterministic identity pieces) before checking
   nonzero Shift. Leave other kinds to their current explanations. Combine
   all violations into one replaceable INFERENCE_GAP condition with
   POLICY_MAP_OPENING. Qualify POLICY_MAP_ALTERNATIVE to recommend only shifts
   measured by the row, including their caps. Keep map-specific diagnostics,
   unrelated conditions and the no-row path. Never rematch to T22.
3. Read the resolved estimand stems and effective reference at classification
   (`_support.py:4779–4793`, `estimators/tmle.py:8126–8139`, first by default,
   explicit name otherwise). For ate_policy check each non-reference policy
   against that reference only. Use step 2's identity and measured-shift
   predicates on both sides. Accept only (identity, measured active) or
   (measured active, identity). Name both policies of each failed comparison
   in the same fit-wide condition, including identity against identity and
   active against active. Skip this comparison check for ey_policy alone.
   Carry the same decision
   through reclassification. In `_support.py:4597–4628` keep resolved map
   checks across all draws and folds without letting a fitted rule inherit
   fixed-policy evidence. Leave tuned, two-phase, classifier, longitudinal and
   other rows under their existing rules.
4. `_support.py:3509–3639` already passes reasons and matched limits to each
   output. Leave stamping and the independent PositivityWarning path in
   `interventions/policy.py:5899–5902,5937–5939` intact.

## 4. Tests

* Add public paired fits with natural reference, same rows, seed, learners,
  bounds, bins and folds within each comparison. Check natural and shifted
  ey_policy and ate_policy individually, finite estimates, SEs and ordered
  Wald endpoints, unchanged inference status, and the fit-wide label in the
  frame. Pin before/after numeric equality for the same policy by disabling
  just the new pair check in a test control or using independent pre-fix
  values with floating tolerances. Keep nonzero witnesses where the cap binds.
* Known route at 320 bins uses section 0's reproduction. Add +0.25 uncapped
  positive, +0.5 uncapped negative, wrong cap, +1 at 3 and nonidentity Scale.
  Learned route uses the study fixture, 40 bins, three folds and declared
  bounds. Pair +0.5 at 5 with +0.5 at 1.5, accept both measured uncapped
  policies, reject −0.5 and +3 uncapped and +1 at 5. Verify extrapolation
  warnings on both supported and experimental uncapped fits and absence on
  the interior capped controls. Do not use warning presence as the label.
  Recheck 20 bins, automatic bins, in-sample learned and repeated splitting
  outside this row. A different fold count within stacked remains subject to
  the same policy check. Keep different learner settings eligible.
* Check supported reason, evidence and exact limits together. On failure check
  row retained, one reason naming offending policy and measured alternatives,
  consistent limits without “any cap”, and no stale reason on reclassification.
  Exercise mixed good/bad policies, renamed policies, adjacent representable
  deltas and caps. Keep the mutation test of map kinds.
* On both routes fit A = Shift(0, None), B = Scale(1, None) and C = Shift(+0.5,
  cap) named distinctly, with cap 3 for known and 5 for learned. With A first
  and default reference, require one condition naming B vs A, the retained
  row and experimental labels even on C vs A and the means. Preserve zero
  estimate and SE for B vs A and all other numeric outputs. With C as explicit
  reference require both reversals supported, with negated values, equal SEs
  and reflected endpoints relative to C vs A. Require all three means supported
  when requested alone. Replace B with a second measured active shift (+0.25
  uncapped for known, +1 uncapped for learned). Require support with explicit
  natural reference or means alone, and fit-wide failure naming B vs C with C
  as reference despite the eligible A vs C.
* In `tests/unit/test_policy_map_label.py:110–115,158–166,229–290,418–428` split
  arbitrary-shift expectations by row and pin both exact grids independently
  against the study tuples and the two special limits. On these rows substitute
  each positive identity fixture for the original natural reference, keeping
  it first. Appending it would test an unmeasured difference. Preserve coverage for
  every other row. In `test_point_shift_learned_density_design.py:329–390`
  keep declared-row equality and committed passes, assert the new attached
  limit and preserve the bin and learner tests. In `test_point_tuned_cap_support.py:27,78–79`
  change the known declared positive to cap 3, keeping the tuned negative.
  Keep `tests/studies/support_cases.py:737–747,2528–2544` as coverage for
  the existing keys. No waiver, red-cell change or lowered threshold.
  Explain each shared test edit in review and the PR.

## 5. Studies

Both shift-policies and point-shift-learned-density are **unaffected**.
The matched primary grids retain their labels. The deliberately wrong uncapped
control reads estimates and SEs, never this label. No inputs, statistics,
comparators, verdicts or artifacts change. The in-sample red cell keeps its
owner. Other consumers including mtp-density-tails and policy-point-mtp are
unaffected for the same numerical reason and supply no additional licensing
cells here. No fix to a study or invalidated verdict, no Recorded before entry,
no new studies or reruns, zero core-hours. Repeat classification in the PR.

## 6. Plots and assessment

No new estimator, option, engine, result, fitted method, family, estimand or
support-key value. All plotting, refutation, validation and sensitivity
operations keep their input types, arrays and availability. Displays of support
inherit the revised labels. No KINDS, matrix or exemption changes.

## 7. Documentation

Update `docs/technical-reference/point-treatment-tmle.md:3071–3080,3211–3221`
including the incorrect claim that policy kind is ignored, `index.md:35`,
`nuisance-learners.md:692–719`, and `method-evidence/` pages
`continuous-modified-treatment-policies.md:132–139` and
`point-shift-learned-density.md:95–100,145–156,256–266` in that directory.
Give both grids and the rule for means and emitted comparisons in section 1
in the docs and attached limits. Explain why an active reference allows several
reversed comparisons with identities, while two identities or two active maps
compared directly make the whole fit experimental. Cover the scope of interval
checks, design gates versus measured settings,
fit-wide behavior, independent extrapolation warning and analyst responsibility
for learner validation with links to tools. Keep generated evidence intact.
No public roadmap row exists for this audit item.

## 8. Order and dependencies

No row dependency. Review this plan, pin failures, implement record, condition
and limits, then docs. Run the focused modules above plus test_point_density_learner_support,
test_support_rows and test_shift_fit with --tb=short -rfE. Check Ruff, formatting,
mypy, prose, docs impact with draft body and nox docs. Follow the local fast-suite
gate and targeted-only cloud rule. Review implementation and shared test edits,
remediate, repeat docs impact, then open for merge and require green CI.

## 9. Open questions

None. Keep the existing design gates and use the two finite policy grids.
