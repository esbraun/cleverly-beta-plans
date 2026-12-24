# Probe of `few_cluster_point_estimands` at the base and the head

2026-12-24, [few_cluster_probe.py](few_cluster_probe.py), 10 draws of each `msm_*` and `projection_*` key at 6, 10, 20 and 39 clusters: 18,340 estimate rows a side (all reference arms). Base `ecf4ec94`, head `d36fd988`.

- No point estimate moves. The median SE rises by 1% to 10% at 6 clusters, 1% to 5% at 10, 1% to 3% at 20 and 0.5% to 1.4% at 39. The stacked fits with estimated propensities move the most.
- The new rule withholds 2% to 12% of the intervals at 6 clusters, at most 5% at 10 and at most 1.4% at 20 (most cells of these: none). The base withheld at most 1.4%.
- The study counts a withheld interval as a miss, so its coverage at 6 clusters reads lower (0.84 to 0.94 against 0.90 to 0.98). Among the released intervals coverage does not fall.
- The study is already in `reruns-pending.md` (roadmap fix 6, X151), so it gets no `recorded-before` row. Its pending row and its page now say that X319 moves these cells too. The rerun may read a higher floor for the coefficient kinds.
