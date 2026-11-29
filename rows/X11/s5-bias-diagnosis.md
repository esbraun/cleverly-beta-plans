# S5 z0: where the inward bias of the necessity end comes from

Diagnosis only. No code changed on `claude/x11-n2-limits` (still 1600256) or `claude/x11-n2-study`.

## Verdict

- **The bias is a finite-sample, second-order effect that vanishes with n. It is not a method defect, and no code change is needed.**
- **The centre is unbiased.** On fresh seeds, the S5 z0 centre has (ψ̂ − θ_n)/se = −0.006 ± 0.023. The pilot's centre shift of about +0.05 SD does not reproduce, so it was sampling noise.
- **The scale part is real but small.** At the necessity strength it moves the lower end in by +0.048 SD and the upper end in by −0.052 SD at n = 2,000. Measured as the half-difference, that is about −0.05 SD, against the builder's −0.084.
- **The fold-norm scale ν̄̂ runs low by 0.62% at n = 2,000.** About 0.38 points of that is the Jensen bias of the square root, and about 0.24 points is the doubly robust remainder −‖α̂_v − α_v‖².
- **σ̂ runs high by 0.36%**, which partly offsets the ν̄̂ shortfall on the lower end.
- **Both scale biases are O(1/n).** In end-SD units they are O(n^{-1/2}): at n = 8,000, ν̄̂ is low by 0.16% (a factor of 3.9) and its part of the end bias halves.
- **The pilot's 0.129 is not reproduced.** The pilot measured 0.129 on the z0 lower end at necessity from 385 draws (SE about 0.05). The fresh estimate is 0.044 ± 0.023 from 1,880 accepted draws.

## Method

- **Harness:** the study's own S5 law, fit and truth harness from `/home/user/cleverly-tmle-n2s` at 03ddb5ad, with PYTHONPATH on its `src`, read-only:
  - `_learned_rule_ovb_limits_law.draw`, `fit`, `split_rules`, `parameter_truth`, `level_grid`, `bounds_at`;
  - `ov.sensitivity_elements`.
- **Fold scores:** rebuilt as in `level_fold_norm(masked=True)`. On every accepted draw the rebuilt scale reproduced the package's `nu_limit` to 2e-16.
- **Seeds:** outside every declared and pilot range (the probe used 777_004_000 onwards).
  - Sample seeds: 913_700_000 + i.
  - Fold seeds: 913_800_000 + i.
  - n = 2,000: i in 0..1999.
  - n = 8,000: i in 100000..100599.
- **Runs:** four processes; 2,000 draws at n = 2,000 (1,880 accepted, 120 refused as `fold_norm_precision`) and 600 draws at n = 8,000 (all accepted).
- **Scripts and raw records:** `/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/s5diag/` (`diag.py`, `analyse.py`, `analyse2.py`, `n2000_*.jsonl`, `n8000_*.jsonl`).
- **Standardized bias:** mean(err)/sd(err), as in `evidence.properties.standardized_bias`. The scale and centre parts below are divided by the same SD.
- **The ± values:** Monte Carlo standard errors. For per-fold means they are taken over draws.

## 1. Skew of the z0 fold scores

The fold scores are φ_v = 2/(ĝ q̂)(d_v) − 1{Z = z}1{A = d_v}/(ĝ q̂)², with V = 10 folds of 200 rows each.

| n | skewness, median | 5% | 95% | fold t, median | smallest fold t per draw, median |
| --- | --- | --- | --- | --- | --- |
| 2,000 | −2.24 | −3.28 | −1.70 | 5.80 | 3.55 |
| 8,000 | −2.17 | −2.48 | −1.90 | 11.91 | 9.56 |

The left skew is strong, as the −α² term predicts. The study's "median t 3.56" is the smallest fold t of each fit. The typical fold sits at t ≈ 6, where the expansion 1/(8t²) is accurate and the C6nu screen rarely binds.

## 2. The DR fold mean against the true norm

The quantity is mean over draws and folds of (â_v − ‖α_v‖²)/‖α_v‖². The true ‖α_v‖² is computed on the grid at each fold's realized rule, with the law's g and q.

| n | all draws | accepted |
| --- | --- | --- |
| 2,000 | −0.60% ± 0.13% | −0.47% ± 0.13% |
| 8,000 | −0.13% ± 0.11% | −0.13% ± 0.11% |

The DR fold mean is low by about 0.5% at n = 2,000. This is the remainder −‖α̂_v − α_v‖² of the Riesz identity, and it shrinks by about 4 when n is multiplied by 4, consistent with O(1/n) for a correctly specified logistic ĝ and q̂. On the root it is half that: about −0.24% of ν_v.

## 3. The square root over accepted fits against the true ν_v

| n | mean (√â_v − ν_v)/ν_v, accepted | mean of −s_v²/(8â_v²) | (ν̄̂ − ν̄_n)/ν̄_n |
| --- | --- | --- | --- |
| 2,000 | −0.62% ± 0.06% | −0.46% | −0.62% ± 0.06% |
| 8,000 | −0.16% ± 0.06% | −0.09% | −0.16% ± 0.06% |

At n = 2,000 the root's −0.62% splits into about −0.24% from the DR remainder (point 2) and about −0.38% from the curvature of the root. The curvature part is a little below the plug-in −s²/(8â²) = −0.46%, because the screen drops the low-t draws. Both parts shrink as 1/n.

The root-bias correction proposed earlier, √â + s²/(8â^{3/2}), would remove most of the 0.38 points. It would leave the remainder, which no plug-in removes without the mechanism's error. Its unconditional mean is infinite, and it is finite only under the C6nu floor. On the low-t folds that the screen selects, it overshoots: by +2% on the normal and left-skewed laws of the earlier simulation (`impl-n2/sim2.out`).

## 4. How the end's bias splits

The lower end at the necessity strength (S = 0.707) is ψ̂ − Sσ̂ν̄̂, against the target θ_n − Sσ₀ν̄_n. The upper end mirrors it. The values are in SDs of the end's error over accepted draws.

| n | end | total | centre ψ̂ − θ_n | σ̂ part | ν̄̂ part | cross |
| --- | --- | --- | --- | --- | --- | --- |
| 2,000 | lower | +0.044 ± 0.023 | −0.004 ± 0.019 | −0.056 ± 0.006 | +0.098 ± 0.010 | +0.004 |
| 2,000 | upper | −0.056 ± 0.023 | −0.004 ± 0.019 | +0.056 ± 0.006 | −0.098 ± 0.010 | −0.004 |
| 8,000 | lower | +0.035 ± 0.041 | +0.003 ± 0.034 | −0.021 ± 0.011 | +0.049 ± 0.018 | +0.002 |
| 8,000 | upper | −0.031 ± 0.041 | +0.003 ± 0.035 | +0.022 ± 0.012 | −0.051 ± 0.018 | −0.002 |

Compared with the builder's split:

- **Centre:** the builder read +0.05 SD and the fresh draws give −0.004 ± 0.019, so the pilot's centre shift was noise.
- **Scale:** the half-difference of the ends is −0.050 ± about 0.012 against the builder's −0.084. The pilot's scale estimate has an SE of about 0.026, so the two agree within about 1.4 SE.
- **ν̄ part:** it falls from 0.098 to 0.049 SD as n goes from 2,000 to 8,000. That is O(n^{-1/2}) in SD units: an O(1/n) relative error times an end distance that grows as √n.
- **Calibration strength (gated):** the bias is +0.016 and −0.026 at n = 2,000. Its scale part of ±0.021 is well inside the 0.25 SD bias margin.

One more observation: the 120 refused draws at n = 2,000 have a centre of +0.23 se. The refusal is mildly correlated with a high ψ̂. Because the pilot reads accepted draws only, this lowers the accepted centre by about 0.01 SD, which is negligible.

## Recommendation

1. **Change no code.** The scale is consistent and the bias is second order. Correcting it would trade a 0.05 SD inward bias at n = 2,000 for a heavy-tailed estimator that overshoots on the low-t folds the screen selects, and it would not touch the DR remainder.
2. **Keep S5's n and strengths.** Do not read the pilot's 0.129 as a defect signal. The fresh estimate is 0.044 ± 0.023, and the gated calibration bias is ±0.02.
3. **State a limitation** on the evidence page. Suggested sentence: "at S5's z = 0 the fold-norm scale runs low by about 0.6% at n = 2,000, from the curvature of the square root and the doubly robust remainder of each fold's norm, both O(1/n). This moves the necessity end about 0.05 SD toward the estimate at the necessity strength and 0.02 SD at the calibration strength, and halves by n = 8,000."
4. **If the design test needs a bound for this row**, set its expectation from this diagnosis: necessity-end bias 0.04 to 0.06 SD at n = 2,000, centre 0.
5. **The other scales** (σ̂, the majorant and ν²_sup) have full-sample t-ratios of 32 to 60 on the n = 400 fixtures, and their root bias is below 0.02%. They need nothing.
