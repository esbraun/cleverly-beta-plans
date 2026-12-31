# X369: check of the second read

The [second read](independent-review-2.md) of cleverly-tmle `b620886c` closes all eight findings and reports one new major. It stands, and is repaired in `8e80980f` (`git diff 9bc7add3 8e80980f`, 3 files; main `f692d5fe` merged in before it).

**The finding.** With `isotonic=True` a projected level is the average of its block of horizons. The sentence on ties read each risk's own horizon only. The script `pooled.py` of the review shows a first risk that moves with the policy of visit 2 and lacks the sentence.

**The repair.** `pooled_reads` in `estimator.py` gives each estimate every fit of the blocks it reads: the fits of one regimen and cause that share a projected level, where the projection moved one of them. `policy_tie_labels` reads that in the fit, in the stored draw and in a truncation replay. An unpooled early risk stays without the sentence.

**Found beside it.** The simultaneous band of a projected curve is built from the levels before the projection, and those records never carried the sentence. They do now.

**Checks.** `pooled.py` now counts `[1, 1, 1, 1, 1]` in the pooled row and `[0, 1, 0, 0, 0]` in the other. The new test `test_a_pooled_early_risk_reads_the_later_policy` covers both rows: risk, difference, its stored copy, restricted mean, stored draw, replay and band. Taking the repair out of the fit, the replay or the band makes it fail each time. `inference.md` names the pooled case beside the exception for early risks. Static tier 12,300 passed, 765 related tests passed (all isotonic modules among them), mypy, ruff and the docs build clean.
