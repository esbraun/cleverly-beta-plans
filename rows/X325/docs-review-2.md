# X325 independent repeat documentation review

**Pass.** All three findings are closed. I reviewed the corrections and affected
text in library `18f8199e37ca..29f6e4301360` against the dispositions at plans
`f44286153dc7`. Unchanged sections and the separate statistical review were
outside this repeat.

| Finding | Verification |
| --- | --- |
| D1 | The CV-TMLE and inference pages now apply the cluster check to both conditional forms. The remaining exceptions distinguish learned rules and the stacked fit's fold diagnostic. The binary leave-out example requires equal total masses and observed-arm weighting. The known-score refusal gives only the stacked alternative, consistent with `fold_evaluated_cluster_refusal`. |
| D2 | CV-TMLE, scope and refusals, and the sensitivity guide each assign learner choice and validation to the user and link to the relevant learner checks. I verified both destination headings. The corrections imply no learner certification and add no learner, learner-dependent support rule or study gate under the four nuisance requirements in `guide/science.md`. |
| D3 | Scope and refusals now identifies `fold_median_stopping` as an `inference_gap` for repeated fold-evaluated medians under a declared stopping rule. As in `_combined_elements`, otherwise available limits are withheld even at zero strength. The point summaries remain available. The default doubly robust choice avoids the plug-in learner restriction but remains subject to this check. |
