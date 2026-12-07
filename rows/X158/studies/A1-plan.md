# X158 alarm A1: tail dose-curve pairs read `supported` and under-cover

Rev 3, 2026-12-07 (design reviews 1 and 2 folded in). Status: draft for design review 3
(guide/studies.md step 2). Pinned cleverly-tmle `4e57880a`. No verdict moves until this study
runs and is read.

## The alarm

`p05_smoke.py sieve` (oracle outcome regression; the registered study's pooled-hazard density
`hazard_learner(2)`, default bins; `common.py:law`, n = 2,000, 200 replicates; seeds 1000-1199):

- interior pairs (doses 1.0 and 2.5): coverage and SE ratio pass;
- pairs at dose 4.0 (bandwidths 0.8 and 1.2, support `[0.5, 4.5]`): mean reported Kish about 76,
  `supported` in 154 of 200 fits, coverage 0.82 to 0.84, SE ratio 0.75;
- the band's joint coverage: 0.81.

## What is already known (design reviews 1 and 2)

The weights are heavy-tailed. The alarm law is `A | W` normal with sd 1 and `Var(m(W)) = 0.36`.
On it, `H = w_{h,a0}(A) / g(A | W)` has an infinite fourth moment, so the sample Kish (what
`support_from` reads, `estimators/dose_response.py:1822`) overstates the population Kish. The
population Kish is exactly `n` times a per-pair constant, with a closed form:
`E_W[1/g(a | W)] = sqrt(2 pi) sum_{w2} p(w2) 0.64^{-1/2} exp(c(a, w2)^2 / 1.28)`.

| pair (h, a0) | n = 1,000 | n = 2,000 | n = 4,000 |
| --- | --- | --- | --- |
| (0.8, 2.5) interior | 358 | 717 | 1,434 |
| (0.8, 3.5) | 88 | 175 | 350 |
| (1.2, 3.5) | 82 | 163 | 326 |
| (0.8, 4.0) | 16 | 33 | 66 |
| (1.2, 4.0) | 14 | 29 | 58 |
| (0.8, 4.25) | 5 | 11 | 21 |
| (1.2, 4.25) | 7 | 15 | 30 |

**The TMLE plug-in drives the shortfall, not only the label's statistic** (design review 2,
probes in `probes/a1-review2/`). The review used the oracle `Q` and a near-oracle density (true
bin hazards on the fit's own edges) at n = 2,000, 400 fits. It paired each fit with the one-step
estimate on the same draw and the same true nuisances:

- (0.8, 4.0): TMLE covers 0.802 (0.787 among `supported` fits); the one-step covers 0.927 (0.922).
- (1.2, 4.0): TMLE covers 0.787 (0.768); the one-step covers 0.922 (0.917).
- Interior pairs cover 0.955 to 0.96 under both.
- On each draw, TMLE minus one-step has mean +0.21 SE and sd 0.5 times the one-step sd.
- At n = 4,000 (200 fits) the dose-4.0 pairs' population Kish is 58 to 66, above the floor of 50.
  TMLE still covers 0.765 to 0.805; the one-step covers 0.91.
- With `fluctuation="linear"` (200 fits, `probes/a1-review2/armA_linear.py`), TMLE covers 0.52 to
  0.58 at the dose-4.0 pairs, and the label reads `experimental` there as documented (D20).

Mechanism: the targeted fit is `Q0 + eps H` read at the quadrature nodes. With `eps` the score's
ratio to a sample `sum H^2` that misses the tail, the plug-in moves by a heavy-tailed factor
times the one-step's correction. This does not shrink once the population Kish passes 50.

Other settled points:

- An SE ratio below one does not map to coverage under these tails. The idealised one-step has SE
  ratio 0.70 and covers 0.937 (`cov.py`), so coverage is read directly.
- Ruled out: clipping atoms, the boundary kernel, the quadrature breaks (review 1).
- The registered `dose_response_law` (bounded `tanh` mean, `sigma = 1.5`) has bounded weights on
  `D`, and its edge pairs calibrate. A study on that law alone cannot see this regime.
- The near-oracle density's error against the truth is median 0.1%, max 1.2% at n = 2,000, and
  max 4% at n = 1,000. Kish read from it equals the true-`g` Kish to 0.1.

## Question

At pairs the label reads `supported`, under heavy-tailed weights, does the TMLE interval cover?
If not, how much of the shortfall is the TMLE substitution (TMLE against the paired one-step with
the same nuisances), and how much is the influence-curve variance (the one-step's own coverage)?
Does the population Kish crossing the floor fix it, and does a node-based Kish label separate the
pairs that cover?

## Design (for review)

- **Primary law: the alarm law** (`common.py:law`), without the clip, support `[0.5, 4.5]`.
  - Exact truths come from a two-point `W2` x Gauss-Hermite `W1` x Gauss-Legendre rule in `a`.
  - The design test recomputes them independently with adaptive quadrature.
  - Population Kish comes from the closed form above.
- **Contrast law: the registered `dose_response_law`** (bounded weights) at pairs whose sample Kish
  is 60 to 80 at n = 2,000. The design test fixes the pairs.
- **Pairs.** The seven pairs in the table above, declared now, on one curve per fit. One fit gives
  every pair.
- **Replicates are the unit.** Pairs from one fit are not independent draws, so counts are in
  replicates. Every MCSE is clustered by replicate. Paired contrasts use the per-replicate
  difference.
- **Per-fit records.** For each fit and pair the driver records:
  - the TMLE estimate, SE, interval, label and reported sample Kish;
  - the node-based Kish, read from the fit's density at the quadrature nodes;
  - the paired one-step estimate and SE, built from the same `Q` and the fit's own density read
    at the observed doses and the nodes, with the fit's quadrature rule;
  - a second one-step from the true `g`, as a reading.
- **Arms.**
  - (a) Oracle `Q`, near-oracle density: true bin hazards on the fit's own edges (the review's
    `OracleHazard`, passed `edges=bin_edges(A, default_density_bins(n))`). Its density error is
    reported per n, not called zero.
  - (b) Oracle `Q` with the registered `hazard_learner(2)`, the user's situation. Its density error
    at the nodes is reported (guide/studies.md, "Nuisances in estimator studies").
  - (a-lin) Arm (a) with `fluctuation="linear"`, at n = 2,000 only, as a reading.
- **Support-extended twin.** Arm (a), n = 2,000, the same draws with support `[0.5, 5.5]`.
- **Ladder.** n = 1,000, 2,000, 4,000.

### Gated readings (declared now)

Coverage MCSE at 3,000 replicates is about 0.004. Each gate below needs at least 3,000
replicates whose pair reads `supported`.

- **G1 (headline): does a supported tail pair cover?** Arm (a), n = 2,000, pairs (0.8, 4.0) and
  (1.2, 4.0). Read TMLE coverage among replicates labelled `supported`.
  - Below 0.92 at either pair: a finding, wrong support label (major).
  - At least 0.93 at both: alarm cleared.
  - Otherwise: inconclusive, reported.
- **G2 (attribution): is the shortfall the substitution?** Same cells. The paired gap is one-step
  coverage minus TMLE coverage, among `supported` replicates, with a per-replicate paired MCSE.
  - A gap of at least 0.05: the finding names the TMLE substitution under heavy-tailed weights as
    its cause, and routes the fix to the estimator.
  - A gap below 0.02 with G1 failing: the finding names the influence-curve variance, and routes
    the fix to the label.
  - Otherwise: both causes are named.
- **G3 (above the floor): does the shortfall survive past the floor?** Arm (a), n = 4,000, the
  same two pairs, whose population Kish is 58 to 66. Same thresholds as G1.
  - If G3 fails, no Kish-floor or Kish-statistic fix alone is accepted for this finding.

### Controls (each with a declared expectation, so the study can fail both ways)

- **C-interior.** Pair (0.8, 2.5) in arm (a) at n = 2,000 must have TMLE coverage of at least
  0.93, and an absolute TMLE-minus-one-step gap below 0.02. If either fails, the study is invalid.
- **C-moderate.** Pairs (0.8, 3.5) and (1.2, 3.5), arm (a), n = 2,000 (population Kish 163 to
  175), are expected to cover at least 0.93. A miss here is reported as extending the finding,
  not as invalidating the study.
- **C-contrast.** The contrast law's matched pairs at n = 2,000, arm (a)-equivalent (oracle `Q`
  and true bin hazards). Expected: TMLE coverage at least 0.93, and an absolute paired gap below
  0.02. If either fails, the attribution to heavy tails is withdrawn, and the finding is
  restated as a general edge-pair defect.
- **C-one-step.** The one-step at the dose-4.0 pairs, arm (a), n = 2,000, is expected to cover
  0.91 to 0.95 (the idealised value is 0.937). This is a reading: it bounds how much of G1 the
  influence curve alone explains.

### Reported readings

These come with counts and replicate-clustered MCSE.

- Arm (b), (a-lin), the twin, n = 1,000, and the 4.25 pairs. The 4.25 pairs read `supported` in
  only 28 to 55% of fits at n = 2,000, so they are not gated.
- Sample Kish against population Kish, per pair and n.

### Candidate fix acceptance (declared now, read by the same run)

- **Node-based Kish label.** The acceptance cell is arm (a), n = 4,000, pairs (0.8, 3.5),
  (1.2, 3.5), (0.8, 4.0) and (1.2, 4.0). It requires at least 1,000 replicates per pair that the
  node-based Kish reads at or above 50. Acceptance needs TMLE coverage of at least 0.93 among
  them. Current evidence (TMLE about 0.79 at dose 4.0, n = 4,000) says it will fail on the
  dose-4.0 pairs. The node-based label is therefore not expected to be the fix, and is read to
  confirm that.
- **An estimator fix** (for example a weighted fluctuation that moves `1/g` into the fluctuation's
  regression weights) is out of scope here. If G2 routes the finding to the estimator, the fix
  plan declares its own acceptance on these same cells and seeds.

### Size and runtime

- **Replicates.** 4,000 in each gated cell (arm (a) at n = 2,000 and at n = 4,000). That gives at
  least 3,000 `supported` at dose 4.0, where 84% read `supported` at n = 2,000. Every other cell
  gets 1,600.
- **Time per fit.** Measured by review 2 with four pairs: 1.1 s in arm (a) and 1.5 s in arm (b)
  at n = 2,000. Budget 2 s and 3 s with seven pairs, and double at n = 4,000.
- **Total.**
  - Arm (a): 4,000 x (2 + 4) s at n = 2,000 and 4,000, plus 1,600 x 1 s at n = 1,000.
  - Arm (b): 1,600 x (1.5 + 3 + 6) s across the ladder.
  - Twin, (a-lin) and contrast: 3 x 1,600 x 2 s.
  - About 17 core-hours with the driver's one-step pass. To be confirmed in the smoke step (two
    replicates per group).
- A cloud runner with hourly checkpoints.

## Questions for design review 3

1. Are G2's attribution thresholds (a gap of at least 0.05, a gap below 0.02) right for routing
   between the estimator and the label?
2. Is the paired one-step built from the fit's own density the right comparator? Or should the
   true-`g` one-step be the gated one, with the fit's-density one-step as a reading?
