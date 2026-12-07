# X158 alarm A1: dose-curve pairs read `supported` and under-cover under heavy-tailed weights

Rev 5, 2026-12-07 (design reviews 1 to 4 folded in). Status: draft for design review 5
(guide/studies.md step 2). Pinned cleverly-tmle `192fddd6` (branch `claude/x158-f2`, which adds
`density_breaks`; review 4 checked that its changes are result-neutral on this path). No verdict
moves until this study runs and is read. This is an alarm study for a finding and its fix plan,
and it seeks no grid row, so its control pair reads from the gated fits (`guide/studies.md`
asks for distinct control seeds only for grid cells).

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

**The shortfall reaches pairs every Kish statistic reads as well supported** (design review 3,
370 arm (a) fits at n = 2,000, probes in the review's scratch, summarised here):

| pair | TMLE coverage (MCSE) | one-step | paired gap | sample Kish (median) | node Kish | population Kish |
| --- | --- | --- | --- | --- | --- | --- |
| (1.2, 3.5) | 0.859 (0.018) | 0.935 | +0.076 | 305 | 177 | 163 |
| (0.8, 3.5) | 0.908 (0.015) | 0.941 | +0.033 | 256 | 184 | 175 |
| (0.8, 2.5) interior | 0.957 | | +0.008 | | | 717 |

So no Kish floor, sample or population, can be the fix by construction. Review 3 also found
that the near-oracle density does not confound the paired gap: re-targeting every fit with the
true `g` moves the TMLE by sd 0.006 to 0.007 of the one-step's sd, against a gap sd of 0.47 to
0.49, and flips coverage on at most 0.5% of draws.

Other settled points:

- An SE ratio below one does not map to coverage under these tails. The idealised one-step has SE
  ratio 0.70 and covers 0.937 (`cov.py`), so coverage is read directly.
- Ruled out: clipping atoms, the boundary kernel, the quadrature breaks (review 1).
- The registered `dose_response_law` (bounded `tanh` mean, `sigma = 1.5`) has bounded weights on
  `D`. Its registered edge pairs (0.5, 0.25) and (0.5, 4.75) calibrate. **But it shows the same
  TMLE substitution gap at low population Kish** (design review 4, 160 fits, all replicates):
  (0.4, 0.1) and (0.4, 4.9), population Kish about 32, TMLE 0.831 and 0.844, gaps +0.106 and
  +0.081. Those pairs read `supported` in 0 of 160 fits there; on the alarm law the pairs of the
  same population Kish read `supported` in about 88% of fits. So the gap itself is partly a
  general low-Kish effect; what the tail adds for certain is a sample Kish that overstates
  support. At population Kish about 175, (1.0, 0.5) and (1.0, 4.5) cover 0.944 with gaps +0.019
  and +0.025. A reading: (1.0, 0.1) reads `supported` (Kish 75) and covers 0.881 (160 fits,
  below the 3,000-draw rule, not narrated).
- The near-oracle density's error against the truth is median 0.1%, max 1.2% at n = 2,000, and
  max 4% at n = 1,000. Kish read from it equals the true-`g` Kish to 0.1.

## Question

Under heavy-tailed weights, do dose-curve pairs the label reads `supported` cover? If not, how
much of the shortfall is the TMLE substitution (TMLE against the paired one-step with the same
nuisances), how much is the influence-curve variance (the one-step's own coverage), and does it
survive at n = 4,000?

## Design (for review)

- **Primary law: the alarm law** (`common.py:law`), without the clip, support `[0.5, 4.5]`.
  - Exact truths: a two-point `W2` x Gauss-Hermite `W1` x Gauss-Legendre rule in `a`; the design
    test recomputes them with adaptive quadrature.
  - Population Kish from the closed form above; the design test tabulates it for every pair and n.
- **The curve.** `DoseResponse(doses=(2.5, 3.5, 4.0, 4.25), bandwidths=(0.8, 1.2),
  support=(0.5, 4.5))`: a grid of eight pairs, one fit for all of them.
- **Estimator settings.** `DoseResponseTMLE` defaults (`cross_fit=True`, `n_folds=5`, logistic
  fluctuation) and `DoseResponse` defaults (`nodes_per_piece=8`, Kish floor 50); `random_state`
  = the replicate's seed.
- **Seeds.** One stream per (law, n), disjoint from each other and from every pilot seed (review
  4 checked). Arm (b), (a-lin) and the twin reuse arm (a)'s draws at their n, so their contrasts
  with arm (a) are paired. The cells:

| law | arm | n | R | seeds | role |
| --- | --- | --- | --- | --- | --- |
| alarm | (a) | 2,000 | 4,000 | 20,000-23,999 | G1, G2, G4, C-interior |
| alarm | (a) | 4,000 | 4,000 | 40,000-43,999 | G3, fix acceptance |
| alarm | (a) | 1,000 | 1,600 | 10,000-11,599 | reading |
| alarm | (b) | 2,000 | 1,600 | 20,000-21,599 | reading |
| alarm | (a-lin) | 2,000 | 1,600 | 20,000-21,599 | reading |
| alarm, support `[0.5, 5.5]` | twin (a) | 2,000 | 1,600 | 20,000-21,599 | reading |
| contrast | (a) | 2,000 | 4,000 | 60,000-63,999 | G4 |
| dial (`b = 0.45`) | (a) | 2,000 | 1,600 | 70,000-71,599 | reading |

  Arm (b) runs at n = 2,000 only.
- **Refusals.** A `DataError` is a failed replicate: counted, reported, and left out of every
  denominator. Above 1% in a gated cell, the gate reads inconclusive.
- **Arms.**
  - (a) Oracle `Q`, near-oracle density: true bin hazards on the fit's own edges
    (`probes/a1-review2/oracle_fit_lib.py:OracleHazard`, `edges=bin_edges(A,
    default_density_bins(n))`). Its density error at the nodes is reported per n.
  - (b) Oracle `Q` with the registered `hazard_learner(2)`. Its density error at the nodes is
    reported (H²-weighted median and max ratio).
  - (a-lin) Arm (a) with `fluctuation="linear"`, n = 2,000, a reading.
  - Twin: arm (a), n = 2,000, support `[0.5, 5.5]`; its truths and population Kish (a different
    equivalent kernel) come from the design test.
- **Contrast law: the registered `dose_response_law`** (bounded weights, support `[0, 5]`), arm
  (a)-equivalent (oracle `Q`, true bin hazards), n = 2,000, one curve
  `DoseResponse(doses=(0.1, 0.25, 0.5, 4.5, 4.75, 4.9), bandwidths=(0.4, 0.5, 1.0),
  support=(0.0, 5.0))`. Matched pairs, by population Kish: (0.4, 0.1) and (0.4, 4.9) (about 32)
  against the (x, 4.0) pairs (29 and 33); (1.0, 0.5) and (1.0, 4.5) (about 175) against the
  (x, 3.5) pairs (163 and 175). The registered (0.5, 0.25) and (0.5, 4.75) (73) and (1.0, 0.1)
  (75) are readings.
- **Within-law tail dial (a reading).** The alarm law with the `W` coefficient in the treatment
  mean set to `b = 0.45` (`3 b^2 = 0.61 < 1`, so `H` has a finite fourth moment), with `Q`, `W`
  and the outcome unchanged. Population Kish is 73 and 66 at (x, 4.0) and 26 and 35 at (x, 4.25)
  (review 4's `kish.py`); the design test tabulates every pair. It separates the tail from the
  law at fixed `Q`.

### Per-fit records (driver procedure)

A `DoseResponseResult` keeps neither the density nor the rule nor `Q` at the nodes
(`estimators/dose_response.py:1655-1682`), so the driver captures them:

1. The rule: `curve.quadrature(density_breaks(bin_edges(A, default_density_bins(n))))`, as
   `_quadrature` builds it (`:1555-1567`).
2. The fit's density: wrap `cleverly.estimators.dose_response.fit_nuisances` and keep
   `nuisance.density`; read it with `density_at` at the observed doses and at every node.
3. `Q` at the nodes and the observed doses: the oracle's closed form.

Per fit and pair it records: the TMLE estimate, SE, interval, label and sample Kish; the paired
one-step and its SE from the captured density, rule and `Q` (gated; the SE uses the library's
variance convention, `ddof=1`, which review 4 found the re-target's SE differs from by 2.5e-4
relative under `ddof=0`); the true-`g` one-step and
a true-`g` re-target (readings); the node-based Kish,
`n (sum_k m_k |w_k|)^2 / mean_i sum_k m_k w_k^2 / g_hat(a_k | W_i)` on the fit's rule (`m_k` the
masses, `g_hat` the fit's density).

**Validity check (read by code, every fit).** Re-target with the public `target_pair`
(`dose_response.py:579`) on the captured density, rule and `Q`; it must equal the library's
estimate to 1e-10 at every pair. A failing fit stops the run. **Its control:** in the smoke
step, a deliberate mutation (the density read one bin off at the observed dose) must break it.
Review 4 verified both on two fits: the re-target matches with |diff| = 0.0 at all eight
pairs, and the mutation moves the estimate by 3e-4 to 4e-2 (0.02 to 1.0 SE).

### Gated readings (declared now)

A pair's coverage in one cell is one indicator per replicate, so its MCSE is binomial with the
`supported` count as denominator (about 0.0075 at 0.78 and 0.004 near 0.95, at 3,000).
Replicate clustering applies to pooled readings and to paired contrasts across arms. Every gate
needs at least 3,000 `supported` replicates per pair and reads the point estimate.

- **G1: do supported pairs cover?** Arm (a), n = 2,000, pairs (0.8, 3.5), (1.2, 3.5),
  (0.8, 4.0), (1.2, 4.0). TMLE coverage among `supported` replicates, per pair.
  - Below 0.92 at any pair: a finding, wrong interval at a `supported` label (major).
  - At least 0.93 at all four: alarm cleared.
  - Otherwise inconclusive.
  - Current evidence (370 fits): 0.91, 0.86, 0.79, 0.77. A finding is expected.
- **G2: what drives it?** Same cells. Paired gap = one-step coverage minus TMLE coverage among
  `supported` replicates (per-replicate paired MCSE, about 0.0066 at 3,000).
  - Gap at least 0.05 and one-step at least 0.93: the TMLE substitution; the fix goes to the
    estimator.
  - Gap at least 0.05 and one-step below 0.93: both; the fix goes to the estimator, and the
    label must also answer the influence-curve shortfall.
  - Gap below 0.02: the influence curve; the fix goes to the label.
  - Otherwise: both named, reported.
  - **Combining pairs:** the fix goes to the estimator if any gated pair's gap is at least 0.05,
    and the label clause applies if any gated pair's one-step is below 0.93. (1.2, 3.5)'s
    one-step at 0.935 sits near the line (about 15% chance its branch flips); the other pairs
    decide the routing either way.
  - Current evidence: gaps 0.03 to 0.15, one-step 0.91 to 0.94. "Both" is expected at dose 4.0.
- **G3: does it survive at n = 4,000?** Arm (a), the same four pairs, G1's thresholds.
  Review 2's 200 fits: 0.77 to 0.81 at dose 4.0. A finding is expected.
- **G4: how much is the heavy tail?** The contrast law against the alarm law at n = 2,000,
  per matched pair (four alarm pairs, each against its own Kish band's two contrast pairs read
  separately). The gap is read over **all replicates** on both laws, because the contrast pairs
  near Kish 32 are never `supported`; the alarm law's supported-conditional gap is reported
  beside it. The two cells are independent, so the difference's MCSE is
  `sqrt(m1^2 + m2^2)` of the two paired MCSEs. Per matched pair, three outcomes:
  - **tail-attributed:** alarm gap minus contrast gap at least 0.05;
  - **general** (a low-Kish TMLE substitution defect, on bounded weights too): contrast gap at
    least 0.05;
  - **inconclusive:** otherwise.
  Both "tail-attributed" and "general" can hold at once; both are reported. Contrast coverage is
  a reading, not part of the rule (it measures the influence curve, not the substitution). G2's
  routing to the estimator stands whatever G4 reads.
  Expected from review 4's 160 fits: at Kish about 32, "general" (contrast gaps +0.08 to +0.11
  against alarm gaps +0.13 to +0.15); at Kish about 175, (1.2, 3.5) about even odds of
  "tail-attributed" (difference about 0.054), (0.8, 3.5) inconclusive (difference about 0.01).

### Controls

- **C-interior (validity).** Pair (0.8, 2.5), arm (a), n = 2,000: TMLE coverage at least 0.93
  and an absolute paired gap below 0.02. If either fails, the study is invalid (a mis-built
  one-step, with no residual term or a sign error, fails it). Review 3: 0.957, gap +0.008;
  review 4: paired MCSE about 0.0022, so it passes with probability near 1 when built right.
- **The validity check and its mutation control** (above).

### Reported readings

With counts and MCSE: arm (b), (a-lin), the twin, the tail dial, n = 1,000, the 4.25 pairs,
(1.2, 2.5), the contrast law's registered pairs and (1.0, 0.1), and G1's pooled coverage across
the four pairs with replicate-clustered MCSE;
sample, node and population Kish per pair and n; the true-`g` re-target against the library
TMLE. Cells of 1,600 replicates cannot confirm under-coverage under the 3,000-draw rule
(`guide/studies.md:206-207`); they are reported, not narrated as findings.

### Candidate fix acceptance (declared now, read by the same run)

- **Node-based Kish label.** Per pair, arm (a), n = 4,000, the four G1 pairs, at least 1,000
  replicates the node-based Kish reads at or above 50: TMLE coverage at least 0.93 among them.
  Expected to fail ((1.2, 3.5) reads node Kish 177 and covers 0.86 at n = 2,000), so a
  label-statistic fix is not expected to be accepted.
- **An estimator fix** (for example a fluctuation that moves `1/g` into the regression weights)
  is out of scope; its fix plan declares acceptance on these cells and seeds.

### Size and runtime

- The cell table above.
- **Pass probabilities**, from review 4's figures and, before the run, a pilot of at least 1,000
  contrast-law fits (seeds 90,000-90,999, outside every cell) that the design test reports:
  - G1 and G3: about 3,500 `supported` replicates per pair at dose 4.0 (87 to 89%); a finding is
    near certain ((0.8, 3.5) at 0.908 is about 2.6 MCSE below 0.92). At a true 0.95 every pair
    clears, and the chance of a false finding across four pairs is near 0.
  - G2: paired MCSE about 0.0066.
  - G4: as stated under G4; the pilot replaces review 4's 160-fit figures.
- Review 3 timed library fits at eight pairs: 1.5 to 1.9 s (a) and 2.4 to 2.9 s (b) at
  n = 2,000, 3.2 to 3.8 s and 4.5 to 6.5 s at n = 4,000. The driver adds about 1.5 s per fit at
  n = 2,000. Expect about 21 to 24 core-hours with the dial and the pilot; the smoke step (two
  replicates per cell) confirms.
- A cloud runner with hourly checkpoints.

## Questions for design review 5

1. Does G4's three-outcome rule, read over all replicates, fail cleanly both ways?
2. Should the tail dial be gated rather than a reading, given that it holds `Q` fixed?
