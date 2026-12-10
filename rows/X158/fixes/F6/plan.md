# X158-F6 fix plan: a dose-curve fluctuation with a bounded plug-in shift

Rev 3, 2026-12-10 (pilot 2 read; floor measured in `floor/`; MSM residual probed in `msm-resid/`).
Rev 2, 2026-12-07 (plan review 1 folded in; its scripts are in `review1/`). Status: plan review 2. Finding:
[X158-F6](../../../../external-review/library-audit-2026-12-06/findings/X158-F6.md). Evidence:
the declared A1 study (`../../studies/A1-plan.md` Rev 9, results `../../studies/a1/results/`),
pilot 1 (`pilots/p01_candidates.py`, `pilots/reading-p01.txt`) and review 1's checks. Pinned
cleverly-tmle `192fddd6`.

## Problem

The shipped path (`estimators/dose_response.py`: `_CellRows` and `solve_fluctuation`, the tiled
`_node_pass` at lines 255-268, `_fluctuate` and `influence_curve` at 1810-1811; `target_pair` in
`dose_response.py:579` is the reference the tiles are held bitwise to) fits
`logit Q_eps(a, W) = logit Q(a, W) + eps H(a, W)`, `H = w(a) / g(a | W)`, on the rows and shifts the
plug-in by `eps H(a_k, W)` at every quadrature node. Where `g(a_k | W)` is small, `eps H` at the
nodes is huge: on the alarm law the per-fit maximum of `|eps H|` over the nodes has median 155 to
343 on the logit scale at dose 4.0 to 4.25 (review 1, `review1/p04.py`). The logistic saturates
there, so the plug-in moves by amounts no expansion in `eps` describes (the first-order term has
the wrong sign and four times the spread of the actual TMLE-minus-one-step difference; the
`eps^2` term averages 80 to 400 SEs, `review1/p03.py`). The result is a point pushed one way
(+0.09 to +0.23 one-step SEs on average) and spread more than its SE.

This is a finite-sample failure that scales with the effective sample size, not a failure of
asymptotic linearity: on the alarm law `E[H^k]` is finite for `k < 3.78`, and the saturated
region's contribution shrinks like `n^-0.47` relative to the SE. It matches A1: the gap is
"general" at population Kish 32 on the bounded-weight registered law, appears at matched Kish on
the dial, and shrinks only slowly from n = 2,000 to 4,000.

## The fix, part A: the weighted fluctuation

Fit `logit Q_eps(a, W) = logit Q(a, W) + eps w(a)` with row weights `omega H / w` (that is
`omega / g(A | W)` where `w != 0`, zero elsewhere, never formed as `1/g` on rows with `w = 0`).
The score is `Pn[omega H (Y - Q_eps)] = 0`, the same EIF score, so `Pn D*(Q*) = 0` with the same
influence curve `H (Y - Q*) + int w Q* - psi`. Strata: one cell per stratum as now (the mask in
`omega`), covariate `w 1{V = v}`; the per-stratum scores sum to the pooled one. The linear
fluctuation gets the same change, and there it is exact:

    psi_wTMLE = Pn[int w Q] + (int w^2 da) * Pn[H (Y - Q)] / Pn[w^2 / g(A | W)],

a Hájek-normalised one-step. `q_bounds` only scales the outcome, so it has no clip to interact
with. The plug-in shift at the nodes is `eps~ w(a_k)`, bounded by `|eps~| max w`, so its expansion
holds at every order: each row term is `w^k H` with variance at most `max(w)^(2k) E[H^2]`, finite
whenever the EIF variance is. With an estimated `g`, this is stated in the docs as a lemma with its
conditions (cross-fitted `g-hat`, `E[w^2/g-hat]` bounded in probability, the usual product rate),
not as a cited theorem; the current CV-TMLE route assumes `1/g-hat` bounded. Not an estimated-index
fit, so the linear-remainder term does not arise.

Precedents, to read first-hand before the docs cite them: Robins, Sued, Lei-Gomez and Rotnitzky
(2007) Stat Sci 22(4); Rotnitzky, Lei, Sued and Robins (2012) Biometrika 99(2); Stitelman,
De Gruttola and van der Laan (2012) Int J Biostat 8(1); Díaz, Williams, Hoffman and Schenck (2023)
JASA (lmtp: an intercept fluctuation with density-ratio weights, the direct continuous-treatment
precedent); Kennedy, Ma, McHugh and Small (2017) JRSS-B 79(4). Blocked ones go to the local reading
thread through the coordinator.

**Variance (decided, Q1).** The SE uses the residual at the initial cross-fitted `Q` (the
one-step's residual) with the integral term at `Q*`, centred as `make_estimate` does. The `Q*`
residuals are fitted values of a one-parameter regression dominated by high-leverage rows
(leverage about `w H s2 / sum w H s2`), so they run low exactly where coverage is decided; the
initial cross-fitted residual has no such fitting bias and is asymptotically equivalent. It is
not "conservative" in general: it adds `Pn[H^2 (Q0 - Q)^2]` only through the initial fit's error.
Pilot 1: the weighted point with this SE gains 0.01 to 0.03 (0.920 against 0.902 at alarm
(0.8, 4.0)); a leverage-corrected `Q*` residual recovers less (0.910, `review1/p02.py`). The band's
multiplier draws use the same per-row influence curve. Pilot 2 confirms it with the fitted density
before part A is implemented, because the registered study's regeneration depends on it (pilot 1
on (0.5, 0.25): about 0.924 with the `Q*` residual, about 0.942 with the initial one).

## What pilot 1 shows (and does not)

Paired differences with paired MCSE, every piloted pair, are in `pilots/reading-p01.txt` and
review 1's `an*.py`. In summary:

- At Kish about 175 to 350 (dose 3.5) the weighted TMLE equals the one-step (gap 0.000 to 0.003).
- At dose 4.0 to 4.25 it closes 70% to 85% of the alarm gap at dose 4.0, less at 4.25 (dial
  (0.8, 4.25): 0.818 against the one-step's 0.907).
- On the registered law it closes 29% to 58% of the gap; with the one-step SE it still trails the
  one-step by 0.01 to 0.03 at Kish about 30 (point spread, weighted minus one-step, 0.30 one-step
  SEs). The weighted remainder scales like `1/sqrt(population Kish)`, so a support floor stays
  necessary for the new estimator.
- The first 400 seeds read low for every estimator in the contrast and alarm n = 4,000 cells
  (alarm n = 4,000 interior 0.935 against A1's 0.952; the one-step at dose 4.0 0.90 against A1's
  0.928 to 0.932). Absolute coverage is read from A1 plus the paired gap, never from 400 seeds:
  the weighted TMLE with the `Q*` residual is then about 0.90 at alarm n = 2,000 dose 4.0 and 0.91
  to 0.92 at n = 4,000. All fail G1's 0.93, so part A alone is not acceptable; parts A and B ship
  together and are accepted jointly.
- Pilot 1 counts every fit, not only `supported` fits as G1 does, used the true `g`, an oracle `Q`
  (so `eps` is `O(n^-1/2)` and both submodels barely move `Q`: blind where targeting does real
  work), and no strata. Pilot 2 closes those gaps.

## Part B: the label

`supported` stays tied to the registered study's measured configuration. **The Kish read by
`support_from` becomes the node Kish**, the population-Kish estimate
`n (Pn int w)^2 / Pn int w^2 / g-hat` from the `g_block` the node pass already reads, in place of
the sample Kish of `H` at the rows. In A1 the node Kish tracks the population Kish within about
10%, also on the B arm with the registered hazard learner (36 against 32.9, 70 against 65.8, 30
against 29.0), while the sample Kish runs 2.5 to 3 times high under the tail. It reads only the
fitted density's values, so the no-nuisance-tracking rule holds. A1's rejection of a node-Kish
floor at 50 was measured on the old TMLE and does not carry over.

**Measured floor: 60** (`floor/floor.py`, `floor/reading.txt`; see "Floor reading" below).
**The floor's value is measured, not chosen (L3):** pilot 2 reads coverage of the new estimator
and variance against node Kish on every cell, fitted density, and the floor is the smallest value
at which every supported cell's coverage is at least 0.93 with its MCSE. Review 1's estimate: 50 to
60 (excludes alarm n = 2,000 dose 4.0, node Kish 32 to 36; keeps n = 4,000 at about 62 to 70).
Rejected: a tail-index (Hill) guard, because the dial (finite fifth moment) under-covers like the
alarm law at matched Kish, Hill cannot tell 3.78 from 4.5 at n = 2,000, and after the fix only
`E[H^2]` matters; a sample-to-node Kish ratio, which only adds noise to the node Kish.

**Candidate V3 for the one-step's own tail shortfall (piloted, not adopted):** for binary `Y`,
`E[H^2 (Y - Q)^2 | W] = int w^2 Q (1 - Q) / g da`, which the node pass already evaluates; the
node-integrated variance `Pn[int w^2 Q(1-Q)/g da] + Var_n(int w Q*)` (Tran, Petersen, Schwab and
van der Laan 2023, J Causal Inference; read first-hand before citing). With the true `g` it
covers 0.95 to 0.98 at dose 4.0 to 4.25, with intervals 1.4 to 1.7 times wider there and about the
same width elsewhere. Open: its behaviour with the fitted density, continuous outcomes (needs a
conditional-variance model), and the band, whose multiplier draws need per-row influence curves.
Pilot 2 reads it on the B arm; it is adopted only if it beats the node-Kish floor on statistical
merit there, and then the plan says how the band uses it.

## Pilot 2 (before plan review 2)

The A1 driver's laws and seeds, the library's fitted density (not the true `g`), and every
candidate computed from the same fit: current TMLE, weighted TMLE with the initial-`Q` and the
`Q*` residual, the one-step, V3, and the node Kish per pair.

| cell | why |
| --- | --- |
| alarm (a) n = 2,000 and 4,000, dial, contrast | A1's gated cells |
| alarm (b), the registered `hazard_learner(2)` | the fitted tail |
| alarm, misspecified `Q` (logit without `sin a` and `W2`) | `eps = O(1)`: targeting does real work |
| alarm, linear fluctuation | a `supported` configuration (A1: 0.54 to 0.58) |
| registered law, `strata=["V"]` | strata path |
| alarm (a) n = 1,000 | the floor's low end |

R = 800 per cell (paired MCSE about 0.004 to 0.01; absolute coverage still read against A1).
Results go to `pilots/p02/`.

## Pilot 2 reading (`pilots/reading-p02.txt`, 400 fits per cell, A1 seeds from replicate 400)

Fitted density on every cell. "w0" is the weighted TMLE with the initial-`Q` residual.

- **w0 tracks the one-step everywhere**, within one paired MCSE at almost every pair: on the B arm
  (registered hazard learner) it reads 0.948 and 0.935 at dose 4.0 against the one-step's 0.922;
  with a misspecified `Q` (eps = O(1)) 0.943 and 0.948 against 0.948 and 0.950, where the current
  TMLE reads 0.885 and 0.880; on the linear fluctuation 0.917 and 0.920 against the current 0.595
  and 0.568. The `Q*` residual ("w*") trails w0 by 0.02 to 0.08 at low Kish: the variance choice
  (initial-`Q` residual) stands.
- **What is left is the one-step's own shortfall at low node Kish:** pooled over every cell, w0
  covers 0.914 at node Kish below 35, 0.931 at 35 to 50, 0.913 at 50 to 65 (503 fits), 0.931 at
  65 to 80, 0.941 at 80 to 120 and 0.943 to 0.953 above. The floor is read from these bands in plan
  review 2 (pilot 2's alarm n = 4,000 seeds read the one-step at 0.90 to 0.91 where A1's 4,000
  fits read 0.93, so the floor must be read with A1's absolute levels, not these seeds alone).
- **V3 (node-integrated variance) over-covers:** 0.95 to 0.99 at dose 4.0 to 4.25 and 0.96 to 0.98
  at some Kish-175 pairs. It is not adopted; the label answers the low-Kish shortfall.

## Floor reading (`floor/reading.txt`)

Method. Pilot 2's 400 seeds read low against A1 on several cells, so absolute levels come from A1
(1,600 to 4,000 replicates per pair, same laws, fitted density): for each pair and floor `F`,
A1's one-step coverage among fits with node Kish at least `F`, plus pilot 2's paired
(w0 - one-step) gap among its fits with node Kish at least `F`, MCSEs added in quadrature. A pair
is read at `F` only with at least 100 supported A1 fits (and 25 pilot fits). Pairs pilot 2 did not
run (the `twin` cell, some dial and contrast doses) are read from the one-step alone, which w0
tracks within its paired MCSE wherever both were run. Rule (L3): the smallest `F` at which every
pair read reaches 0.93 within one MCSE.

| `F` | worst pair (estimate, MCSE) | rule |
| --- | --- | --- |
| 30, 35 | alarm n = 4,000 (1.2, 4.25): 0.895 (0.012), 0.900 (0.016) | fails |
| 40 to 55 | twin (0.8, 4.0): 0.915 (0.008) to 0.903 (0.025) | fails |
| **60** | alarm n = 1,000 (1.2, 3.5): 0.922 (0.009); twin dose 4.0 has under 100 supported fits | **passes** |
| 65, 70 | alarm n = 1,000 (1.2, 3.5): 0.921 (0.009), 0.920 (0.010) | fails by 0.001 |
| 80 to 100 | alarm n = 4,000 (0.8, 4.0) 0.910 (0.024); then alarm-lin (1.2, 3.5) 0.928 (0.007) | passes |

Without the twin cell the rule passes from 40 (worst alarm n = 1,000 (1.2, 3.5), 0.924). Reading:

- **Twin dose 4.0 is not a Kish matter.** The twin law (alarm, dose support [0.5, 5.5]) has a
  higher population Kish at dose 4.0 than alarm n = 2,000 (41 against 33 at (0.8, 4.0)) yet its
  one-step covers 0.913 to 0.915 at every floor from 30 to 50 (sd/SE 1.31 against 1.23; bias
  -0.24 SE on both). Node Kish does not order the one-step's tail shortfall across laws; at a
  fixed law it does. A floor of 60 leaves twin dose 4.0 with about 5% of fits supported. The
  residual mechanism (a variance estimate that runs low under heavy-tailed `H`, which V3 corrects
  but over-shoots) is the one-step's own and is shared by every Wald interval built on `H`.
- **Alarm n = 1,000 (1.2, 3.5) reads 0.92 to 0.925 at every floor up to 90** (median node Kish
  88): a finite-n shortfall the floor cannot reach without unsupporting the pair wholesale (at
  `F` = 100 it keeps 289 of 1,590 fits and reads 0.955). It sits in G1's [0.92, 0.93) band, not a
  finding (below 0.92). The 65 and 70 "fails" are this pair moving by 0.001: the rule is read at
  the smallest passing `F`, 60, and the acceptance study re-reads it directly.
- What `F` = 60 unsupports: alarm n = 2,000 dose 4.0 and contrast (0.5, 4.9) (node Kish 32 to
  38) entirely; alarm n = 4,000 dose 4.0 (62 to 70) keeps 2,392 to 3,266 of about 3,950 fits. This
  matches review 1's estimate (50 to 60).
- The acceptance study reads w0 itself on every A1 cell including twin. If any pair falls below
  0.93 within MCSE there, the floor is re-measured from the acceptance data by the same rule (not
  chosen), and a pair below 0.92 is a finding, as G1 states.

## The continuous MSM (X158-F2): decide before F2 registers

F2 part A builds the MSM's node covariate `h phi / g`, the same unbounded structure, and F2's
regeneration is declared and queued. Before F2's PR merges, a probe runs the MSM on the alarm law
(oracle `Q`, true and fitted `g`, n = 2,000 and 8,000) with the current and the weighted submodel.
Decision rule, declared now: if the weighted variant's paired coverage gain is at least 0.02 at
any slope or intercept, the change joins F2 part A before F2 regenerates (one regeneration, not
two); otherwise the MSM is noted as checked and F2 proceeds.

**Outcome (`msm-probe/reading.txt`): the rule is met.** The current MSM submodel's library fit is
reproduced exactly (max |dbeta| 1.2e-11). On the tail interval [1.5, 4.0] the weighted variant's
paired gain is +0.022 to +0.037 (MCSE 0.004 to 0.005) at both coefficients, at n = 2,000 and
8,000 with the true `g`, and +0.030 with the fitted interval-normal density; the current slope
covers 0.909 and 0.915 and does not improve with n, while the weighted variant and the one-step
cover 0.947 to 0.958. The mechanism is the same saturation (median max node shift 67 to 79 on the
logit scale; 96% of tail fits pin node cells at the 0.9995 bound). So the weighted fluctuation
joins F2 part A on `claude/x158-f2`, F2's queued runs were stopped, and F2's study is re-pinned
after the change (Rev 8, a design re-check of the changed commit only). F2 merged (cleverly-tmle
#1122) with the weighted fluctuation and the **targeted** residual `Y - Q*` in the MSM influence
curve.

**MSM residual (`msm-resid/run.py`, `msm-resid/reading.txt`).** The F6 MSM probe used an oracle
`Q`, where `eps = O(n^-1/2)` and the two residuals barely differ, so it could not test the residual.
The residual probe reruns the weighted MSM on the alarm law (true `g`, intervals tail [1.5, 4.0]
and interior [1.5, 3.5], R = 2,000 per configuration) with a misspecified `Q` (logistic in `A`,
`W1`, so `eps = O(1)`) at n = 2,000 and 8,000, and with the oracle `Q` at n = 2,000, computing the
SE with both residuals from the same fit:

| `Q`, n | coverage, `Q*` residual | coverage, initial-`Q` residual | paired gain (MCSE) | sd/SE `Q*`, initial |
| --- | --- | --- | --- | --- |
| mis, 2,000, tail | 0.950, 0.945 | 0.956, 0.955 | +0.0065 (0.0018), +0.0105 (0.0023) | 1.01-1.02, 0.99 |
| mis, 2,000, interior | 0.947, 0.945 | 0.952, 0.949 | +0.0045 (0.0017), +0.0035 (0.0013) | 1.03, 1.01 |
| mis, 8,000, tail | 0.949, 0.951 | 0.954, 0.960 | +0.0050 (0.0016), +0.0085 (0.0021) | 1.01-1.02, 0.99-1.00 |
| mis, 8,000, interior | 0.951, 0.950 | 0.955, 0.952 | +0.0035 (0.0013), +0.0025 (0.0013) | 0.99-1.00, 0.98-0.99 |
| oracle, 2,000 | 0.944-0.947 | 0.947-0.950 | +0.0010 to +0.0030 (0.0007-0.0012) | 1.01-1.03, 1.01-1.02 |

(intercept, slope in each cell.) Both residuals cover within about 0.005 of 0.95 here; the `Q*`
residual's SE runs 1 to 3% short everywhere and the initial-`Q` residual's is within 2% of the
replicate sd, with a positive paired gain in every configuration (largest at the tail slope with
`eps = O(1)`, which does not shrink from n = 2,000 to 8,000). The one-step tracks the initial-`Q`
residual. **Decision: the MSM influence curve switches to the initial cross-fitted `Q` residual
with the integral term at `Q*`**, the same variance as the curve (Q1), on statistical merit and so
that one rule covers every dose-response target. F2's study is regenerated with part A's
regeneration (one run, see below); its verdicts are not expected to move (its n = 8,000 cells read
0.944 to 0.957 with the `Q*` residual), but its recorded SEs do.

## Part A scope, tests and regeneration

- Code: `_CellRows` and `solve_fluctuation` (covariate `w`, weights `omega H / w`); `_node_pass`
  (shift by `eps w(nodes)`; `g` at the nodes is still read for the zero and minimum checks);
  line 1810; `target_pair` (the reference); `node_memory`'s array count if it changes; the
  variance; the continuous MSM's influence curve (initial-`Q` residual, F2's weighted fit is
  otherwise unchanged).
- Docs: `dose-response.md` "The estimator" (the submodel, the lemma and its conditions, the
  variance), "Support label" (node Kish, the measured floor), and the sources above.
- Tests and witnesses:
  - the linear Hájek identity above, exactly, on a misspecified initial `Q`;
  - bounded shift: `|psi - plug-in| <= |eps| max w` on the logistic path;
  - the EIF score at tolerance, with a mutation that drops the `1/g` weights and fails (from a start
    where `Pn[H (Y - Q)]` is nonzero);
  - per-stratum score zero, with a pooled-`eps` mutation that fails;
  - the SE uses the initial-`Q` residual, on data where `Q*` and `Q` differ materially, for the
    curve and for the continuous MSM (a mutation back to `Y - Q*` fails both);
  - the label reads node Kish against the floor 60, with a pair at node Kish just below and just
    above it;
  - `w = 0` and `g = 0` on the same row gives no NaN;
  - the old covariate, written inside the test (no alias remains), shows the saturation on a
    heavy-tailed toy and the new one does not;
  - the tiles stay bitwise equal to `target_pair`.
- Regeneration: the registered `dose_response` study (every cell), F2's continuous dose MSM
  study (the T16 dose rows), and `dose_response_npcausal`'s Python half, recorded in
  `band_rerun.REGENERATED`; R lanes follow and never block. `python -m tests.docs_impact` and the slow notebook
  test for the dose-response tutorial.

## Acceptance study (declared after pilot 2; Opus design review first)

The A1 driver at the fix commit, its validity check changed to the new reference, on A1's cells
and seeds (alarm n = 2,000 and 4,000, dial, contrast, B arm) plus the misspecified-`Q`, linear and
`alarm-a-1000` cells: G1's rule (supported-conditional coverage at least 0.93, a finding below
0.92), the interior C-check and its controls. The registered study's regeneration is the grid
evidence.

## Open questions for review 2

1. Floor 60 by the L3 rule, with twin dose 4.0 and alarm n = 1,000 (1.2, 3.5) read as above: is
   the reading sound, and is anything beyond the floor owed for a shortfall that node Kish does not
   order across laws (twin)? V3 is not adopted (over-covers 0.95 to 0.99).
2. The MSM residual switch and F2's regeneration (answered above; review the evidence).
3. Answered in Rev 2: the F2 probe moved the MSM (weighted fluctuation joined F2).
