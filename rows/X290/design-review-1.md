# X290 study design review 1: dose-response-near-floor

Reviewed: cleverly-tmle `f7fd846f`. `study` is `tests/studies/dose_response_near_floor.py`, `props` is
`tests/studies/dose_response_near_floor_properties.py`, `regen` is
`tests/canonical/dose_response_near_floor/regenerate.py`.

**Verdict: queue after fixes.** 0 blockers, 3 should-fix, 6 nits. The law, oracles, sizes, gates and controls are sound. The
three fixes concern how a verdict is read and what the descriptive arms store. None moves a threshold, a pair, a seed of a
gated arm or a draw count.

## Pass probabilities

Recomputed from `pilot/blk` with a Jeffreys beta-binomial predictive, independently of the design test. The counts equal
`study.PILOT`. The binary gate needs a share of 0.94344 of 32,000; the Gaussian gate needs 0.94688 of 8,000.

| gated cell | pilot coverage | pass probability | passes and alarms | control | control power |
| --- | ---: | ---: | ---: | --- | ---: |
| binary (1, 0.1) | 0.9502 | 0.99999 | 0.0002 | Wald; quarter width | above 0.9999; about 1 |
| binary (1, 4.9) | 0.9468 | 0.98495 | 0.078 | Wald; quarter width | 0.99995; about 1 |
| binary (0.5, 0.25) | 0.9518 | above 0.9999 | 0.0000 | quarter width | about 1 |
| binary (0.5, 4.75) | 0.9494 | 0.99994 | 0.0013 | quarter width | about 1 |
| Gaussian (1, 0.1) | 0.9569 | 0.99993 | 0 | quarter width | about 1 |
| Gaussian (1, 4.9) | 0.9580 | 0.99999 | 0 | quarter width | about 1 |
| Gaussian (0.5, 0.25) | 0.9572 | 0.99995 | 0 | quarter width | about 1 |
| Gaussian (0.5, 4.75) | 0.9569 | 0.99992 | 0 | quarter width | about 1 |

A quarter-width interval covers about 0.4, against a ceiling of 0.945. The four primary coverage gates each miss with probability
below 1e-17.

**All gates, controls and primaries together: at least 0.985**, by the sum of the misses. Target 0.90: met.

**Discrimination.** The binary gate passes a true coverage of 0.945 with probability 0.89 and 0.9425 with 0.24. The binary Wald
readings clear it with probability 0.0018 or less. The Gaussian Wald readings clear theirs with 0.07 to 0.39, as declared.

**The pilot stands for the real fits.** Real arm fits and the pilot simulation ran on the same fresh samples:

| arm | fits | largest estimate gap, in SEs | largest SE gap | mean SE gap | hits that differ |
| --- | ---: | ---: | ---: | ---: | ---: |
| binary | 250 | 0.0048 | 0.50% | 0.01% | 0 of 1,000 (skew-t and Wald) |
| Gaussian | 50 | 0.0026 | 0.29% | 0.00% | 0 of 200 |

A fresh 8,000-draw run of the simulation read skew-t 0.9466, 0.9485, 0.9501 and 0.9501, in line with the pilot.

## Checks that found nothing

- **Truths.** All 15 arm-pair truths, the heavy and strata ones included, were recomputed by adaptive
  quadrature with an independently written local-linear weight. The stratum used a closed-form skew normal. The largest gap is 2e-15.
- **Oracles.** The fit reads `bin_edges(A, default_density_bins(n))` (`dose_response.py:1870`), the call `study.fit_edges` makes,
  refined bins included. The paired SE gap above confirms both scales.
- **Positivity.** It holds on `D` for the registered law. The heavy law violates the overlap condition by design and gates nothing. In 60 heavy fits none
  failed, and 6 and 22 fell below the floor.
- **Red gate.** The driver writes the artifacts and manifest, copies them, `near-floor-intervals.csv` included, then raises. This matches `regen`.
- **Accounting rule.** `coverage_limit_rule` uses the verdict's floor, ceiling, roles and strictness.
- **Stored columns.** `df`, `acceleration`, `below_floor` and `past_band` each feed the table. The recompute check can fail (the design test shows it).
- **No cell gates or labels a learner.** The design test passes (22 tests).

## Should-fix

### S1. The published reading ignores lost fits and a red control

`props.interval_table` computes `gate` and `reading` from the surviving rows alone (`props:270`), before the driver's accounting. It never reads the
Wald control.

- I built 32,000 rows with 200 fits lost, inside the 1% bound, and coverage 0.9467 on the rest. The table says `gate True, reading passes`.
  `properties.csv` says `passed False` (worst case fails).
- With `binary__h1_a0_1__wald_control` red, the table still says `passes`, although `regen` says the binary positives then license nothing.

**Fix.** Count each lost fit as a miss for the gate, from `requested_replicates`, and as the accounting does for the bound. For the binary
arm, publish `not licensed` when either Wald control is red. Test both. With no failure and green controls no number changes.
**Changes the declaration:** the reading rule only.

### S2. The family's joint verdict contradicts the per-pair readings

`regen` reads each pair alone ("repaired at that pair"). All 18 gated and control cells share one family, and `coverage_limit_verdicts` sets
`property_passed` for the whole family. I made one Gaussian pair red: every binary pair kept `passed True` and got `property_passed False`.
`red_cells.red_rows` lists each such row as red by "the family's joint clause". So one Gaussian miss would put 18 rows in the red-cell ledger and leave
a repaired binary pair with two published verdicts.

**Fix.** Give each gated arm its own family, so a Gaussian red cannot reach a binary row. State in `regen` that a pair's reading uses its own `passed` and that
`property_passed` is the arm's joint claim. **Changes the declaration:** the family names and one sentence.

### S3. The learned-nuisance arms cannot tell a learner miss from an interval miss

`guide/studies.md`, "Nuisances in estimator studies", asks an adaptive arm to report its nuisance error. The `sieve` and `strata` arms store none, and
recovering it later means refitting about 44 core-hours. The effect is not small. In 30 paired fits the sieve's SE averaged 1.10 to 1.17 times the oracle's
(range 0.83 to 2.33), and its estimate differed by an SD of 0.33 to 0.44 oracle SEs. The sieve arm also draws its own samples, so "what learning
adds" is an unpaired difference with a standard error of about 0.0036.

**Fix.** Store two columns on those arms: the RMS error of the outcome regression and of the log density at the observed doses in the pair's window. Report their means in
the table. Optionally draw the sieve arm on the binary arm's first 4,000 seeds, which pairs the comparison at no cost. **Changes the
declaration:** two stored columns, and the seeds of a descriptive arm if paired. No gate moves.

## Nits

1. **The gate does not witness the skew part.** On 8,000 simulated draws the plain t interval covered 0.945 to 0.948, and an interval with the skew on the wrong side
   covered 0.953 to 0.963. The study shows that the shipped interval covers, not why. The unit tests hold the direction. Say so on the page, and add a `t_coverage` column,
   which the stored rows already give. No declaration change.
2. **Pilot numbers without a file.** `regen` quotes SE ratios "0.97 to 1.02" and a standardized bias below 0.02. The committed blocks give 0.970 to 0.999 and no bias. My
   8,000 draws agree with the bias (0.0094 at most) and give ratios of 0.973 to 0.982. Commit the output or quote the blocks. Text only.
3. **The red route does not say that the record is run again.** The sibling `dose-response` declaration does. A repeat costs 58 core-hours, so state it. Text only.
4. **Descriptive cells get no accounting row**, so they can lose any share of fits unseen by a gate. Publish the requested count beside `replicates` in the table. Table column only.
5. **Seeds.** Two of the 32,000 binary replicates share one 32-bit seed, so one sample appears twice. One Gaussian seed and two heavy seeds equal pilot seeds of other
   arms. No other streams overlap. The effect is at most one hit. Record it; no change.
6. **Gaussian wording.** `reading` returns `passes` or `not repaired` for a Gaussian pair, where `regen` and the plan say "measured, no repair". Use a Gaussian label. Text only.

## What I ran

About 300 paired oracle fits, 30 sieve fits, 2 strata fits (32 and 38 s), 60 heavy fits, 6 primary replicates through `draw_and_fit`, 8,000 simulated draws and the
design test. The sieve and strata samples are too few to say anything about coverage. I did not run the smoke or the driver's declared path; the driver findings are from its code.
