# SE ratio of the learned-rule limit ends: where the pilot's shortfall comes from

This is a diagnosis only. No code, threshold or study module changed on `claude/x11-n2-study` (head 4c98bc98).

## Verdict

- **The limit's own terms add no measurable shortfall.** On the same draws, each end's SE ratio equals the point estimate's SE ratio to within about ±0.01. Averaged over the eight learned-rule calibration ends of S1, S6 and S7, end minus point is +0.000.
- **Every component of the scale is calibrated or slightly conservative.** The terms are the learned-rule variance rule, the ν̄ curve and the σ² curve.
- **Wherever the pilot's shortfall sits, it is in the SE ratio of the point estimate θ̂ itself, which every row of a fit shares.** It is not in the limit machinery.
- **The point-estimate SE ratio on this law at n = 2,000 is near 1 elsewhere.** The fresh draws give 1.014 at S1, 0.992 at S7, and 1.053, 0.965 and 1.001 for S6's three parameters. learned-rule-cvtmle reads 0.997 on 6,000 draws.
- **The pilot's 0.965 to 0.973 readings are within Monte Carlo noise of that value.** At 1,600 draws each row has an SE of about 0.018.
- **Recommendation: no method fix, no stated limitation for the SE ratio, and no design change.**

## Pilot setup against learned-rule-cvtmle

| | pilot S1 (`_learned_rule_ovb_limits_law.fit` → `learned_rule_cvtmle` base `fit`) | learned-rule-cvtmle |
| --- | --- | --- |
| n | `law.N = 2_000` | `PRIMARY_N = 2_000` |
| folds | `base.N_FOLDS = 10` | `n_folds = 10` |
| evaluation | `cv_evaluation=True`, `targeting_scheme="pooled"` | same fit function |

S1 is the same fit, at the same n and the same V. S6 and S7 use the same law (`non_exceptional`), n and V.

## Method

- **Harness:** the study's own harness from `/home/user/cleverly-tmle-n2s` at 4c98bc98, read-only: `law.draw`, `fit`, `split_rules`, `parameter_truth`, `bounds_at`, `end_reading`, `end_variance` and `ov.sensitivity_elements`.
- **Agreement check:** on every draw the rebuilt end SE matched the package's to 1e-12. `end_reading` also checks the reported limit.
- **Seeds:** `stream_seed(STUDY, "se_ratio_diagnosis", scenario, r)`, with fold seeds from `"se_ratio_diagnosis_fold"`.
  - The S1 draws r = 0..599 and the S6 and S7 draws r = 0..399 miss every seed in `learned_rule_run.declared_sample_seeds()`, the pilot's sample and fold seeds for r < 4,000 in every cell, `_other_pilot_and_smoke_seeds()`, and the probe ranges 777_004_000+ and 781_004_000+.
  - One collision exists further up the stream: S7's fold seed at r = 803 equals a declared seed. It was not used.
- **Runs:** 600 S1 fits, then 400 S6 and 400 S7 fits as a contrast, all at n = 2,000 with 4 processes and one thread per library. A fit takes about 0.4 s. No limit refused on these draws.
- **SE ratio:** mean SE over the SD of the error against the per-draw target, as the pilot defines it. The ± values are bootstrap SEs over draws. A difference between two rows is bootstrapped on the same draws.
- **Scripts and raw records:** `/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/sediag/`. The files are `sediag.py`, `sediag6.py`, `analyse.py`, `analyse6.py`, `s1_0.json`, `s6_0.json` and `s7_0.json`.

## 1. S1: the point estimate, each end, and each end without its bias curve (600 draws)

The end is ψ̂ ± S·σ̂ν̄̂. Its curve is IC + side·S·(ν̄̂ψ_σ²/(2σ̂) + σ̂c_ν̄). Its target is θ_n ± Sσ₀ν̄_n.

| quantity | SE ratio | notes |
| --- | --- | --- |
| point θ̂ (the estimate's own SE) | 1.014 ± 0.029 | SD of the error 0.01472; mean SE 0.01492; bias −0.025 SD |
| calibration lower (S = 0.274) | 1.008 ± 0.029 | end minus point −0.005 ± 0.006 |
| calibration upper | 1.020 ± 0.029 | end minus point +0.007 ± 0.006 |
| necessity lower (S = 0.707) | 1.003 ± 0.028 | end minus point −0.011 ± 0.013 |
| necessity upper | 1.032 ± 0.028 | end minus point +0.018 ± 0.016 |

The next rows strip the end's bias-curve terms in two ways.

- **"Bias-curve terms removed" (the point SE against the end's error).** At the calibration strength the end's SD is 0.01531 (lower) and 0.01447 (upper), against 0.01472 for the point. The end's SE moves in step: 0.01544 and 0.01477 against 0.01492. Removing the bias curve therefore changes the numerator and the denominator alike, and leaves the ratio where the point's is.
- **The scale alone, b̂ = σ̂ν̄̂ against σ₀ν̄_n.** Its SE ratio is 1.028 and its bias is +0.055 SD.
  - The σ² curve against the error of σ̂²: 0.981.
  - The ν̄ curve against the error of ν̄̂ − ν̄_n: 1.040.
  - The ν̄ curve already carries the draw-to-draw variation of the target. ν̄_n has SD 0.0064 across draws, and ν̄̂ − ν̄_n has SD 0.0144, against ν̄̂'s 0.0158.
- **Covariance of θ̂ and b̂.** The curve's cross-moment is −1.85e-5. The empirical covariance is −2.29e-5 ± about 0.5e-5, which is within one SE. The correlations are −0.15 (curve) and −0.19 (empirical). Its split:
  - σ part: curve −1.92e-5, empirical −2.22e-5.
  - ν̄ part: curve +0.07e-5, empirical −0.07e-5.
- **The variance rule.** For each end's curve, three rules give the same SE:
  - the package's fold rule (`cross_validated_variance` of the fold curve);
  - the centred row rule (`influence_variance`);
  - the fold rule on curves centred within each fold.

  The three SE ratios agree within 0.003. For example, the calibration upper end reads 1.020, 1.021 and 1.018. The fold means of ψ_σ² (centred over the whole sample) and of the ν̄ curve (centred within folds) are too small to matter.

The candidates the coordinator named are therefore all excluded on S1:

- **The learned-rule variance rule PR 2 adopted for limits.** It equals `influence_variance` within 0.03% of the SE.
- **The ν̄ curve.** It is 4% conservative.
- **The σ² curve.** It is 2% low, but it carries about a quarter of the bias-curve variance and a 0.274-scaled share of the end's. That is far too little to move the end's ratio by more than about 0.001.

## 2. S6 and S7 contrast (400 draws each): end minus point on the same draws

| row | point SE ratio | lower end | upper end | end − point (lower, upper) |
| --- | --- | --- | --- | --- |
| S6 value (learned) | 1.053 ± 0.034 | 1.067 | 1.039 | +0.014 ± 0.008, −0.014 ± 0.009 |
| S6 natural (learned) | 0.965 ± 0.033 | 0.990 | 0.958 | +0.025 ± 0.014, −0.008 ± 0.013 |
| S6 static0 | 1.001 ± 0.036 | 1.004 | 0.999 | +0.003 ± 0.007, −0.002 ± 0.007 |
| S7 optimal (lower: fold-norm, upper: exact known) | 0.992 ± 0.035 | 0.983 | 0.984 | −0.009 ± 0.007, −0.007 ± 0.007 |

- **The ends follow their point estimate here too.** On these draws the learned-rule rows that read low are low because their point estimate reads low (S6 natural). S6 value reads 1.05 for the same reason.
- **The contrast between learned and known-regime rows is noise at this resolution.** S6's parameters share draws, but their errors correlate only 0.5 to 0.76. On the same draws, value − static0 is +0.052 ± 0.043, and natural − static0 is −0.036 ± 0.032. Scaled to 1,600 draws these SEs are about 0.022 and 0.016. The pilot's −0.026 and −0.025 are 1.2 and 1.6 SE.
- **The premise that known-regime rows use `influence_variance` does not hold in the measured numbers.** S6 static0's reported point SE equals the fold rule's to every digit. Its end SE reproduces the package's limit under `end_variance`'s fold rule, and the centred rule differs from it by 0.03%. Even if a row did read the other rule, the rule could not explain a 3.5% difference.

## 3. Is the pilot's shortfall real?

- **One pilot row has SE ≈ c/√R ≈ 0.71/40 ≈ 0.018 at 1,600 draws.**
- **The flagged rows sit 1.5 to 2.0 SE below 1:** S1 upper 0.973, S6 0.965 to 0.968, S7 0.965 and 0.974.
- **The scenarios draw on separate streams, so they are independent.** The ends of one fit are not: the S1 lower and upper errors share θ̂ and correlate highly.
  - Averaged per scenario, the learned-rule rows read S1 0.983, S2 0.985, S6 0.967 and S7 0.969.
  - Their mean, 0.976 ± about 0.009, is about 2.6 SE below 1.
- **That mean is the point estimate's ratio, not the limit's, by sections 1 and 2.** It should be weighed against the other point readings on this law at n = 2,000:
  - learned-rule-cvtmle: 0.997 ± about 0.009 on 6,000 draws;
  - the optimal-value study: 0.988 on 1,600 draws;
  - these fresh draws: about 1.004 ± 0.020, averaged over S1, S6 and S7.
- **The pooled evidence puts the point estimate's ratio near 0.99, with no 3.5% shortfall.** The pilot's learned-rule block is the low tail of that spread.
- **One pilot pattern does not reproduce.** In the pilot, S1's upper end reads 0.020 below its lower end (0.973 against 0.993), which is about 2.8 times its same-draw SE of 0.007. On the fresh draws the sign is reversed: upper − lower is +0.012 ± 0.012.
  - A real error in the θ̂–b̂ cross-moment would push the two ends apart with a fixed sign.
  - The fresh cross-moment is within one SE of the empirical covariance.
  - So this is a noise excursion, not a component defect.

## Recommendation

1. **Method fix: none.** None of the three locations named in the request carries a shortfall: the limit variance rule, the ν̄ curve and the σ² curve. The end SE ratio is the point SE ratio plus a term that averages zero.
2. **Stated limitation: none for the SE ratio.** The one finite-sample statement this round needs is S5's (see `s5-bias-diagnosis.md`). If the evidence page should mention the SE ratio at all, one sentence covers it: the limit ends' SE ratio follows the bounded estimate's own, because the scale's curve adds less than 1% to the end's SE ratio at n = 2,000.
3. **Design change: none.**
   - The pilot ladder already did its job. At 1,600 draws the family calibration factor is 0.9788.
   - The declared run reads 4,000 draws per cell, and its 99% interval and red-cell reading for the SE-ratio band are unchanged.
   - If the declared run's learned-rule rows again read low as a block, the red-cell reading applies as declared. Its diagnosis should first read the point estimate's own SE ratio on the same draws, as here.
4. **Optional, cheap confirmation before the final pilot.** Refit the pilot's own S1, S6 and S7 draws (stream `"se_ratio_pilot"`, r < 1,600) and read the point estimate's SE ratio on them.
   - It costs about 0.4 s a fit, about 8 minutes for the three cells on 4 cores.
   - If those draws' point ratio is near 0.97, the pilot's shortfall belongs to the draws, not to the limits.
   - I did not run it, to stay within the few hundred fits asked for.
5. **The one study change before the final pilot.** This diagnosis leads to no change, so the only change is S5's. The S5 limitation sentence is now on the evidence page, after the S5 refusal paragraph (commit f80181a5 on `claude/x11-n2-study`, pushed; docs build with `-W`, prose and link tests pass). The S5 pilot extension to 1,600 fresh draws is the runner's step.

## What the design test still says

On f80181a5 (4c98bc98 plus the S5 evidence-page sentence), `tests/unit/test_learned_rule_ovb_limits_design.py` fails 3 of 71 tests. All 3 read the committed pilot CSV.

- **`test_no_gated_row_is_flagged_at_its_pilot_se_ratio`** flags six rows:
  - S1 value_upper 0.9732;
  - S6 natural 0.9681 and 0.9671;
  - S6 value 0.9652 and 0.9682;
  - S7 optimal_upper 0.9648.
- **`test_the_gated_family_reaches_the_target_at_the_pilots_spreads`** fails on S5's necessity power of 0.8267. The SE-ratio part of the product, 0.9788, passes.
- **`test_each_necessity_positive_is_equivalent_with_power_at_its_pilot_bias`** fails on S5 z0_lower_level_mask, with power 0.827 at bias 0.194.

The S5 failures are the other diagnosis's subject. Under that diagnosis's plan they clear when the S5 pilot reaches 1,600 draws.

The SE-ratio flag is the ladder's own rule (plan 5.3, step 3): a plug-in pass probability below 0.90 at the pilot's SE ratio.

- **Where the rule cuts.** With c ≈ 0.71 at R = 4,000, a row passes that rule only at a pilot ratio of about 0.973 or more.
- **No departure is confirmed.** At 1,600 draws each flagged row's 99% interval, about ±0.046, contains 1. This diagnosis finds no defect, which by step 3 lets the declaration proceed.
- **The rule still reads the committed pilot means**, so the test keeps flagging those rows. There are two ways to clear it, and the choice is the coordinator's:
  1. **Extend again.** Add one more 400-draw block for the six flagged rows (S1, S6 and S7, r = 1,600..1,999 on `"se_ratio_pilot"`), as step 3's block size allows. If the true ratio is near 0.99, the 2,000-draw readings move only to about 0.97 to 0.975, so this may not clear S6 and S7.
  2. **Record this diagnosis as the step-3 reading.** Make the design test accept a flagged row that carries a recorded no-defect diagnosis and whose 99% pilot interval contains 1, which is the case step 3 already describes. This changes a test, not a threshold.

  I recommend option 2. The flag measures the noise of the pilot's point estimate, which a declared run of 4,000 draws re-reads in any case.

## The check on the pilot's own draws

On the coordinator's approval, I refitted the declared pilot draws of S1, S6 and S7: `pilot.sample_seed` and `pilot.fold_seed`, r = 0..1,599, 4 processes, about 7 minutes in all. The refits reproduce every pilot end ratio to four places, and none refused. Scripts and records are `pilotrefit.py`, `pilot_S1.json`, `pilot_S6.json` and `pilot_S7.json` in the scratch directory above.

The ± values are bootstrap SEs over the 1,600 draws. End minus point is bootstrapped on the same draws.

| row | point SE ratio, same draws | end SE ratio (pilot) | end − point |
| --- | --- | --- | --- |
| S1 value_lower | 0.983 ± 0.017 | 0.9931 | +0.010 ± 0.004 |
| S1 value_upper | 0.983 | 0.9732 | −0.010 ± 0.004 |
| S6 value_lower | 0.966 ± 0.017 | 0.9652 | −0.001 ± 0.004 |
| S6 value_upper | 0.966 | 0.9682 | +0.003 ± 0.004 |
| S6 natural_lower | 0.964 ± 0.018 | 0.9681 | +0.004 ± 0.007 |
| S6 natural_upper | 0.964 | 0.9671 | +0.003 ± 0.006 |
| S6 static0_lower | 0.993 ± 0.018 | 0.9925 | −0.000 ± 0.004 |
| S6 static0_upper | 0.993 | 0.9930 | +0.000 ± 0.004 |
| S7 optimal_lower | 0.974 ± 0.016 | 0.9735 | −0.000 ± 0.004 |
| S7 optimal_upper | 0.974 | 0.9648 | −0.009 ± 0.003 |

- **The check confirms the diagnosis.** Each low end ratio sits on a low point ratio on the same draws. The S6 rows read 0.964 to 0.966 at the point estimate, and static0 reads 0.993 there too. Each end follows its point estimate to within 0.01.
- **S1's ±0.010 split between lower and upper** is the θ̂–scale cross-moment. On the fresh draws its sign was reversed (−0.005 and +0.007), so no consistent sign appears.
- **S7's upper end reads below its point on both samples:** −0.009 ± 0.003 here and −0.007 ± 0.007 fresh. That is a real but small effect, under 1%, on the exact-known scale's curve. It is not the 3.5% in question, and it is inside the 0.01 that the diagnosis allows.

## The record

Ladder step 3 lets a flagged row proceed on a recorded no-defect diagnosis while its 99% pilot interval contains 1. Every flagged row's 99% pilot interval contains 1. This is the record of the six flagged rows:

| row | pilot draws | pilot SE ratio | point SE ratio, same draws | 99% pilot interval |
| --- | --- | --- | --- | --- |
| S1 value_upper | 1,600 | 0.9732 | 0.9830 | contains 1 |
| S6 natural_lower | 1,600 | 0.9681 | 0.9643 | contains 1 |
| S6 natural_upper | 1,600 | 0.9671 | 0.9643 | contains 1 |
| S6 value_lower | 1,600 | 0.9652 | 0.9657 | contains 1 |
| S6 value_upper | 1,600 | 0.9682 | 0.9657 | contains 1 |
| S7 optimal_upper | 1,600 | 0.9648 | 0.9737 | contains 1 |

The verdict for all six is no defect: the shortfall is the pilot point estimate's Monte Carlo low tail.

The test copy is `SE_RATIO_DIAGNOSES` in `tests/unit/test_learned_rule_ovb_limits_design.py`. A record excuses a row only under three conditions:
- its pilot draw count and SE ratio, to four places, match the reading diagnosed here;
- its 99% interval, ratio ± 2.576·c/√draws with the row's `spread_constant`, contains 1;
- a new pilot reading of the row, at another count or another ratio, has not replaced it.

## S5 z0_lower: the same check at the intermediate level

After the S5 extension (d26281ff), one row stays flagged: S5 z0_lower, at 0.9697 over 1,515 reported draws (1,600 drawn, 85 refused as `fold_norm_precision`). z0_upper reads 0.9784, and the z1 rows read 0.99 to 1.02. S5 is a different law, with intermediate density as low as 0.045 at z = 0, so the S1 finding was not assumed to carry over.

**The run.** I refitted the declared S5 pilot seeds (`pilot.sample_seed` and `pilot.fold_seed`, r = 0..1,599) with 4 processes in 9 minutes. The refits reproduce the pilot exactly: 85 refused at z0, 5 at z1, and end ratios of 0.9697 and 0.9784 at z0. The script and records are `pilotrefit5.py`, `analyse5.py` and `pilot_S5.json` in the scratch directory above.

The ± values are bootstrap SEs over draws. "End − point" compares the end with the point estimate on the same reported draws.

| level | point SE ratio, reported draws | point SE ratio, all 1,600 draws | lower end | upper end | end − point (lower, upper) |
| --- | --- | --- | --- | --- | --- |
| z0 | 0.9708 ± 0.016 | 0.9698 ± 0.016 | 0.9697 | 0.9784 | −0.001 ± 0.004, +0.008 ± 0.005 |
| z1 | 0.9964 ± 0.018 | 0.9969 ± 0.018 | 0.9910 | 1.0046 | −0.005 ± 0.004, +0.008 ± 0.005 |

**Findings**

- **The low end ratio sits on a low point ratio.** At z0 the point estimate reads 0.971 on the same 1,515 draws, and the lower end follows it to within 0.001.
- **The variance rule is not the cause.** The reported point SE equals the fold rule's, and the centred row rule gives 0.9711.
- **The refusal screen does not cause the low reading.** The point ratio is 0.970 over all 1,600 draws, the same as over the reported ones. The refused draws carry larger SEs (0.0272 against 0.0255) and a centre 0.20 SE high, but there are too few of them to move the ratio.
- **The low point ratio is not reproduced on fresh draws.** The S5 bias diagnosis's fresh draws (seeds 913_700_000+, same harness, `s5diag/n2000_*.jsonl`) give a z0 point SE ratio of 1.0002 ± 0.016 on 1,880 reported draws, and 0.992 on all 2,000.
  - Against the pilot's 0.971 ± 0.016, the difference is about 1.3 SE.
  - The pooled reading is about 0.985, so the pilot's 0.97 is its Monte Carlo low tail.
- **n = 8,000 says little about this question.** The 600 draws there give 0.972 ± 0.029, too noisy to separate a real shortfall from noise.
- **The 99% pilot interval contains 1.** It is 0.9697 ± 2.576 · 0.6619/√1,515 = [0.926, 1.013].

**Record.**

| row | pilot draws | pilot SE ratio | point SE ratio, same draws | 99% pilot interval | verdict |
| --- | --- | --- | --- | --- | --- |
| S5 z0_lower | 1,515 (reported, of 1,600) | 0.9697 | 0.9708 | [0.926, 1.013], contains 1 | no defect: the point estimate's Monte Carlo low tail, which the limit follows |

The record is added to `SE_RATIO_DIAGNOSES`. With it, all 73 design tests pass.
