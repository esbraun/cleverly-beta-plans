# R · Initial historical results

The [first fixed checks](runs/evidence/primary-data.jsonl) used the pinned
source on [Debian](runs/wave-evidence.txt). The [driver](probes/R/primary_data.py)
at [the execution revision](https://github.com/esbraun/cleverly-beta-plans/blob/a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30/external-review/external-follow-up-audit/probes/R/primary_data.py)
catches individual refusals and section exceptions. Claims below cover only the
observed inputs. Keep [the archive queue](R-recovered.md) separate.

| Earlier ID | Reproduction or reconstruction | Close variant and tripwire | Disposition |
| --- | --- | --- | --- |
| X146-F1 | Named selectors stopped with a configuration error on both learners. All six index controls returned finite fits. | Same result under grid search for names. Plain, weighted and clustered checks included. | No recurrence here. EFA-019 concerns routing through a different pipeline. |
| X146-F2 | Numeric 1/2 coding retained the class order, weights, loss and predictions. | 1/3 and 0/2 also agreed. Swapping columns changed probabilities by up to .967. Text labels refused. | No recurrence here. |
| X146-F3 | A single NaN and 1% contamination each gave a column-specific DataError for GLM and screening. | Infinity was rejected and clean controls returned masks. | No recurrence here. |
| X146-F8 | The estimated high-atom mass for the ensemble was .733247 versus .73325 observed, with positive high-atom correlation and negative low-atom correlation. | Alternate high atom, regression reference and public shift fits retained correct column order or finite estimates as applicable. | No recurrence here. Finite shifts do not establish calibration. |
| X146-F9 | Default and explicit classification returned identical regimen means with a zero-weight third level. The original learner task stayed unset. | Positive third-level weights retained agreement. Complementing Y reversed the ATE from .009732 to −.009732. | No recurrence here. |
| X147-F1 | W1 and its twin K gave .079240. Removing both gave .371503. | With W2, the corresponding numbers were .078875 and .371010. | No recurrence for the duplicate adjustment check. |
| X147-F2 | Automatic and explicitly selected targets agreed for RR (1.18030), OR (1.45857) and the two arm means. | Each single-arm request agreed separately. A mismatched ATE selection was refused in planning and fitting. | No recurrence on these requests. |
| X147-F3 | Both clean ID types recognized 200 clusters. Missing 20 or 600 IDs triggered the corresponding error count. | Nullable integers, arrays and the longitudinal container refused missing IDs. | No recurrence on these inputs. |
| X149-F1 | The reconstructed cross-fit probe stopped before the comparison. It requested estimates on the result set. | [The repair](briefs/D-3.md) extracts the single result and tests the fitted family only. | The [fixed run](runs/evidence/bands-only.jsonl) confirmed the code guards. See [repeated bands](Band-results.md) for different issues. Archived reproduction tracked separately. |

## X151 status checks

The immutable [main assignment](briefs/R-main-a.md) runs 18 cells. Keep the
[excluded pilot](runs/R-primary-sampling/pilot/) separate. No progressive coverage
decision uses an unfinished cell.

For X151-F1 both the [90%](runs/R-primary-main/logs/rmain-a/giant90-summary.jsonl)
and [70%](runs/R-primary-main/logs/rmain-a/giant70-summary.jsonl) cluster shares
returned the expected non-issuing status, including refusal of both SE and CI,
in all 600 attempts each. For either, the observed match rate was 1.000,
plug-in MCSE 0 and exact 99% interval [.99121, 1]. Under the
[equal-size control](runs/R-primary-main/logs/rmain-a/equal-summary.jsonl) all
1,000 issued, with match rate 1.000, plug-in MCSE 0 and exact 99% interval
[.99472, 1]. None of those intervals was supported. The supported-coverage
comparison is inconclusive. No supported coverage rate can be inferred from
the pooled descriptive result.

## X151 ATT comparisons

The main and confirmation comparisons follow the [frozen criteria](briefs/R-primary-main.md).
Coverage and its Monte Carlo SE use the indicated denominator. Limits are two-sided
exact 99%. Short counts hits after shrinking each endpoint's distance to the estimate
by 75%. Every shortened comparison triggered the alarm and lost at least five
percentage points. Warned counts fits with one or more recorded warnings. The
links give every status and denominator, below-floor groups, unconditional issuance
and yield, and bias and SE diagnostics. No fit errors or invalids were reported here.

| Cell | Denominator | Hits / issued | Coverage (MCSE) | Exact 99% | Short | Warned | Decision |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| [mix6att](runs/R-primary-main/logs/rmain-a/mix6att-summary.jsonl) | pooled | 1143/1200 | 0.95250 (0.00614) | [0.93438, 0.96691] | 536 | 1200 | No alarm |
| [att6](runs/R-primary-main/logs/rmain-a/att6-summary.jsonl) | pooled | 9036/10000 | 0.90360 (0.00295) | [0.89575, 0.91106] | 3582 | 9994 | Clear alarm |
| [att6](runs/R-primary-main/logs/rmain-a/att6-summary.jsonl) | supported | 650/697 | 0.93257 (0.00950) | [0.90430, 0.95472] | 239 | 696 | No alarm |
| [att6](runs/R-primary-main/logs/rmain-a/att6-summary.jsonl) | supported in [24,32) | 567/607 | 0.93410 (0.01007) | [0.90377, 0.95737] | 214 | 606 | No alarm |
| [att15](runs/R-primary-main/logs/rmain-a/att15-summary.jsonl) | supported | 1235/1306 | 0.94564 (0.00627) | [0.92740, 0.96053] | 470 | 1305 | No alarm |
| [tail10](runs/R-primary-main/logs/rmain-a/tail10-summary.jsonl) | supported | 2229/2400 | 0.92875 (0.00525) | [0.91415, 0.94162] | 873 | 2399 | Clear alarm |
| [tail15 main](runs/R-primary-main/logs/rmain-a/tail15-summary.jsonl) | supported | 3755/4000 | 0.93875 (0.00379) | [0.92833, 0.94811] | 1457 | 3824 | Triggered 4R |
| [tail15 confirmation](runs/R-primary-main/logs/rmain-confirm-a/tail15-summary.jsonl) | supported | 14995/16000 | 0.93719 (0.00192) | [0.93208, 0.94203] | 5839 | 15310 | Clear alarm |

The clustered X151-F4 witness did not reproduce the old miss in the pooled
comparison. Omitting ID under the same mixture gave 9,303 experimental intervals,
of which 8,386 covered (descriptive .90143, MCSE .00309). The three att6 rows
overlap. Their difference does not establish a causal effect of assigning a label,
and the non-alarm among supported intervals does not establish calibration for
[X151-F15](../library-audit-2026-12-06/findings/X151-F15.md).

### X151-F16 · Supported steep-tail ATT intervals

**Both tail10 and tail15 reproduced undercoverage.** In the independent tail15
confirmation, the nominal 95% intervals covered 93.72% of the time, a shortfall
of 1.28 percentage points. The library issued a supported influence-curve
interval on every ATT attempt in both tail15 stages. Neither stage had a fit
error, invalid return or withheld ATT interval. The table keeps the two stages
separate. The [confirmation assignment](briefs/R-confirm.md) designated only
supported ATT at n = 2,000, with population truth 0.1451259903. The other
estimands and subgroups are descriptive.

Main's upper 99% limit of 0.9481134 fell in the prespecified [0.948, 0.952]
range. The fresh 4R run gave 0.9420288, below the required 0.948. The
shortened intervals covered 0.36494 (MCSE 0.00381, upper limit 0.37481),
a drop of 0.57225 that exceeded the required 0.05 and triggered the control
alarm. This resolves the only confirmation request. The comparisons are
pointwise, with no familywise guarantee.

Warnings were frequent. The leading messages in both tail15 summaries were
`PositivityWarning` about fitted treatment probabilities outside [0.025, 0.975].
The table counts fits with **any** warning. It gives no separate coverage
estimate for fits without warnings. No confirmation fit fell in the [24, 32)
ATT count band. The [24, 48) and [48, 96) groups had 7,054/7,552 hits
(0.93406, MCSE 0.00286) and 7,941/8,448 hits (0.93999, MCSE 0.00258).
The overall miss therefore occurred beyond the immediate floor boundary.

The ratio of RMS estimated SE to empirical SD was 0.90735 for tail10 and
0.95629 for the tail15 confirmation. Their mean errors were −0.00328
(MCSE 0.00114) and −0.00160 (MCSE 0.00037), respectively. The treatment
logit is nonlinear in W0. These checks used a fixed logistic propensity
learner and the default truncation bounds. They cannot distinguish the
effects of model fit, truncation, the variance correction and finite sample
size, or establish failure for ATC, every count band or other learners.

The high-stakes scorecard should reflect this fresh evidence for the known
[X151-F16 limitation](../library-audit-2026-12-06/findings/X151-F16.md).
The earlier `SATT0.015_3` development reading was 0.9337. The
[registered report](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/sparse_arm_support/registered-report.txt#L164)
gave 0.939 over 2,400 fits. This law was outside the eight ATT laws that
determined the study's coverage verdict. The
[inference reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L325-L328)
acknowledges the limitation. The [review](reviews/X151.md#addendum-after-the-tail15-confirmation)
distinguishes the existing statistical limitation from a separate S3
documentation inconsistency.

The [confirmation records](runs/R-primary-main/confirm/tail15/) at `783d6805a5f`
use stage 2 seed prefix `[20261219,151,2,12]` and the [same frozen source and
plans pins](runs/wave-rmain-confirm-a.txt) as main. The driver verified all
320 chunks of 50 attempts in four ranges,
[0–100](runs/R-primary-main/logs/rmain-confirm-a/tail15-0-verify.log),
[100–200](runs/R-primary-main/logs/rmain-confirm-a/tail15-100-verify.log),
[200–300](runs/R-primary-main/logs/rmain-confirm-a/tail15-200-verify.log)
and [300–320](runs/R-primary-main/logs/rmain-confirm-a/tail15-300-verify.log),
each excluding its upper endpoint.

## Main comparisons beyond ATT

The complete main has 70,100 attempts in 1,402 chunks over 18 cells.
[Main logs](runs/R-primary-main/logs/rmain-a/) include issuance, status,
warning reasons, unconditional yield, mean error and its MCSE, calibration
and eligibility by label. The comparator here is nominal 95% coverage. Limits
are exact 99% and alarms are per comparison under the [frozen rule](briefs/R-primary-main.md).
Counts smaller than 500 cannot clear a comparison. All eligible contraction
controls fired. No fit errors or invalid results entered these decisions.

| Cell | Target | Group | Attempts | Hits / issued | Coverage (MCSE) | Exact 99% | Short hits | Warned | Decision |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| [equal](runs/R-primary-main/logs/rmain-a/equal-summary.jsonl) | ate | supported | 1000 | 0/0 | undefined | undefined | 0 | 0 | insufficient |
| [mix6](runs/R-primary-main/logs/rmain-a/mix6-summary.jsonl) | ate | supported | 1500 | 1435/1485 | 0.96633 (0.00468) | [0.95235, 0.97721] | 647 | 897 | no alarm |
| [mix6](runs/R-primary-main/logs/rmain-a/mix6-summary.jsonl) | ey1 | supported | 1500 | 1/1 | 1.00000 (0.00000) | [0.00500, 1.00000] | 1 | 0 | insufficient |
| [mix6](runs/R-primary-main/logs/rmain-a/mix6-summary.jsonl) | ey0 | supported | 1500 | 1/1 | 1.00000 (0.00000) | [0.00500, 1.00000] | 0 | 0 | insufficient |
| [mix6no](runs/R-primary-main/logs/rmain-a/mix6no-summary.jsonl) | ate | supported | 1500 | 1407/1487 | 0.94620 (0.00585) | [0.92931, 0.96016] | 563 | 901 | no alarm |
| [mix6no](runs/R-primary-main/logs/rmain-a/mix6no-summary.jsonl) | ey1 | supported | 1500 | 1405/1492 | 0.94169 (0.00607) | [0.92427, 0.95622] | 559 | 904 | no alarm |
| [mix6no](runs/R-primary-main/logs/rmain-a/mix6no-summary.jsonl) | ey0 | supported | 1500 | 1406/1494 | 0.94110 (0.00609) | [0.92362, 0.95569] | 547 | 908 | no alarm |
| [mix30](runs/R-primary-main/logs/rmain-a/mix30-summary.jsonl) | ate | supported | 1500 | 1161/1230 | 0.94390 (0.00656) | [0.92481, 0.95946] | 507 | 141 | no alarm |
| [mix30](runs/R-primary-main/logs/rmain-a/mix30-summary.jsonl) | ey1 | supported | 1500 | 1155/1230 | 0.93902 (0.00682) | [0.91928, 0.95528] | 494 | 141 | no alarm |
| [mix30](runs/R-primary-main/logs/rmain-a/mix30-summary.jsonl) | ey0 | supported | 1500 | 1445/1500 | 0.96333 (0.00485) | [0.94895, 0.97468] | 634 | 397 | no alarm |
| [ct40](runs/R-primary-main/logs/rmain-a/ct40-summary.jsonl) | ey0 | supported | 2000 | 1767/1831 | 0.96505 (0.00429) | [0.95245, 0.97515] | 855 | 45 | no alarm |
| [ct100](runs/R-primary-main/logs/rmain-a/ct100-summary.jsonl) | ey0 | supported | 1500 | 41/45 | 0.91111 (0.04242) | [0.74574, 0.98466] | 20 | 0 | insufficient |
| [rare](runs/R-primary-main/logs/rmain-a/rare-summary.jsonl) | ate | supported | 35000 | 610/635 | 0.96063 (0.00772) | [0.93625, 0.97778] | 248 | 184 | no alarm |
| [rare](runs/R-primary-main/logs/rmain-a/rare-summary.jsonl) | ey1 | supported | 35000 | 607/635 | 0.95591 (0.00815) | [0.93048, 0.97420] | 228 | 184 | no alarm |
| [scale](runs/R-primary-main/logs/rmain-a/scale-summary.jsonl) | ate | supported | 1500 | 1376/1498 | 0.91856 (0.00707) | [0.89866, 0.93574] | 529 | 743 | clear alarm |
| [scale](runs/R-primary-main/logs/rmain-a/scale-summary.jsonl) | ey1 | supported | 1500 | 1368/1498 | 0.91322 (0.00727) | [0.89281, 0.93095] | 515 | 743 | clear alarm |
| [scaleno](runs/R-primary-main/logs/rmain-a/scaleno-summary.jsonl) | ate | supported | 1500 | 1384/1497 | 0.92452 (0.00683) | [0.90521, 0.94106] | 559 | 727 | clear alarm |
| [scaleno](runs/R-primary-main/logs/rmain-a/scaleno-summary.jsonl) | ey1 | supported | 1500 | 1382/1497 | 0.92318 (0.00688) | [0.90373, 0.93987] | 567 | 727 | clear alarm |
| [known](runs/R-primary-main/logs/rmain-a/known-summary.jsonl) | ate | pooled | 1000 | 950/1000 | 0.95000 (0.00689) | [0.92950, 0.96607] | 392 | 0 | no alarm |
| [known](runs/R-primary-main/logs/rmain-a/known-summary.jsonl) | ey1 | pooled | 1000 | 957/1000 | 0.95700 (0.00641) | [0.93767, 0.97181] | 395 | 0 | no alarm |

Only 635 of 35,000 attempts qualified for the two supported rare comparisons.
Neither alarmed. The earlier X151-F17 reading came from 82 fits. Keep the two
readings separate. The independent rare20 comparison is descriptive only.

At n=8,000 the supported ATE and treated mean both alarmed with and without
cluster IDs. Supplying the true propensities in the separate pooled comparison
gave 950 and 957 hits per 1,000 attempts respectively. Its denominator differs
from that of the supported comparisons. This is consistent with [the known
X151-F18 limit](../library-audit-2026-12-06/findings/X151-F18.md), and cannot
by itself isolate the cause or validate another method. Including the separate
tail15 confirmation brings the total to 86,100 attempts in 1,722 chunks,
excluding the pilot. The [independent numerical tally](reviews/X151-verify.md)
reconstructed 254 groups and 28 primary comparisons across 1,722 chunks and
86,100 attempts. [The final record](runs/R-verify/tally.jsonl#L133) confirms
seven clear alarms, four inconclusive comparisons, zero invalid or unexpected
cases and no pending confirmations. The first verifier stopped on interleaved
stdout. The revised check reconciled the concurrent messages to the serial
verification logs and saved file hashes. No draws were repeated.
