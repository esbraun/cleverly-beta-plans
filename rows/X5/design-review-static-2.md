# Design review 2: `mediation-static` (row X5), at eab8eed

**Verdict: queue after fixes.** B1 (the ratio scale) and B2 (the ridge on h and r) are fixed
correctly. The S1, S3, S4, S5 and N1, N3, N4 fixes are sound. One new blocker sits in the S2
remediation: the pre-declaration calibration screen `ready()` passes pilots it should stop. It can
be fixed in code, plus a cheap extension of the truth-cell pilot. The estimator, the draws, the
cells and every declared R stay as they are, so **nothing here invalidates the engine pilot
running at eab8eed.**

Counts: 1 blocker, 3 should-fix, 4 nits.

The probe scripts are in this directory:

- `calpower.py` and `calpower2.py`: the calibration family's pass probability and the behaviour
  of the screen;
- `cap.py`: the design columns the engine hands to h and r;
- `hrlimit.py`: the population limits with spline h and r at their own limit, n = 300,000;
- `hrfinite.py`: the IC SD on the grid with h and r fitted at the per-fold training sizes.

Every probe was single-process. I stopped `hrfinite.py` after the rows quoted below.

## Verified

- **B1, the ratio rows.**
  - `calibration_row` writes `log psi` against `log truth` with the log-scale SE. The pilot's
    `_readings` stores `psi` and the log-scale SE, and `summarize` takes the log of both the
    estimate and the truth before `_calibration_row`. A ratio row's `covered` is computed on the
    ratio scale before the overwrite. Because the map is monotone, this is the same event as
    log-scale coverage, and the new test asserts it.
  - The derived controls take the overwritten `estimate`. The noise control's unit is the
    log-scale bound, so its arms read on one scale.
  - The log-scale bounds equal the old delta-method ratio-scale bounds divided by ψ:
    2.991266 / 1.309 = 2.2852, 1.518098 / 1.168 = 1.2997 and 2.764106 / 1.529 = 1.8078. They
    match the declared 2.284617 / 1.299923 / 1.807720. The design test now recomputes them from
    `D_i/θ_i − D_j/θ_j`.
- **B2, the rule.** C = 1 is a fixed constant and does not depend on n or the cell.
  - It was chosen before any pilot, from four arms on S at n = 500 and 2000 with 60 draws
    (`sel_*.txt`). The seeds are integer `draw(n, base + r)`, not the study streams.
  - The data-adaptive rule, 5-fold CV over 9 values of C, gives the same SE/eff within MC error.
    So C = 1 is not a knife-edge tune that passes where an automatic rule would not.
  - The run's gated statistics are on fresh streams. I accept it as a rule fixed in advance.
- **B2, "the population limits of 5.3 are unchanged".**
  - In substance this holds, though not for the reason the docstring gives (N1). The additive
    class does **not** contain the true h or r. Fitted at n = 300,000, the logit error has RMS
    0.044 for h and 0.039 for r, with a maximum of 1.16.
  - With h and r held at that limit, I recomputed every 5.3 limit of a cell that does not replace
    h or r (`hrlimit.py`). The largest move is on S b3: (−0.023, +0.025, −0.010) efficient SD.
    The b-wrong cells move by at most 0.025 and the must-fail cells by at most 0.018 (S g2+b3).
    Every cell that does not involve b stays exactly 0.
  - All of these moves are far below the flag at 0.123 and the margin at 0.25. The pilot
    measures the actual bias in any case.
- **B2, S iie below the 5.2 efficient SD.** This threatens no gated row.
  - The cause is real, and it is the learner class, not a defect. The grid IC SD of the truth cell
    with h and r fitted at the per-fold training size reads for S iie:
    - 0.925 at n = 1,800;
    - 0.91 at n = 7,200;
    - 0.95 to 0.98 at the class limit.
  - These match the observed SE/eff of 0.92 and 0.94. Below the nonparametric bound is possible
    here because g, q and b are correct parametric GLMs and h, r are inconsistent.
  - `root_n_and_efficiency` gates coverage, the SE / own-SD sanity band (0.8, 1.2) and bias,
    not SE/eff. Calibration has no efficiency band. Both rate slopes are measured at −0.48 to
    −0.55.
  - At C = 10⁴ the same probe reproduces the old inflation (1.27 / 1.47 at n = 1,800), which
    confirms the diagnosis behind B2.
  - S iie matters to calibration only through the per-row tolerance (B1 below), and to the
    reading of the published SE/eff column (S2 below).
- **S1.** `extended_share` is the share over the pilot's and the extended pilot's refusals, each
  pilot read alone.
- **S3.** `refused_union` counts the draws on which q3 or q3+L1u fails, and those on which b3 or
  its plug-in fails. `classify` sizes from it.
- **S4.**
  - `must_fail_holds` requires the sign of the mean to equal the sign of the limit, with the
    signed pilot mean.
  - The run's verdict is `signed_robustness_verdicts`, and its rule clause declares `side=`. The
    shared `bias_clause` supports `side`. The test covers both signs.
- **S5.** The docstring covers each family's reading, including the guide's criterion for a
  finite-sample red. Plan 5.6 still owes the same text (N3).
- **N1.** Ties now break by declaration rank. **N3**: `necessity_effects` drops an effect whose
  b3 row is a reading. **N4**: the controls stream is gone, and the docstring says why.
- **S2 departure 1, Bonferroni over 27 rows.** It is sound. On a clean pilot the SE-row test
  flags 0.009 and the coverage test 0.013.
- **S2 departure 3, a flagged consistent row does not refuse.** This is sound: plan 5.1 already
  sizes the row or reads it. See N4 for recording the diagnosis.

## Calibration family: pass probability (computed, `calpower.py`)

The run's spread is √(c/R) = 0.0120 at R = 4,000 and c = 0.572. A row passes only when the
observed SE ratio lies within 0.0392 of 1. The pass probability per row at a true SE ratio ρ:

| ρ | 0.94 / 1.06 | 0.95 | 0.96 | 0.97 | 0.975 | 0.98 | 0.99 | 1.00 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P(pass) | 0.041 | 0.183 | 0.473 | 0.779 | 0.882 | 0.946 | 0.993 | 0.999 |

The implementer's "±0.02" is confirmed: a row passes with at least 0.95 only within ±0.0195.

The family is all 27 rows:

- **at perfect calibration it passes 0.972**, which meets the guide's sizing rule;
- with an iid spread τ of the true ratios across rows it passes 0.724 at τ = 0.01, 0.323 at
  0.015, 0.073 at 0.02 and 0.001 at 0.03;
- with one row off it passes 0.92 at 0.98, 0.76 at 0.97, 0.46 at 0.96 and 0.18 at 0.95.

**Is it near-certain to false-red? No, not on the evidence.** The nine n = 2000 effect rows of the
400-draw check (S, S0, S_cont) have a spread of 0.00099 against an MC variance of 0.00167, so the
data are consistent with τ = 0. Their χ² gives a lower-tail p of 0.135 at τ = 0.02 and 0.062 at
0.03. A spread of 0.02 is therefore not excluded. The nine blocks and ratio rows and Sv were not
checked, and S iie reads 0.943 ± 0.036.

The family is powered as the guide defines it, but it is fragile. Only the pilot can tell whether
it is safe, which is why the screen below matters.

## Blocker

### B1. `ready()`'s calibration screen passes pilots that predict a red run; it departs from the guide's fallback rule

The screen flags a row only when |ρ̂ − 1| > 3.56 × 0.024 = 0.085. Its second test is the
predictive pass of the **law-pooled mean** ratio. Averaging over rows removes exactly the
row-level departures that make the family red.

- The design test asserts this. `flags(_calibration([1.0] * 26 + [1.06])) == []` passes a pilot
  whose plug-in run pass on that row is 0.04.
- Simulated over the full screen, with within-law correlation 0.5 (`calpower.py`):

  | S iie true ratio | P(screen flags) | P(run family passes) | P(screen passes, run red) |
  | --- | --- | --- | --- |
  | 1.00 | 0.060 | 0.972 | 0.026 |
  | 0.97 | 0.069 | 0.758 | 0.225 |
  | 0.96 | 0.088 | 0.461 | 0.492 |
  | 0.95 | 0.124 | 0.178 | 0.720 |
  | 0.94 | 0.192 | 0.040 | 0.775 |
  | 0.97 on all 9 S rows | 0.183 | 0.104 | 0.732 |

- The pooled test also refuses a **clean** pilot 5% (within-law correlation 0.5) to 11% (0.8) of
  the time, because the noisy pooled mean is integrated again. That is far from the docstring's
  "about 0.01 per test" (`calpower2.py`: all flags together are 0.07 to 0.12).
- The guide's "Sizing" rule covers this case. It requires a family-wise predictive pass of at
  least 0.95. At a per-row predictive SD of 0.024 that pass is capped at 0.9965^27 = 0.91 even
  at R = ∞, so "the rule cannot size the family at any R". The guide then prescribes:
  - size each row at target, which is done (R = 4,000);
  - **extend the pilot of any row whose plug-in pass is below 0.90**;
  - diagnose a confirmed departure before declaration.

  The law-pooled rule is a substitute that the guide does not offer.

The gate passes for the wrong reason, a pooled mean near 1. A row at 0.95 then reads red with a
99% interval that excludes 1, which the guide calls a defect suspect. So the run would have to be
diagnosed and, if a learner change follows, repeated. No run verdict is wrong, because each row
is still gated on its own.

**Smallest fix.** Follow the guide's fallback.

1. In `calibration_flags`, keep the Bonferroni row and coverage tests. Replace "pooled" with a
   per-row plug-in pass at the declared R, `calibration_row_pass` at ρ̂. A row below 0.90 owes an
   extended truth-cell pilot. At R_p = 1,000 almost every row will owe one, so in practice the
   step is "extend the truth cells".
2. Run that extended pilot on its own stream, for example `x5s-calpilot`: the truth cell of the
   4 laws at 4,000 draws. That costs about (0.44 + 0.6 + 0.2 + 0.5) s × 4,000 ≈ 2 CPU-h at the
   implementer's rates. Re-read the rows there, where the SD is 0.012. A row whose Bonferroni
   interval excludes 1 (|ρ̂ − 1| > 0.043) is a confirmed departure to diagnose. A row whose
   plug-in pass is still below 0.90 is reported, with the designed per-row red probability, in
   the declaration.
3. Fix the design test so that a 1.06 row is not called clean. Declare the τ table above as the
   designed red probability, as the guide's "Red cells" asks.

- Declaration: it adds a pre-declaration pilot and changes `classify` / `ready`. The estimator,
  the cells, `CALIBRATION_REPLICATES` and the R rules are unchanged.
- Running pilot: **not invalidated.** Its truth-cell rows feed step 1, and the extension is
  additional.

## Should-fix

- **S1. Truth-cell refusals dropped out of `over_limit`.** At 8d49f7a, `classify` put every
  table row into `refused`. Now `truth` and the plug-in are skipped. That is right for the
  consistent family's s, but `over_limit` and `ready()` no longer see refusals on the truth cell
  of S, S0, Sv or S_cont. Calibration, rate, type-I and power all use those learners.
  - Fix: keep the skip for `share`, and add the truth rows to the `over_limit` check.
  - Declaration: no. Pilot: not invalidated.
- **S2. Declare the reading of S iie's SE/eff before the run.**
  `root_n_and_efficiency` publishes SE/eff intervals, and S iie will read about 0.92 to 0.94,
  which excludes 1, under a green row.
  - The reason is now measured: the additive class's IC SD is 0.91 to 0.95 of the bound. State
    in the docstring and plan 5.6 that the family claims root-n behaviour and SE calibration,
    not attainment of the nonparametric bound, and that S iie sits below it because the h and r
    class is inconsistent while g, q and b are correct parametric models.
  - Declaration: text only. Pilot: not invalidated.
- **S3. `pooled_c` claims a check that does not exist.** Its docstring says "a row whose own
  dispersion is high is caught by `calibration_flag`". `calibration_flags` never reads a row's
  c, and a larger bootstrap SD makes a flag *less* likely. A row at c = 0.8 has a per-row pass
  of about 0.98 instead of 0.999.
  - Fix: size R from ∏ᵢ `calibration_row_pass(R, max(C_PLAN, ĉᵢ))`, or flag a row whose ĉ is
    above the mean by 3.56 of its SD (about 0.047). Otherwise, correct the docstring.
  - Declaration: possibly R, if a row's c is high. Pilot: not invalidated.

## Nits

- **N1. `SPLINE_C`'s docstring says the learner "converges to the truth".** It converges to its
  projection on the additive class, with a logit RMS error of about 0.04. Say so, and cite the
  ≤ 0.025 efficient-SD shift of the b-wrong limits.
- **N2. `test_the_h_and_r_splines_carry_the_fixed_penalty` fits A on a design that contains A**
  (`["M1", "A", ...]`). The engine's h design is `(M1, M2, W1, W2, W3)` (`cap.py`). The test
  only checks C, but it would be a better witness with the real columns.
- **N3. Plan 5.6 still lacks the S5 text, and plan 5.1 lacks the S2 screen and the extended
  truth-cell pilot.** Land both in the plan revision before the declaration commit.
- **N4. A flagged consistent row does not stop `ready()`.** That is correct, but nothing records
  its diagnosis. Have the declaration commit carry a `DIAGNOSED` note for each flag, so that a
  flag cannot pass in silence.

## Running pilot

None of these findings changes the estimator, the learners, the seeds or the cells. The pilot's
raw output (psi and the SE per label) supports every fix above. B1's extended truth-cell pilot and
S1's `over_limit` are additions.

## Remediation (2026-11-29, commit 6dd2ec9 on the x5-design2 worktree, fast-forwarded onto the branch)

| item | resolution | where |
| --- | --- | --- |
| B1 calibration screen | Adopted, following the guide's fallback. Law pooling is removed, and `calibration_screen` reads each row alone. A row is to diagnose when its SE-ratio interval excludes 1 or its coverage is off (Bonferroni over 27). A row whose plug-in pass at R (`row_pass` at ρ̂, at its own c) is below 0.90 owes the extended truth-cell pilot. That pilot is the new `calibration` driver mode: 4 laws × 4,000 draws on `x5s-calpilot`, bootstrap tag `x5s-calpilot-bootstrap`, about 7,700 CPU-s, not run. `summarize-calibration` writes `mediation_static_pilot_calibration_extended.csv`, and `classify` reads it in place of the engine pilot's rows. After that pilot, a row still below 0.90 is `calibration_reported` with 1 − pass, and the declaration states it in `CALIBRATION_REPORTED`, which the declared-counts test checks. `ready()` refuses on diagnose rows and on an owed extension. The designed pass is declared in the docstring and `CALIBRATION_DESIGNED_PASS` (τ = 0, 0.01, 0.015, 0.02, 0.03 → 0.972, 0.723, 0.323, 0.073, 0.001), and the per-row table is in the docstring; the design test recomputes both. The 1.06 test now asserts that the row is below the bar with red 0.959 | `mediation_static_sizing.{row_pass, calibration_screen, tau_family_pass}`, `mediation_static_pilot.{calibration_tasks, one_calibration, summarize_calibration, classify, ready}` |
| S1 truth refusals | Adopted. Truth-cell rows and extended-pilot rows (robustness and calibration) enter `over_limit`. The consistent share still reads the robustness cells only. Tested on a synthetic table | `classify`; `test_classify_sees_truth_refusals_and_owes_the_extended_truth_pilot` |
| S2 S iie SE/eff | Adopted. The docstring declares that `root_n_and_efficiency` claims root-n behaviour and SE calibration, not attainment of the bound. It also states that S iie reads about 0.92 to 0.94, and why: correct parametric g, q and b against the inconsistent additive h and r, with your 0.91 to 0.93 at the fold sizes and 0.95 to 0.98 at the class limit | `mediation_static` docstring |
| S3 pooled_c | Adopted, the first option. `pooled_c` is gone. `calibration_replicates_of` sizes R from ∏ᵢ `calibration_row_pass(R, max(C_PLAN, ĉᵢ))`, and the screen uses each row's own c. This gives 4,000 at plan-like c, and a row at c = 2.0 raises R (tested) | `mediation_static_sizing.calibration_replicates_of` |
| N1 SPLINE_C wording | Adopted. The docstring now says the limit is the projection on the additive class (logit RMS about 0.04, at most 1.16), not the truth, and cites the ≤ 0.025 efficient-SD shift | `_mediation_static_law.SPLINE_C` |
| N2 penalty test | Adopted. The test now records every `SplineLogistic` fit inside a real `law.fit` and checks that C = SPLINE_C, the interacted column is binary, and h's design has 5 columns | `test_the_engine_fits_h_and_r_with_the_fixed_penalty_on_their_own_design` |
| N3 plan text | Noted for the coordinator in progress.md | — |
| N4 flag diagnosis | Adopted. `DIAGNOSED: dict[(law, cell, effect), str]`, set by the declaration commit. `ready()` refuses a flagged consistent row with no entry | `mediation_static.DIAGNOSED`, `ready` |

Checks: design test, provenance, docs map, line endings and seed roots all pass (1,477 passed, 2 skipped while the pilot is absent). The `calibration` mode was smoked with 3 draws per law on one core: 12 fits, 27 rows, 0 refusals. The running engine pilot's tree at eab8eed was not touched.
