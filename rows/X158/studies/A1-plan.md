# X158 alarm A1: dose-curve pairs read `supported` while their weights are too heavy for the floor

Rev 2, 2026-12-07 (design review 1 folded in). Status: draft for design review 2
(guide/studies.md step 2). Pinned cleverly-tmle `4e57880a`. No verdict moves until this study
runs and is read.

## The alarm

`p05_smoke.py sieve` (oracle outcome regression; the registered study's pooled-hazard density
`hazard_learner(2)`, default bins; `common.py:law`, n = 2,000, 200 replicates; seeds 1000-1199):

- interior pairs (doses 1.0 and 2.5): coverage and SE ratio pass;
- pairs at dose 4.0 (bandwidths 0.8 and 1.2, support `[0.5, 4.5]`): mean reported Kish about 76,
  `supported` in 154 of 200 fits, coverage 0.82 to 0.84, SE ratio 0.75;
- the band's joint coverage: 0.81.

## What the code and arithmetic already show (design review 1)

- The reported Kish is a sample statistic, `(sum |H_i|)^2 / sum H_i^2` over the observed rows
  (`support_from`, `estimators/dose_response.py:1822`), with `H = w_{h,a0}(A) / g(A | W)`.
- On the alarm law (`A | W` normal, sd 1, `Var(m(W)) = 0.36`), `H` has an infinite fourth moment
  (`E exp(3 (a - m)^2 / 2)` diverges when `3 x 0.36 > 1`), so the sample `sum H^2` usually misses
  the tail that dominates `E H^2`.
- Under the **true** density at n = 2,000, the population Kish `n (E|H|)^2 / E H^2` is 33 at
  `(h 0.8, a 4.0)` and 29 at `(h 1.2, a 4.0)`: both below the floor of 50
  (`probes/p14_weight_moments.py`). Simulated with the true density, the sample Kish has mean 88
  and 86 and reads at least 50 in 84% of draws (`probes/p14_kish_sample.py`), as the smoke saw.
- An SE ratio of 0.75 with no bias predicts Wald coverage `2 Phi(1.47) - 1 = 0.86`, near the
  observed 0.82-0.84: the same tail seen through the sample variance.
- A node-based statistic, `n (int |w|)^2 / int w^2 mean_i(1 / g(a | W_i)) da` (read from the
  fitted density at the quadrature nodes, which the fit already holds), reads 35 and 31 with the
  true density and reaches 50 in 0.3% and 0% of draws (`probes/p14_kish_nodes.py`).
- Ruled out: clipping atoms (1-2 rows outside the support), the boundary kernel (the cut windows'
  weights lie in `[-0.004, 1.13]`), the quadrature breaks (the support end and `a0 +- h` are
  breaks).
- The registered law (`dose_response_law`: bounded `tanh` mean, `sigma = 1.5`) has bounded
  weights on `D`; at matched Kish its normalised third and fourth moments are 0.16-0.24 and
  0.03-0.09 (against 40-53 and infinite here), and its edge pairs calibrate (SE ratio 1.01-1.06 at
  `a = 4.75`). So the registered study cannot see this regime, and a study on its law alone
  would wrongly clear the label.

The suspected defect is in the label's statistic (`low_dose_support_plugin` reads a sample Kish
that overstates the population effective size under heavy-tailed weights), not the floor's value
or the cut window. The study's job is to confirm or clear that, and to measure the candidate fix.

## Question

Among fits labelled `supported`, do pairs whose population Kish is below the floor under-cover?
Does a node-based Kish, read from the fitted density, separate them?

## Design (for review)

- **Primary law: the alarm law**, without the clip, with exact truths (a two-point `W2` x
  Gauss-Hermite `W1` x Gauss-Legendre in `a` rule) and an independent recomputation in the design
  test (adaptive quadrature). Declared support `[0.5, 4.5]`.
- **Contrast law: the registered `dose_response_law`** (bounded weights) at pairs of the same
  sample Kish (60-80 at n = 2,000), which must calibrate.
- **Pairs.** One curve per n with about six declared edge pairs fixed across the ladder (doses
  3.5, 4.0, 4.25 at bandwidths 0.8 and 1.2, final set from the design test so that population Kish
  spans 15-120 across the ladder), plus the interior pair (2.5, 0.8). One fit gives every pair, so
  the ladder gives both a fixed-pair comparison and a fixed-population-Kish diagonal at no extra
  fit cost. The design test tabulates each pair's population Kish and moments per n.
- **Arms.** (a) oracle `Q` with oracle `g`: a hazard classifier returning the true bin hazards on
  the fit's own edges (`bin_edges` is deterministic), so neither nuisance has error and the cell
  reads inference alone; (b) oracle `Q` with the registered `hazard_learner(2)`: the user's
  situation, with density misfit in the tail. (The oracle `Q` alone does not remove the
  remainder: the targeted fit is `Q0 + eps H_n`, and `eps` times the density error is first order
  where the density is wrong.)
- **Support-extended twin.** At n = 2,000 only, the same draws with support `[0.5, 5.5]`, to show
  whether the cut matters at all.
- **Ladder.** n = 1,000, 2,000, 4,000.
- **Cells and readings (declared now).** Per (n, pair, arm): coverage, SE ratio and the share of
  fits labelled `supported`; the reported sample Kish against the population Kish; the node-based
  Kish computed from each fit's density as a second reported statistic. The **headline reading**:
  n = 2,000, arm (a), pairs whose population Kish is below 50: coverage among fits labelled
  `supported`. If it is below 0.92 on at least 3,000 such fits, the label's statistic is a finding
  (wrong support label, major), routed to this row; the node-based Kish's separation (its
  coverage above and below 50) is reported as the candidate fix. If coverage is at least 0.93, the
  alarm is cleared and the label stands. Between the two, it is reported and inconclusive.
  Arm (b), the twin, the contrast law and the other n are reported readings, with counts and MCSE
  printed.
- **Controls.** Positive: the interior pair and the contrast law's matched pairs, reported with
  their MCSE (not gated, which avoids a family of six 0.95 gates). The study can fail its headline
  in both directions: the contrast law shows it does not read every edge pair as miscalibrated,
  and the alarm law's pairs above population Kish 100 show it does not read every heavy-weight pair
  as miscalibrated.
- **Size.** About 4,000 replicates in the headline cells (n = 2,000, arms a and b), so that at
  least 3,000 fits are labelled `supported` (84% expected) as the guide's coverage-reading rule
  needs; 1,600 at n = 1,000 and 4,000 and for the twin and the contrast law, as reports. Coverage
  MCSE at 3,000 is about 0.004, so 0.86 and 0.95 differ by over 20 MCSE.
- **Runtime.** To be measured in the smoke step (two replicates per group); roughly 2.5 s per fit
  at n = 2,000 and twice that at 4,000 on one core: about 4,000 x 2 + 1,600 x (2 x 2 + 1 + 1) fits,
  about 18 core-hours with the oracle-density arm. A cloud runner with hourly checkpoints.

## Questions for design review 2

1. Is the headline threshold pair (below 0.92 a finding, at least 0.93 a clear) right, given that
   the population-Kish-below-50 subset is selected by a quantity the fit cannot see?
2. Should the node-based Kish be declared as the fix's acceptance check now (for example: among
   fits it labels `supported`, coverage at least 0.93 in the headline cell), so that a fix PR can
   be judged by the same run?
