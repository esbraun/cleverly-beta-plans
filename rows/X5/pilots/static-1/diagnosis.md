# Diagnosis of the static-1 calibration departures (2026-11-29)

**Verdict.**

- **The learner-class hypothesis is refuted.** Correctly specified or oracle h and r make the
  worst row worse: S iie goes from 0.965 to 0.89.
- **The cause is the law.** In law S, the influence curve of θ(1,0), and of the ide and iie
  rows that use it, is extremely heavy-tailed. The heavy tail comes from the mediator density
  ratio: Z shifts M2 by 0.6 on top of A's 0.5.
- **What it does to the SE.** At n = 2000 a third of the IC variance of S iie sits in regions of
  total probability below 1/n, which a typical sample does not see. So the IC-based SE runs
  below the estimator's spread.
- **It is a finite-sample limit, and it vanishes slowly.** With oracle h and r, the SE/efficient
  SD of S iie is 0.936, 0.964 and 0.989 at n = 2000, 8000 and 32000.
- **No code defect was found, and no code is changed.**
- **Sv and S0 miss the other way, and it fades with n.** Their SE is 3 to 5% too large at
  n = 2000, and their rows are at about 1 by n = 8000.

## Evidence

### 1. Learner arms on the calibration pilot's own draws and folds (n = 2000, 1,016 draws a law)

The script refits the same draws and folds under five arms. "study" is the pilot itself.

The cells give the SE ratio (mean SE / empirical SD) ± its bootstrap SD.

| row | study (spline h/r) | oracle h/r | GLM on the true logit h/r | flexible u/v | GLM h/r + flexible u/v |
| --- | --- | --- | --- | --- | --- |
| S θ(1,0) | 0.987 ± 0.023 | 0.925 | 0.933 | 0.985 | 0.931 |
| S ide | 0.982 | 0.931 | 0.938 | 0.981 | 0.938 |
| S iie | 0.965 (cov 0.939) | 0.892 (cov 0.899) | 0.901 | 0.962 | 0.900 |
| S0 nie | 1.053 ± 0.021 | 1.024 | 1.028 | 1.059 | 1.035 |
| S0 nte (uses no h) | 1.043 | 1.043 | 1.043 | 1.042 | 1.043 |
| Sv θ(1,0) | 1.059 ± 0.023 | 1.009 | 1.014 | 1.057 | 1.012 |
| Sv iie | 1.104 ± 0.026 | 1.039 | 1.047 | 1.102 | 1.047 |

What the arms show:

- **On S, correct h and r widen the miss.** The SD rises to 1.05 × efficient while the SE barely
  moves.
- **The spline is lighter-tailed, not misspecified in a harmful way.** The ridge-penalized
  spline, with linear extrapolation, shrinks the extreme density-ratio weights. That makes the
  study arm lighter-tailed than the truth.
- **Flexible pseudo-regressions change nothing.** These are per-arm splines with all pairwise
  products, so u and v misspecification is not the cause.
- **On Sv and S0, correct h and r halve the over-estimate.** But S0 nte, which uses no h, still
  reads 1.043, so the learner is not the whole of it there either.

### 2. Bias

No row is biased: |mean error| / SD ≤ 0.03 on every row of the 4,000-draw calibration pilot.

S iie and θ(1,0) under-cover: 0.931 and 0.933. Their coverage at the empirical mean is the same.

### 3. The quadrature is converged, so the efficient SDs are right

With 20, 40 and 80 Gauss-Hermite nodes on M2, every S block and effect SD agrees to 5 digits.

### 4. The IC tail on the grid at the truth

The table gives the kurtosis E[D⁴]/E[D²]², then the share of E[D²] coming from cells of total
weight below 1/n at n = 2,000 / 8,000 / 32,000 / 128,000.

| law | θ(1,0) | ide | iie | ite |
| --- | --- | --- | --- | --- |
| S | K 1,093; 0.24 / 0.15 / 0.09 / 0.05 | K 569; 0.17 / 0.11 / 0.06 / 0.04 | K 2,751; 0.33 / 0.22 / 0.13 / 0.08 | K 5 |
| Sv | K 32; 0.08 / 0.04 / 0.02 / 0.01 | K 15; 0.05 / 0.02 / 0.01 / 0.00 | K 84; 0.14 / 0.07 / 0.03 / 0.01 | K 2 |
| S0 | K 19; 0.06 / 0.03 / 0.01 / 0.00 | nde: K 9; 0.04 / 0.02 / 0.01 / 0.00 | nie: K 49; 0.11 / 0.05 / 0.02 / 0.01 | nte: K 2 |

The rows that fail on S are exactly the rows with K in the hundreds to thousands. ite (K 5) and
θ(1,1) and θ(0,0) (K under 13) pass.

### 5. Scaling in n (S: 600 draws at 8000, 300 at 32000, own streams `x5s-diag-n<n>`)

| S iie | n = 2000 | 8000 | 32000 |
| --- | --- | --- | --- |
| study: SE ratio | 0.965 | 0.888 ± 0.023 | 0.928 ± 0.041 |
| oracle: SE ratio | 0.892 | 0.888 ± 0.025 | 0.926 ± 0.040 |
| oracle: mean SE / efficient SD | 0.936 | 0.964 | 0.989 |
| oracle: coverage | 0.899 | 0.907 | 0.950 |

Reading the scaling:

- **The oracle SE converges to the efficient SD,** at the rate the unseen tail share predicts.
  That rules out a missing IC term.
- **The study arm gets worse from 2000 to 8000.** The fixed ridge penalty shrinks the tail less as
  n grows, so the study arm approaches the oracle.
- **The SD/eff readings of 1.02 to 1.09 are noisy.** At 300 to 600 draws, SDs of a heavy-tailed
  estimator are noisy, and they are within about 1.5 SE of 1.
- **Sv and S0 at n = 8000** (600 draws, study arm): every row is within 0.04 of 1 (SE ratio 0.959
  to 1.014). Their n = 2000 over-estimate is finite-sample.

### 6. Where the tail comes from

The weights for θ(1,0) carry the density ratio p(m | a* = 0, w) / p(m | a = 1, z, w). Under
a* = 0 the marginal over Z mixes the z = 1 component, whose M2 mean is shifted by 0.6. Against
a single normal at a = 1 the ratio grows as exp(c · M2), so its square has a heavy right tail.

The tail shrinks with the M2 coefficients:

| law S variant | iie K | iie tail share at n = 2000 |
| --- | --- | --- |
| as is | 2,751 | 0.33 |
| Z→M2 0.3 | 309 | 0.21 |
| A→M2 0.25 and Z→M2 0.3 (iie truth 0.110 → 0.076) | 64 | 0.12 |
| Z→M2 0, as in Sv | 84 | 0.14 |

Sv still misses at n = 2000, with share 0.14, in the opposite direction. Reducing the shift alone
does not make a ±0.07 family at R = 4,000 and n = 2000 safe.

## What this means

- **No code defect.** The engine's IC, and the SE it gives, are right in the limit. The miss is a
  finite-sample limit of the Wald interval with this law's weights. Under guide "Red cells" this
  is the no-defect diagnosis. Review static-4 S1 made `ready()` refuse every confirmed departure
  outright, on the premise that a confirmed departure means a defect. This diagnosis contradicts
  that premise, so the coordinator has to choose a route.
- **The coordinator's proposed fix should not be adopted.** Correct h and r for the calibration,
  rate, efficiency, type-I and power families would make S worse (iie 0.89 at n = 2000, coverage
  0.90). The spline learners are the better-behaved estimator here.
- **This is a real limitation of the method, and worth documenting.** When a mediator-outcome
  confounder shifts the mediator strongly, the influence-curve Wald interval for interventional
  effects through θ(1,0) under-covers at n = 2000 to 8000: 0.93 at n = 2000 with the study
  learners, and 0.90 with correct h and r. The size of the miss depends on how the h and r
  learners treat the tail.

## Options for the plan (5.2, 5.3, 5.6)

1. **Keep the laws and route the S rows as finite-sample reds (no defect).**
   - Which rows: S θ(1,0), ide and iie, and iie_rr.
   - What it takes:
     - revert static-4 S1 for a recorded no-defect diagnosis with this evidence;
     - publish the rows red under `reporting` with an owner row;
     - state the limitation in the method's evidence page.
   - Sv and S0 (SE 3 to 5% too large at n = 2000) would be the same kind of red if they fail at
     the run.
   - Cheapest, and honest. But the shipping interval claim for S's interventional effects
     becomes "not calibrated at n ≤ 8000 under strong mediator shift".
2. **Redesign the calibration laws for light IC tails.**
   - What it takes: smaller A→M2 and Z→M2 shifts, or a larger M2 noise SD, with K under about
     20 and a tail share at 1/2000 under about 0.05 on every row.
   - What changes: every truth, SD and limit of 5.2 and 5.3, every must-fail prediction (smaller
     effects mean less power), and a full re-pilot.
   - S could stay as the robustness law and get a separate light-tailed calibration law. That
     breaks the "same law" pairing between the calibration and robustness families.
3. **Change only the claim.** Calibration is gated at n = 2000 on the light-tailed rows only. The
   heavy-tailed rows become readings with a declared prediction, from the tail share and the
   n-scaling above.

I recommend 1 for this PR, with the limitation stated and the n-scaling table kept as evidence,
and a redesign (2) only if the interval claim for strongly shifted mediators is wanted.

## Plan 5.3 against the coordinator's proposed change

- 5.3's learner sentence for the calibration, rate, efficiency, type-I and power families stays.
  Correct h and r is the wrong direction (section 1).
- If option 1 is taken:
  - 5.1 and 5.6 must drop "a confirmed calibration departure cannot be an owner row" for a
    diagnosed finite-sample tail. The static-4 S1 rule needs a no-defect route, with this
    diagnosis as its evidence.
  - 5.3 must state the S rows' expected miss: SE ratio about 0.96 to 0.99 at n = 2000 with the
    spline learners, and coverage 0.93 on iie and θ(1,0).
  - The `root_n_rate` and `root_n_and_efficiency` cells on S iie will read the same tail: SE/eff
    0.92 to 0.94 at n = 500 to 8000. They should be declared readings, not gated rows.
- If option 2 is taken: 5.2 (the laws and every truth and SD), 5.3 (every limit, prediction and
  pilot table) and 5.1 (sizing) all change, and both pilots are repeated.

## Reproduction

The scripts and their printed summaries are in `rows/X5/scripts/diag1/`:

- `arms.py` refits the calibration pilot's own sample and fit seeds, or the `x5s-diag-n<n>`
  streams at other n, under the arms;
- `analyze.py` summarizes them.

The grid computations are one-liners on `_mediation_static_law.grid` and `fit(population=True)`:
the kurtosis, the tail share, the quadrature convergence and the law variants.

CPU used: about 5.5 CPU-h, one core per job.
