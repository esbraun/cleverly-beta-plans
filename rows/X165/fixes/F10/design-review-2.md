# X165-F10 design re-review (Opus, medium), head c95b35c6

Verdict: NOT READY TO RUN. No blocker remains among B1-B3/M1-M5. Two new majors (S1 sizing, S2 power-failure
semantics) can make K = 5 fail for power reasons and send the plan to review; S3/S4 are cheap fixes. Fix S1-S4, then run.

Probes: /tmp/x165-f10-designreview2/{arith,bigfit,bigz,tune36}.py. Non-thick design tests: 20 passed.

## First-review findings
- B1 fixed: fit_arm records ci_lower/ci_upper/effective_df/interval_scale (decl 589-632); covered = shipped (run 196-209); Wald/t descriptive (decl 635-668).
- B2 fixed: A1V is a node-2 column for product/balanced (decl 396-424, LAWS 444-455). Probe, 9 fits at n=200k, glm_k1: mean z product -0.31, balanced +0.43, r04 ~0. That is |bias|/SD(n=2000) of 0.03-0.04 +- 0.033. Hidden-A1V mutation: z = -8.6 in one fit.
- B3 resolved by the rule change: se_gate returns True (decl 760); the pass probability is the coverage half only. The "can K=10 pass at all" pre-pilot was not done; the pilot will show it.
- M1 fixed: kept_rows admits every rep only if share >= 0.5 (decl 718-731). The lower_share gate in cell_passes can no longer fail, so it is harmless and redundant.
- M2 fixed: FAILURE_STATUSES, failure_shares (decl 805-829). See S4.
- M3 changed, not fixed: per-arm pooling replaced the max, but see S1.
- M4 fixed: fresh stream 2026120906, 3,000 kept (run confirm_boundary 487-518). Power: 1.00 at 0.92, 0.98 at 0.93. False reading at 0.95: 0.004.
- M5 fixed: smoke and the tree hash are in the key (run 104-110); the cleverly file and version are in run.json. Nit: untracked-file contents are not hashed, and library versions are not in the key.
- m1-m5, m7-m9 fixed or documented. m5 numbers check out (0.0514 at 2,800). m6: three units are now untuned (item 3).

## Majors
S1. Arm pooling hides between-cell heterogeneity, so it undersizes. The fallback is dead and non-monotone.
- Probe: per arm, one cell at 0.93 and 47 at 0.9525. Pooled 0.952 gives R = 2,400. True family pass at 2,400 is 0.0006.
- Per-cell pass at 2,800: 0.27 at true 0.93, 0.67 at 0.935, 0.94 at 0.94. The family product needs every cell in about [0.944, 0.962].
- First-review probes put shipped coverage at 0.93-0.935 in r04 [5,10) cells. So this is the likely regime, not a corner case.
- The pooled predictive SD is about 0.0016 against FALLBACK_SD 0.015. So the fallback can fire only through "no R <= cap", meaning the pilot shows an arm off target. It then sizes at 2,800 as if the coverage were 0.95. Pooled 0.935 gives 2,800, which is less than pooled 0.94 at 7,600.
- Fix:
  - (a) Pool per (arm, law), 8 cells x 400 (SD about 0.004), or use beta-binomial shrinkage of each cell toward its arm. Size on the product of per-cell predictive passes.
  - (b) When no R <= cap reaches 0.95 with the pilot precise, return to review ("diagnose a confirmed departure", guide 203-208) rather than fall back.
  - (c) Write the per-cell predictive family pass into sizing.json.
  - (d) Add a design test: the heterogeneous pilot above must not size at <= 2,800.

S2. A power failure moves K. A cell at true 0.93 lies inside the guide band but fails at 2,800 with chance 0.73, and chosen_floor then reads it as "K = 5 fails".
- Fix: tri-state the cell.
  - pass: interval inside the band.
  - fail: point estimate outside [0.92, 0.98], or interval wholly outside.
  - unresolved: otherwise. Top up an unresolved cell, declared in advance up to REPLICATE_CAP on the same stream (the multiplicity is stated), or return to review.
  - Never advance K on an unresolved cell.
- Plan-owner decision. State the per-cell pass-vs-true-coverage curve in the declaration either way.

S3. Thick-bias gate (item 5): weak and costly.
- The limit is 0.1 + 2.576/sqrt(80) = 0.39, not 0.1 as the docstring says. The original B2 bias was 0.43-0.53, which this gate catches only about 60-85% of the time. The mutation control runs at n = 8,000 and c = -3, not at the gate's own settings.
- Fix: per law, fit glm_k1 and spline_k2 only. Folds do not change the asymptotic bias of a learner class.
  - Use D = 2 draws at n = 100,000 (about 5 s per fit, about 2 CPU-min in total, limit about 0.36), or D = 4 at n = 200,000 (about 8 CPU-min, limit about 0.23).
  - Statistic: mean z times sqrt(2000/n), the bias in SD(n = 2000) units.
  - Run the mutation at the same n and D. It reads z of about -8.6 in a single fit at 200k.
  - Optionally move the 80-draw five-arm check into the pilot record, where bias_over_sd is already read per cell.

S4. The failure bound is decoupled from the floor.
- failures() gates every family band of every candidate (decl 827). So a [5,10) failure share over 1% sends the plan to review even when K = 6 is chosen. And a K = 5 can be chosen with coverage passing while the failure bound fails.
- Fix: gate failures only for bands >= the chosen K, and fold the failure share into cell_passes for [K, 2K) cells.

## Open items
1. The boundary exclusion of refusals is acceptable.
   - Separation refusals pick out the extreme-propensity draws, the likely misses. Dropping them biases boundary coverage up, which works against "below nominal". So a confirmed below-nominal reading is conservative.
   - It also matches what users get: the shipped path refuses these fits.
   - Asymmetry: spline_k* (unpenalized sklearn) does not refuse on separation; it returns extreme fits. So arms are not comparable at the boundary.
   - Report: the refusal share beside coverage per boundary cell, and for the confirming cell the bounds with refusals counted as misses and as hits.
2. The arithmetic is correct. Family pass at 0.95: 2,400 gives 0.937, 2,800 gives 0.990. at_target is 2,800, and the false pass at 0.925 is 0.051. But see S1: it assumes every cell sits at exactly 0.95.
3. If K = 6, the [3,6) screen lacks r04, complement and three_level at n = 500. Those are the laws most likely to under-cover (r04 [2.5,5) n = 500 read shipped 0.88). The boundary claim then rests on the other units.
   - Cause: discreteness. A minority count of 3 reads 2.98 < 3, and TUNE_LOWER_SHARE is 0.55.
   - Probe: three_level c=-4.0 gives mass 0.475 at share 0.516. r04 c=-4.8 gives mass 0.555 at share 0.42.
   - The admission already enforces 0.5, so fix tune_choice to maximize kept_per_draw(mass, share), the admission-adjusted yield, with no 0.55 constraint. Nothing then goes untuned.
4. Balanced is still the plan's law: about 4 k_eff rows at 50/50 (300 rows gives k_eff 75; 30k rows gives 7,505). Thick bias is about 0 (B2 above).
5. See S3.
6. Harmless: json writes a bare NaN, which Python reads. But it is lossy. Write the at-target family pass (0.990) and the per-cell predictive pass instead (S1c).
7. "Stop at first" is right for an existential claim. The false-confirm risk is per arm and per unit tried: up to 5 arms per unit, at 0.004 each, is about 0.02 per unit, and it adds over the units tried.
   - Fix: confirm only the lowest screened arm per unit, or Bonferroni boundary_holds over the confirmed cells (for example 0.99/m). State the bound.

## Minor
- Primary loop (run 572-583): an added boundary band's reps (for example [3,6) reps landing at 6-12) are credited into family cells. That can displace tail reps and change already-read family verdicts. It is deterministic and terminates, but it is path-dependent. Fix: do not credit boundary-generator reps into family bands, or document it.
- cell_passes' lower_share clause is vacuous under the M1 admission. Keep it as a guard, but the test's "off its shape" case cannot occur in real data.
