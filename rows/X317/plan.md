# X317 — Declare the measured targets of the structural nested mean rows
Rev 2, 2026-12-24

## 0. Sources read

Unless marked otherwise, source anchors refer to cleverly-tmle b8da26d12e79.
For the zero level see also cleverly-tmle 388c1fc5897e,
src/cleverly/_support_rows.py:7471-7522, tests/structural_targets.py:121-135
and tests/unit/test_structural_support.py:92-98. This row implements the
X221 evidence rule in rows/X317/progress.md. See docs/roadmap.md:225,364 for
eligibility and completion, and guide/science.md:14,57 for the extension and
remainder checks. The sources for this decision are the implementation, study
declarations and committed checks below. No new literature claim is needed.

## 1. Scope

Qualify each reported static mean and built-in difference on seven G42 rows.
A passing coefficient check licenses neither. Require the same statistic, resolved
plans, cause, final visit and interval family on a passing gated check belonging to
the row. Preserve X221's reversal of a difference and coverage of a point by a
scored interval (src/cleverly/_support.py:3419–3446). A missed target remains
computable and reads experimental with the row and its measured alternatives.
No new refusal. Keep the existing configuration labels for blips and ey_reference,
including both regimen-free L rows. On each regimen row the gated
ey_reference checks also score the all-zero level. Qualify that level through
the ordinary target map, regardless of the user's choice of contrast reference.
Arbitrary functions and simultaneous bands gain no support.

## 2. Statistical reason

Under the existing identified linear SNMM, a static mean is the reference mean
plus the sum of the coded blips averaged over the target feature distribution.
Its influence curve includes the reference curve, the feature averaging term and
the loaded coefficient curves (src/cleverly/longitudinal/structural.py:888–915).
At every decision the dense reference code or dose zero has coding vector
c(0) = 0. This zeros the entire added value, feature term, coefficient gradient
and own contribution. Thus L(0) = ey_reference and their influence curves
coincide on every fit, including with modifiers and weights. The cluster
loadings coincide too, giving equal working variances, deciding-cluster counts,
interval references and withholding decisions (388c1fc5897e,
structural.py:1005-1031). The equality holds split by split and survives median
aggregation. It is the statistic itself that the study gated under another name.

Subtracting levels cancels the reference term. Correct marginal coefficient
variances can coexist with a wrong covariance and hence a wrong variance for the
sum. Even an accidental equality on a constant-feature law cannot establish that a difference
equals a particular blip throughout a row. Repeated fits also aggregate each statistic separately.
No changes to identification, nuisance assumptions, estimating equations, curves,
remainder or intervals. No new estimated-index regression or linear-remainder
case, so no H1/H2 decision or withholding change.

## 3. Declarations and implementation

In src/cleverly/_support_rows.py:7215–7525 give the local row constructor a
targets argument and supply the following MeasuredTarget sets. Digits are ordered
dense codes. D means the built-in difference from the all-zero plan of the same
length. All visits are singleton ranges ending at the last decision, cause 0,
interval wald. Preserve the separate configuration checks for point, wald and
wald_t. X221 groups both Wald references in wald (_support.py:4257). On clustered,
s2c scores 11, 00 (ey_reference) and D11. The thin spread1 gates add direct
Student t evidence for 11 and D11 only. The zero mean qualifies by the shared
Wald family and the normal interval scored in s2c. State both the identity
and this limit in the support text (75181ce8de0e, _support_rows.py:7363-7370,
7553-7558). No gated thin-cluster check directly calibrated the zero mean.

| G42 suffix | visit | levels | D | study setups |
| --- | --- | --- | --- | --- |
| two_nodes | 2 | 11, 10, 01, 00 | 11, 10 | s2, h, p, m and their five-fold checks |
| repeated | 2 | 11, 10, 01, 00 | 11, 10 | repeated s2, h, p, m |
| three_nodes | 3 | 000 | 111, 101 | s3 |
| categorical | 2 | 12, 00 | 12, 21 | k |
| dose | 2 | (0.5, 0.25), (0, 0) | (0.5, 0.25), (1, -0.5) | c, against (0, 0) |
| weighted | 2 | 11, 00 | 11 | s2w |
| clustered | 2 | 11, 00 | 11 | s2c and thin spread1 |

Use a shared immutable set for identical declarations. Keep all current evidence,
cells, limits and floors, clarifying the configuration-only wording. No row
lookup by user label. In longitudinal/structural.py:1065,2045,2099,2140,3024–3137
build a name-to-Target map alongside the level and pair loops from resolved
_StaticRegimen.codes and the actual reference. Compress constant categorical
codes to one string and retain ordered tuples for mixed paths. For continuous
nodes retain exact numeric doses using canonical dose=<float repr> tokens
(normalize signed zero). The generic longitudinal/_target_descriptors.py:123–146
drops the values and would collapse high and mid. Leave that behavior alone for
other engines. Render these tokens in _support.py:6025–6040 so a miss lists
readable doses and never raises a lookup error.

Apply qualify_target (_support.py:5844) only to level and contrast records after
restamp_cluster_reference, using point for withheld and wald for shown intervals.
support_for alone only checks target identity on point-treatment rows (:4238).
Ensure the final median also carries the check after status precedence and before
bands, preserving the original row_record and any stricter status. Never promote
a configuration miss. Check split copies and the smooth-contrast path
(structural.py:4587,4710–4785) for consistent propagation.

## 4. Independent inventory and tests

Extend tests/end_of_study_targets.py and tests/unit/test_measured_target_inventory.py:
47,505,562–577,613–855,887–960. Remove UNDECLARED and assert exact regimen-row
equality. Build the independent structural study map in tests/structural_targets.py.
The generic resolved_plans hook (tests/studies/support_cases.py:252) intercepts a
different classifier. Read the study's own setup plans and references and check
them against actual static_regimens on representative fits (:1989–2045). Verify
thin a and n independently. Do not infer targets from strings in user labels.
Map every primary scenario and every positive calibration cell exactly once,
including clustered_thin_calibration. Check both directions, exact multiplicity,
pass flags, and agreement with scenario-specific summary truths where present.
Pin the non-regimen estimands explicitly within mixed scenarios so an unexpected
new name fails. Join study-prefixed five-fold citations as well as bare cell names.

Use tests/studies/structural_nested_mean_laws.py:309–312,347–560 and
structural_nested_mean_repeated.py:17–54,243–250. For ordinary calibration use
interval_calibration/<setup>_<label>__correctly_specified, where ey_<plan> means
level and ate_<plan> means D. Mirror the same mapping on primary estimand names.

- In every setup with regimens verify that the study reference resolves to
  the all-zero plan. Map ey_reference primaries and ey0 calibration cells
  to this level once, retaining the original statistic name and truth for
  joins. Include repeated and five-fold checks. Keep blips and all statistics
  of regimen-free setups outside the map.
- In addition to that level, s2 scores levels 10 and 11 and D11. h scores level 11 and D10 and D11.
  p scores level 01 and D11. m scores D11. Place n as a passing
  booster check of the zero level and D11 on the
  two-node configuration, corroborating targets already scored by s2. Its cells
  are absent from the row's cited list, so never rely on n alone. Place l with
  the appropriate no-regimen row.
- Repeated primaries and unsuffixed checks belong to repeated. The extra _k5
  before the double underscore belongs to two_nodes, with l_k5 on covariate_feature.
  Compare the five-fold truth against the same repeated-study scenario. Controls,
  ladders, split witnesses and diagnostics add no targets.
- tests/studies/snmm_clustered_thin.py:131–133,218–244,341,373–384 assigns
  a=11 and n=00. Place spread0, spread1 and packed primaries on clustered,
  with only a vs n among the four primary statistics. The seven cited deciding
  checks are first and modifier on spread0 and packed, and modifier, contrast
  and level_a on spread1. Only the last two score regimen intervals. Of 25
  positive checks, six other equal-cluster checks test width only. Place the
  remaining twelve and their three primaries elsewhere because sizes and dense
  have unequal clusters and dense40 has only 40. Never use diagnostic level_n.
  Check level_a against the study truth directly because no primary scores it.

Extend tests/unit/test_structural_support.py:92,123,409,547,596 and
test_structural_deciding_clusters.py:834 with per-estimate assertions on mixed
fits. Retain every split and cluster boundary witness. Add tests following
test_measured_targets.py:192–254 for every table row, reversed pairs, renamed
plans, relabelled categorical levels, a changed reference, withheld status,
unmeasured reasons and unchanged numbers with qualification disabled. On S3 require
D111, D101 and 000 supported and both nonzero means experimental. Check
D01 experimental even with both means and blips supported, 10 versus 11
experimental despite two measured means,
high dose level experimental, and a one-node dose perturbation. Exercise repeated
and clustered restamping with a measured and a missed target together.

Require _assert_zero_plan_is_the_reference on all seven rows, on the final
report and every split. Compare the entire influence curve, psi,
inference status, reference_df and support record exactly. Compare std_error when shown.
When withheld, std_error raises CapabilityError. Check the retained plugin_std_error
diagnostic and the refusal on both copies (inference/influence.py:3018-3036). Include modifiers,
a nonzero contrast reference, relabelled categories and signed dose zero.
On G42.clustered use both cases at 75181ce8de0e,
tests/unit/test_structural_deciding_clusters.py:866-887. With 200 equal
clusters of 14, scatter 28 untreated first decisions for a Student t interval
with finite reference_df on the zero mean itself. Pack them into two clusters
for withholding. Require full identity and supported status in both cases.
These are regression tests of the separate cluster loadings and reported
inference. They add no calibration evidence. Retain the mixed and parametrized
restamping checks at lines 831-863. Support alone cannot detect a wrong
standard error or degrees of freedom.

Use D01 as the missed target in mixed two-node, repeated and frozen-copy
tests and when disabling qualification. Keep the early mean and its difference
as misses on clustered. Preserve summary, frame and reason checks for genuine
misses and verify the ordinary two-plan fit has all individual targets supported.

Mutate the inventory in both directions by adding level 111, dropping level
000 or D101, swapping 12 and 21 levels, changing visit, cause, interval or one dose, moving a _k5
cell, substituting a width or diagnostic cell, and flipping a passing flag.
Each must fail its intended assertion even when another check scores the same
target. Mutate runtime qualification away and require the mixed-fit tests to fail.
Review shared-test changes against the original witnesses and list them in the PR.

## 5. Studies

Read-only audit of tests/canonical/{structural_nested_mean_study,
structural_nested_mean_repeated,snmm_clustered_thin}/performance-tests.csv and
properties.csv found respectively 61, 29, 24 passing cleverly primary rows and
61, 58, 25 passing positive calibration rows. No red exception. No new study,
rerun, comparator, sizing or CPU budget (0 study hours). No artifact edits.

## 6. Plots and assessment

No new kind, class, fitted method, engine, estimand, family or key. Plotting,
refutation, validation and sensitivity keep their existing operations and
capability matrix because inputs and inference are unchanged. Verify that
summaries and model checks propagate the resulting labels (structural.py:5081).
No sweep or plot exemption.

## 7. Documentation

Replace the G42 exception at docs/technical-reference/longitudinal-tmle.md:2371
and place all seven ids once in its measured-target tables. Add the exact sets
and coefficient distinction at structural-dynamic-effects.md:471–487,529,878.
Update docs/examples/model-based-over-time.ipynb:464,813,873 and saved output,
explaining that never, ey_reference and always versus never are supported.
Only the always mean is experimental among those two levels. Explain the
identity in the target table discussion and correct the examples in
docs/user-guide/longitudinal-estimators.md and reading-output.md. Use D01
for the unmeasured repeated and frozen-copy examples. Pin each name in
tests/unit/tutorial_semantics/model_based_over_time.py:185,
including supported blips and ey_reference. Preserve numerical assertions.
Search other SNMM notebook outputs for label claims. No X317 entry exists in
docs/roadmap.md at this base.

## 8. Order

After plan review, land inventory witnesses and runtime declarations together on
the implementation branch. Update docs and tutorial checks, run the named
targeted tests plus test_support_rows.py, test_structural_repeats.py and the
tutorial semantic check. Include test_record_summaries.py, test_summary_contract.py
and test_support_reason_text.py with their structural fixtures. Review mutations,
remediate, then open the merge-ready PR and require green CI. X221 is already present. No runner dependency.

## 9. Open questions

None. A gated check covers another name for the same statistic when the
identity holds throughout the row.
