# X332: review of the study's claims and docs

A fresh reviewer read cleverly-tmle `5ad5dbb0` on 2026-12-28 and recomputed all 92 cells from the replicate rows. Every coverage, interval, SE ratio and verdict agrees. Verdict: merge after fixes. No blocker.

| finding | severity | answer at `6d43e871` and after |
| --- | --- | --- |
| 30 clusters: the coverage without the term used 1.96 beside a reported t(20) interval | major | .9283 in place of .9123, and the page names the quantile |
| ".930 to .947 where the rules do not settle" holds for gated cells only | major | said so; index.md also names the .862 of a main-terms model |
| the label tables left out the contrast with treating everyone, where BIC covers .885 to .902 | major | the column is in both tables |
| high coverage from draws whose rule equals the comparator, without its size | minor | shares, and coverage and SE ratios of the other draws |
| the share of draws with a positive term needs its laws | minor | "at effects of 0 to 0.15" |
| the EP paragraph, roadmap F27 and one notebook quoted the interval without the term | minor | each says so and gives the number with it |
| the primary's own gate of .90 was not stated | minor | stated |
| gate wording, composition laws, stratum SE ratios, "third study" | nits | fixed |

A second fresh reviewer read the fixes: all are in place and every new number recomputes. It found 2 minors and 3 nits in wording, all fixed, so no further repeat is due.
