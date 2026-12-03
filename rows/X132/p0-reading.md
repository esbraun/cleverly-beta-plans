# X132 P0 reading (rev 8 pilot) and the rev 9 change

Source: cleverly-tmle `origin/claude/x132-p0` at `80155e05`. Files read:
`tests/studies/inverse_weight_calibration_p0.json` and `p0/p0-records.parquet` (41,606 records,
summarized by script and not printed). Scripts: `rows/X132/prototype/gates.py` (gates from the
records) and `rows/X132/prototype/iwref.py` (the comparison of references). Every rate below is at
`n = 2000` unless stated.

## What P0 found

**P0-d stopped.** It measured the oracle member-level rejection at `0.0125` over 10,000 draws each.

| law | floor | rate at 0.0125 | 99% upper bound | rate at 0.05 | groups |
| --- | --- | --- | --- | --- | --- |
| L0 | 5 | 0.0143 | 0.0173 | 0.0548 | 10.0 |
| L0 | 10 | 0.0134 | 0.0163 | 0.0549 | 9.8 |
| L1 | 5 | 0.0160 | 0.0192 | 0.0493 | 10.0 |
| L1 | 10 | 0.0160 | 0.0192 | 0.0493 | 10.0 |
| LW | 10 | 0.0165 | 0.0244 (2,000 draws) | 0.0470 | 9.4 |

On L1 both floors form the same ten groups. So the excess is a tail error of the chi-square
reference for a sum of heavy-tailed group moments, not a small-group effect.

**Gates the summary left as None,** recomputed from the records with `pilot.py`'s rules:

| gate | rung | reading | verdict |
| --- | --- | --- | --- |
| P0-a | L1 interaction 0.8 | mean slope 0.997; slope-rule rate 0.000 | passes |
| P0-b | 0.8 | population gap 1.570 at floor 10 (2.915 at floor 5), ≥ 0.25; the lowest group has the largest `\|z\|` in 0.998 of fits | passes |
| P0-c | 0.8 | `propensity[1]` at `0.0125`: 0.996; arm 0: 0.964; any finding 0.996; unweighted residual 0.962 (chi-square reference) | passes; rerun under the new reference |
| P0-e | `σ_b = 2` | cross term dropped, rejection at 0.05: 0.203 (lower bound 0.183), at least 0.15; clustered size 0.0545 at 0.05 (upper bound 0.0675); member level at `0.0125`: 0.0090 at `σ_b = 2` (upper bound 0.0152), 0.0140 at 2.5 (0.0214), 0.0125 at 3 (0.0196); no non-PSD member on LC | passes |

Rungs 1.0 and 1.2 and `σ_b` 2.5 and 3 also pass. The first passing rung is chosen: L1 0.8 and
`σ_b = 2`.

The other gates are as reported: P0-f `c = 0.18` (power 0.90), P0-g ratio 0.995, P0-h oracle balance
0.055 and 0.0535, the clustered and large-call fallbacks near 0.05, the B2N control 0.98, and the
B2L family rate 0.026.

## The options

Each option was measured on the same laws. Oracle cells use 6,000 draws per law; learned cells use
L1 with a main-terms logistic, ten folds and 300 fits per cell. The rates are member-level
rejections at `0.0125`, with rates at 0.05 in brackets.

| reading | chi-square, floor 10 | chi-square, floor 20 | redraw, floor 10 |
| --- | --- | --- | --- |
| L0 oracle, arm 1 | 0.0125 (0.0485) | 0.0127 (0.0488) | 0.0110 (0.0485) |
| L0 oracle, arm 0 | 0.0112 | 0.0122 | 0.0103 |
| L1 oracle, arm 1 | 0.0162 (0.0512) | 0.0150 (0.0520) | 0.0138 (0.0520) |
| L1 oracle, arm 0 | 0.0142 | 0.0142 | 0.0110 |
| L1 learned, interaction 0.4, arm 1 / arm 0 | 0.373 / 0.157 | 0.370 / 0.147 | 0.367 / 0.157 |
| L1 learned, 0.6 | 0.897 / 0.677 | 0.897 / 0.653 | 0.897 / 0.673 |
| L1 learned, 0.8 | 1.000 / 0.960 | 1.000 / 0.953 | 1.000 / 0.960 |
| L1 learned, 0.8, `n = 1000` | 0.893 / 0.497 | 0.880 / **0.243** | 0.890 / 0.463 |
| mean groups (L1 learned at `n = 2000`; at `n = 1000`) | 9.2–9.3; 9.0 | 9.0; 7.1 | as floor 10 |

- **(a) Floor 20.** It barely moves L1's oracle excess (0.0150), so the P0-d gate would pass with
  probability only 0.71 at 10,000 draws. At `n = 1000` it merges the low-score strata and halves arm
  0's detection (0.50 to 0.24 at `0.0125`; 0.71 to 0.43 at 0.05). Those strata are the ones the row
  exists for. Rejected.
- **(b) Redraw reference.** The indicator is redrawn from the fixed score, the groups and `V` are
  held fixed (they are label-free), and `W` is recomputed. The test is exact on oracle scores (0.0110
  and 0.0138, both consistent with 0.0125) and keeps the chi-square's detection on learned scores at
  every cell above. It costs `2 n` multiply-adds per draw per member, far less than balance. On
  clustered fits and above the work cap it falls back to the chi-square reference, as balance does.
  Adopted.

## Remediation (rev 9)

- 2.3 gains "The reference": the redraw reference, its integer finding predicate, `B = max(2000,
  400 m)`, the shared `_WORK_CAP`, the `chi_square_large` and `chi_square_clustered` fallbacks, the
  seed rule with `IW_TAG = 0x49575431`, and the recorded `reference`, `draws`, `resolution` and
  `seed`.
- 2.2 fixes the floor at 10.
- 1.1 item 1, 2.8, 2.12 (a new `IW_CANNOT_SHOW` line), section 3 (`_weight_calibration.py`,
  `assessment.py` and `_learner_assessment.py` rows), section 4 (new test 32, tests 1-32), section 6
  (public names) and section 7 (docs and roadmap Eligibility) follow.
- 5.2: P0-d is replaced by the redraw size gate (10,000 oracle draws each of L0 and L1, 99% upper
  bound at most 0.01875, pass probability 0.997 at an exact 0.0125; a failure is a code defect), plus
  2,000 draws at `n = 10^5` for the chi-square fallback. P0-c reruns at rung 0.8 under the new
  reference. P0-a, P0-b, P0-e and P0-f to P0-h stand.
- 5.3: S1, S2 and S4 read the redraw reference, and a red cell there is a code defect. S3 reads the
  clustered chi-square. M1 becomes a mismatch mutation, because the same mutation in both the
  statistic and its reference is still a valid test. New cell S1N gates the large-call fallback at
  `n = 10^5` (R = 5,000).
- 9: Q4 is rewritten.

## Rev 10 addendum (plan review 9)

- The redraw keeps its exactness, with a cost model taken from timing: about 5.5 ns per drawn
  indicator, and its own cap `_IW_DRAW_CAP = 2 · 10^9` with a `B` reduction to `200 m`.
- The battery cost is accepted in writing: about 2.2 s at `n = 10^5` and 11 s at `n = 10^6`,
  computed once per result and cached.
- `nuisance_models()` stays argument-free and resolves the fit's seed. Only
  `inverse_weight_calibration` takes `random_state=` and `draws=`.
- The large-call chi-square fallback is gated at the member level on L1 (S1N). The clustered
  chi-square's member-level rate is disclosed (all three LC rungs above) rather than gated, because
  a gate at R = 3,200 would pass with probability only 0.66 at an exact rate.
