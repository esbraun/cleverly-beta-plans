# X132 Part B pilot P0-B: reading (2026-12-05)

Run: four cloud runners at tmle 89e38f72be (`brief-p0b.md` rev 2), 2,190 chunks merged, results on
tmle `claude/x132-partb-p0` at fea5083891 (`tests/studies/inverse_weight_calibration_longitudinal_p0b.json`,
`p0b/`). Summary stop list empty; learned family 23 on every fit group.

## Gates (plan B 5.2): all six pass

| gate | LB0 | LB3 |
| --- | --- | --- |
| (i) family-wise, R = 10,000, upper bound <= 0.075 | 435 (0.0435, upper 0.0485) | 426 (0.0426, upper 0.0475) |
| (ii) cumulative (always) at 0.05/23, R = 57,500, expected 125, bounds [0.4, 1.5] alpha' | 102 (0.82 alpha') | 81 (0.65 alpha') |
| (ii) cumulative (never) | 98 (0.78 alpha') | 103 (0.83 alpha') |

The redraw is conservative at the learned family (0.65 to 0.83 of alpha'), inside the tolerance.
LB3's 99th weight percentile has median 120 (q10 70, q90 242): the heavy-weight law is heavy.

## Recorded readings

- **Recorded oracle laws.** LB3s family-wise 87/2000 (0.044), cumulative 1 and 0 of 2000; LB6
  family-wise 71/2000 (0.036), cumulative always 7, half 2, never 5 of 2000.
- **Bands (size).** LB0 family-wise 24/500 (0.048), LB3 18/500 (0.036); fallback share 0.
- **False alarm.** Correct cross-fitted GLM: any member 12/1000 (0.012), per-node treatment 6/1000.
  Regularized booster: any member 8/200 (0.04).
- **Decision (d): per-node members.** The pooled per-factor form rejects 208/1000 on the correct GLM
  and 51 to 67 of 300 on LB4 at every `c`: it fails the size tolerance, so the plan ships per-node
  members.
- **LB1 (`d`).** Per-node detection 0.85 to 1.0 at every rung and `n`; node-2 slope inside its family
  interval on 290 to 300 of 300. Cumulative detection grows with `n` and `|d|` (d = -2: 42, 182, 296 of
  300 at n = 1000, 2000, 4000). Chosen `d = -2`.
- **LB4 (`c`).** Per-node treatment findings 0 to 3 of 300 at every cell (at size); slope inside its
  interval 300/300. Cumulative detection at `c = -2`: 102, 285, 300 of 300; at `c = -2.5`: 246, 300,
  300. Chosen `c = -2` (power 0.95 at n = 2000).
- **LB5.** Cumulative detection 287/300 (0.96); the censoring member 18/300 (0.06), as expected by
  construction.

## Next

The declared study (plan B 5.3), sized by Part A's rule on these rates; its design review; brief.
