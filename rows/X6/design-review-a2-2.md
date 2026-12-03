# Design review 2: continuous-survival-early-interval (X6 a2), commit 64b2ec2a

Second review of the study design, before any pilot or primary run. No repository file was changed.
(`tests/unit/test_continuous_survival_early_interval.py` shows as modified in the worktree. That
edit is not mine, and this review does not depend on it.)

**Verdict: changes needed.** On the design test's own synthetic rows, where the t is exact by
construction, the pilot's sizing rule returns count 0, which stops the declaration. On a population
where the t's benefit is known to exist, it stops in about three pilots of four. Both causes are in
`_pilot.py` and in one constant of `_readings.py`. Everything else is close to ready.

## What I ran

All scratch files are in `/tmp/claude-0/a2/review2/`.

- **Design test.** `pytest -q -n 4 tests/unit/test_continuous_survival_early_interval_design.py`:
  28 passed, 2 skipped (the skips wait for committed artifacts).
- **Laws.** I computed each cell's expected observed events by every target time, per arm and cause
  (`events.py`, from `Law.expected_events`).
- **Fits.** I ran 16 fits on the new laws: 8 of W1 and 8 of W4, on seeds outside every study stream
  (`fits.py`, `fits.csv`). I read the first-quartile df and the interval gap. For W2, W3 and W5,
  whose laws did not change, I read the df from the mini-pilot (`mini_df.py`).
- **Sizing calibration** (`calib.py`, `calib_truth.out`, `spread.py`). The known population is the
  committed `continuous_survival_variance/variance-rows.csv.gz` without V2: 4 cells of about 6,000
  fits, 18 risk and difference rows each, the same 72-row shape as this study's benefit family.
  - I drew 12 simulated 1,000-fit pilots from it.
  - On each pilot I ran this study's `pilot.clause_power`: the lower-bound plug-in with
    √(1000/R) spread scaling.
  - I compared the result with the true power at R, from runs of R drawn from the population.
- **Controls.** I computed `coverage_control_power` and `harm_control_power` exactly at plausible
  inputs (`covctl.py`).
- **Synthetic ladder.** I ran `pilot.primary_count` on the design test's `_synthetic(fits=1000)`
  rows (`ladder.py`).
- **Alternative statistic.** I re-read the committed screen with a debiased mean squared deviation
  (`msd.py`).

## First review: status of each finding

| # | first-review finding | status |
| --- | --- | --- |
| 1 | W4 refusals | **Fixed.** W4 has its own law (`MID_RARE_SHIFT = -1.0`) and W1's shift is -1.8. The sparsest arm and cause by the first time expect 10.5 (W1), 8.4 (W2), 62.7 (W3), 10.3 (W4) and 14.8 (W5) events, so the Poisson P(0) is at most 0.0002. `test_every_arm_and_cause_expects_seven_events_by_the_first_quartile` gates this. None of the 16 new-law fits refused. |
| 2 | Pseudo-run power noisy and biased | **Replaced by a method that is not valid** (blocker B2). |
| 3 | No joint or void probability | **Partly fixed.** Both are computed (`ships`, `void`). The controls are sized at 0.975 each, so void is at most about 0.05, and `harm_rows` and `harm_later` now have probabilities. The joint ship probability is reported but not sized (M2). |
| 4 | `global_110` could void the run | **Fixed** (it is reported). The mutation test the first review asked for, showing that the later-row clause can fire, was not added (m3). |
| 5 | Declaration text and ties to committed artifacts | **Partly fixed.** The red-cell text now matches `ship_rule`, and the `CURVE_T_RISKS` and `CURVE_T_FUNCTIONALS` ties exist. The test that recomputes `ship-rule.csv`, `variant-readings.csv` and `share-floor.csv` from committed rows is still missing, and so is a check of the committed pilot (M3). |
| 6 | Skew-widened t | **Fixed** (dropped and declared). But the plan file is still rev 5 (m1). |
| 7 | Placebo permuted across cells | **Fixed.** It now permutes within cell, and a within cell × time placebo is reported. |
| 8 | Exactness not read by code | **Fixed.** `long_rows` refuses a gap above 1e-9. There is a test fit with the functionals flag on, and a NaN df makes the gap infinite. My 16 fits: max gap 8.3e-17. One small hole remains (n2). |
| 9 | Functional harm split | **Fixed** (declared). |
| 10 | `ic_t` coverage 0 on functionals | **Fixed.** Functionals now store an IC SE. |
| 11 | Nuisance error and oracle | **Fixed.** `oracle_std_error`, `spread_over_oracle` and `plugin_standardized_bias` are reported, and there is a k ≠ 1 witness for `restricted()`. |
| 12 | Share floor treats the SE as exact | **Fixed.** The SE-ratio spread is bootstrapped from the pilot. The SE ratio is smooth, so √ scaling is fine for it. |
| 13 | Noisy, non-monotone ladder | **Fixed** for the clauses, which are now deterministic. But two control readings are not monotone, which the docstring denies (B1, m2). |
| 14 | `width_ratio` | **Renamed** `critical_ratio`. The risk-scale width ratio was not added (n4). |
| 15 | W2 and W3 descriptions | **Fixed** in the law and study docstrings. |

## Fresh review: checked and found sound

- **The laws are sparse enough at the first quartile for the t to matter.**
  - **W1 and W4.** In the 16 new-law fits:
    - W1 control cause 1 has median ν 15 (range 5 to 29), so the t widens it about 9%.
    - W4 treated cause 2 has median ν 11 (range 7 to 27), about 12%.
    - W4 control cause 1 has median ν 17.5.
  - **W2.** Treated cause 2 has median ν 8.6 in the mini-pilot.
  - **Comparison.** These rows are about as sparse as the rows of the variance study that chose
    the candidate (treated cause 2, 9.5 to 16 events).
  - **No refusal source in sight.** Every arm and cause expects at least 8.4 events by the first
    quartile. The only other library refusal near this regime is a Cox library whose every member
    has a non-finite loss. That fits on all events pooled across time, not on the first-quartile
    count, and none of the 16 fits refused.
- **W3.** ν is at least 42 at every row (mini-pilot), so the t moves its intervals by at most 3%.
  In `benefit_comparator`, W3 credits the t for being narrower than the global factor at large n.
  The within-cell placebo cancels that, as it should. This is the cell's declared role, not a flaw.
- **Seeds.**
  - Run seeds are `SeedSequence(SEED, spawn (cell, r))`.
  - Pilot seeds are `SeedSequence(RESAMPLING_SEED, spawn blake2b)`.
  - Reading seeds are `SeedSequence([RESAMPLING_SEED, a, b])`, whose first parts (cell index,
    then 100, 300 and 400) do not overlap.
  - The placebo seeds are 2026612053 and 2026612054.
  - These streams are disjoint, and no other study uses 202661205x.
- **Harm-control bound.** The control's interval contains the shipped one in every fit (factor
  > 1 and q_ν ≥ z). So `P(fires) = P(C ≥ k) − P(S ≥ k)` exactly, and the bound in
  `harm_control_power` is tight.
- **Effect at the pilot's size.** With f_σ(d) = E|d + σZ|, ∂f/∂σ = 2φ(d/σ). This is smaller for
  rows farther from 0.95, so a paired E-difference grows with R. The pilot's effect is therefore a
  conservative stand-in for R ≥ 1,000, and only for R ≥ 1,000 (m4).
- **Share-floor sizing.** It is the guide's "size each arm at target" rule, and the family product
  covers SE ratio × coverage over the 24 rows. On the synthetic rows it reads 3,600.
- **Every check has something to measure.** The sparse first-quartile rows exist in W1, W2 and W4.
  The functionals carry a finite df. The harm-row clause has rows near 0.97 to read. The reported
  oracle and nuisance readings have the efficiency SD and initial estimates they need.

## Findings

### B1. Blocker: the coverage control cannot be sized when the t is exact, so the declaration stops

- **Where:** `readings.SHRUNKEN_SE_FACTOR = 0.85`, `pilot.coverage_control_power`,
  `pilot.primary_count` (`CONTROL_POWER = 0.975`).
- **What happens:** at a row where the t covers exactly 0.95, the t at 0.85 s covers
  P(|T_ν| ≤ 0.85 t_ν):
  - 0.914 at ν = 8;
  - 0.910 at ν = 15;
  - 0.904 at ν = ∞.

  That is 0.006 to 0.016 below the clause's edge of 0.92. The pilot reads that coverage at its 90%
  upper bound, about +0.011 at 1,000 fits, which puts it about 0.922, *above* the edge. As R grows,
  the clause's 99% interval narrows around a value inside (0.92, 0.98), so the control passes the
  clause more often and its "fires" power *falls* with R.
- **Exact powers of both rows together** (`covctl.py`):

  | t's coverage at the control rows | R = 1,200 | R = 2,400 | R = 4,000 | R = 8,000 |
  | --- | --- | --- | --- | --- |
  | 0.95 | 0.978 | 0.969 | 0.958 | 0.932 |
  | 0.955 | 0.82 | 0.61 | 0.35 | 0.05 |
  | 0.96 | 0.44 | 0.09 | 0.006 | 0 |

  - The committed screen's first-quartile t coverages range from 0.934 to 0.972.
  - The harm control needs R ≥ about 2,000 to reach 0.975 (M1).
  - So the ladder can never meet both controls.
- **On the design test's own synthetic rows** (t exact, 1,000 fits; `ladder.py`), `primary_count`
  returns **0, so the declaration stops**:
  - `coverage_control` falls from 0.978 at 400 to 0.33 at 8,000;
  - `harm_control` rises from 0.17 to 1.0;
  - `void` is at least 0.17 at every count;
  - every rule clause has power 1.0.

  The design test does not catch this. It checks only `ship_rule` on 1,500 synthetic fits, where
  0.91 still falls below the edge by chance.
- **Why it matters:**
  - A correct candidate on correct laws ends the pilot with "stop, back to the plan". The pilot
    costs about 18 CPU-h (1,000 × the 66 s summed over the five cells' median fit times).
  - If the count were forced, the run would be void with probability 0.2 to 1.
- **Fix:**
  - Set `SHRUNKEN_SE_FACTOR = 0.70`. At t coverage 0.95, 0.97 and 0.98 the shrunk coverage is
    0.85, 0.89 and 0.915, and the power stays at 1.000 through R = 8,000 up to t coverage 0.97
    (0.93 to 0.50 at 0.98). 0.75 is the weakest factor that still works, and only up to t
    coverage 0.97.
  - Declare the change as a deviation from plan 4.2. The control's job is to show that the clause
    sees an anti-conservative SE, and a 30% shortfall shows it as well as a 15% one.
  - Add a design-test assertion that `primary_count` on `_synthetic(fits=1000)` returns a nonzero
    count with `void ≤ 0.05`. That is the end-to-end check that would have caught this.

### B2. Blocker: the rule clauses' analytic power is too conservative, and its spread scaling is not valid; the cap is out of reach in most pilots

- **Where:** `pilot.clause_power`, `pilot.effects`. Power is
  Φ(L / (s₁₀₀₀ √(1000/R)) − z₀.₉₉₅), where L is the 10% quantile of the pilot's own bootstrap.
- **Three problems:**
  1. **Double conservatism.** L sits below the pilot's point in two ways: by 1.28 s₁₀₀₀, and by
     the bootstrap's own attenuation of the |·| statistic.
     - On the synthetic rows: `benefit_comparator` reads point 0.0109 with 10% to 90% bootstrap
       quantiles 0.0077 to 0.0103, so the bootstrap's centre sits about 2 sd below the point.
     - L is then scaled up as if it were the true effect at every R. The deficit, measured in
       run-sized SDs, grows like √R, which is why the method demands more fits the more it is
       given.
     - With L ≈ θ − 1.28 s₁₀₀₀, the cap of 8,000 is reachable only if θ / s₁₀₀₀ ≳ 2.6. The true
       90% count is then about 2,100.
  2. **√(1000/R) understates the spread.** The E statistic is non-smooth at 0.95. Paired rows that
     straddle 0.95 make its spread shrink more slowly than 1/√R. On the population,
     `benefit_comparator` reads:

     | R | true SD | √-scaled SD |
     | --- | --- | --- |
     | 1,000 | 0.00053 | (reference) |
     | 2,000 | 0.00042 | 0.00037 |
     | 4,000 | 0.00032 | 0.00026 |
     | 8,000 | 0.00026 | 0.00019 |

     This is anti-conservative by a factor of 1.2 to 1.4 at the counts that matter. The same
     scaling sizes `harm_later` and `functionals_at_zero`.
  3. **Cap reachability.** The minimum detectable E gain at the cap, at 90% power and one-sided
     0.995, is about 3.86 × 0.00026 ≈ **0.0010**. The selection fits' gain is 0.0017. The cap is
     adequate for a true gain of at least about 0.001, not for the plan's "gain beyond time" of
     0.0008.
- **Calibration** (12 simulated pilots; `calib.py`, `calib_truth.out`). True power at R:

  | clause | R = 2,000 | R = 4,000 | R = 8,000 |
  | --- | --- | --- | --- |
  | `benefit_comparator` | 0.74 | 0.98 | 1.00 |
  | `placebo_beaten` | 0.84 | 0.998 | 1.00 |
  | `benefit_shipped` | 1.00 | 1.00 | 1.00 |

  The true count is about 3,000 for `benefit_comparator` and about 2,400 for `placebo_beaten`.
  The pilot's method gives:

  | clause | count 0 (cap not reached, declaration stops) | the other pilots' counts |
  | --- | --- | --- |
  | `benefit_comparator` | 9 of 12 | 2,000 to 7,200 |
  | `placebo_beaten` | 9 of 12 | 2,000 to 4,400 |
  | `benefit_shipped` | 1 of 12 | 800 to 5,200 |

  A plug-in at the point instead of L returns 800 to 5,600, also mostly pilot luck. The pilot's
  pseudo-run SD at R, read by resampling R fits from the pilot, tracks the truth well (`spread.py`):
  0.00026 to 0.00033 at 4,000 and 0.00020 to 0.00026 at 8,000, against true values of 0.00032 and
  0.00026.
- **Why it matters:** a held-out family is unlikely to show a larger gain than the fits that chose
  the candidate. On those fits, the declaration stops about 75% of the time although a count of
  about 3,000 to 4,000 gives power ≥ 0.98.
- **Fix:**
  - **Declared effect.** Size the rule clauses at a declared minimal gain δ*, per the guide's
    "Power cells: … from the declared contrast". For example, δ* = 0.0010 for
    `benefit_comparator` and `placebo_beaten` (the cap's MDE) and a larger, stated δ* for
    `benefit_shipped`.
  - **Spread at R.** Take it from pseudo-runs at R drawn from the pilot (`family_draws(...,
    sample_size=R)`, at least 1,000 draws). Use one seed per clause across all R (common random
    numbers), and take the running maximum so the ladder is monotone.
  - **Bootstrap shift.** Price the run's own percentile shift: either compute the pseudo-run lower
    bound, or adopt M4's statistic.
  - **Declaration.** Write δ*, the MDE at the declared count, and the power at the pilot's point
    estimate into the declaration.
  - **Excess clauses.** Apply the same pseudo-run spread to `harm_later` and
    `functionals_excess`.

### M1. Major: the harm control's row choice makes its power non-monotone and can stop the declaration

- **Where:** `pilot.harm_control` chooses the gated row with the highest pilot shipped coverage.
- **What happens:** the control fires only if the shipped row does *not* lie above 0.98.
  - The highest of 72 noisy coverages at 1,000 fits sits about 2.5 sd (about 0.017) above that
    row's truth, so pilot maxima of 0.970 to 0.975 are plausible.
  - With `shipped_hits = 975`, `harm_control_power` reads 0.90 at 2,000, peaks at 0.984 at 4,000,
    and falls to 0.971 at 8,000, below 0.975.
  - With 960 to 970 it reaches 0.975 only from about 2,800, which binds against B1's falling
    coverage control.
- **Fix:**
  - Choose the row by a rule away from the extreme: for example, the gated later row whose
    shipped pilot coverage is closest to 0.95, or the highest among rows whose shipped 90% upper
    bound is below 0.97.
  - Optionally set the factor at 0.997.
  - Declare the change. The control tests that the harm-row clause can fire, which any row shows.

### M2. Major: the joint probability that the t ships is reported but not sized

- **Where:** `pilot.powers` (`ships` is the product of five readings) and `primary_count`, which
  holds each rule clause to 0.90 separately.
- **What happens:**
  - The ship verdict needs `benefit_comparator`, `benefit_shipped`, `placebo_beaten`, `harm_rows`
    and `harm_later` all at once.
  - With the binding clause at 0.90 and `placebo_beaten` highly correlated with it, the joint
    chance of shipping a working candidate can sit near 0.8 to 0.85.
  - The product of separately computed bounds is neither the joint probability nor a valid bound
    under arbitrary dependence. It is a bound only under positive association.
  - `harm_rows_pass` reads every row at its own 90% upper bound at once, then takes a union bound,
    so it is very conservative.
- **Fix:**
  - Compute the three "above" clauses on the same pseudo-runs (one `family_draws` call can return
    several statistics), and read their joint pass at δ*.
  - Require the joint pass, times `harm_rows` and `harm_later`, to be at least 0.90.
  - Write the joint figure into the declaration, as the first review asked.

### M3. Major: the fast suite does not recompute the committed verdicts, and nothing checks the committed pilot

- **Where:** `tests/unit/test_continuous_survival_early_interval_design.py`.
- **What happens:**
  - `test_the_committed_interval_rows_recompute_from_the_replicates` recomputes only
    `interval-rows.csv.gz`.
  - `test_the_shipped_flags_are_the_committed_verdicts` reads `ship-rule.csv` but does not
    recompute it.
  - `test_a_declared_run_is_refused_until_the_pilot_is_committed` *skips* once the pilot exists,
    so after that nothing asserts that the declared constants equal the pilot's readings.
- **The template does both:** `test_continuous_survival_variance_design.py`
  (`test_the_committed_readings_follow_from_the_committed_rows`, plus its pilot tests).
- **CLAUDE.md:** "the fast suite recomputes their verdicts from committed artifacts".
- **Fix:**
  - Add a test that rebuilds `variant_readings`, `ship_rule` and `share_floor` from the committed
    `interval-rows.csv.gz` and compares them with the three CSVs. The bootstraps are seeded, so
    they reproduce exactly. If it is too slow for its CI tier, use the tier rules in
    `tests/ci-budget.json`.
  - Add a test that, once the pilot is committed, asserts `regenerate.pilot_refusals() == []`.

### M4. Major: the percentile interval of the |·| statistic is biased, so the run's level and power depend on how rows sit around 0.95

- **Where:** `readings.excess` and `readings.clause_readings`, with `percentile_interval` over
  `family_draws`.
- **What happens:**
  - At R fits a row at exactly 0.95 reads E ≈ σ_R √(2/π). That is 0.0055 at R = 1,000 and 0.0019
    at R = 8,000, the size of the effects being tested.
  - The bootstrap adds that noise a second time, so its centre sits 1 to 2 sd off the point (B2,
    point 1).
  - In the expected direction (the t's rows nearer 0.95) this is conservative for every "above"
    clause and for `harm_later`. Under a null whose rows are dispersed differently, it can go the
    other way.
  - So neither the nominal 0.005 per clause under the null of benefit nor the pilot's power is
    what the run delivers.
- **Fix (preferred):**
  - Gate on the debiased mean squared deviation, mean[(ĉ − 0.95)² − ĉ(1 − ĉ)/(R − 1)]. It is
    unbiased at every R and smooth, so its bootstrap is centred and its spread scales as 1/√R.
    That also makes B2's analytic scaling valid.
  - On the committed screen it gives the same signal (`msd.py`). The 99% intervals and
    point-over-SD ratios of MSD and E are:

    | difference | MSD | E |
    | --- | --- | --- |
    | comparator − t | 1.7e-5 to 4.1e-5, z 5.9 | 0.0010 to 0.0023, z 5.9 |
    | placebo − t | 1.7e-5 to 4.0e-5, z 6.3 | 0.0010 to 0.0023, z 6.4 |
    | shipped − t | z 8.4 | z 11.6 |

  - Keep E as a reported reading.
  - This is a plan change, so declare it in rev 6.
- **Fix (minimum):** keep E. Measure the null pass rate once on synthetic rows: a second
  independent placebo as the "candidate", or the shuffled candidate over about 50 seeds, at small
  B. Report it in the declaration.

### m1. Minor: the plan file does not record the deviations, and one deviation is unlisted

- **Rev 6 is cited but not written.** `regenerate.py` says "plan-a2 rev 6 records them", but
  `/home/user/cleverly-beta-plans/rows/X6/plan-a2.md` is still rev 5. It still lists the
  skew-widened t, W4 as "W1's law at 500 units", the global 1.10 as a control, "power 0.90" for
  each control, and the pseudo-run sizing.
- **Unlisted change.** The coverage control's W1 row moved from treated cause 1 (plan 4.2) to
  control cause 1 (`COVERAGE_CONTROL_ROWS`). The move is right, because the control arm is the
  sparse one under the -1.8 shift, but it is not in the deviation list.
- **Fix:** write rev 6 before the pilot. Include this row, the 0.975 control target, and whatever
  B1, B2, M1 and M4 settle.

### m2. Minor: `primary_count`'s docstring says every reading is monotone in the count

- **What happens:** `coverage_control` and `harm_control` are not monotone (B1, M1). Selecting the
  first count that meets every condition is still correct, since `reach` is a subset of `meets`.
- **Fix:** state which readings are not monotone, and test the ladder on synthetic rows.

### m3. Minor: no test shows that the later-row harm clause can fire

- **What happens:** with `global_110` reported, nothing exercises `harm_later` on rows that should
  fail it.
- **Fix:** add a design test that moves the synthetic t's later rows to about 0.97 (for example,
  by scaling `statistic`) and asserts that `harm_later` fails.

### m4. Minor: ladder counts below 1,000

- **What happens:**
  - At R < 1,000 the pilot-size effect *overstates* the run's (∂f/∂σ argument above).
  - `guide/studies.md` sizes primaries at 1,000 or more. `primary_replicates` will in practice
    return more, but `primary_count` does not enforce it.
- **Fix:** start the ladder at 1,200, or add `replicates ≥ 1,000` to `meets`.

### n1. Nit: two edge cases in the count and its refusal

- **Wrong denominator.** `primary_rule_count` passes `study.PILOT_REPLICATES` (1,000) as the pilot
  size, not each cell's kept fits. That errs slightly to the conservative side when fits are lost.
- **Crash instead of refusal.** `sizing.primary_replicates` raises `ValueError` beyond 50,000, so
  `pilot_refusals` would crash instead of refusing.
- **Incomplete message.** The refusal text "a benefit clause or control cannot reach power 0.90"
  also covers a share floor or primary floor above the cap, and controls at 0.975.
- **Fix:** pass per-cell kept counts, catch the `ValueError`, and name the binding reading in the
  message.

### n2. Nit: a NaN df on a functional is still a silent miss in the reported t variant

- **What happens:** `target_readings` stores df = NaN. While `CURVE_T_FUNCTIONALS` is false the
  shipped q is z, so the gap stays finite, and the t variant then reads `|z| <= NaN` as a miss.
- **Fix:** refuse a non-finite `curve_df` in `long_rows`.

### n3. Nit: the placebo seed is derived by arithmetic

- **What happens:** `PLACEBO_SEED + int(by_time)` uses integer offsets, the pattern
  `seeds.stream_seed`'s docstring warns against.
- **Fix:** derive both seeds from labels, for example `stream_seed(STUDY, "placebo", by_time)`.

### n4. Nit: the risk-scale width ratio of plan 2.2 is still not published

- **What happens:** `critical_ratio` is the inference-scale ratio.
- **Fix:** add the mean ratio of t to shipped width on the risk scale for risk rows.

## Severity count

- blocker: 2 (B1, B2)
- major: 4 (M1 to M4)
- minor: 4 (m1 to m4)
- nit: 4 (n1 to n4)

---

## Round 3: re-review of fc4f6101

**Verdict: ready to pilot. No blockers and no majors are left.** Four minor findings and one nit
remain. Fix them alongside the pilot or before the declaration; none of them changes how the pilot
runs.

### What I ran

All scratch files are in `/tmp/claude-0/a2/review2/`.

- **Design test.** 30 passed, 4 skipped. The skips are the committed-artifact and pilot tests,
  which wait for their files. The new end-to-end test sizes a correct t on
  `_synthetic(fits=1000, seed=3)` and passes.
- **New sizing on a known population** (`calib3.py`, `calib3_run.py`, `calib3_truth.out`). As in
  round 2, the population is the committed variance fits without V2. I re-implemented the rule
  part of `sizing_gains` and `run_powers`: the three clauses on D, the gain = max(declared, the
  pilot's 90% lower bound), the pseudo-run spread at R, a joint pass ≥ 0.90, and a ladder from
  1,200. I ran it on 10 simulated 1,000-fit pilots, then compared each pilot's count with the
  joint power of runs of that size drawn from the population.
- **The run's own bootstrap SD of D** (`bootsd.py`). Four runs of 4,000 drawn from the
  population, compared with the SD across runs.
- **Null level of the D clause** (`null_msd.py`). I simulated 72 rows in 4 independent cells of
  18 rows, R = 4,000, with a within-fit correlation of 0.36 and 500 bootstrap draws. Two variants
  share each fit's statistic and have **equal true D**. I applied the clause exactly as coded,
  point − z₀.₉₉₅ · bootstrap SD > 0, in four null configurations:
  - **mirror:** the rows sit at 0.95 ± δ, δ ~ U(0, 0.02);
  - **near:** the same with δ ~ U(0, 0.004), well inside the Monte Carlo noise;
  - **dispersion:** one variant has half its rows at 0.95 and half at 0.936, the other has every
    row at 0.9401;
  - **atnominal:** both cover 0.95 on every row, one with random widths and one with a constant
    width (a placebo against a comparator).

### Round 2: status of each finding

| finding | status |
| --- | --- |
| B1 (coverage control) | **Fixed.** At 0.70 a correct t's shrunk coverage is 0.85 to 0.89. The new test asserts coverage-control power ≥ 0.975 at every rung of the ladder. |
| B2 (power method, spread scaling, cap) | **Fixed** (details below). In all 10 simulated pilots the count fell between 2,400 and 7,200, and no pilot stopped the declaration. Round 2's method stopped in 9 of 12. |
| M1 (harm-control row) | **Fixed.** The row is the later row nearest 0.95, so the shipped interval can no longer fire there by chance. |
| M2 (joint ship probability) | **Fixed.** The three rule clauses and `harm_later` are read jointly on the same pseudo-runs. Every family draws on one seed with identical cells and fit counts, so the multinomial counts match across families. I checked that the masked first-quartile columns are exactly the `first_quartile` family in the same order. `ships` must reach 0.90. |
| M3 (recompute tests) | **Fixed.** The new tests recompute the variant, ship and floor CSVs, and assert `pilot_refusals() == []` once the pilot is committed. Their skips are guarded by "not registered". |
| M4 (biased percentile bootstrap) | **Fixed by moving the "above" clauses to D.** Using point ± z · SD rather than percentiles is correct: under resampling of R fits, E*[D*] = Σ(ĉ − 0.95)², the plug-in, which sits ĉ(1 − ĉ)/(R − 1) above the debiased point. Re-centring the pseudo-runs on the point is right for the same reason. |
| m1 to m4, n1 to n4 | **Done.** Plan rev 6 has 4.6. The `primary_count` docstring now says which readings need not be monotone, the later-row mutation test exists, the ladder starts at 1,200, and the edge-case fixes are in. |

### B2 in detail: is the new sizing valid?

- **Spread.**
  - The pseudo-run SD at R is a bootstrap at size R of the pilot.
  - D is smooth, so its leading variance term is linear. Pilot noise in the rows' deviations adds
    a non-negative term, so the pseudo-run SD is at or slightly above the true SD.
  - On the population, the run's own bootstrap SD of D at R = 4,000 was 6.2e-6 to 6.6e-6 for
    `benefit_comparator`, against a true across-run SD of about 6.2e-6. The interval is therefore
    neither inflated nor deflated by more than about 5%.
  - So the pass criterion gain + (x − x̄) − z·SD > 0 is a valid, mildly conservative power at
    the gain.
- **Calibration of the counts** (truth from population runs at the population D gain of 2.9e-5,
  `calib3_truth.out`). True joint power by count:

  | R | 2,000 | 2,800 | 3,600 | 4,800 | 6,400 |
  | --- | --- | --- | --- | --- | --- |
  | true joint power | 0.73 | 0.905 | 0.96 | 0.995 | 0.998 |

  The 10 pilots' counts:
  - **Declared gain binding, 7 pilots:** counts of 4,800, 4,800, 5,200, 5,200, 5,600, 6,000 and
    7,200, each with true joint power ≥ 0.99.
  - **Pilot bound binding, 3 pilots:** pilot 1 at 4,000 and pilot 5 at 4,400, both ≥ 0.98.
    Pilot 8's 90% lower bound was 3.9e-5, above the true 2.9e-5. Its count of 2,400 has a true
    joint power of only about 0.82.
- **Cap.** The detectable D gain at 8,000 is about 3.86 × 4.5e-6 ≈ 1.7e-5. That is below the
  declared 2.3e-5 and 2.4e-5, so the cap can be reached whenever the held-out gain is near the
  selection fits' gain.

### Is the max(declared, pilot bound) rule valid?

The rule is valid, but it gives a weaker guarantee than its docstring states:

- **The count can undersize.** The count is min(count at the declared gain, count at the pilot
  bound). Whenever the pilot's 90% lower bound exceeds the true gain, which happens with
  probability at most about 0.10, the run is sized for a gain larger than the truth. Pilot 8
  above is that case.
- **What it does guarantee:**
  - When the true gain is at least the declared gain, P(power ≥ 0.90) ≥ 0.90 over the pilot's
    luck.
  - Unconditionally, at the population gain, P(ship) is about 0.9 × 0.99 + 0.1 × 0.82 ≈ 0.97.
  - That is a recognised "assurance" design (sizing at a lower confidence bound). It is not the
    guide's pure "declared contrast" sizing, under which the pilot could only raise the count.
- **The docstring overstates it.** `DECLARED_GAIN` says "both are conservative readings of the
  gain"; the pilot's is conservative only with probability 0.90. And `ships ≥ 0.90` is
  conditional on the sizing gain being true.

### Does the D clause hold its level under the null of no gain?

Null rejection rate of the clause, simulated as described above:

| null case | sims | SD of point/SD (ideal 1) | rate at z > 1.645 (nominal 0.05) | rate at z > 2.326 (nominal 0.01) | rate at z > 2.576 (nominal 0.005) |
| --- | --- | --- | --- | --- | --- |
| atnominal | 600 | 0.93 | 0.040 | 0.012 | 0.008 |
| dispersion | 600 | 0.96 | 0.052 | 0.010 | 0.007 |
| mirror | 600 | 1.03 | 0.048 | 0.018 | 0.012 |
| near | 600 | 1.01 | 0.047 | 0.015 | 0.010 |

- **Extra runs.** 1,500 more runs each of the mirror and near cases (`nullB_*.out`) gave SDs of
  0.97 to 1.01. Their exceedances at z₀.₉₉₅ were 9 in 1,500 (mirror) and 10 in 1,500 (near).
- **Pooled over all 5,400 null runs.** The standardized statistic is centred (mean within ±0.05)
  and its SD is 0.93 to 1.03. It has 41 exceedances at z₀.₉₉₅, a rate of **0.0076** (95% CI about
  0.0055 to 0.010) against the nominal 0.005. The rate at z > 2.326 is about 0.013 against 0.01;
  at z > 1.645 it is 0.04 to 0.07 against 0.05.
- **The far tail is about 1.5 times nominal.** The sum of squared deviations is slightly
  heavier-tailed than normal at R = 4,000. With 500 bootstrap draws, part of that excess is noise
  in the SD estimate; the run uses 10,000 draws.
- **The verdict still holds its level.** A ship needs all three "above" clauses at once, plus the
  harm clauses. Under a null of no gain against the comparator, P(ship) ≤ P(`benefit_comparator`
  passes) ≈ 0.008. That is not a material threat to the verdict, but it is not 0.005 either.
- **Bootstrap-design caveat.** In an earlier version of my simulation the within-fit factor was
  shared across cells. The per-cell bootstrap then understated the SD by up to 1.6× and the null
  rate reached 0.067. The study's cells are independent draws, so this does not apply to it. But
  the bootstrap's validity rests on the cells being independent, and the docs should say so.

### Remaining findings

1. **Minor. The interval for D is a normal interval with a mildly heavy far tail (null rate about
   0.008 against 0.005).**
   - **Where:** `readings.clause_readings`, "above" branch.
   - **Fix (either):**
     - Report the measured null rate in the declaration.
     - Or use a studentized or bias-corrected-and-accelerated bootstrap for D.

     Do not tighten z ad hoc.
2. **Minor. The sizing-gain rule's guarantee is misstated.**
   - **Where:** the `pilot.DECLARED_GAIN` comment, `sizing_gains`, and the `powers` and
     `regenerate.py` text.
   - **Fix:** state the guarantee as about 90% assurance of power ≥ 0.90 when the true gain is at
     least the declared gain. Alternatively, size at the declared gain alone, which on the
     population gives counts of 4,800 to 7,200, within the cap. On statistical merit I prefer the
     declared gain alone (the guide's rule, and the pilot can then only raise the count). The
     assurance design is acceptable if it is declared as such.
3. **Minor. The ship claim has changed estimand.**
   - **What happens:** the benefit is now "closer to 0.95 in mean squared deviation (D)", while
     the plan's summary and the docs quote E (0.0059 against 0.0075).
   - **Why it matters:** D weights the worst rows. A t could win on D by fixing a few badly
     under-covering rows while being slightly worse on many others. `harm_later`, on E, only
     partly guards against that.
   - **Fix:** state the claim in D in plan section 2 and in the method-evidence page. Publish E
     alongside as a reported reading. Rev 6 should quote the selection fits' D numbers (2.9e-5,
     3.0e-5 and 1.6e-4 with their intervals).
4. **Minor. The ladder takes the first crossing of a Monte Carlo-noisy joint power.**
   - **What happens:**
     - With 2,000 pseudo-runs the Monte Carlo SE at 0.90 is 0.007.
     - The counts change multinomial size between rungs, so one seed does not give truly common
       random numbers.
     - Taking the first rung at ≥ 0.90 favours noise.
   - **Fix:** take a running maximum of the gain-shifted power (it should be monotone), or require
     ≥ 0.90 + 2 Monte Carlo SE, or raise `PSEUDO_RUNS` to 5,000 on the decisive rungs.
5. **Nit. `ships` multiplies the joint power by the `harm_rows` bound.**
   - **What happens:** the product is a bound only under positive dependence.
   - **Fix:** use the Bonferroni bound, `rule_joint − (1 − harm_rows)`. The difference is
     negligible while `harm_rows` is about 1.

### Severity count for round 3

- blocker: 0
- major: 0
- minor: 4
- nit: 1

verdict: ready to pilot
