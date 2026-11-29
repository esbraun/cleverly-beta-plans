# Paired remedy check for the S calibration departures (2026-11-29)

This follows `diagnosis-review.md`, at 875a173. No code was changed. Scripts and printed outputs
are in `rows/X5/scripts/diag1-review/`:

- `remedy.py` fits each draw and evaluates every remedy;
- `remedy_analyze.py` summarizes;
- `remedy_paired.py` gives the paired differences.

## What was compared

Every variant is computed on **one fit per draw**: the engine's own folds and initial nuisances
(`result.nuisance`). The four variants are therefore exactly paired.

- **tmle** is the shipped targeting step. The script's re-implementation agrees with the engine
  to 0.0 on every fit.
- **(a) `a_untIC`** is the TMLE estimate with the variance of the untargeted IC, D at the initial
  cross-fitted nuisances. This is what medoutcon reports ([C1] `R/estimators.R:998, 1025`, in
  `sources.md`).
- **(b) `wtd`** is a weighted fluctuation, with one tilt per block. Each tilt has an indicator
  column, and the magnitude of the clever covariate becomes a regression weight:

  | tilt | column | weight |
  | --- | --- | --- |
  | q | 1{A = a'} sign(Δu) | \|H_Z\| |
  | b | 1{A = a'} | H_Y^(k), read at that block's q̃ |
  | v | 1{A = a*} | 1/g(a* \| W) |

  - The solved scores are exactly the shipped ones. Their maximum |mean IC| is 1.7e-12 over every
    fit.
  - The IC is the EIF at the targeted nuisances, as in plan 2.3 step 10.
- **(c) `onestep`** is the untargeted plug-in plus the mean of the untargeted IC, with that IC:
  [1]'s estimator (11).

I did not add a CV-TMLE variant. The engine's pooled tilt over out-of-fold fits is already the
cross-fitted TMLE ([1] Theorem 3: "the cross-fitted form of Zheng and van der Laan (2011)").
Fitting the tilt on held-out folds would leave the same leverage within each fold, on fewer rows.

I did not add a coefficient-capped fluctuation either. medoutcon's |β| ≤ 2 rule ([C1]
`:848-854`) zeroes a tilt and leaves its score unsolved, so it gives up Theorem 3's premise.

## Results

### Law S, the review's fresh draws (`x5s-review-n2000`, 2,000 draws, n = 2000), `remedy_S.txt`

The cells are the SE ratio (bootstrap MC SE), the coverage (binomial MC SE), and bias / SD (MC SE
0.022).

**Oracle h and r**

| row | tmle | (a) untargeted-IC SE | (b) weighted | (c) one-step |
| --- | --- | --- | --- | --- |
| θ(1,0) | 0.972 (0.016), 0.927 (0.006), −0.000 | 1.010, 0.935, −0.000 | **1.016 (0.016), 0.950 (0.005), −0.026** | 1.016, 0.952, −0.028 |
| ide | 0.972, 0.931, +0.002 | 0.999, 0.940 | **1.003, 0.945, −0.019** | 1.004, 0.949, −0.021 |
| iie | 0.945 (0.016), 0.910 (0.006), −0.015 | 0.992, 0.926 | **0.993 (0.017), 0.948 (0.005), +0.015** | 0.991, 0.951, +0.017 |
| iie_rr | 0.947, 0.909, +0.006 | 0.995, 0.926 | **0.999, 0.950, +0.036** | 0.998, 0.952, +0.038 |

Paired (b) − tmle, oracle h and r:

| row | SE ratio | coverage |
| --- | --- | --- |
| θ(1,0) | +0.044 (0.006) | +0.023 (0.004) |
| ide | +0.032 | +0.014 |
| iie | +0.048 (0.008) | +0.038 (0.005) |

**Study learners**

| row | tmle | (b) weighted |
| --- | --- | --- |
| θ(1,0) | 1.025, 0.953 | 1.032, 0.958 |
| ide | 1.017, 0.952 | 1.020, 0.956 |
| iie | 1.011, 0.950 | 1.005, 0.953 |
| iie_rr | 1.015, 0.947 | 1.012, 0.955 |

Every |bias/SD| is ≤ 0.03. Paired coverage changes by +0.003 to +0.005.

### Law S, the calibration pilot's own draws (`x5s-calpilot`, replicates 0-1,449, study learners), `remedy_Spilot.txt`

| row | tmle | (a) | (b) weighted | (c) |
| --- | --- | --- | --- | --- |
| θ(1,0) | 0.983 (0.018), 0.933 (0.007) | 1.000, 0.939 | 0.989, 0.937 | 0.983, 0.938 |
| ide | 0.991, 0.948 | 1.003, 0.949 | 0.994, 0.951 | 0.990, 0.950 |
| iie | 0.991, 0.934 (0.006) | 1.012, 0.943 | 0.993, 0.939 | 0.985, 0.937 |
| iie_rr | 0.987, 0.929 (0.007) | 1.008, 0.941 | 0.990, 0.932 | 0.982, 0.931 |

On these draws no remedy moves the study arm much: the paired coverage change from (b) is
+0.003 to +0.004 (0.003 to 0.004). The study-learner coverage reads 0.934 on the pilot draws and
0.950 on the fresh draws, for the same estimator. That gap is about 2 MC SE. Pooled over the
6,000 study-learner draws, S iie covers about 0.94, with an SE ratio of 0.99 to 1.01.

### The other laws with the winner (b), study learners, 400 draws each, `remedy_others.txt` and `remedy_paired.txt`

| row | tmle | (b) weighted | paired SE-ratio change | paired coverage change |
| --- | --- | --- | --- | --- |
| S0 nie | 0.970, 0.932 | 0.950, 0.932 | −0.020 (0.003) | 0.000 |
| S0 nde | 0.960, 0.938 | 0.955, 0.935 | −0.005 | −0.003 |
| S0 θ(1,0) | 1.007, 0.955 | 0.999, 0.953 | −0.008 | −0.003 |
| Sv iie | 1.032, 0.955 | 0.987, 0.948 | −0.045 (0.005) | −0.008 (0.004) |
| Sv θ(1,0) | 1.031, 0.965 | 1.006, 0.963 | −0.025 | −0.003 |
| Sv ide | 0.993, 0.948 | 0.978, 0.945 | −0.016 | −0.003 |
| S_cont θ(1,0) | 1.018, 0.950 | 1.028, 0.963 | +0.010 | +0.013 (0.006) |
| S_cont ide / iie / ite | | | +0.011 / +0.006 / +0.001 | +0.003 to +0.005 |

- **Total effects do not move.** Every ite and nte row changes by at most 0.003.
- **On S0 and Sv, (b) pulls the SE ratio down.** That is the direction of their pilot
  over-estimates: S0 nie 1.053 → about 1.03, and Sv iie 1.052 → about 1.01. The 400-draw
  absolute readings are noisy (MC SE 0.035), so only the paired changes are informative. No
  coverage gets worse beyond its MC SE.

## Which remedy is theoretically justified, and the engine change

- **(b), the weighted fluctuation, is justified by [1] Theorem 3 as it stands.**
  - The supplement S4 proof uses two facts. The last fit solves the summed scores of
    (12)-(14). And the empirical-process term is controlled, given the training folds, over a
    finite-dimensional tilt class.
  - Both facts hold here. The scores are identical: every IC mean is ≤ 1.7e-12. The class is
    indexed by one coefficient per tilt per block, a fixed dimension, so plan 2.3 step 6's
    conditional argument carries over unchanged.
  - The remainder (plan 2.4) and its rate conditions are properties of D and of the nuisance
    limits, not of the submodel. Both the robustness table and the efficiency claim therefore
    stand.
  - There is precedent. medoutcon ([C1]) already moves the IPW 1/g' into case weights, and the
    package ships weighted fluctuations (`weighted-ltmle`).
  - What (b) changes is finite-sample. The leverage of a row in the b tilt goes from H_i²/ΣH² to
    H_i/ΣH. That removes the absorption of heavy-weight residuals found in the review.
- **(c), the one-step, is justified by [1] Theorem 2 and performs the same as (b).** But it is a
  different estimator, and it loses the substitution property: estimates are not confined to
  [0, 1]. The plan ships the TMLE.
- **(a), the untargeted-IC variance, is consistent under the same conditions, but it is only a
  partial fix.** Oracle S iie coverage goes from 0.910 only to 0.926. The estimate and its SE no
  longer co-move.

The engine change that (b) implies, in `src/cleverly/estimators/_mediation_targeting.py`
(`target_static`, `_Columns`, `_apply`):

1. Replace the pooled multi-column q and b tilts, which have one column H per block, by per-block
   single-column tilts with the indicator columns and weights above. Each block then has its own
   q̃_k and b̃_k.
   - Steps 3 and 4 keep the order q → b, run per block, with H_Y^(k) read at q̃_k.
   - Step 6 builds each fold's pseudo-outcome from that fold's initial models and block k's two
     pooled coefficients.
   - Step 7's v tilt becomes column 1{A = a*} with weight 1/g.
2. Plan 2.3 needs these updates:
   - Steps 3, 4 and 7 describe the new submodels.
   - Step 8's "one set of tilts" becomes per-block tilts. ide + iie = ite still holds exactly,
     because effects are block differences. The joint covariance still comes from the stacked ICs.
   - Step 9's rank-revealed basis is moot for single columns. The iie-null coincident-column case
     disappears.
   - Step 10 is unchanged.
3. Tests need these updates:
   - Re-point mutations M5, M6 and M8, and the fold-dependency test.
   - Re-run the exact-law pins, which do not move at the population fit.
   - Add a nonzero witness: the S oracle-h/r calibration reading, iie coverage at about 0.95, with
     the shipped submodel as a deliberate-mutation control reading about 0.91.
   - Re-pilot under a fresh declaration that records the change.

## What it does and does not settle

- **It fixes the estimator-level weakness.** With correct h and r, S's interventional intervals
  go from 0.91 to 0.93 coverage to 0.945 to 0.95. This matters more as n grows, because the
  study's spline approaches the truth (diagnosis-review section 2).
- **It does not by itself clear the study-learner S rows on the pilot's draws.** iie reads 0.939
  and θ(1,0) 0.937 after the change. Those rows stay at about 0.94 when pooled, and a fresh
  4,000-draw pilot may still flag them under the coverage-consistency rule.
- **Every remedy leaves that residual, so it is not the TMLE mechanism.** It is a ~0.01 coverage
  shortfall at an SE ratio of about 1. It fits the estimator's heavier-than-normal tails at
  n = 2000, where the kurtosis of the mean is about 3 + 2,751/2000. The new pilot should read it
  before anything else is concluded.
- **Sv and S0 may stay just above the SE band.** Their over-estimates shrink but may persist:
  about 1.03 on S0 nie.

CPU used: about 2.5 CPU-h. That is 1.6 for S at 2,000 draws × 2 arms, 0.3 for S0, Sv and S_cont,
and 0.6 for the pilot draws.
