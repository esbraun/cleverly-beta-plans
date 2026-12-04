# Design review: continuous-survival-early-interval (X6 a2), commit 498019ba

Reviewer's checks, run against the branch (no repository file modified):

- Design test: 18 passed.
- Laws: a Monte Carlo count of events by the first target time, per arm and cause, in every cell
  (1,000 draws each; 2,000 draws for rare_cause1). The DataError in the mini-pilot was reproduced.
- Representation: `target_readings` gaps on the mini-pilot (flag off) and on one W1 fit with
  `CURVE_T_FUNCTIONALS` monkeypatched true (flag on, all five kinds).
- Pseudo-run power: calibrated against a known population, the 6,000-fit cells of
  `continuous_survival_variance/variance-rows.csv.gz` minus V2. The script is
  `/tmp/claude-0/-home-user/3ae59efd-f977-54b0-8aa3-1c58bc054693/scratchpad/pseudo.py`.
- Placebo stratification: tried on the same fits (`/tmp/claude-0/-home-user/3ae59efd-f977-54b0-8aa3-1c58bc054693/scratchpad/strat.py`).
- Mini-pilot (`/tmp/claude-0/a2/minipilot.parquet`, 20 to 40 draws per cell): `ship_rule`,
  `clause_readings` and `powers` ran through `long_rows` without error. Its numbers are not
  evidence.

Checked and found correct:

- **Weibull sampling.** `T = Exp(h)^{1/k}` gives `S = e^{-h t^k}`. The cause is drawn with
  probability `h_j/h`, which is valid because both causes share the shape.
- **Truths.** `F_j = h_j/h (1 - e^{-h t^k})` has a witness test.
- **Restricted means.** The closed form `Γ(1/k)P(1/k, hτ^k)/(k h^{1/k})` follows from
  substituting `s = h t^k`.
- **Efficiency bound.** The bound in `v = u^k` is right: `dΛ_l = h_l dv`,
  `c_l = 1{l=j} - h_j/h (1 - e^{-h(t^k - v)})`, and the integrand is `S/S_c`. The Gauss rule is
  split at `admin[0]^k`.
- **Censoring.** Uniform administrative censoring gives `S_c = clip((b-u)/(b-a), 0, 1)`.
- **Seeds.**
  - Run seeds are `SeedSequence(SEED, (cell, r))`.
  - Pilot seeds are `SeedSequence(RESAMPLING_SEED, blake2b label)`.
  - Reading seeds are `SeedSequence([RESAMPLING_SEED, a, b])`, and the placebo has its own seed.
  - These streams are disjoint, and no study elsewhere uses any of the three integers.
  - W1 and W4 share a law but draw from different spawn keys.
- **Paired cluster bootstrap.** It is paired across variants, with multinomial resampling of fits
  within each cell. All rows of a fit move together.
- **Levels.** Every interval is at 99%. Harm uses the CP lower bound > 0.98. The excess clauses use
  the 99.5th percentile, which agrees with the pilot's `z_{0.995}`.
- **Share floor.** It reads the t's coverage, the SE ratio on `s`, and fails a conservative row.
- **Coverage control.** Its power is read at the pilot's 90% upper bound.
- **Harm control.** Its power is read at the pilot's 90% bounds, through an order-statistic
  argument that is exact for the in-sample 0.995 quantile.
- **Functionals.** They carry finite df (mini-pilot median 25 to 50 at n = 1,000), so the
  functionals clause has something to measure.

## Findings

1. **Blocker. W4 (rare_cause1 at n = 500) loses about 4 to 5% of its fits to a library refusal.**
   - **Where:** `CELLS["w4_rare_half_n"]` and `RARE_SHIFT`/`RARE_TIMES` in
     `continuous_survival_early_interval_law.py`.
   - **What happens:** at n = 500 the control arm expects 3.1 cause-1 events by t = 0.72.
     - P(zero) was 0.040 on 1,000 draws and 0.052 on 2,000 draws.
     - The engine then raises `DataError: Arm 'control' has no event of cause 'cause1' at or before
       the first target time 0.72` (reproduced on the mini-pilot's W1 draw 26).
     - The treated arm expects 5.5 events, with P(zero) about 0.002.
     - W1 at n = 1,000 is borderline: control cause 1 expects 6.0 events, P(zero) about 0.001 to
       0.003.
   - **Why it matters:** the failure bound is 0.01.
     - **The pilot refuses the declaration.** After 1,000 W4 fits, `failure_refusals` will stop it
       with certainty. That wastes the pilot's W4 fits and forces a redesign after the fact.
     - **The surviving fits are biased.** They are conditioned on at least one event, so W4's
       coverage readings would describe a truncated law, not the declared truth.
     - **W4 is extreme even when it fits.** With about 3 control cause-1 events, its first
       quartile sits at the df floor of 5.
   - **Fix:**
     - Re-specify W4 so that every arm and cause expects at least about 7 events by the first time
       at n = 500 (P(zero) ≤ e^{-7} ≈ 0.001). Options are a milder cause-1 shift for W4 or a later
       first target time. Keep W4 as "the size floor".
     - Add a design test that computes, from the law, the expected count of each arm and cause by
       the first time in every cell. It should assert that the Poisson P(zero) stays well under
       `FAILURE_BOUND`, for example ≤ 0.002.

2. **Major. The pilot's pseudo-run power is dominated by the 1,000-fit pilot's own noise, and it is
   biased.**
   - **Where:** `pilot.pseudo_run_power`, `pilot.primary_count`.
   - **What happens:** pseudo-runs resample R fits from the pilot, so the pilot's row coverages act
     as the "true" coverages. At 1,000 fits those coverages carry a row SD of about 0.007, which
     is the same size as the |cov − 0.95| that E averages.
     - **Attenuation.** The |·| bias of E at the pilot's size is baked into the pseudo-population,
       and the run's size adds more. The docstring's claim, "so the slight bias of E near 0.95 at
       that size is in them", is wrong: the pseudo-runs carry the pilot-size bias plus the
       run-size bias.
     - **Plug-in at the point estimate.** Power is read at the pilot's point estimate. The pilot's
       SE of the clause difference is about √(R/1000) times the run's SE.
   - **Calibration on a known population:** the population was the committed variance fits (four
     cells × about 6,000 fits). Each pilot was 1,000 fits per cell drawn from that population.
     - **True power.** At R = 4,000, `benefit_comparator` has true power 0.98 (population
       difference 0.00167, run mean 0.00153, run SD 0.00032).
     - **Pilot powers.** Twelve simulated pilots reported 0.23 to 1.00 (mean 0.74), and only 42%
       of them reached 0.90.
     - **Pilot points.** Their point differences ranged from 0.0006 to 0.0020; most were below the
       population's.
     - **Placebo clause.** For `placebo_beaten` the true power is 0.96 and the pilots read 0.08 to
       1.00 (mean 0.56).
     - **At R = 1,200.** True power is 0.50 and the pilots read 0.07 to 0.76.
   - **Second bias:** a run's percentile interval is itself attenuated a second time (its bootstrap
     mean sits below its point). The pseudo-run criterion `draw > z·spread` omits that shift, so it
     overstates power by about 0.4 SD.
   - **Why it matters:** the declared count, or the "cap reached, stop" refusal, would mostly
     reflect the pilot's luck, not the design. On these numbers the pilot is more likely to push
     the count to the cap and stop the declaration than to size it right. It can also undersize,
     after a favourable pilot.
   - **Fix (any of these):**
     - **Declared effect.** Size from a declared effect δ*, for example half the committed-fit gain
       (about 0.0008 for each benefit clause). Take the run SE from the pilot's pseudo-run spread,
       which is well estimated. Use the power Φ(δ*/s_R − z_{0.995} − bias shift). This is the
       guide's "power cells: declared contrast".
     - **Lower bound.** Read the plug-in at a lower bound of the pilot's effect, for example its
       80% bound (`repeated_sizing.PILOT_LEVEL`), as the harm and coverage controls already do.
     - **Debiased E.** Replace |cov − 0.95| with a debiased deviation. For example,
       sqrt(max((cov − 0.95)² − cov(1−cov)/R, 0)), or the mean squared deviation minus its
       binomial variance, which is unbiased. Either removes the size dependence the plan worried
       about. Changing E is a plan change, so declare it.

3. **Major. No joint pass probability and no void probability; three gating readings have no
   probability at all.**
   - **Where:** `pilot.powers`, `pilot.primary_count`, `readings.ship_rule`.
   - **What happens:** the ship verdict needs five rule readings: `benefit_comparator`,
     `benefit_shipped`, `placebo_beaten`, `harm_rows` and `harm_later`. Instrument_ok needs three
     controls. Each sized clause is held only to power 0.90 on its own.
     - `harm_rows` and `harm_later` have no computed pass probability.
     - `global_110_control` has none either (finding 4).
   - **Why it matters:**
     - With two controls at 0.90 and a third unsized, the chance of voiding a 75 to 150 CPU-h run
       is 0.19 or more under a correct design.
     - The chance that a genuinely better t ships could sit near 0.7.
     - The project sizes calibration families family-wise at 0.95 (`FAMILY_WISE_PASS`).
   - **Fix:** on the same pseudo-runs, compute the joint probability that every rule clause passes.
     Size it to ≥ 0.90. Add the harm clauses by pseudo-run, `harm_rows` as a CP-low test per row.
     Separately, compute the joint probability that every control behaves, and require ≥ 0.95. In
     practice that means each control at about 0.98 or more. Write both numbers into the
     declaration.

4. **Major. `global_110_control` can void the run because of a property of the law, and nothing
   computes its probability.**
   - **Where:** `readings.ship_rule` (role `"control"`), `CLAUSES["global_110_later"]`.
   - **What happens:** the control "fires" only if E(1.10·z) − E(shipped) has a 99% upper bound
     above 0.005 over the later rows. A 1.10 factor reads about 0.969 nominal. Suppose the later
     shipped rows of the new laws under-cover at about 0.935 to 0.94, which is plausible at W4 and
     W2. Then 1.10 brings them to about 0.955, E(global) falls below E(shipped), the clause passes,
     and the run is void. Nothing is wrong with the instrument in that case.
     - The committed fits' margin (0.0147 against 0.0063) came from later rows near 0.95.
     - Plan 4.2 itself calls this "an instrument check that the clause computes, not a power
       statement".
   - **Fix (either):**
     - Demote it to `reported`, and keep the instrument proof as a design test on mutated
       synthetic rows (the clause must fire on rows whose later coverage is moved to 0.97).
     - Or compute its probability in `powers()` and size it with the other controls (finding 3).

5. **Major. The declaration text contradicts the code, and promised ties to committed artifacts are
   missing.**
   - **Where:** `tests/canonical/continuous_survival_early_interval/regenerate.py` docstring; the
     design test.
   - **Placebo text:** "Red-cell readings" still says an instrument check that fails includes "the
     placebo passing the benefit clause or not beaten by the t", and that this voids the run. In
     the code, the first is `reported` (deviation a). The second is a rule clause (deviation b),
     whose failure means "does not ship", not "void". Only the code is read after the run, and the
     two readings give different outcomes for the same data.
   - **Missing tie:** "Merge condition" says "the design test ties" `CURVE_T_FUNCTIONALS` to the
     committed `functionals` verdict. No such test exists.
   - **Missing template tests:** the template (`test_continuous_survival_variance_design.py`) also
     has:
     - (i) a test that the library default matches the committed ship rule (here: risks carry
       `curve_t_reference` iff `ships`);
     - (ii) a test that recomputes `ship-rule.csv`, `variant-readings.csv` and `share-floor.csv`
       from `interval-rows.csv.gz`, and asserts `instrument_ok`.
     CLAUDE.md requires that the fast suite recompute verdicts from committed artifacts.
   - **Fix:** rewrite the red-cell paragraph to match `ship_rule`. List the voiding controls by
     name, and name the rule clauses, `placebo_beaten` among them. Add (i), (ii) and the
     `CURVE_T_FUNCTIONALS` tie, each skipping until the artifacts exist, as the template does.

6. **Major. The plan's reported "skew-widened t" variant is missing and cannot be added after the
   run.**
   - **Where:** `readings.VARIANTS`, `study.TARGET_FIELDS`.
   - **What happens:** plan 2.2 and 4.1 declare it as a reported variant that "enters only if it
     beats the t under the same rule". It needs each fit's curve, for example its acceleration or
     third moment. The rows store only the statistic, the df and the IC SE, so no reading can be
     computed from the committed rows later.
   - **Fix (either):**
     - Record per target the curve's acceleration (or the library's `skew_t` critical values for
       both tails) as an extra field, and implement the variant as reported.
     - Or amend the plan (rev 6) to drop it, with the reason, before the pilot.

7. **Major. The decisive placebo is permuted across cells of different n, so beating it credits
   sample-size allocation.**
   - **Where:** `readings.placebo_quantiles`.
   - **What happens:** after deviation (b), `placebo_beaten` is the only clause that shows that the
     t's allocation carries information. Its permutation runs across W3 (n = 4,000, df about 200,
     q ≈ z) and W4 (n = 500, small df). Any rule that widens with 1/n, or by time, beats such a
     placebo, so the clause does not test "widens where the curve is sparse" in the sense the docs
     claim.
   - **Stratification on the committed fits (all rows, V2 excluded):**

     | placebo permuted | E |
     | --- | --- |
     | across all cells | 0.0073 to 0.0075 |
     | within cell | 0.0076 to 0.0077 |
     | within cell × time | 0.0067 to 0.0069 |
     | within row | 0.0055 |
     | the t, for reference | 0.0059 |

     - The within-cell placebo costs nothing in power on those fits.
     - The within-cell × time placebo tests plan 2.2's "gain beyond time" on held-out laws.
     - The within-row placebo beats the t. That confirms deviation (a)'s Jensen effect is real and
       large: E rewards dispersion of widths where rows over-cover.
   - **Fix:** permute within cell for `placebo_beaten`. Add a reported within-cell × time placebo.
     State in the docs that E rewards width dispersion, so the claim is "beats a constant widening
     and its own widths reallocated within a cell".
   - **Judgement on the two deviations:** both (a) and (b) are sound and should stay. (a) is right
     because the placebo can legitimately beat the comparator. (b) is right because the
     comparator clause alone is passed by shuffled widths, which
     `test_a_shuffled_candidate_does_not_ship` demonstrates. Declare both in plan rev 6 together
     with this stratification.

8. **Minor. The exactness of the statistic is recorded but read by no code.**
   - **Where:** `interval_gap` (study `EXTRA_COLUMNS`) and the pilot's `gap` column.
   - **What I checked:** cover iff |z| ≤ q is exact on every scale. The maximum gap is ≤ 4.4e-16 for
     risk (range-logit), difference (identity), ratio (log), RMTL and RMST (range-logit, or
     identity for their differences). That holds both with the flag off (mini-pilot) and with
     `CURVE_T_FUNCTIONALS` forced true (one W1 fit).
   - **Why it matters:** `guide/studies.md` requires exactness gates to be read by code. A future
     library change, for example clipping or a range fallback, would silently break every variant.
   - **Fix:**
     - Refuse in `extra_artifacts` (or assert in the design test on committed rows) when
       max(interval_gap) > 1e-9.
     - Add a design-test fit with `CURVE_T_FUNCTIONALS` monkeypatched true, which checks
       functionals under the t.
     - Guard a non-finite df: `max(nan, 5.0)` returns nan and counts as a silent miss.

9. **Minor. Functional harm sits in the functionals clause, not in the main harm clause: a third,
   undeclared deviation.**
   - **Where:** `ship_rule`.
   - **What happens:** plan 4.2's harm clause covers "a risk, difference, ratio, RMST or RMTL" in
     the ship rule. The code reads functional harm only in the `functionals` role. The split is
     more sensible: a ratio row should not block risks when ratios would not take the t. But it is
     a change.
   - **Fix:** declare it alongside (a) and (b).

10. **Minor. `ic_t` publishes coverage 0 on every functional row of the run.**
    - **Where:** `readings.long_rows`, where functionals get `ic_std_error = NaN`, and
      `covered()`, where `NaN <= q` is False. The pilot's rows do carry an IC SE, so the pilot and
      the run disagree.
    - **Fix:** write NaN coverage for undefined variants, or store the functionals' IC SE.

11. **Minor. Plan items missing from the record: the nuisance error, and any use of the efficiency
    bound.**
    - **Nuisance error:** plan 4.1 says "the record reports the nuisance error". Only
      `initial_estimate` is stored.
    - **Efficiency bound:** `laws.efficiency()` is implemented but read nowhere. No oracle-SE
      reading exists.
    - **Why it matters:** W5 exists to re-measure that heavy weights are "a standard-error problem".
      The variance study showed this with the oracle SE (coverage 0.95 to 0.98), which needs
      `efficiency/√n`.
    - **Fix:** store `oracle_std_error` for risks and differences, and add a reported `oracle`
      variant (coverage at z·oracle). Report the initial-estimate error as the nuisance reading, or
      add one. Otherwise remove `efficiency()` and amend the plan.
    - **Witness:** add a k ≠ 1 witness for `restricted()`, for example quadrature of F_j over
      [0, τ] for `weibull_admin`. Only k = 1 is tested.

12. **Minor. The share-floor sizing treats the mean SE as exact.**
    - **Where:** `pilot.at_target_count` uses `sizing.calibration_pass`, whose "mean reported SE is
      treated as exact".
    - **What happens:** at first-quartile rows r ≈ 0.3 to 0.45, so SE noise adds roughly r²/R to the
      log-ratio variance on top of about 1/(2R). The interval is wider than assumed, and 3,600
      under-sizes the 24-row family.
    - **Why it matters:** non-gating for the ship verdict, and the plan predicts the floor stays at
      0.40. But the "0.95 family-wise" statement would be false.
    - **Fix:** read the SE ratio's spread from the pilot (bootstrap at R) instead.

13. **Minor. The count is chosen at the first R where six Monte Carlo-noisy powers all reach 0.90.**
    - **Where:** `pilot.primary_count`.
    - **What happens:** there are 400 pseudo-runs per reading (SE ≈ 0.015 at 0.9), with fresh seeds
      at each R, so the powers are not monotone. Taking the first crossing selects favourable
      noise, and the functionals' later R is not re-checked against the others.
    - **Fix:** use common random numbers across R (one seed per clause), 2,000 or more pseudo-runs,
      and a monotone envelope.

14. **Nit. `width_ratio` is not the width ratio the plan quotes.**
    - **Where:** `variant_readings`.
    - **What happens:** it is mean(q_ν)/z, the critical-value ratio on the inference scale,
      repeated identically on every variant's row. Plan 2.2 quotes risk-scale width (+13 to 23%).
    - **Fix:** rename it `t_critical_ratio` and add the risk-scale width ratio for risks.

15. **Nit. Two cell descriptions overstate what the cells test.**
    - **W2:** its administrative censoring starts at 0.4, after its first two times (0.12, 0.36).
      It touches only the upper quartile (about 18% censored there), so "heavier censoring" never
      reaches the rows the study is about. The design test even asserts this.
    - **W3:** it is the base law that chose the candidate, held out only in n.
    - **Fix:** describe them so in the docs and the method-evidence page, or start W2's window
      before its first quartile if the plan meant censoring to shape the early sparsity.

**Merge gate.** The primary rule on the 12 later risks and differences of each gated cell, on the t
interval, is appropriate, and the same pattern as the variance study. The record's move to
`reporting` when `ships` is false is declared. The `harm_*` clauses, not the primary rule, carry
the relative "no harm" claim. One caveat: W4's later rows inherit finding 1's sparsity, so fix W4
before the primary rule's count is read.

verdict: changes needed
