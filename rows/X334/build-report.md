# X334 implementation report, revision 10

## Open questions

1. Where are the per-unit shared-row records for the registered groups? The committed scope, refits and settle files I found store summary statistics. They do not establish whether two means give positive weight to a common row. Among the plan's 218 remaining groups, 214 have a median at most .3 and four O3 limits have no recorded correlation. A verdict for these groups still needs evidence. From tmle, run

~~~python
from pathlib import Path
import pandas as pd
d = pd.read_csv("../plans/rows/X334/evidence/audit-groups.csv")
print((d.median_r <= .3).sum(), d.median_r.isna().sum())
for f in Path("tests/canonical/asymmetric-refit/incremental-interventions").glob("*.csv"):
    x = pd.read_csv(f)
    print(f, set(x) & {"shared_rows", "row_index", "no_gap", "curve_df"})
~~~

2. Which mechanism columns should supply the unobserved level's retention probability when only observed-history retention is available? How should different histories across repeated splits be combined? I have no validated answer for those cases. The longitudinal record currently reads observed retention and derives node factors from bounded cumulative prefixes. The ordinary fold record concatenates validation observations. These checks expose the distinction between cumulative and node bounds and the fields available to the record.

~~~python
import inspect
from cleverly.longitudinal.sequential import Mechanism
from cleverly.longitudinal.estimator import _regimen_record
from cleverly.inference._hidden import fold_record
print(inspect.getsource(Mechanism._cumulative_with_unbounded))
print(inspect.getsource(_regimen_record), inspect.getsource(fold_record))
~~~

## Scope, departures and remaining checks

- The code computes the interval choice at read time, carries hidden variance separately, preserves the larger boundary supplement, and updates endpoint, summary, bootstrap, band and covariance readers. It uses the existing experimental_for. No edit to _inference_status.py was necessary.
- The two inventory files were started before library edits. I expanded gate labels and added the four blank correlations during final review. se-length-refits.csv covers 1,267 candidate groups including all 549 in the plan. It is conservative. 131 entries, 52 within the audit, still need a study-specific determination. Group inclusion does not establish a direct SE gate. low-r-overlap.csv covers 914 candidates including all 218 above. Design hints cannot certify observed overlap. I could not complete either inventory to the requested standard.
- The common gates include performance SE ratios, calibration intervals, robustness bands, root-n SE checks and paired ratios. The asymmetric Wald width gate uses c3_ey1 and c3_ate, a mean and a continuous skew interval. The few-cluster length comparisons use clustered references. Neither selects the new bounded difference interval.
- The ledger and evidence pages flag potential impact in advance. They do not certify that all these studies move. The new gated driver is declared separately pending actual evidence. The release note is proposed in evidence/changelog.md because the repository publishes release notes externally. See docs-review.md for docs-impact waivers.
- Records are unavailable for manual components without fit information, incomplete fold records, point routes missing the requisite propensity or outcome levels, and longitudinal routes without steps, observed mechanisms, bounds or required continuous ratios. Missing and incompatible records use the experimental reason. I did not establish that every formerly supported builder supplies records. Repeated splits, hazard fits, censoring, nondefault bound replays and stacked routes need further verification. The affected support classifications are not cleared for merge.
- For T1 the public fit rejects an empty covariate list or only constant columns. Treatment and outcome are paired across opposite W values so W is orthogonal. No change to validation. Several section 4 edge cases use constructed records instead of full estimator fits. Dedicated end-to-end weighted, stacked, survival, and added-part omitted-variable tests remain incomplete. No full study, external refit, documentation build, or full test suite ran.

## Section 4

The final targeted run passed. Each mutation was installed in memory, tested for an assertion failure, and removed in a finally block. The 32 final assertion failures are below. Rows without a named mutation use the indicated positive checks.

| Test | Witness and result | Mutations detected |
|---|---|---|
| T1 | Known .5 tilt, scaled ATE endpoints within 1e-12 and MOVER over 5% longer | High-r guard also checked by T8 |
| T2 | Rare x2 half-widths and small x1.05 length passed | Direct width checks |
| T3 | Actual 5% stratum, disjoint strata, contrast, shared first regimen node, tilt and folded predictions passed | Row positions in place of indices |
| T4 | Leverage, df and cluster exclusions, margin and policy union passed | Direct formula checks |
| T5 | Endpoint SE and shift, .28 to .32 switch, gamma zero passed | Dropping endpoint supplement |
| T6 | Null and level grid, inversion and nesting passed | Direct grid checks |
| T7 | Mirror and skew direction passed | Flip skew sign |
| T8 | .29, .3, next float, .31 and one shared row at .1 passed | Remove sharing, remove correlation, reverse comparison, repeat one arm |
| T9 | Identical records, clusters, tiny tilt, one or 40 distinguishing rows, exact and near-zero risks passed | Variance branch and missing label |
| T10 | Removed and substituted components recompute scale and supplement | Direct copy checks |
| T11 | Weighted constant and empty cuts, fractional outcomes, alpha .10, three levels and missing outcomes, tiny weights, pre-bound order, cancellation, node residual, stopped follow-up, folded predictions passed | All 20 changes from credit through MOVER in the log |
| T12 | Four-member band critical value, unchanged fourth band, widths and covariance diagonal passed | Standardize by summed SE, omit diagonal part |
| T13 | The larger supplement wins in both directions | Sum both |

Numerical checks include the reach 0.01424736, cancelling variance 8.179469505540586e-5, and 7.92533812585989e-5 with the first residual .03. For tied_parts draws [66,104,0] and [66,104,1], the added variances were 0 and 2.409852581866e-5. A separate enumeration of cuts based on fitted fold predictions checks the total. Individual cut and credit arrays were not all separately compared with external outputs.

~~~text
position test_indexed_rows FAIL
skew test_sign FAIL
share test_indexed_rows FAIL
r test_choice FAIL
reverse test_choice FAIL
same arm test_choice FAIL
variance test_no_gap FAIL
label test_no_gap FAIL
credit test_cancellation FAIL
outcome only test_first_regression_residual FAIL
node sum test_cancellation FAIL
bounded test_both_orders FAIL
unbounded test_before_bound FAIL
cell means <lambda> FAIL
sign test_cancellation FAIL
all rows test_three_levels_missing FAIL
observed test_three_levels_missing FAIL
whole test_cuts FAIL
gap <lambda> FAIL
V test_first_regression_residual FAIL
prediction <lambda> FAIL
up <lambda> FAIL
down <lambda> FAIL
last test_last_prediction_and_stopped FAIL
share prefix test_cancellation FAIL
full test_last_prediction_and_stopped FAIL
stopped test_last_prediction_and_stopped FAIL
MOVER test_choice FAIL
band test_bands FAIL
covariance test_bands FAIL
both test_supplements FAIL
end test_endpoints FAIL
~~~

## Baseline comparison

At ad1a0f39524f8818fa1bc9c6b62aa6f84eddaa57 and the edited source, check_bits.py compared float.hex() for the estimate, SE and both endpoints of each of 72 results from 12 TMLE fits. Seeds 8, 13 and 17, binary or bounded continuous outcomes, cross-fitting on and off, estimator seed 0. All 288 numbers matched. This sample does not establish equality on every unaffected route.

## Committed replay

- check_wald.py used the disjoint static assignments and the committed arm, acceleration and nu columns on seven asymmetric_wald groups. Of 28,000 rows, 27,881 showed limits. No shown pair exceeded .3. The covered counts in wald-audit.csv agreed before and after. The paired reading was (352, 160, 0.26072569504707727). Withheld rows remain misses.
- check_committed.py ran the missing-column branch for 11 deterministic-regimes, 11 incremental-interventions and 12 mtp-pricing groups. committed-audit.csv reports 41,200 group-replicate keys requiring external work. No changed verdict can be inferred from that output. The new filter uses actual replicate keys. Coverage misses and rejection keys can be selected when moments are complete. A missing column requires all keys. No early stop was used. Final SE and length verdicts still require refits. No verdict or support promotion is claimed.

## Commands and final lines

From tmle with Python 3.13, one BLAS thread and at most four pytest workers. Here P means ../env/Scripts/python.exe, R means ../env/Scripts/ruff.exe, E means ../plans/rows/X334/evidence. Pytest commands used -p no:cacheprovider --basetemp ../tmp/<run> -q. The following groups summarize repeated runs.

~~~text
git archive --format=zip -o ../tmp/base.zip ad1a0f39 src tests/unit
warning: lazy fetching disabled; some objects may not be available
fatal: could not fetch 51c71811bb766de03f0f66480defb3365e35f02d from promisor remote
git ls-tree and git cat-file --batch on local base blobs
1851 files extracted
P E/check_bits.py ../tmp/base/src
P E/check_bits.py src
72 []
P E/check_mutations.py
end test_endpoints FAIL  (expected, 32 of 32)
P -W ignore -m tests.studies.correlated_contrast_interval
two_stochastic 0.00012599999999998723 -5.5703421653063856e-08 6.415558890178729e-07 False
16 smoke draws, none lost
P E/check_committed.py
mtp-pricing 12 {'missing acceleration, effective_df, correlation, shared_rows, no_gap'} []
P E/check_wald.py
(352, 160, 0.26072569504707727)
P -m pytest tests/unit/test_{correlated_contrast_interval,interval_reference,policy_variance,point_contrast_support,point_contrast_arithmetic,asymmetric_default,asymmetric_audit,recorded_before}.py --tb=short
6 failed, 815 passed, 43 warnings in 425.33s
P -m pytest selected policy, missingness, route and new interval checks
2 failed, 59 passed, 10 warnings in 14.55s
P -m pytest tests/unit/test_correlated_contrast_interval.py plus the replicate-key, policy and learned-rule reader checks --tb=short
56 passed, 15 warnings in 7.33s
CLEVERLY_TEST_TIER=static P -m pytest -n 4 --dist loadgroup tests/unit
15 failed, 11837 passed, 1 skipped in 242.54s
P -m tests.docs_impact --worktree --base HEAD --body-file E/docs-review.md
PASS
P -m tests.prose --path <changed page>
Split one only where it carries more than one idea. (advisory)
R check .
All checks passed!
R format --check .
3958 files already formatted
P -m mypy --cache-dir ../tmp/mypy
Success: no issues found in 407 source files
git diff --check
(no output)
~~~

The targeted failures in the new fixtures, policy expectation and legacy refit schema were corrected and rerun individually or in selected groups. Four audit failures remain. Three require omitted tmle3_stratified files including interval-audit.parquet. canonical-ltmle lacks settle.csv, so the earlier audit returns moved instead of the settled neutral result. The static run preceded the final fixture and record fixes. Its two ledger failures lack tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz. Its 13 CI scope failures came from bash returning Wsl/Service/E_ACCESSDENIED. The full static tier was not repeated after those final edits.

Access messages encountered, with no permission changes or network fetches

~~~text
warning: unable to access '<home>/.config/git/ignore': Permission denied
git sparse-checkout add 'tests/canonical/correlated_contrast_interval/**'
fatal: Unable to create '<home>/Documents/Projects/cleverly-tmle-lean/.git/worktrees/tmle/info/sparse-checkout.lock': Permission denied
~~~

## Shared tests

- test_asymmetric_default.py keeps two MOVER witnesses in its low-correlation region with share .29 and .23. The turning-limit witness calls mover_ci directly on the original 40 high-correlation cases. Their reported intervals still undergo inversion checks.
- test_policy_variance.py updates the policy contrast scale while retaining the union, frame and variance checks.
- test_learned_rule_fold_covariance.py and its readers update the three-full-variances and direct contrast expectations for shared rows. The stratum check retains MOVER on the disjoint low-correlation stratum.
- _inference_status_support.py reconstructs the summed SE. test_missingness_tilt_targeted.py adds the gamma-zero interval check. test_asymmetric_audit.py adds non-prefix selection and missing-moment checks. No registered gate was relaxed.

## Files changed

Library worktree

- `docs/references.md`
- `docs/roadmap.md`
- `docs/technical-reference/collaborative-tmle.md`
- `docs/technical-reference/cv-tmle.md`
- `docs/technical-reference/inference.md`
- `docs/technical-reference/longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/asymmetric-wald-intervals.md`
- `docs/technical-reference/method-evidence/correlated-contrast-interval.md`
- `docs/technical-reference/method-evidence/cross-fitted-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-competing-risk-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-survival-curve-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-weighted-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/deterministic-point-treatment-regimes.md`
- `docs/technical-reference/method-evidence/eliminated-competing-events.md`
- `docs/technical-reference/method-evidence/hazard-mtp.md`
- `docs/technical-reference/method-evidence/hazard-multinode.md`
- `docs/technical-reference/method-evidence/hazard-time-varying-multinode.md`
- `docs/technical-reference/method-evidence/hazard-time-varying.md`
- `docs/technical-reference/method-evidence/incremental-propensity-interventions.md`
- `docs/technical-reference/method-evidence/known-mechanism-sample-weights.md`
- `docs/technical-reference/method-evidence/learned-rule-contrast.md`
- `docs/technical-reference/method-evidence/long-horizon-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/long-horizon-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/long-horizon-sequentially-doubly-robust-estimation.md`
- `docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md`
- `docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md`
- `docs/technical-reference/method-evidence/mtp-boundaries.md`
- `docs/technical-reference/method-evidence/mtp-density-tails.md`
- `docs/technical-reference/method-evidence/mtp-policy-variance.md`
- `docs/technical-reference/method-evidence/mtp-pricing.md`
- `docs/technical-reference/method-evidence/ordinary-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-competing-risk-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-survival-curve-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-weighted-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ovb-limit-coverage.md`
- `docs/technical-reference/method-evidence/point-modified-treatment-policies.md`
- `docs/technical-reference/method-evidence/point-survival-curve.md`
- `docs/technical-reference/method-evidence/point-treatment-survival-policies.md`
- `docs/technical-reference/method-evidence/repeated-cross-fitted-longitudinal.md`
- `docs/technical-reference/method-evidence/repeated-outcome-ipsi.md`
- `docs/technical-reference/method-evidence/repeated-outcome-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/repeated-outcome-sdr.md`
- `docs/technical-reference/method-evidence/separable-effects.md`
- `docs/technical-reference/method-evidence/sequentially-doubly-robust-estimation.md`
- `docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/stochastic-point-treatment-regimes.md`
- `docs/technical-reference/method-evidence/stratified-incremental-msm.md`
- `docs/technical-reference/method-evidence/survival-dr-tmle.md`
- `docs/technical-reference/method-evidence/vector-modified-treatment-policies.md`
- `docs/technical-reference/point-treatment-tmle.md`
- `docs/technical-reference/validation-methods.md`
- `docs/user-guide/inference.md`
- `src/cleverly/_summary/_estimates.py`
- `src/cleverly/estimators/tmle.py`
- `src/cleverly/estimators/two_phase.py`
- `src/cleverly/inference/_hidden.py`
- `src/cleverly/inference/_summaries.py`
- `src/cleverly/inference/delta.py`
- `src/cleverly/inference/influence.py`
- `src/cleverly/inference/multiplier.py`
- `src/cleverly/inference/policy.py`
- `src/cleverly/inference/results.py`
- `src/cleverly/longitudinal/estimator.py`
- `src/cleverly/sensitivity/_tilt_targeting.py`
- `tests/canonical/recorded-before.md`
- `tests/studies/correlated_contrast_interval.py`
- `tests/studies/evidence/asymmetric_audit.py`
- `tests/studies/evidence/asymmetric_refit.py`
- `tests/unit/_inference_status_support.py`
- `tests/unit/test_asymmetric_audit.py`
- `tests/unit/test_asymmetric_default.py`
- `tests/unit/test_correlated_contrast_interval.py`
- `tests/unit/test_learned_rule_fold_covariance.py`
- `tests/unit/test_learned_rule_fold_covariance_readers.py`
- `tests/unit/test_missingness_tilt_targeted.py`
- `tests/unit/test_policy_variance.py`

Plans evidence directory

- `implementation-report.md`
- `changelog.md`
- `docs-review.md`
- `se-length-refits.csv`
- `low-r-overlap.csv`
- `committed-audit.csv`
- `wald-audit.csv`
- `check_bits.py`
- `check_mutations.py`
- `check_committed.py`
- `check_wald.py`

## Scratch cleanup

Automatic approval review rejected forced recursive cleanup with "rejected: blocked by policy". I removed ordinary scratch files and empty directories. Hidden pytest Git fixtures remain under tmp/static and tmp/static2. The subsequent attempted cleanup of hidden files in those two directories was also blocked.
