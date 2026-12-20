# Review 1 of the X151-F5 0.2.12 plan (re-selection on the calibrated SE)

Reviewer: Opus design review, 2026-12-20. Subject: `plan.md` rev 0 at plans `8af9939bb8e`; library
`claude/x151-f18-calibrated-g` at `8e45c131`; D-F18-2 records at `b49b1822` / `bb684010`.
Nothing here ran longer than a minute. The repro scripts are quoted inline so they can be committed
with the next revision.

Counts: **2 blockers, 6 majors, 9 should-fix, 6 minors.**

## Verdicts on the three factual claims the plan rests on

**C-1. `scale_IS` has no supported EY1/ATE fit at F_is = 160: confirmed.** On the k20 variant of
both D-F18-2 blocks, scale_IS EY1 and ATE have c_lab median 33.9 (dev) / 34.0 (held), max 56.8 /
52.2. Supported fits: 0 of 600 in each block; fits with c_lab ≥ 160: 0. EY0 is supported on 599 /
600. `coverage()` returns `pass: False` at n = 0 (`tests/studies/sparse_arm_support.py:1354-1357`),
so F18 step 7's gate on scale_IS fails with certainty. See B-1 (iii) for why F_is = 40 does not
rescue it either.

**C-2. `multiplier.py:1693` (I11): the arithmetic is right, the severity is not.** Run on the F18
branch:

```python
# PYTHONPATH=src:. python band_repro.py   (wt-r1s)
from cleverly.datasets import make_binary_outcome
from cleverly.estimators import TMLE
from cleverly.inference.multiplier import median_bands, simultaneous_bands
from tests.conftest import FAST_KWARGS
frame = make_binary_outcome(300, seed=11)[0]
est = TMLE(**{**FAST_KWARGS, "estimands": ("ey1", "ey0", "ate")}).fit(
    frame, outcome="Y", treatment="A").single().estimates
kw = dict(random_state=0, n_replicates=10_000, band_scale="identity")
one = simultaneous_bands(est, **kw)
two = median_bands([est, est], est, **kw)  # two identical draws: must equal `one`
```

- Shipped m (1.020-1.027): critical 2.3217 (one) against 2.2969 (two); every width ratio
  0.9893 = 1/√m.
- Re-applying `LeverageCorrection(4, 30, 0)` (m = 1.5): critical 2.3217 against 1.96 (2.32/√1.5 =
  1.90, raised to the z floor by `_floored`); every band is **15.6% narrow** (ratio 0.8442).

So `median_bands` divides the multiplier out of the critical value whenever its **per-draw**
estimates carry a scaling `LeverageCorrection`. The same line also ignores the
`variance="switched"` branch of `_critical_std_error` (`multiplier.py:1295-1316`), which
standardizes a switched estimate by its curve's own SE.

**But no shipped path reaches it at `8e45c131`.** The callers are `tmle.py:5359` (only for a
repeated `effect_modification` projection), `longitudinal/estimator.py:10987`,
`longitudinal/structural.py:2725` and `study.py:4408` (narrowing a repeated longitudinal or
projection band). None of them carries leverage. `TMLE._leveraged` returns the report unchanged for
msm, effect_modification, regimes, policies, incremental, treatment_observation, learned_rule and
intermediate-value fits (`tmle.py:5090-5106`). The longitudinal engines never call
`with_arm_leverage`. A point TMLE with `repeats > 1` builds no band (`tmle.py:5338-5348`). The
public `median_bands` called on `result.repeats` is also safe: on a `repeats=2` TMLE fit the
combined estimates carry m = 1.027 / 1.020, but every per-draw estimate has `leverage=None`, so
the critical value reads uncorrected curves and the half-width takes √m once (critical 2.3348).

**Severity: latent wrong-result defect, should-fix, not a blocker.** It turns live the moment I10
(MSM or projection coefficients take the correction) or any change that stamps leverage on per-draw
estimates lands. That is exactly what section 8 item 2 proposes in the same PR. See S-1 for the
ordering and the witness.

**C-3. I12 (`replicate.py:726`): confirmed at function level.** `with_linearized(apply_leverage(est,
LeverageCorrection(20, 20, 2)), rw)` on a JK1 design: `replicate.influence_variance` /
`est.variance` = **1.2000 = m**, while `restamped.variance` is correctly uncorrected (the existing
test pins that part only). The diagnostic reaches users as `to_frame()`'s `influence_curve_std_err`
(`influence.py:2806`) and feeds `survival/result.py:851`. See S-2.

## Blockers

### B-1. The selection rule is aimed away from the gates the registered run reads

Step 1 of 5.6 takes the **narrowest** candidate that clears bars read with their SE: SE/SD fails
only when point + 1.28·SE < 0.97, which at R = 600 (ratio SE ≈ 0.03) accepts points down to 0.932.
Step 6/7 then gates on the 99% lower ends: SE ratio ≥ 0.92 at N = 2,000. That needs a point of
about **0.961** (0.92 + 2.576 × 0.0158) for even odds. The two rules disagree in exactly the region
the objective pushes the candidate into. The plan's own probe shows the effect: `out/passdev.txt`
joint pass probability of the readable gated set at F_is = 160 is **0.065 at b = −1, 0.131 at
b = 0, 0.227 at b = +1** (κ on). With κ off it drops to 0.015-0.065. The rule will pick b = −1
(every b passes the dev bars, `out/summ.txt`, and b = −1 is narrowest), which is the **worst**
registered forecast in the grid.

The top-ups in 5.7 do not repair this. More held draws sharpen a forecast; they do not move a true
SE/SD of 0.96 above the 0.961 threshold. (i) The guide fixes the forecast standard, and the plan's
0.80 is below it: `guide/studies.md:248-258` requires plug-in pass probability ≥ 0.90 per
calibration cell, a family product ≥ 0.95 at target, and an extended pilot plus diagnosis for
any reading below 0.90. (ii) Raising N lowers the lower-end threshold and is cheap on the cells
that bind. Recomputed with ratio SE ≈ 1/√(2N):

| N | threshold for 50% | P(pass) at true 0.96 | at 0.97 |
| --- | --- | --- | --- |
| 2,000 | 0.961 | 0.48 | 0.72 |
| 4,000 | 0.949 | 0.84 | 0.97 |
| 6,000 | 0.944 | 0.97 | 1.00 |

(iii) **scale_IS at a lowered F_is is not rescued by sampling.** At F_is = 40 only 71 / 600 dev
(73 / 600 held) EY1 fits have c_lab ≥ 40. At R = 2,000 that leaves about 237 supported fits, and
the CP99 lower end ≥ 0.92 then passes with exact probability **0.16 at a true coverage of 0.95**
(0.39 at 0.96). At F_is = 20 every fit is supported, and the dev forecast is 0.48-0.65
(`out/passdev.txt`).

**Fix.**
1. Add a constraint to step 1: a candidate passes only if every reading that step 6/7 will gate
   has a dev predictive pass probability of at least 0.90 on the registered reading at its
   registered N (`p_coverage`, `p_ratio`; `expected_supported` for N). Only then apply the
   narrowest-valid preference. This is a stricter rule, not a looser one, so D-F18-2's "read with
   SE" choice still stands.
2. Fix each gated cell's registered R *before* step 6 from the held forecast. Use N = 4,000-6,000
   for any reading whose held SE/SD is under about 0.98: today that means scale_rigidQ (0.960 /
   0.968), A3 ate (0.963), A3_0.12 ate[2 vs 0] (0.955) and IS_S0.03_3. That costs a few
   core-hours at 4.2 s a draw, against a 2,400 core-hour regeneration that a red run would repeat.
3. For scale_IS, size R from `expected_supported` at the chosen F_is, so the supported n is at
   least 2,000, or move it to reported (owner card O-3).
4. Replace V5 with the guide's rule (M-5).

### B-2. Block C does not fit the families that hold most of the red keys

Block C fits "TMLE in sample (estimated g), TMLE fold-evaluated (estimated g), DRTMLE (known g)".
The ledger tells a different story (`red_cells.CLAIMS["X151-F5"]`, counted on the branch; 540
keys, as the plan says). In few-cluster-arm-means, the **stacked** families (`tmle_stacked_*`,
`tmle_stacked_d5_*`) hold 181 of 313 keys, and the known-g TMLE families (`tmle_in_sample_known`,
`tmle_fold_evaluated_known`, `tmle_stacked*_known`) another 125 together. Few-cluster-floor-stacked's
85 property keys are **all** stacked (`stacked_estimated` 32, `stacked_known` 24,
`stacked_d5_estimated` 18, `stacked_d5_known` 11). Few-cluster-point-estimands' 62 keys span
`tmle_stacked`, `tmle_in_sample`, `tmle_fold_evaluated` and `drtmle_known`, including ratio
estimands (rr, or, paf, par, arms3_*) that read the contrast rule C3. The worst over-width in
`few_cluster_floor_stacked/properties.csv` is on `stacked_d5_estimated` (median 1.57-1.67 at
J = 4-9) and on the `*_fixed_bounds` families (median 1.80-2.48, shown up to 3.71 at J = 4). Block C
fits neither.

The selection can therefore pass every bar and still leave most of the inventory's keys unmoved
or unread. The regeneration that would reveal this costs 2,400 core-hours.

**Fix.** Enumerate block C as (study, family, law, J) tuples that cover every family carrying
ledger keys: stacked and stacked_d5 for both g modes, in-sample and fold-evaluated for both, and
drtmle_known. Read the ratio estimands of point-estimands through C3. Re-cost with the timing
smoke: a stacked fit is a fold-stacking refit, so 0.3 s a draw is not the right prior. If cost
forces a subset, pick one representative per (fold structure × g mode), and state why each omitted
family moves with one that was fitted.

## Majors

### M-1. The over-width bar is not the clause that makes the reds red, and it reads designed inflation as over-width

- **Not aligned with the owning gates.** I6, I8 and I9 are red on a **99% upper end of the SE
  ratio over 1.07**. I7's screen is 1.20 at the 99% end; the few-cluster clause 2 is a 1.20
  ceiling. A reading at a true 1.08 passes U = 1.10 with P = 0.97, and stays red in its own study.
  A reading at a true 1.15 fails the bar only with P ≈ 0.65 at R = 600 (fails when the point is
  over 1.138). The selection can pass while every H red stays red, and nothing forecasts that
  before step 7.
- **Ill-posed on small counts.** `half_width()` divides by the t quantile, so the SE ratio
  includes everything the factor puts into the variance. That includes HC3's +1/c over the
  unbiased level, and κ/c, which D6 put in the variance to *price a t term*. At c_fac = 10, K0
  reads √(1 + 4.42/10) = 1.20 on a perfect base SE. The bar therefore penalizes where κ sits (the
  variance rather than the df), not width. It also drives the choice toward whichever form moves
  the term out of the variance.

**Fix.** For each block H and block C reading, read the **owning study's own over-width clause**
at its registered R and file a held forecast of each owned red clearing (S-7). Keep U = 1.10 only
as a secondary guard on S/W readings, and state what it means for K0 at small c_fac.

### M-2. C2's "derived count" plugs a variance-bias count into the HC3 constant, which only coincides at w ≡ 1

The plan's formula (from `../plan.md` 6b.7 item 3) is the relative bias of the plug-in variance:
−(2A − B), with A = Σw³h⁴/(Σwh² · Σw²h²) and B = Σw²h⁴/(Σwh²)². I re-derived it from
E[ê²] = σ²(1 − 2wh²/S + h²T/S²), and it is right. C2 then sets c_w = 1/(2A − B) and keeps
m = 1 + (2 + b)/c_w. Expanding the weighted HC3 (dividing by (1 − ℓᵢ)², ℓᵢ = wᵢhᵢ²/Σwh²) gives a
factor over HC0 of **1 + 2A** to first order, and the unbiased (HC2-level) factor is 1 + (2A − B).
At w ≡ 1, A = B = 1/vs and all three line up (1 + 2/vs, 1 + 1/vs). For w ≠ 1, 2/c_w = 4A − 2B ≠ 2A.
The "2" is the HC3 convention (6b.2 says so), and it does not carry over to the bias count. The
plan's "Both are derived, not tuned" (4.3) is therefore true of the order only.

**Fix.** Write the weighted factor as the first-order weighted jackknife (1 + 2A) plus
b·(2A − B), or another form derived in one place, and make b's meaning explicit. The unit witness
must compare against a **numerical delete-one refit of the weighted fluctuation** on a weighted
law, not only "C2 = vs at w ≡ 1" (which every candidate satisfies). Do the same for C3's ATT/ATC
pooled column if C3 touches it.

### M-3. K1's derivation does not match its definition, and D6's own result argues against its premise

- The shipped reference is t(min(F1 df, c_lab − 1)) (plan section 1). "The t term the reference
  does not already carry" is therefore κ(1/c_fac − 1/(min(F1 df, c_lab − 1) + 1))₊. K1 subtracts
  only F1's term. Without an F1 reference, the derived form is D6's **transfer**
  (`cluster_arm_allowance`, `_arm_leverage.py:101-138`), not the bracket K1 keeps.
- D6 tested exactly the pure-t transfer and it **failed**: A1 pooled contrast 0.9414, arm mean
  0.9401 (`../d6/result/result.md:12`). On ~100-cluster laws the needed term exceeded the t term.
  That was on the pre-R1s base SE, so it may pass now, but the plan must cite it rather than assert
  that κ duplicates the t.
- The supporting probe measures the wrong condition. `f1binds.py` counts df < c_lab − 1, but K1 is
  zero only where F1 df ≤ c_fac − 1, and c_fac is often a third of c_lab. Re-read on the dev k20
  records (script `k1share.py` below):

| cell | F1 binds | K1 = 0 | K1/K0, median on binding fits |
| --- | --- | --- | --- |
| L0.04_id | 0.95 | 0.03 | 0.22 |
| L0.03_id | 0.69 | 0.03 | 0.22 |
| L0.01_id / L0.02_id | 0.33 / 0.35 | 0.07 / 0.04 | 0.10 / 0.14 |
| ATT30_*_id | 0.35-0.36 | 0.30-0.33 | 0.00 |
| L0.12_id, scale_L0.0065_id, iid_equal100 | 0.00 | 0.00 | n/a |

  On the L-laws K1 keeps 10-22% of κ where F1 binds. The statement "where it binds, κ prices the
  t penalty twice" holds for ATT30 only.
- **Most of K1 can be read now.** Where F1 binds, the stored df *is* F1's df, so K1 is exact on S.
  Where it does not, F1 df ≥ c_lab − 1, which brackets K1 in [κ(1/c_fac − 1/c_lab)₊, κ/c_fac]. If
  both ends of the bracket give the same verdict, S′'s refit is unnecessary for that cell.

**Fix.** Add two shapes to the grid: "transfer" and the reference-aware transfer
κ(1/c_fac − 1/(df_shipped + 1))₊. Both are post-processings of S, because c_fac, c_lab and df are
stored. Correct sections 3 and 4.2, and run the bracket before committing S′'s 3.5 core-hours.

### M-4. K2 has no law that can show its target failure, and it jumps at 40 clusters

F1 sets a reference only below `FEW_CLUSTER_THRESHOLD` = 40 (`cluster.py:1603-1610`,
`_inference_status.py:149`). K2 therefore moves the factor from vs_cl to the row count on every
fit with K < 40 and leaves it on vs_cl at K ≥ 40. Two consequences:

- The width jumps between 39 and 40 clusters, by up to √(1 + 4.42/c_fac) against √(1 + 2/c_row).
  That is non-monotone in K.
- The stated risk, "a sparse arm at few clusters loses its correction", has no cell that can
  show it. Block C's laws do not have a sparse arm at J ≤ 10, and S's sparse clustered cells have
  K in the 30s or more. F5 6b.3 itself found that fits needing the cluster count are short on the
  row count (ATT30_*_id EY1 0.929-0.935, pre-R1s).

**Fix.** Add a witness: a few-cluster law (J ∈ {6, 10, 20}) with a sparse treated arm (c_lab near
F), in block C, with a pass condition that K2 must meet. Report widths at J = 36-44 for K1 and K2.
If K2 survives only through the over-width bar, say so in the result.

### M-5. V5 and the joint figure: the guide already settles this, and the arithmetic understates the joint

- See B-1 (i). `guide/studies.md:248-258` and `guide/step-prompts.md:126, 422` already set the
  standard: ≥ 0.90 per calibration cell (plug-in), family ≥ 0.95 at target, extend the pilot below
  0.90, and diagnose a confirmed departure before the declaration. V5's three options all depart
  from it. It is not an owner choice.
- The 0.152 is the product of 8 readings that treat EY1 and the ATE of the same cell as
  independent. On scale_rigidQ the ATE is dominated by the sparse arm, so the cell's joint is
  closer to min(0.423, 0.484) than to 0.205, and the true joint is roughly 0.25-0.30. That is still
  far below the guide, so the conclusion stands. The figure should come from a simulation over the
  held draws (resample each cell's held draws jointly across its estimands), not from a product.
- I recomputed (`out/passprob.txt`): 0.985 × 0.851 = 0.838 for scale_L0.0065_noid EY1; the
  8-reading product is 0.1524; and existing gated readings 0.060 / 0.152 = 0.395, matching
  "about 0.39". The section 6 thresholds also check out: coverage ≥ 0.933, ratio ≥ 0.961 at
  N = 2,000, P(ratio) 0.88 / 0.71 at 0.98 / 0.97, against the plan's 0.86 / 0.69.

**Fix.** Drop V5. File per-reading plug-in probabilities, a simulated family figure, the N each
reading needs, and a diagnosis note for each confirmed departure (scale_rigidQ: dev 1.045, held
0.960).

### M-6. Inventory: I10 is one of nine compositions that skip the correction and the label

`TMLE._leveraged` returns the estimates unchanged, with **no correction and no
`sparse_arm_plugin` label**, for any fit with regimes, policies, incremental, msm,
effect_modification, treatment_observation, an intermediate value, a learned rule, or a
non-discrete treatment (`tmle.py:5090-5106`). Every one of these that reads inverse-propensity arm
weights ships a supported interval on a sparse arm with no correction. The plan lists MSM only.

**Fix.** Add one inventory row per composition. For each, give the decision: corrected (with a
derived count and a witness), labelled with `NO_ARM_COUNT_REASON`, or exempt with a reason. The
CLAUDE.md rule applies: refuse or label an unsupported composition, do not approximate it. For MSM
coefficients, the "contrast rule over the arms the design reads" (section 8 item 2) is not
derived. A coefficient's IC weights each arm by its row of the design inverse, so a share-weighted
count needs those weights. Without that derivation, label it; do not correct it.

## Should-fix

- **S-1 (I11).** Keep the fix: `_critical_std_error` at `multiplier.py:1693`. Land it **before or
  with I10**, which is what makes it reachable. Use a witness with m ≈ 1.2 (critical 2.32 → 2.12,
  above the z floor) as well as m = 1.5. At 1.5 the floor masks part of the loss (1.90 → 1.96).
  Add a switched-variance member to the same witness. Correct the I11 row: the band loses the
  multiplier only when per-draw estimates carry one, which no shipped path does today.
- **S-2 (I12).** Confirmed as above. The witness is `to_frame()["influence_curve_std_err"]` on a
  linearized replicate fit with m ≠ 1, equal to the uncorrected curve SE. The mutation is the
  current body.
- **S-3 (I3/I4 counts).** The branch has **10** F5 strict xfails, not 9: the plan misses
  `test_rm19_one_sided_increment_diagnostic.py:1318`, which reads the regenerated
  `tests/canonical/drtmle/replicates.parquet`. Also list the pins
  (`test_few_cluster_floor_design.py:1837`, `test_few_cluster_point_estimands_record.py:201`). The
  two witness xfails (`test_few_cluster_arm_means_design.py:684` and
  `test_few_cluster_floor_stacked_design.py:289`) **fit live** (`_se_over_sd()` < 3.0 against the
  3.63 the reason cites). They flip at step 5e, when the constants change, not at step 7, so 5e
  must re-run and re-declare them. If I9 clears, `OWNED_PARAMETRIC_KEY` and
  `EXCEPTION_DECISIONS` in `test_red_cell_ledger.py:147-171` and `ACCEPTED_BY_EXCEPTION` need the
  same change.
- **S-4 (C3 definition).** Define s as the treated arm's share of the **residual** (leverage-shrunk)
  part of the contrast's IC variance, computed in the library from h and the targeted residuals.
  `se₁²/(se₁² + se₀²)` from `se_ic` includes each arm's plug-in Q-term and ignores Cov(IC₁, IC₀),
  so the emulation estimates a different quantity. Specify RR/OR/PAF on their delta-method (log)
  scale and the multi-arm contrasts. Keep the `LEVERAGE_FACTOR_COUNT_MIN` floor on every new count.
- **S-5 (block C pooling).** `se_ratio` computes mean(hw)/sd(psi) over its mask. Pooling J values
  whose ψ SDs differ makes that a ratio of mixtures. Pool per-cell ratios (or standardize by each
  cell's SD) and pool coverage as counts.
- **S-6 (H reds F5 can't reach).** Compute, from each red's record, how much of its SE comes from
  F5 (m − 1). I8: F5 raised the SE by 0.45%, so C3 can remove at most that against an upper end
  0.0014-0.0037 over 1.07. It may clear by noise or not at all. If F5's share is below the excess,
  record it and route the red rather than claim it as "Selection".
- **S-7 (held read of the selection's own bars).** 5.7 reads only the registered gates on the held
  block. Read every 5.5 bar and every owned red's own clause there too (M-1), and declare the
  response in advance (for example, a held failure of a dev-passed bar returns the plan to review;
  nothing reselects). This is the winner's-curse check, and it is also the forecast of how many
  reds step 7 clears.
- **S-8 (vacuous passes).** A bar "read with its SE" passes any reading with small n: the CP upper
  end at n = 0 is 1. That matters for the floor and F_is rungs (at r = 160 the in-sample group is
  nearly empty) and for in-sample cells. Set a minimum n per reading. Below it the reading is
  "unread" and listed, never a pass.
- **S-9 (held already read).** `probes/passprob.py` read the D-F18-2 held block at today's
  constants. Say so in the plan and state that no grid or bar choice used it. Otherwise the held
  forecast in 5.7 is partly contaminated.

## Minors

- **m-1.** The I1 numbers omit `stacked_d5_estimated` (median to 1.67) and the `*_fixed_bounds`
  rows (median to 2.48). The fixed_bounds rows hold no ledger key, but the regeneration moves them.
- **m-2.** "F1's t binds on 33-95%" should say what "binds" means (df < c_lab − 1) and that it is
  not K1's zero condition (M-3).
- **m-3.** The 5.5 pooled-coverage bar is a point (< 0.945), not "read with its SE". Fine at
  n ≈ 20,000; say so.
- **m-4.** The section 6 table's "ratio SE about 0.016" assumes near-normal ψ. On sparse-arm cells
  the bootstrap SD is larger, so derive the per-reading threshold from the stored `ratio_ci99`, as
  `passprob.py` does.
- **m-5.** In-sample rung readings that ignore labels condition on c_lab ≥ r. That is a selected
  subsample (scale_IS at r = 40 is the 12% of draws with the larger arm). Say that the reading is
  conditional.
- **m-6.** The task brief names `tests/canonical/red_cells.py`, which does not exist. The plan's
  `tests/studies/evidence/red_cells.py:1202` is right.

## What is exact, and what needs new draws

- **Exact re-reads of S:** b; κ size under the bracket; the transfer shape; K1 on F1-binding fits;
  all floors (F, F_att, F_is); the k_min variants. The record holds every input. `parity.py`
  matched 16,440 records to < 1e-8, and the only path from b or κ to the interval is m
  (df = min(F1, c_lab − 1) does not move with b or κ).
- **Bracket only on S:** K1 on non-binding clustered fits.
- **New fields (S′):** F1's own df, C3's residual share. Not stored, and not emulable exactly.
- **New draws:** blocks W, H and C (C must fit the families of B-2), the K2 witness of M-4, and the
  extra registered R of B-1.

## Decision cards

V1-V5 are design calls the plan should make on merit:

- **V1:** the over-width bar uses each owning gate's clause (M-1). Gating over-width in the
  registered run (option 3) widens the claim, so leave it out and report it.
- **V2:** derived counts, once M-2 and S-4 make them derived.
- **V3:** the K shape is chosen by the grid with the transfer shapes added (M-3).
- **V4:** one reading, the one the code runs, consistent with D-F18-2. Record it in the step-6
  declaration; it is not a choice.
- **V5:** `guide/studies.md` governs (M-5).

Genuine owner choices:

- **O-1.** The go for step 5c at its re-costed size: B-2's families and B-1's extra R will raise
  it above 40 core-hours.
- **O-2.** The fallback if no derived K shape brings few-cluster J ≤ 6 under its clause-2 ceiling.
  Options: ship K2 (empirical, M-4), keep the over-width red under an owned exception, or narrow
  the claim at J ≤ 6.
- **O-3.** scale_IS: gate it at the chosen F_is with R sized for about 2,000 supported fits, or
  move it to reported. Moving it narrows F18's approved step 7.
- **O-4.** A gated reading with a *confirmed* departure after diagnosis (scale_rigidQ's SE ratio,
  if the held top-up confirms it): gate it at a larger N, or report it. This is a claim-scope
  question, not a sizing one.

## Probe used for M-3

```python
# k1share.py: K1/K0 on the D-F18-2 dev k20 clustered records (records only, no fits)
import gzip, json, glob, sys, collections, numpy as np
res = collections.defaultdict(list)
for root in sys.argv[1:]:
    for p in glob.glob(f"{root}/dev/*.jsonl.gz"):
        cell = p.split("/")[-1].rsplit(".", 3)[0]
        if not (cell.endswith("_id") or cell in ("iid_equal100", "ct_equal100")):
            continue
        for line in gzip.open(p, "rt"):
            for est, v in json.loads(line)["variants"]["k20"].items():
                if not (np.isfinite(v["c_lab"]) and np.isfinite(v["c_fac"]) and v["allowance"] > 0):
                    continue
                cf, cl, df = v["c_fac"], v["c_lab"], v["df"]
                binds = abs(df - (cl - 1)) > 1e-9
                lo = max(1 / cf - 1 / (df + 1), 0) * cf if binds else max(1 / cf - 1 / cl, 0) * cf
                res[cell].append((binds, lo, lo if binds else 1.0))
for c, rows in sorted(res.items()):
    a = np.array(rows, float); b = a[:, 0] == 1
    print(c, len(a), b.mean(), np.mean(a[:, 2] == 0), np.median(a[b, 1]) if b.any() else None)
```

## Remediation (plan rev 2)

| finding | adopted or rejected | section changed | reason, where not adopted as written |
| --- | --- | --- | --- |
| C-1 | adopted | 4.4, 5.6 step 2, 6.4, card O-3 | |
| C-2 (I11 severity) | adopted | 2 (I11), 8 item 1 | |
| C-3 (I12) | adopted | 2 (I12), 8 item 3 | |
| B-1 | adopted | 5.6 step 1 (b), 5.7, 6.2-6.4 | The dev read shows the constraint binds only on scale_IS at F_is = 160 (`out/sel2_160.txt`); the held read finds the departures (scale_rigidQ on every candidate), so the guide's extended pilot (5.7) and card O-4 carry the rest. Cells are also sized at target (guide rule; `out/targetsize.txt`): the scale cells move from 2,000 to 2,400-3,600 |
| B-2 | adopted | 2, 5.3 (block C table), 5.8 | Every family carrying a ledger key is fitted, plus `*_fixed_bounds`. Stacked main fits time at 0.02-0.03 s (`pilot-timing.csv`); `drtmle_known` at 0.74-0.87 s dominates, so C costs about 25 core-h, not 10 |
| M-1 | adopted | 5.4, 5.5, 5.6 step 1 (i) and step 6 | Owned clauses rank eligible candidates rather than bar them: over-width falls with width, so a bar on it cannot pick a wider candidate, and a red it cannot clear goes to O-2 or its route. U = 1.10 stays as a guard on S′ and W, with the K0 note |
| M-2 | adopted, different form | 4.3, 5.2 | The factor is m = 1 + 2A + b·B, not (1 + 2A) + b·(2A − B). HC3 over HC0 is 1 + 2A; the unbiased level is 1 + 2A − B; so HC3 − HC2 = B. With b·B, b = −1 is unbiased and b = 0 the jackknife, as unweighted. The review's form at b = −1 gives 1 + B over HC0, which leaves a relative bias of about 2(B − A) against the truth (zero at w ≡ 1, nonzero whenever A ≠ B). Both agree at w ≡ 1. Witness: a weighted delete-one refit, as asked |
| M-3 | adopted | 3, 4.2 | K1 is redefined as κ(1/c_fac − 1/(df_ref + 1))₊ with df_ref the shipped min(F1 df, c_lab − 1). That is the review's derived form and the `rt` shape, exact on S, so S′ is not needed for K. The F1-only form is bracketed on S (`rt`, `k1hi`): same verdicts at κ = 2.42 for every b; at κ = 1.21 they differ only at b = −1 (contrast stratum). D6's A1 failure is cited |
| M-4 | adopted | 4.2, 5.3 (C-e), 9 (O-2) | K2 is dropped from the candidates: it has no derivation and jumps at 40. It is measured only for O-2. K1 is continuous at 40 to first order (4.2). The sparse-arm few-cluster law at J ∈ {6, 10, 20} is an eligibility witness for every shape |
| M-5 | adopted | 6.3, 6.4; V5 removed | Simulated at the at-target N: b = 0 K0 F_is 160, product 0.612, simulation 0.251; b = −1 K1, 0.195 / 0.125 (`out/joint2_target.txt`). The simulation can read below the product because it carries the pilot's own uncertainty as well as the EY1-ATE correlation |
| M-6 | adopted | 2.1, 8 item 2 | Regimes are corrected (an arm indicator; static regime ≡ arm mean). Learned rule, policies, incremental, MSM, effect modification, treatment observation and intermediate value are labelled below F. Non-discrete treatment and the longitudinal engines are exempt (no arm row count) and documented |
| S-1 | adopted | 8 item 1 | |
| S-2 | adopted | 8 item 3 | |
| S-3 | adopted | 2 (I4), 7 (5e), 8 item 7 | |
| S-4 | adopted | 4.3 | Extended to every contrast through the delta-method gradient γ_a; s_a is computed in the library, which is why S is refitted (S′) |
| S-5 | adopted | 5.4 | |
| S-6 | adopted | 2 (preamble, I5-I9) | I8 is routed: C3 cuts its SE by about 0.03% against an excess of 0.0014-0.0037 |
| S-7 | adopted | 5.7 | |
| S-8 | adopted | 4.4, 5.4 | n ≥ 200; below it a reading is unread and listed |
| S-9 | adopted | 6.4 | `joint2.py` also read the held block for three candidates; that is stated too, and flagged readings file on held plus a fresh extended pilot |
| m-1 | adopted | 2 (I1) | |
| m-2 | adopted | 3 ("Where F1's t binds") | |
| m-3 | adopted | 5.5 | |
| m-4 | adopted | 6.1 | |
| m-5 | adopted | 3 (F_is row), 9 (O-3) | |
| m-6 | no change needed | | The plan already cited `tests/studies/evidence/red_cells.py:1202` |
| V1-V4 | adopted as decisions | 4.2, 4.3, 4.6, 5.5, 6.1 | |
| V5 | adopted (removed) | 6.2-6.3 | |
| O-1 to O-4 | adopted as cards | 9 | O-1 re-costed: step 5 about 70 core-h, cap 86 |
