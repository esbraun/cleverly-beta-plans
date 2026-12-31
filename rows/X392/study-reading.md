# X392: reading of the study and its registration

Study: all 63 `projection_log_ratio` keys of `few_cluster_point_estimands` at cleverly-tmle
`42b7b1aaa3fc46f9cb296ea175bdef5a6d8214f5`, 8,000 draws each, 25.7 CPU-hours on three machines. Combined
manifest `f5fa239fca0a93ec8ef80c71e75e444255195d8c4951ae8363cfa83290d677be`. Registered at
`87f12b08008c102da051e547d71ea9a17d5ac319`, after a merge of main. Repaired in
`d1813ba05d65e040ae48cc60b88a3bbc599eea80` after the [independent reading](registration-reading.md). The repair
amended the manifest (generation mode, failure bound, digests of the inherited rows), now
`fa51040a27ac5caa59cf2170440942e89c4250328a4bd2c83d1be4bc4dcaf967`. No result file changed.

## Result

- Entries unchanged: 9 in sample, 10 stacked. Every positive from its entry up passes. The lowest 99%
  coverage limit there is .9055 (it was .9184).
- Of 504 positives, 48 are red (none before): 42 slopes and 6 intercepts, at 6 clusters (27), 7 (13), 8 (6)
  and 9 (2, both stacked). All fail on all-draw coverage
  (.64775 to .90750). Shown-only coverage is at least .951388. 15 also fail accounting, none fails bias.
- Only the 2,520 rows of these keys differ from the earlier record. Every other row is identical.
- One more lost fit at six clusters, replicate 3874. The recorded failure is a nonpositive inference Jacobian.

## Fresh comparisons

The diagnostic pairs versions by draw on stream `x392-diagnosis`, 400 draws on each of the 16 designs
with a red positive. The columns in `tests/diagnostics/x392_withheld_intervals/reading.csv` follow
the earlier record (`871dbf76`), before X392 (`828d34e3`) and after (`42b7b1aa`).

- With known probabilities each pair shares 25,600 estimates. Intervals shown number 25,476, 24,290
  and 24,271. Hits number 24,542, 23,680 and 23,586. X392 loses 84 intervals and regains 65.
- With estimated probabilities each version has 25,597 rows. The same three stacked fits fail on
  `unequal_share` (six clusters, draws 208 and 385, seven clusters, draw 340). Each pair therefore
  shares 25,594 estimates out of 25,600 requested. The earlier code shows 25,470 intervals.
  Before and after X392 points, SEs and statuses match, as do both endpoints on all 23,726 shown.
- All 2,949 intervals newly withheld since the earlier record carry `few_deciding_units_plugin`.
  This status cannot separate X319, X336 and X343.
- Counting the six missing coefficients as misses gives 19,200 requests across the 48 reds.
  Fresh coverage is .955052, .8590625 and .857604 in version order.

## Route of the reds

All 48 remain below entry with owner `X54-estimand-floor`. None qualifies for the calibration
exception in [the plan](plan.md) at lines 332–339. The largest coverage upper bound is .915662.
The plan calls for suspected-defect review. The existing owner does not settle that question.
See the [registration close report](registration-close-report.md) and [per-cell checks](evidence/registration-close/reds.csv).
