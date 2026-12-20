# R · Collaborative search cost and advance warning

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, plans
`0390efa74a0c731b1832f2aefd92ae5638c79467`.
[Command and pinning](briefs/R-search-warning.md), [worker record](runs/wave-rsearch-pair.txt).
Both seed-1 processes finished with status zero and empty stderr. The earlier
seed-0 import failure remains [in the pilot](R-scale-pilot-results.md).

## X153-F2

In the [greedy case](runs/R-search-warning/greedy.jsonl), the single
CostWarning was already present at entry to the first wrapped classifier.
It named 1,579,750 candidate-search fits, 63,190 nonempty sets per branch,
the 100,000-fit threshold, cheaper strategies and the planner. The full
plan was 1,579,775 fits. [Ordered](runs/R-search-warning/ordered.jsonl)
gave 8,875 candidate-search and 17,775 total fits without a search warning.
Both stopped at the first learner, with zero completed calls. Removing
the greedy warning or adding a false ordered warning broke the check.
This addresses advance notice for the tested L0 pair. Neither total is
an observed full run. The guide's count of columns is a separate issue.

## Findings

### R-111: The C-TMLE cost guide counts the reference level as a search column

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** DOCS
- **Component:** Collaborative TMLE, estimating the greedy search size before a fit.
- **Location:** [The search's cost](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/collaborative-tmle.md#the-searchs-cost), lines 110–115, says “a categorical covariate contributes one column per level”. In `src/cleverly/data/causal_data.py:3353–3359` the encoder uses `dropped, kept = levels[0], levels[1:]`. The selector takes `p = len(names)` from the encoded mechanism adjustment in `src/cleverly/estimators/ctmle.py:3514–3515`.

**What is wrong.** Applying the stated counting rule to the archived 100-covariate example gives 365 columns and 1,669,875 planned greedy treatment fits. The actual planner uses 355 columns and 1,579,750. The guide's worked total agrees with the planner, but the explanation of how to count the columns does not.

**Why it is wrong.** One level per categorical is the reference. For mechanism adjustment on all columns, add the numeric count to the sum of the numbers of retained indicators. The guide's own triangular count then gives the search cost. The empty set needs no treatment fit.

**Reproduction.** [Run the seed-1 pair](briefs/R-search-warning.md) on the audit pin. Compare `all_levels_width` with `reference_dropped_width` in the [greedy record](runs/R-search-warning/greedy.jsonl). Read the counts before the first learner. The [ordered comparison](runs/R-search-warning/ordered.jsonl) changes only the strategy. Neither probe needs to finish the search.

**Impact.** A reader predicting the cost of a combination of text and numeric columns can budget for substantially more work or expect the search warning below its actual threshold. With 46 two-level categorical inputs and the documented fold multiplier of 25, the written rule gives 92 × 93 × 25 / 2 = 106,950. Reference coding gives 46 × 47 × 25 / 2 = 27,025. These are arithmetic examples on opposite sides of the 100,000-fit warning threshold. Neither is a measured runtime.

**Suggested fix.** State that each categorical input contributes its observed level count minus one and work the reduction through the 355-column example.

**Related.** [X153-F2](../library-audit-2026-12-06/findings/X153-F2.md) addressed advance cost disclosure. The remaining discrepancy concerns predicting the encoded width from the guide.
