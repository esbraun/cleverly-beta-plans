# Fix-3 post-run review 2: `asymmetric-wald`

**Verdict.** The run agrees with the declaration. All 12 gated cells pass, no falsifier fires,
both mutation witnesses fail their tail clause as required, and the three paired gains clear
1/2. Nothing found here is an estimator or design defect, so the run stands as recorded and
both classes flip (plan section 7, items 7 and 8). The two owners' closing conditions (plan 5.5)
hold.

Inputs: declaration `cd4ac53c` (2026-11-13 20:56:04 UTC), artifacts `dc33a79b` (21:06:57 UTC).
`git diff --name-only cd4ac53c dc33a79b` lists only the 13 files under
`tests/canonical/asymmetric_wald/`. `run.log` records commit `cd4ac53c` equal to its upstream, a
clean tree, exit 0, 4 cores, BLAS threads 1, wall 421.8 s, and a sha256 for each of the 12
published files. The declared reading is the docstring of `regenerate.py` at `cd4ac53c`, so the
declaration and its reading precede the run. The declared run superseded `65f052eb` before any
held-out fit (only non-held-out smokes ran under it; `pr3-notes.md`).

## Recompute through the fast-tier code

From the worktree at `dc33a79b`, `PYTHONPATH=src:.`:
`summarize_properties(stamped(read_parquet("property-replicates.parquet")))` gives 67 rows by 80
columns. Against the committed `properties.csv`, every numeric column agrees to `rtol=1e-9`; the
only string differences are three all-null columns (`bias_equivalent`, `bias_discriminated`,
`comparator`) on two rows, which read back as `nan` against `nan`. `falsifiers(summary, rows)`
equals `falsifiers.csv` (every `fired` and every `value`). The verdicts below are therefore the
code's, not the CSV's.

## Gated cells (R = 4,000; legs on the first 2,000)

| cell | rule | full coverage | lower-leg CP lower | shown upper-leg CP upper | below / above | tail CP lowers | gain `b`, `c`, lower | passed |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | --- |
| `d1_ey1` | range-logit (PR 2) | 0.9523 | 0.9344 | 0.9617 | 61 / 123 | 0.0107 / 0.0242 | (reported) | yes |
| `d1_ate` | MOVER | 0.9520 | 0.9406 | 0.9665 | 50 / 135 | 0.0084 / 0.0269 | (reported) | yes |
| `d2_ey0` | range-logit (PR 2) | 0.9518 | 0.9411 | 0.9657 | 115 / 78 | 0.0224 / 0.0143 | (reported) | yes |
| `d2_ate` | MOVER | 0.9510 | 0.9383 | 0.9635 | 77 / 119 | 0.0141 / 0.0233 | (reported) | yes |
| `c1_ey1` | skew-widened t | 0.9543 | 0.9417 | 0.9661 | 110 / 73 | 0.0213 / 0.0132 | (reported) | yes |
| `c1_ate` | skew-widened t | 0.9545 | 0.9411 | 0.9657 | 116 / 66 | 0.0226 / 0.0118 | (reported) | yes |
| `c2_ey1` | skew-widened t | 0.9560 | 0.9400 | 0.9648 | 51 / 125 | 0.0086 / 0.0246 | (reported) | yes |
| `c3_ey1` | skew-widened t | 0.9458 | 0.9294 | 0.9564 | 115 / 102 | 0.0224 / 0.0195 | (reported) | yes |
| `c3_ate` | skew-widened t | 0.9485 | 0.9350 | 0.9608 | 108 / 98 | 0.0208 / 0.0186 | (reported) | yes |
| `ho_sparse_treat_ate` | MOVER | 0.9583 | 0.9439 | 0.9678 | 121 / 45 | 0.0237 / 0.0074 | 194, 79, 0.6348 | yes |
| `ho_hurdle_ey1` | skew-widened t | 0.9494 (3,995 shown) | 0.9339 | 0.9612 | 146 / 56 | 0.0293 / 0.0097 | 75, 0, 0.9318 | yes |
| `lognormal06_ey1` | skew-widened t | 0.9470 | 0.9311 | 0.9578 | 175 / 37 | 0.0358 / 0.0058 | 41, 0, 0.8788 | yes |

The tail clause passes at a 99% CP lower bound of at most 0.040 (193 one-sided misses of 4,000).
The closest reading is `lognormal06_ey1`'s heavy side, 175 below (0.0438, CP lower 0.0358), which
is the uncorrected first-order residue that plan 9.3 predicted (0.038 exploratory) and which the
claim words as "no one-sided miss rate shown above 0.040", not as a per-tail rate.

## Falsifiers (`falsifiers.csv`)

| falsifier | reading | threshold | fired |
| --- | --- | --- | --- |
| MOVER, `d1_ate` / `d2_ate` | lower-leg CP lower 0.9406 / 0.9383; tails pass | 0.92 | no |
| skew, `c1_ey1` / `c1_ate` / `c2_ey1` | 0.9417 / 0.9411 / 0.9400; tails pass | 0.92 | no |
| means (PR 2 rule), `d1_ey1` / `d2_ey0` | any leg: 0.9344 / 0.9411; tails pass | 0.92 | no |
| MOVER against identity, `d1_ate + d2_ate` | `b = 356`, `c = 160`; 99.5% lower bound of `c/(b + c)` 0.2586 | above 0.50 fires | no |
| harm (width), `c3_ey1` / `c3_ate` | 99% bootstrap upper bound of the mean width ratio 1.0282 / 1.0229 (point 1.0271 / 1.0220) | 1.08 | no |

The C3 widths sit below the predictor's 1.049 / 1.039, in the direction the plan noted (the
predictor errs high on a law with finite moments). C3's coverage is 0.9458 and 0.9485, at least the
capped t's (0.9450 and 0.9478), as the nesting requires (the hull contains the capped t on every
sample, so a fit the capped t covers is covered; the coverage equals the capped t's plus `b` new
covers, `b = 3` on each C3 cell).

## Witnesses

| witness | heavy-side reading | tail clause | required | result |
| --- | --- | --- | --- | --- |
| `sign_flip_witness` (`-a` on `ho_hurdle_ey1`'s fits) | 221 below of 3,995, CP lower 0.0464 | fails | fail | as declared |
| `mover_swap_witness` (arm sides swapped on `ho_sparse_treat_ate`'s fits) | 474 above of 4,000, CP lower 0.1057 | fails | fail | as declared |

Both instruments discriminate. The sign-flip witness's two-sided coverage stays at 0.935, so only
the tail clause sees it, as 9.6 predicted.

## Lost fits and withheld intervals

- `ho_hurdle` lost 5 of 4,000 fits (replicates 1078, 1421, 1814, 2042, 2383), each a recorded
  `DataError` `empty_design_cell` (`property-failures.csv`), against an exact expectation of 6.23
  (`expected_failed`). The bound is 0.01 (40 fits); `property-failure-accounting.csv` passes every
  leg at the worst case (lower leg, both tails, and the paired gain with `c + 5`). Three lost fits
  (1078, 1421, 1814) fall among the first 2,000 and count as misses in the lower leg.
- No held-out fit was lost.
- Withheld (constant-cell) intervals: `d1_*` 7 of 4,000 (exact expectation 4.46; Poisson
  `P(X >= 7)` about 0.16), `d2_*` 0 (expectation 0.24), `ho_sparse_treat_ate` 1 (0.77),
  `rare_ate` as reported. Each withheld interval is a miss in the lower leg and in the paired gain.

## Controls and reported cells (read, not gated)

- On every difference the identity normal and the rev 4 range-logit controls fail the tail clause
  on the heavy side (`d1_ate` 258 and 247 below, `d2_ate` 225 and 219, `ho_sparse_treat_ate` 239 and
  218 above), and MOVER moves the misses to the light side by about the 30% over-correction 9.2
  derived (`d1_ate` 50 / 135, `ho_sparse_treat_ate` 121 / 45). The logit-t control passes the tail
  clause on the held-out differences but keeps its misses one-sided (191 / 51 and 189 / 33).
- The capped t fails the tail clause on `ho_hurdle_ey1` (221 below) and `lognormal06_ey1` (216),
  and passes it on C1 and C2; the skew-widened t moves the heavy tail down on each (C1 144 to 110,
  `c2_ey1` 171 to 125 above, H2 221 to 146, lognormal 0.6 216 to 175).
- The two-sided Cornish-Fisher shift (`cf_shift_control`) loses two-sided coverage on C3
  (0.930 / 0.937) and on `d1_ate` (0.930), as 9.3 and 9.4 argued.
- `lognormal_ey1` (lognormal 1.2, the stated limit) reads 0.922 with 302 below (0.0755): red as a
  reported cell, a limit the page states, not an owner's cell.
- `identity_msm_v2_w` (a continuous coefficient, no-harm) 0.9508, width ratio 1.020.
- `ho_hurdle_ate` 0.9454 and `ho_hurdle_ey0` 0.9527 (SE ratio 0.946 and 0.962, the leverage leg),
  reported.

## Primary

`boundary_v2` `ate[V=2]` at n = 2,000, R = 1,000, MOVER: coverage 0.951 (CP 0.9307 to 0.9669),
SE ratio 1.0009, bias -0.0007 (equivalent); `performance-tests.csv` passes. The shipped identity
interval of the same fits is in `primary-shipped.csv`, read by no verdict.

## Owners (plan 5.5)

- `F3-difference-near-bound` closes: `ho_sparse_treat_ate` passes with its paired gain over
  identity normal (lower bound 0.6348 above 1/2) and neither MOVER falsifier fired.
- `F3-skewed-continuous` closes for its two cells: `ho_hurdle_ey1` and `lognormal06_ey1` pass with
  their paired gains over the capped t (0.9318, 0.8788) and the skew falsifier did not fire.
  `lognormal_ey1` stays a stated limit (0.922 here, 0.918 exploratory).
- The committed `small-sample-wald` rows of both owners record the replaced intervals; they move to
  the standing-record owner, as `strata-boundary-mean`'s pointwise rows did at PR 2 (8.2).

## What follows

The flips of plan 7 item 8 go ahead for both classes: correlated MOVER on the arms' range-logit
intervals for bounded differences with components, and the skew-widened t for unclustered
continuous-outcome targets. Then 9.8's audit, 9.10's docs, and the registration of the study.
