# Evidence attached to the missing-outcome rows

Source and artifact check at [the library pin](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e). No estimation, study regeneration or new performance tests. Compare the [row inventory](../runs/D-scope/rows.md) with the registered artifacts directly. The comparison is restricted to the two specific links below.

## D08 cites a negative control and a diagnostic as a licensing case

The [registry](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2199-L2206) lists two studies. SupportRow calls its cells the licensing cells or truth rows (`src/cleverly/_support.py:2966–2969`). `tests/studies/support_cases.py:1170–1193` links the same randomized missing-outcome ATE key to both. The user guide at `docs/user-guide/reading-output.md:230–243` describes a study that checked and passed for this type of fit.

| Study and setting | Recorded evidence | Interpretation |
| --- | --- | --- |
| mar-drtmle, binary_mar_randomized | n=2,000, 800 replicates, ATE .96125, arm 0 .96125 and arm 1 .95375. All three package rows passed. | Positive support for this key |
| drtmle-one-wrong, mar_q_wrong_pi_slow | n=4,000, 1,000 replicates, two first-order bias controls on the arm means, ATE .941 diagnostic only | Checks whether an expected failure is detected. No positive pass for this case |

Read `tests/canonical/drtmle_mar/summary.csv:2–4` and [performance tests](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_mar/performance-tests.csv#L2-L4), then `tests/canonical/drtmle_one_wrong/properties.csv:2–3,21`. The latter study's [rules](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/drtmle_one_wrong_properties.py#L10-L29) explicitly give no verdict for this ATE. Its other positive cases involve different nuisance specifications. The counterargument is that the second study measured the right configuration and supplies useful contextual evidence. That is true. Listing that setting next to the passing case without its role makes it appear to be an additional licensing result. Keep the first citation. Distinguish the second case and retain its negative evidence. No claim of miscalibration follows.

## D10 sends a three-arm limit to a binary row and changes the coverage number

The [decision table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/support_dispositions.py#L501-L509) keys the failed high-arm estimate to D10.outcome. The [measured limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2956-L2958) repeat that assignment and .9225. The join at lines 3440–3463 uses the row ID. D10.outcome covers a binary observational treatment and missing outcomes. D10.three_arm covers three arms and both outcome and treatment missingness. It already has a qualitative warning at lines 2237–2246.

The registered [performance test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_composite/performance-tests.csv#L15) gives .92625 (741/800), with coverage limits [.89919, .94808] at 99%. The lower limit misses .90. The coverage decision remains red. The quoted bias interval and SE ratio round correctly. The .9225 figure would imply 738 hits. The same study's summary line 15 and `docs/technical-reference/method-evidence/red-cells.md:207` corroborate the three-arm attribution and the larger value.

Inspect the two links on the pinned source using the following read-only selections.

```bash
git grep -n 'mar_q_wrong_pi_slow' -- tests/canonical/drtmle_one_wrong/properties.csv
git grep -n 'binary_mar_randomized' -- tests/canonical/drtmle_mar/performance-tests.csv
git grep -n 'composite-high-arm' -- src/cleverly/_support_rows.py tests/studies/evidence/support_dispositions.py
git show HEAD:tests/canonical/drtmle_composite/performance-tests.csv | sed -n '1p;15p'
```

Reconcile the disposition and public limit together. Preserve the failed verdict and the existing warning on D10.three_arm. A regression check should compare scenario, estimand, implementation, denominator and number, allowing for display rounding. The error concerns the evidence a user sees and where it appears. No new interval calculation or severity claim follows from the difference in hit counts.
