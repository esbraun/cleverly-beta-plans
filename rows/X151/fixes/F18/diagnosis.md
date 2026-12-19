# X151-F18 diagnosis (development probes, 2026-12-17)

**Finding.** In the registered sparse-arm-support run, supported ATE and EY1 intervals on the
scale cells (n = 8,000) cover 0.913-0.919. Their SE ratio is 0.85-0.89, and there is no bias
(|bias|/SD < 0.01). By c_lab band, coverage is 0.87-0.89 at [20, 30), 0.91-0.93 at [30, 40) and
0.93-0.98 at 40 and above. On `L0.02_id` at n = 2,000, coverage is 0.952 at c_lab [20, 30).

## p01: an n ladder at a fixed sparse count (`probes/p01_n_ladder.py`, `.txt`)

The probe uses the mix law with 30% high clusters (propensity 0.9). The low propensity is scaled
so the low region expects about 36 treated rows at every n. Fits are unclustered and
cross-fitted with D2's learners, using 1,500 replicates per rung.

| n | supported | EY1 coverage | EY1 SE/SD | ATE coverage | ATE SE/SD | median c_lab |
| --- | --- | --- | --- | --- | --- | --- |
| 2,000 | 1,486 | 0.950 | 0.990 | 0.946 | 0.987 | 29.8 |
| 4,000 | 1,497 | 0.929 | 0.933 | 0.934 | 0.937 | 31.9 |
| 8,000 | 1,499 | 0.903 | 0.855 | 0.907 | 0.858 | 34.0 |

Median c_lab stays between 30 and 34 across the ladder, yet the SE falls short by more as n
grows. So the count alone does not price the shortfall.

## p02: estimated against known treatment mechanism (`probes/p02_known_g.py`, `.txt`)

Same laws, 1,500 replicates per arm. The "known" arm passes the true propensity as
`treatment_probabilities=`.

| n | g | EY1 coverage | EY1 SE/SD | ATE coverage | ATE SE/SD |
| --- | --- | --- | --- | --- | --- |
| 2,000 | estimated | 0.947 | 0.986 | 0.949 | 1.000 |
| 2,000 | known | 0.954 | 1.031 | 0.955 | 1.044 |
| 8,000 | estimated | 0.911 | 0.866 | 0.918 | 0.875 |
| 8,000 | known | 0.940 | 1.006 | 0.948 | 1.012 |

With the known mechanism the SE ratio is restored, so the missing variance comes from estimating
g.

## Reading

The low-propensity region holds a fixed number of treated rows (about 36), so the fitted
propensity there does not converge as n grows. Its relative error stays near 1/√36.

The influence-curve variance treats g as known. When the outcome regression is not exact (D2's
learner is an L2-penalized logistic regression), the g-estimation error times the Q residual is
not second order in that region. It adds variance that the IC misses.

At n = 2,000 the well-supported part of the sample carries enough of the total variance to
dilute this term. At n = 8,000 the sparse region dominates the total variance, and the missing
term shows.

The leverage count c_lab measures how concentrated the variance share is. It does not measure
how many rows inform the propensity in the region that carries that share. So the floor of 20
cannot price this term.

## Open for the fix plan (Opus plan, then review)

- **Candidate label rule.** Count the treated rows that inform g where the IC weight concentrates
  (a propensity-side count), as well as c_lab.
- **Candidate variance term.** Add a g-estimation term, as in Benkeser et al. 2017 and van der
  Laan 2014 DR inference, which is already in the library's DR-TMLE.
- **Candidate scope.** State the support row's limit by n and the share of variance in the
  sparse region.
- **Checks still needed.**
  - Whether the default learner and the clustered fit behave the same way (the scale cells say
    yes for the clustered fit).
  - A Q-correct control: with an exact Q, the term should vanish.

## p03: which part of the propensity fit (`probes/p03_g_learner.py`, `.txt`)

Setup: the scale law at n = 8,000, 1,200 replicates per arm, run at cleverly-tmle main b5ae2ea0.

| g learner | fit | EY1 coverage | EY1 SE/SD | ATE coverage | ATE SE/SD | SD (EY1) |
| --- | --- | --- | --- | --- | --- | --- |
| D2's (penalized logistic on W0-W5 and v) | cross-fitted | 0.932 | 0.908 | 0.927 | 0.897 | 0.0528 |
| unpenalized logistic on v alone | cross-fitted | 0.955 | 1.021 | 0.953 | 1.004 | 0.0526 |
| D2's | in sample | 0.919 | 0.852 | 0.907 | 0.844 | 0.0524 |
| v alone | in sample | 0.949 | 0.974 | 0.944 | 0.960 | 0.0519 |

The spread of the estimates is the same in every arm: SD 0.052-0.053. What moves is the
estimated SE. With the six covariates that don't affect treatment in the propensity model, the
IC variance estimate falls about 10% short when cross-fitted, and about 15% short in sample.
With the correct two-parameter g it is right.

So the shortfall is in the **variance estimate**, not the estimator. The low-propensity region
has about 32 training treated rows per fold, and the propensity fit spends degrees of freedom
on noise covariates there. Those noise fits shrink the IC weights of the treated sparse rows.
The leverage count c_lab is computed from the same fitted g, so it cannot see this.

The registered scale cells read SE/SD 0.85-0.89 with the same learner. That is in line with this
arm, and the gap grows with n because the sparse region's share of the variance grows (p01).

The next step is a fix plan. Options:
- a correction that prices the propensity model's dimension in the region carrying the IC
  weight (an effective-parameter or leverage term on the g fit, analogous to the outcome-side
  leverage correction);
- a label rule that reads the g fit's local dimension against the sparse count;
- a documented limit by learner class.

A Q-exact control and a default-learner arm come before the plan's study.

## P04 (2026-12-19): the mechanism probe

P04 (`probes/p04_mechanism.py`, readings in `probes/p04_out/`, interpretation in the plan's
step 1 "Outcome") ran nine arms on shared draws at n = 8,000. The reported SE falls short by the
amount the propensity's balance in the sparse region predicts, on every arm, to within 0.01.
The estimator does not read the fitted propensity whenever the outcome model is correct there,
including a rigid parametric one, so the shortfall is not tied to the absorbing outcome model.
The default learner library falls short too (0.92 of its known-propensity SE). The estimator
self-normalizes in the sparse region: it ignores the fitted propensity's level there and reads
only its shape. Recalibrating the propensity for the estimate as well (R1) restores coverage but
costs the estimator 2-9% in MSE at five treated rows per level set. Fixing only the variance's
level on each calibrated level set while keeping the fitted shape (R1s; P04b, P04c) restores the
SE on the six arms read (SE/SD 1.02-1.07, coverage 0.955-0.972) and leaves the estimate alone.
A flat calibrated variance (R1v) does the same except where the fitted propensity is noisy
inside the region (0.99-1.01 there).
