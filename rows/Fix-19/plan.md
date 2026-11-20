# Fix-19 plan (rev 2)

Rev 2 answers `plan-review.md` (verdict revise): the 31-node quadrature itself is wrong at a
wide spread (found by the specified Monte Carlo check), so the pooled reading moves to a grid
integral; tau and cell-count guards; the explicit-coverage witness; the pilot-script audit.

Silent undersizing in study calibration. Reported by the P1 thread on 2026-11-20.

## Defect

`tests/studies/repeated_sizing.py::calibration_replicates` returns R = 400 when the pilot
heterogeneity bound `tau` is large. Repro on main `1c64e423`: ratios `{a__X: 1.01, b__X: 0.97}`,
3,200 pilot draws, within-arm squared label correlation 0.5. `heterogeneity_bound` gives
tau = 0.1113, `calibration_family_pass_probability` is NaN at every R, `nan < 0.95` is False, and
the `while` loop exits at its first step with R = 400.

Root cause. `pooled_pass_probability` integrates the cell pass probability over
`mu + tau z` with a 31-point probabilists' Gauss-Hermite rule whose outer nodes are at
z = +-9.893. When `tau * 9.893` (plus the group-mean noise term) exceeds the pilot mean ratio,
`calibration_pass` is evaluated at a negative SE ratio. There `wald_coverage` is negative and
`binom.cdf(k, R, p < 0)` is NaN; one NaN node poisons the weighted sum. The SE half is wrong there
too (a negative `spread` flips the signs of both normal arguments). Measured on main: every
negative ratio gives NaN in both the two-sided and one-sided branches, and ratio 0 gives 0. For a
group mean near 1 the NaN starts at tau of about 0.09.

The other rules fail open differently. `calibration_size` reads `fails(R) <= budget`: a NaN failure
bound walks to the cap and returns `CalibrationSize(cap, False)`, which looks like an honest
"budget not met". `primary_replicates` and `property_bias_replicates` read `>=`, so a NaN walks to
their "no budget" error. `score_assessment.calibration_replicates` and its `n_rule` decision read
`<` on pooled probabilities and would fail open like the reported loop. Only the calibration cell
can produce the NaN today (bias gates and coverage-floor probabilities are finite for finite
inputs), but every comparison should refuse a non-finite probability rather than rely on that.

## Fix (one cleverly-tmle PR)

1. **Cell probability.** `calibration_pass` returns 0 at any SE ratio <= 0, in both branches, and
   evaluates its formula only at positive ratios. An SE ratio is positive by construction, and
   the pass probability tends to 0 as the ratio falls to 0, so this is the continuous extension
   of the same function. Positive ratios are unchanged bitwise (same expressions on the same
   values). A non-finite ratio raises `ValueError`.
   *Why not truncate or move to the log scale:* the normal model's mass below zero is below
   1e-19 at any tau where the old code was finite, and the NaN cases are exactly those where the
   quadrature reaches below zero; the fix changes no finite result. A log-scale model would move
   every declared size and is a different rule.
2. **Pooled reading.** `pooled_pass_probability` raises `ValueError` (naming the group's cells and
   tau) when a cell probability is non-finite or the result is non-finite. This covers every
   pooled caller: the calibration rules, `robust_probability`, `property_bias_*`,
   `score_assessment`'s row rule and n-rule.
3. **Rules.** A helper `_checked(probability, rule)` raises `ValueError` on a non-finite
   probability; `calibration_replicates`, `calibration_size` (each `fails` call),
   `primary_replicates` (each clause), `property_bias_replicates` and `RobustReading.probability`
   use it. `heterogeneity_bound` raises on a non-finite pilot value or noise entry (a NaN
   statistic otherwise reaches `brentq`).
4. **Accurate pooled integral.** The 31-node probabilists' Gauss-Hermite rule spaces its nodes
   about 0.6 tau apart near the centre, while a cell's pass probability changes over the noise of
   its estimate (0.0032 of a ratio at R = 50,000). At tau 0.07 and R 8,000 one cell read 0.569
   against an adaptive-quadrature 0.519; in the P1 case the family read 0.136 against a
   simulation's 0.152 at R 20,000. Both expectations become sums on one value grid with step
   min(1e-4, tau / 20, sigma / 20) to 10 SDs; the inner one is an FFT convolution with the
   normal law of tau z. Agreement with the 31-node rule at committed spreads (tau about 0.013 or
   less) is about 1e-5 or better, and the post-fix design-test run must show every declared size
   unchanged. The robust reading's outliers keep their 31 nodes (no tau there).
5. **Guards on inputs.** `pooled_pass_probability` raises on a negative or non-finite tau (a NaN
   tau took the no-spread branch) and on a cell-probability sequence whose length is not the cell
   count (a short one dropped cells).
6. No change to any threshold, margin, step, cap, target or seed.

## Tests (`tests/unit/test_repeated_sizing.py`)

- The P1 repro: tau within 1e-3 of 0.1113; the family-wise pass probability is finite and below
  0.25 at R = 400, 4,000 and 50,000; `calibration_replicates` raises "no budget" and
  `calibration_size` returns the cap with `budget_met` false. A seeded simulation of the pooled
  model at R = 20,000 (100,000 draws) agrees with the reading within 4 simulation SEs, and the
  reading exceeds 0.1 (the old rule fails this by about 20 SEs).
- One cell, no pilot noise: the reading equals adaptive quadrature (`scipy.integrate.quad` with
  the band edges as break points) within 1e-4 at (tau, R) = (0.02, 20,000), (0.05, 8,000),
  (0.07, 8,000), (0.1, 8,000).
- Explicit-coverage witness: `calibration_pass(m, 4000, [-0.5, -0.1], 0.95, one_sided=True)` is
  0 (main reads 0.99999993).
- A NaN, negative or infinite tau and a one-callable list for two cells raise.
- `calibration_pass` is 0 at ratios -0.1, -1e-9 and 0 for both branches and equals the main-branch
  formula bitwise on a grid of positive ratios (copy of the old expression in the test as the
  reference); a NaN ratio raises.
- Deliberate-mutation controls: a cell callable that returns NaN at one node makes
  `pooled_pass_probability` raise; monkeypatching `calibration_family_pass_probability`,
  `calibration_failure_bound`, `coverage_floor_pass_probability` and `pooled_pass_probability` to
  return NaN makes `calibration_replicates`, `calibration_size`, `primary_replicates` and
  `property_bias_replicates` raise instead of returning a size. Each control fails on main.
- `heterogeneity_bound` raises on a NaN pilot value.

Targeted runs only: `tests/unit/test_repeated_sizing.py` plus the 32 design-test files that import
the module and the study design tests that reach it.

## Audit (done before the fix; repeated after it)

A pytest plugin wrapped `pooled_pass_probability`, `calibration_pass` and the five rules, logged
each distinct caller and every non-finite return, and ran on main `1c64e423`:

- the 32 `tests/unit` files that import `repeated_sizing`: about 80 distinct caller sites (every
  declared `calibration_replicates`, `calibration_size`, `primary_replicates`,
  `property_bias_replicates` and robust-probability n-rule reading on committed pilots, including
  the LTMLE, SDR and IPSI repeated studies, projection compositions, continuous-survival causes,
  variance and functionals, dose response, known-score ATT, the option studies, isotonic binding,
  adaptive TMLE trial). **No non-finite value.**
- the other 112 study, design and pilot test files (second pass; result in progress.md).
- direct calls not reached by any test: `score_assessment.calibration_replicates()` (15,200,
  equal to `R_CAL`), `design_numbers()` (tau = 0), `n_rule()` (finite, decision "move").
- `tests/studies/mtp_study_tools.py` (the hazard family's own sizing) uses a normal cell
  probability with a ratio-free spread; it is finite for every finite ratio.

- Pilot scripts (review item 5): `tests/canonical/{ipsi_repeated,sdr_repeated}/pilot.py` pin
  the summaries they feed `apply_pilot_rules` (ratios to 4 decimals) into the properties module,
  and the design tests re-apply the rules to those pins; rounding by 5e-5 cannot carry a spread
  from the committed scale to the NaN regime (tau about 0.09). The raw pilot outputs are not
  committed, so the pins are the evidence.

So far no registered or declared study was sized by a NaN. The post-fix run of the same files must
leave every declared size unchanged; any change is reported to the coordinator as an undersized (or
mis-sized) study with its evidence, and a rerun goes through an Opus design review and a runner
thread.

## Provenance

`repeated_sizing.py` is a Python module whose manifest hash is recorded but not gated, and the fix
changes no finite result, so no regeneration and no provenance row.
