# X132 P0 reading 2 (the rev 9+ rerun under the redraw reference)

Source: cleverly-tmle `claude/project-thread-nzzhpp` at `b429887d` ("X132 P0 rerun results at
a391964d"). Files read: `tests/studies/inverse_weight_calibration_p0.json` and
`p0/p0-records.parquet` (51,606 records, summarized by script and not printed). Every rate is at
`n = 2000` unless stated; bounds are one-sided 99% Clopper-Pearson.

## Decisions

Floor 10, L1 interaction 0.8, `sigma_b` 2.0, L2 interaction 0.18. The stop list is empty. S1N takes
the gated form at R = 40,000, and the library ships `_LARGE_CALL_FORM = "gated"` with
`_LARGE_CALL_RATE = 0.0128`.

## Gates

| gate | reading | rule | verdict |
| --- | --- | --- | --- |
| P0-a (rung 0.8) | mean slope 0.9969; slope-rule rate 0/500 (upper 0.0092) | mean in [0.95, 1.05], rate at most 0.10 | passes |
| P0-b (0.8) | population gap 1.570 at floor 10 (9 groups, lowest share 0.2, score min 0.00075); lowest group has the largest `\|z\|` in 0.998 of fits | gap at least 0.25, share at least 0.80 | passes |
| P0-c (0.8, redraw reference) | `propensity[1]` at `0.0125`: 0.996 (498/500, lower 0.983); arm 0: 0.966; any finding 0.996; unweighted residual 0.962 | at least 0.90 | passes |
| P0-d redraw size | L0: 0.0127 (127/10,000, 0.0102-0.0156 at 99%, upper 0.0156); L1: 0.0144 (144/10,000, upper 0.0174) | upper at most 0.01875 on both | passes |
| P0-d fallback | `chi_square_large` at `n = 10^5` on L1 oracle: 0.0128 (128/10,000, upper 0.01567) | at most 0.01875 gives S1N gated | gated, R = 40,000 |
| P0-e (`sigma_b = 2`) | cross term dropped, rejection at 0.05: 0.2035 (lower 0.183); clustered size 0.0545 (upper 0.0675); clustered member level 0.0090 (upper 0.0152); no non-PSD member | dropped at least 0.15 | passes |
| P0-f | `c = 0.18`: computed power 0.901; measured redraw power on 300 L2 fits 0.89 (267/300, 0.841-0.928) | computed in [0.88, 0.95] | passes |
| P0-g | SE ratio 0.9947, bootstrap SD 0.0223 (1,000 fits) | in [0.90, 1.10] | passes |
| P0-h oracle | randomization reference: `m = 2` 0.055 (upper 0.0680), `m = 4` 0.0535 (upper 0.0664) | upper at most 0.075 | passes |
| P0-h LC (`sigma_b = 2`) | clustered normal: `m = 2` 0.056 (upper 0.0691), `m = 4` 0.060 (upper 0.0735) | upper at most 0.075, else descriptive | gated, narrowly (see below) |
| P0-h large | `m = 4` 0.0465, `m = 20` 0.0455, bound 0.05 0.0425 (4.3% clipped), control 0.9825 (2,000 each) | recorded for B2N | recorded |
| P0-h learned | B2L family rate 0.026 (13/500); null-form normal family 0.038 (19/500) | recorded for B2L and the docs | recorded |

Other LC rungs: `sigma_b = 2.5`: dropped 0.222, balance 0.0455 and 0.051, member 0.014; `sigma_b = 3`:
0.2445, 0.0505 and 0.043, member 0.0125. Rungs 1.0 and 1.2 of L1 also pass P0-a to P0-c.

For the docs (not gates): empirical-variance alternative on L0 oracle 0.0302 at the member level and
0.079 at 0.05, on L1 0.0355 and 0.0867; null-form normal balance 0.0515 (`m = 2`) and 0.0575
(`m = 4`), empirical 0.066 and 0.081; weighted size (LW) 0.047 at 0.05; LH on 300 fits: member 0.053
at 0.05, shipped rule 0.010, slope finding 0.013, balance at `m = 20` 0.0033; CTMLE reads both
members descriptive (`IW_SELECTED`, family 1); DRTMLE tests both (family 4), no finding.

## What was surprising

1. **iw-L1 at 0.0144 is plausibly chance.** The finding rule `20 m (1 + k) < B + 1` at `B = 2000`,
   `m = 4` admits `k <= 24`, so the exact size is at most 25/2001 = 0.012494. Against that, 144 of
   10,000 gives z = 1.72 and a one-sided binomial p of 0.050; over the two laws checked (L0 and L1)
   the chance that either reads this high is 0.097. Pooled L0 and L1 give 271/20,000, z = 1.35,
   p = 0.096. Nothing else in the same records departs: on L1 arm 1 the rate is 0.0256 at 0.025,
   0.0500 at 0.05 and 0.1013 at 0.10; arm 0 is 0.0115 at `0.0125`; KS of the arm-1 p-values against
   uniform gives p = 0.16, and of the tail below 0.1 rescaled p = 0.48. Not a stop.
2. **S1's rate at 0.05 on L0 oracle is 0.0547** (547/10,000, the iw-L0 draws). The exact size is
   at most 100/2001 = 0.04998, so z = 2.17 and the one-sided p is 0.017. It is one of about 16
   cut-points by member by law read here, and the KS of the same p-values gives p = 0.19 (tail
   p = 0.84), so it reads as chance. S1's pass probability at 0.0547 is 0.990.
3. **B2C at `m = 4` is the tight cell.** P0-h's LC rate 0.060 has upper bound 0.0735, inside the
   0.075 rule, so the clustered band stays gated, but at the plan's R = 3,200 its pass probability
   is 0.84. The other `sigma_b` rungs read 0.051 and 0.043 at `m = 4`, so 0.060 may be high by
   chance, but a pilot of 2,000 cannot tell 0.060 from 0.065. Under the averaged sizing rule
   (rev 13.3, "Declared allocation") LC_oracle is 40,000: B2C `m = 4` then passes with probability
   1.000 at 0.065 and 0.935 at 0.070.
4. **The large-call fallback's p-values reach 3.5e-249** on a few L1 draws at `n = 10^5`: a heavy
   tail of single treated rows at tiny scores. The rate at `0.0125` is unaffected.
5. **Timing.** A LH key took 1.80 s (the plan budgeted 0.15 s per fit), a B2N key 1.71 s (plan 1 s),
   a L0 oracle key 0.27 s and a L0 logistic key 0.48 s (with the randomization balance call and the
   mutated reading). The redraw member alone costs 0.07 s at `n = 2000`; the fallback at
   `n = 10^5` 0.045 s.

## Declared allocation (rev 13.3)

The first allocation (rev 13.2) sized each cell at P0's point rate: LC_oracle 5,600 and L0_oracle
3,200, product 0.957. The study review (`study-review-declared.md`, finding 1) showed that this
ignores the pilot's own error. The rule is now family-wise over pass probabilities averaged over
that error. For a rate cell the average is the beta-binomial mass of its passing counts under the
Jeffreys posterior of its P0 count. For B1 it is the average over `N(0.9947, 0.0223^2)`. A cell
exact on the oracle score is read at `min(P0 rate, limit)`: S1 and S4 at 100/2001, S2 at 50/2001,
B2 at 0.05 (finding 2). The product over every gated cell must reach 0.95. At the rev 13.2 counts
it is 0.68.

Declared: L0_oracle 16,000 and LC_oracle 40,000, averaged product **0.952**. The allocations with
the fewest keys that meet 0.95 (18,800 and 31,600; 16,000 and 36,000) sit at 0.9500 to 0.9504, so
16,000 and 40,000 keeps a margin of 0.002 against the rule's approximations. A quadrature with 120
nodes overstated the average by about 0.003, so the code uses the exact beta-binomial form.

| cell | group | R | rule | P0 count | point | averaged |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | L0_oracle | 16,000 | ceiling 0.075 | 547/10,000 (limit 0.04998) | 1.0000 | 1.0000 |
| S2 | L0_oracle | 16,000 | ceiling 0.05 | 14/1,000 | 1.0000 | 1.0000 |
| S3 | LC_oracle | 40,000 | ceiling 0.075 | 109/2,000 | 1.0000 | 0.9989 |
| S3c | LC_oracle | 40,000 | lower above 0.075 | 407/2,000 | 1.0000 | 1.0000 |
| S4 | LW_oracle | 3,200 | ceiling 0.075 | 94/2,000 | 1.0000 | 1.0000 |
| F1 | L0_logit | 2,000 | ceiling 0.05 | 4/500 | 1.0000 | 1.0000 |
| M1 | L0_logit | 2,000 | floor 0.80 | 500/500 | 1.0000 | 1.0000 |
| D1 | L1_logit | 1,000 | floor 0.80 | 498/500 | 1.0000 | 1.0000 |
| B1 | L0_oracle | 16,000 | ratio band [0.93, 1.07] | 0.9947 (SD 0.0223) | 1.0000 | 0.9816 |
| B2 | L0_oracle | 16,000 | ceiling 0.075 | 110/2,000 (limit 0.05) | 1.0000 | 1.0000 |
| B2C m = 2 | LC_oracle | 40,000 | ceiling 0.075 | 112/2,000 | 1.0000 | 0.9973 |
| B2C m = 4 | LC_oracle | 40,000 | ceiling 0.075 | 120/2,000 | 1.0000 | 0.9804 |
| B2N m = 4 | large | 5,000 | ceiling 0.075 | 93/2,000 | 1.0000 | 0.9993 |
| B2N m = 20 | large | 5,000 | ceiling 0.075 | 91/2,000 | 1.0000 | 0.9996 |
| B2N bound | large | 5,000 | ceiling 0.075 | 85/2,000 | 1.0000 | 1.0000 |
| B2N control | large | 5,000 | floor 0.50 | 1,965/2,000 | 1.0000 | 1.0000 |
| B2L | L0_logit | 2,000 | ceiling 0.075 | 13/500 | 1.0000 | 0.9996 |
| B3 | L2_logit | 1,000 | floor 0.80 | 267/300 | 1.0000 | 0.9954 |
| S1N | L1_large | 40,000 | ceiling 0.01875 | 128/10,000 | 1.0000 | 0.9993 |
| family-wise product | | | | | 1.0000 | 0.9521 |

## Declared run: CPU estimate

| group | R | seconds per key | CPU-hours |
| --- | --- | --- | --- |
| L0_oracle | 16,000 | 0.270 (`fit-L0-oracle`) | 1.20 |
| LC_oracle | 40,000 | 0.057 (the review's 10 smoke keys; 0.041 in 20 of mine) | 0.63 |
| LW_oracle | 3,200 | 0.080 (20 smoke keys) | 0.07 |
| L0_logit | 2,000 | 0.484 (`fit-L0-logit`) | 0.27 |
| L1_logit | 1,000 | 0.127 (`fit-L1-0.8`) | 0.04 |
| L2_logit | 1,000 | 0.295 (`fit-L2`) | 0.08 |
| LH_logit | 1,000 | 1.798 (`fit-LH`) | 0.50 |
| L0_flex | 300 | 39 (the review's smoke keys, single-threaded) | 3.25 |
| large | 5,000 | 1.709 (`fit-large`) | 2.37 |
| L1_large | 40,000 | 0.045 (`iw-L1-large`) | 0.50 |
| primary | 1,000 | 0.270 (upper) | 0.08 |
| total | | | 9.0 |

This is within the plan's 12 CPU-hour budget. C5 fits single-threaded (`threadpool_limits(1)`, and
the declared run holds every thread variable at 1), so `--jobs` does not oversubscribe.
