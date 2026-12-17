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
