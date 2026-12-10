# Study design review: X132 Part C design pilot (replicate, case-control, two-phase), at tmle 54590d5698

**Verdict: fix then run.** 1 blocker, 4 major, 4 minor, 2 nits.

The harness is sound: chunks, merge, seeds, the fallback loop and the stop gates all work. The
problem is what three of the seven groups can show. Run as declared, they would:

- **Two-phase:** measure a size near 0 for a reason the pilot cannot attribute.
- **Estimated prevalence:** never exercise the term that group exists to test.
- **Replicate floor-40 fallback:** repeat the default form exactly on two of the three designs.

What I read: the pilot module and its laws, the design unit test, the families pilot's gate
helpers (`_rate`, `_reference_gate`, `_family_gate`, the seed functions), `member()` and the
replicate, two-phase and case-control branches of `_weight_calibration.py`,
`_phase_two_design`, `assemble` (how the family is counted), `replicate_df`, and plan C
sections 2.6 and 5.2 with the P0-C reviews.

The probes are scripts in `scratchpad/probe/`. They ran on their own seeds, never on the
`x132-p0c-designs` stream.

## Probe results (pre-run estimates, not gate outcomes)

| group / form | R (keys) | rate at 0.0125 | rate at 0.05 | mean W/df | note |
| --- | --- | --- | --- | --- | --- |
| rep-jkn F (default = floor-40) | 2,500 | 0.012 / 0.011 | 0.053 / 0.051 | 1.72 (F mean 1.58) | at level |
| rep-boot F (default = floor-40) | 2,500 | **0.023 / 0.017** | 0.077 / 0.074 | 1.35 (F mean 1.22) | about 1.8x: expect the reference gate to fail |
| rep-brr F | 2,500 | 0.019 / 0.016 | 0.058 / 0.055 | 1.80 (F mean 1.78) | borderline at 1.5x |
| replicate bands, family-wise | 2,500 | | 0.048 / 0.053 / 0.051 | | at level |
| cc-unmatched bootstrap-t | 400 (800 members) | 0.013 | 0.060 | | plausible |
| cc-matched bootstrap-t | 400 (800) | 0.021 | 0.054 | | uncertain |
| cc sandwich (unmatched / estimated / matched) | 600 | 0.022 / 0.020 / 0.013 | 0.060 / 0.062 / 0.055 | 1.01-1.02 | expect a red on unmatched |
| **tp augmented, shipped fit** | 200 fits (400 members) | **0.000** | **0.000** | **0.46** | variance about 2x too large |
| tp, oracle propensity | 200 (400) | 0.000 | 0.000 | 0.51 | so the fitted score is not the cause |
| tp, oracle propensity, spline-by-Y `G_hat` | 150 (286) | 0.000 | 0.000 | 0.34 | a flexible `G_hat` makes it worse |

Expected decisions if the pilot ran today:

- **Replicate members: numbers only.** rep-boot fails the default form, and floor-40 is the same
  form on rep-boot.
- **Case-control: bootstrap-t probably ships.** The matched group is the risk.
- **Two-phase: numbers only,** because the size falls below 0.4 times the level.

## Findings

1. **[blocker] The two-phase reference is about twice conservative at the truth.** The pilot
   would record a size of 0, and nothing in the pilot can say why. The augmented statistic has
   mean W/df of 0.46 on the shipped fit and 0.51 with an oracle treatment learner. So the cause
   is not the estimated propensity.

   Per-group check, oracle score, 300 members, group 0:
   - realized variance of the augmented moment: about 4,300;
   - mean of `V_gg`: about 13,600, of which the sampling term is about 10,800.

   `V` roughly matches the variance of the *unaugmented* moment (about 15,000). With a spline
   `G_hat` (by `Y`) the ratio gets worse (mean W/df 0.34), not better. So "inconsistent `G_hat`
   makes it conservative" (plan 2.6) does not explain it either. The fitted, tilted `pi*` seems
   to remove sampling variance that the `(xe - G_hat)` sampling term still charges.

   Find and fix this before spending 10,000 fits. Otherwise the run only confirms "numbers
   only" for a form that may be one variance term away from passing. The fixed form needs a
   200-key smoke with mean W/df near 1. Also, the docstring's "correct learners" is untrue for
   `G_hat`: `LinearRegression` on `(W1, Y)` cannot fit a decile indicator times `e`. Name the
   regime the cell measures.

2. **[major] The estimated-prevalence term is never exercised.** On cc-estimated, the
   prevalence term `se^2 J J'` is a median 0.1% of the sandwich diagonal. Dropping it leaves
   every rate unchanged: mean W/df 1.015 against 1.013, and 0.020 at 0.0125 in both. So the
   cc-estimated group cannot tell a correct design from one that ignores the estimated
   prevalence. It would back a claim about that term that it never tested. Fix: shrink the
   outside sample until the term matters (about 200 to 500), or strengthen the A-Y association.
   Add a mutation control that refits a few hundred keys with `prevalence_se=0` and must move
   the rate measurably.

3. **[major] The floor-40 fallback repeats the default on two designs.** The grouping starts
   from 10 bins. At these sample sizes, every bin clears an expected count of 40, so on rep-jkn
   (n about 2,400) and rep-boot (n about 3,600) both forms give G = 10 with identical p-values.
   The merge to `nu - 10` binds only on BRR. The default's likely failure on rep-boot therefore
   carries straight through to floor-40, and the fallback order tests nothing.

   The plan presumably meant a form with fewer groups relative to `nu`. Decide what "floor 40"
   should mean: for example, cap G at a smaller share of `nu` (G at most `nu/3`), or merge to
   `nu - 20`. Then check in a smoke that the variant differs from the default on every design.
   Also, no switch in `src/` ships `replicate_f_floor_40`. The decision label has nothing to set.

4. **[major] The two-phase family-wise gate does not read the family.** `reading.family_size`
   is 5: three slopes plus the two members. The record holds only the two members, and
   `_any_below` tests them at 0.05/5. The counted rate's nominal is about 0.02, not 0.05, so the
   0.075 ceiling passes members inflated by about 3.5x. Record the slope p-values and gate the
   whole family, or gate the members at their own share (`1.5 x 0.05 x 2/5`), as the plan's
   band-kinds rule does.

5. **[major] The replicate law barely separates the design variance from the null form.** The
   PSU effect (`U_SD = 0.5`) gives a design effect of about 1.3. The null-form variance with the
   F reference rejects at 0.010 / 0.055 / 0.018 at 0.05 on jkn / boot / brr. So on rep-boot a
   design variance broken to the null form would *pass*, and on the other two it fails only
   through the lower bound. Raise `U_SD` (about 1.0, for a design effect of 2 or more) or make
   cluster sizes per group larger. Add a mutation control: the null-form variance, run on a few
   hundred keys per design, must fail.

6. **[minor] The matched design is a weak witness that the weights are used.** With unit
   weights, cc-matched gives mean W/df 1.10 (0.025 at 0.0125). Unmatched gives 3.8. A wrong
   matched weight of modest size would pass. Use 1:1 matching or a stronger A-Y effect if the
   matched weights are part of the claim. The unmatched groups exercise the weights well: 0.79
   at 0.0125 unweighted.

7. **[minor] The chance of a false fallback when every form is right is not stated.** Each
   design has about 6 reference gates at 0.997, which gives a pass probability of about 0.98 per
   design and about 0.95 for all three. State it in the brief. With `R = 10,000`, rep-brr at
   about 1.4x (probe 0.016-0.019) is a coin flip on the 1.5x ceiling. Record that as an expected
   borderline result, not a surprise.

8. **[minor] The case-control bands use the sandwich only.** If the bootstrap-t ships for the
   members, the bands still run on the sandwich variance, which over-rejects on unmatched
   members (finding 2's table). The band gate measures that variance, so this is consistent. The
   decision text should say "sandwich bands" explicitly.

9. **[minor] The unit tests cover only the replicate path.** The planted tests exercise only the
   replicate fallback. Add planted case-control (bootstrap fails, so the sandwich ships) and
   two-phase (fails, so numbers only) tests, and a test that the tp family-wise gate reads the
   whole family (finding 4). `test_one_record...` skips cc-unmatched, cc-estimated and tp.

10. **[nit]** The `tested` stop gate for a fallback form is written only when the form before it
    fails. That is fine, but the summary then has no record that the fallback was tested when
    the default ships. Consider always computing it.

11. **[nit]** Bands: `not_psd` and `not_finite` are stored but not summarized. Record their
    spread, as the omissions are.

## Checked and fine

- **Nulls.**
  - The replicate score integrates `u` out exactly by Gauss-Hermite. `u` is independent of
    `(W, Z, c)`, and the weights are functions of `(W1, c)`, so the group moments have
    conditional mean zero.
  - The case-control weights recover the population: unmatched exactly, and matched through
    `(1 - q_m)/(3 q_m)` with cases drawn from `P(W1 | Y = 1)`. The score passed is the
    population `P(A | W)`.
  - The two-phase sampling model is correctly specified on `(W1, Y)`.
- **Sample sizes.** Case-control has 2,000 rows (1,000 + 1,000, or 500 sets x 4), the two-phase
  cohort has 4,000 rows, and the replicate `n` is about 1,300-3,600.
- **Bootstrap discreteness.** B = 2,000, giving an exact size of 25/2001 = 0.01249 at 0.0125.
- **Design df.** `nu` is read as declared (30 / 60 / 16), and the stop gate checks members and
  bands.
- **Seeds.** The `x132-p0c-designs` streams are distinct from the families pilot's `x132-p0c`,
  and `sample_seed` and `fit_seed` are separate digests.
- **`summarize()` fallback.** It reads every group of a design before a form ships, and the
  last form falls to `numbers_only`.
- **Runtime.** Replicate keys take about 0.05 s, case-control about 0.4 s and tp about 0.7 s,
  so the whole pilot is about 6 CPU-hours.
