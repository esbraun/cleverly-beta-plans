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
| X149-F1 | The reconstructed cross-fit probe stopped before the comparison. It requested estimates on the result set. | [The repair](briefs/D-3.md) extracts the single result and tests the fitted family only. | Audit harness error, unresolved until the corrected section and archived case run. |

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
