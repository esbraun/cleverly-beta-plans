# X6 plan review (rev 1)

Reviewer: adversarial statistical and code review, 2026-11-13. Code read at cleverly-tmle
`d25c4631`. Plan read: `rows/X6/plan.md` rev 1, `rows/X6/exploratory/*`, `rows/X6/progress.md`,
X70 `sources.md` section 2 (`origin/main`). Accepted items in the brief are not re-raised.

**Exploratory check run for this review.** `/tmp/claude-0/x6-review/diag.py` is the plan's
`x6_early_diag.py` with one fold seed (`SPLITS = (0,)`). It ran on 193 fresh draws of the base law,
seeds `SeedSequence((20261113, 6, r))` for r = 10000 to 10600, a stream no declared study reads,
with one thread per process and about 30 minutes of wall time on 4 processes. Readers:
`/tmp/claude-0/x6-review/ci.py` gives the paired ratio of mean SEs with a draw bootstrap, and
`read.py` reads it against `continuous_survival_law.efficiency_sd`. Rows: `out_*.csv`. No error
rows.

## Blockers

### B1. The PV variance runs below the IC variance at the gated middle time, so the regeneration is predicted to fail a registered row

The plan states that the PV mean SE is "close to the IC's (ratio 0.99 to 1.04)" (2.1.2) and
"within 1% to 4% of the IC's" at the gated times (2.1.4). It also says the PV "repairs M1 without
widening the gated rows" (8.1). The study's SE ratio is mean SE over SD, so the ratio that matters
is mean PV over mean IC. The range 0.99 to 1.04 is the mean of per-draw ratios, and only at
t = 0.46 (`early_read.out`). The plan's own `max_ratio.out` gives a different picture at t = 1.12:
treated cause 2 has 1.038/1.093 = **0.950**, RD cause 2 has 0.961 and control cause 1 has 0.968.
The direction is down, and the plan never states it.

My 193 fresh draws, shown as mean PV / mean IC with its 95% draw-bootstrap interval:

| target at t = 1.12 | PV/IC | registered IC SE ratio (`summary.csv`) | predicted PV SE ratio | pass probability at R = 7,586 (`calibration_pass`) |
| --- | --- | --- | --- | --- |
| treated, cause 2 | 0.965 (0.937, 0.993) | 0.978 | 0.944 | 0.22 |
| RD, cause 2 | 0.974 (0.953, 0.994) | 0.987 | 0.961 | 0.93 |
| control, cause 1 | 0.974 (0.961, 0.986) | 0.991 | 0.965 | 0.97 |
| RD, cause 1 | 0.983 (0.972, 0.992) | 1.003 | 0.986 | 1.00 |

Two independent runs agree that the PV mean sits 3% to 5% under the IC mean in the sparse cell at
the gated middle time. One is the plan's 260 draws (0.950) and the other is my 193 draws
(0.965). Against the closed-form efficient SD, the IC mean reads 0.98 and the PV mean reads 0.95
in that cell. The registered run has the empirical SD at 0.984 of the efficient SD and the IC at
0.963. So the IC tracks the estimator's real spread and the PV falls short of it. The product of
the four pass probabilities is about 0.2. The 100 CPU-h local regeneration (5.2) is therefore
likely to turn a currently green gated row red. At the new studies' R = 3,200 a row at 0.944
passes with probability below 0.1.

**What this probably is, and why it matters.** At the true nuisances the PV equals P D² exactly
(T-a1, and `efficiency_sd` is the same formula in continuous time). It is a first-order quantity.
In a cell with about 32 events the realized squares in P_n D̂² also carry the variance of the
hazard's estimation error, which the estimator's finite-sample spread carries too. The PV drops it
by construction. That is a hypothesis, not a diagnosis. Either way the claim on which 8.1 rests
is contradicted by the plan's own data.

**Fix before part (a)'s code starts.** Read mean PV / mean IC at 1.12 and 2.32 on at least 1,000
fresh draws, and diagnose the gap: compare the PV at the true hazards with the PV at the fitted
hazards on the same draws. Then re-decide the default on that reading, with these candidates in
view:

- PV.
- The IC on the range-logit scale, with M1 handled by the declared floor.
- A PV with a finite-sample correction that the diagnosis justifies.

State the PV/IC ratios with their direction in 2.1.2 and 2.1.4, and size every study and the
regeneration at the predicted PV ratios rather than at 1.00.

## Majors

### M1. No gated cell exercises PV's model dependence under the default library

2.1.3 concedes that the PV drops the drift term when the hazard is wrong and the propensity is
right, which is the case where the IC variance keeps the TMLE's double-robust inference. V1 to V4
all keep the truth inside the default library: the law docstring says the `"interaction"` Cox
member holds it. V5 uses the grossly wrong `("treatment",)` library and is reported only.
`continuous_survival_support` labels every default-library fit `supported` whatever the law, and
on real data the default Cox library is always somewhat wrong. The default flip is therefore
validated only where its weakness cannot show.

Add a gated cell with a mild misspecification inside the default library, with correct propensity
and censoring. Examples are a time-varying cause-1 effect (non-proportional hazards) or a term in
X3² that no member holds, sized so the IC interval is predicted calibrated. Read PV and IC paired
on it.

### M2. The events-per-cell floor (5.1, 8.3) is not a sound reading of the ladder as declared

1. **Rounding.** "Rounded down to a multiple of 4" sets the floor below the smallest rung that
   passed. For example a 15.6-event pass gives a floor of 12, which labels unmeasured cells
   supported. Use the rung's value or round up.
2. **Monotonicity.** "Smallest rung whose rows all pass" lets a lucky pass at a low rung sit
   under a red rung above it. Require every rung at or above the floor to pass.
3. **Share.** Every rung sits at the first quartile (share 0.25) or later. Dropping the share
   floor makes a large-n fit at share 0.05 supported, at a share no cell measured. Keep a share
   floor at the lowest measured share (0.25), or add a lower rung.
4. **What drives the shortfall.** M2 is driven by weights, not events. Control cause 1 has 40 to
   41 events and reads 0.962. The 4,000-unit reported cell has about 160 events and reads 0.948
   with coverage 0.918 for RD cause 1 at 0.46 (`reported-cells.csv`, 400 draws). The claim "16
   fails, 32 passes" (8.3) rests on two points that are confounded with share. A red caused by
   weights would lift an events floor arbitrarily high, and the plan has no reading for that case.
5. **Undefined terms.** State whether `MEASURED_N` (n ≥ 1,000) stays. V3 at n = 500 implies it
   goes, but nothing says so. Also define rungs by observed events per arm and cause in a fit
   (what `continuous_survival_support` can read), not by expected events per 1,000. The rule
   itself, the smallest observed count by t over the arms and causes an estimate reads, is
   computable from the user's data. That part is sound.

### M3. The shipping rule for the PV default is not paired against the IC interval

The declared red-cell reading (5.1) withholds PV only if V1 and V3 are both red at the first
quartile and V2 or V4 is red at the median. V1 and V3 (8 to 9.5 events) are expected to be red
for any variance, and any other PV red just lifts the floor. So PV could ship as the default while
turning IC-green rows red, which B1 predicts. Declare a paired rule instead. PV ships only if it
passes every gated row that the IC range-logit interval passes on the same fits, and if it repairs
at least one row that the IC range-logit interval fails. Otherwise the default stays IC
range-logit.

### M4. 5.3's wrong-hazard control targets a failure the correct estimator must not show

The plan says: "Wrong hazard (treatment-only library) ... the bias must exceed the
standardized-bias margin". With the propensity right, the all-unit-tilt TMLE is doubly robust.
The registered study gates exactly that as a positive property
(`double_robustness/treated_c1__mechanism_correct`). Correct code therefore yields "uninformative",
and a bias would signal a defect, not a working control. Replace it with controls that can fail:

- **Targeting necessity.** The initial plug-in is biased under the wrong hazard while the TMLE is
  not.
- **Factual-tilt mutation.** `tilt="factual"` is biased under the wrong hazard.

### M5. Part (d): the support label and the cheaper design

1. **Support label.** The plan labels the cross-fitted bootstrap cell (B2) "by its own reading".
   No read source covers a bootstrap of a cross-fitted, discretely selected fit. Under
   `guide/science.md` (data-adaptive selection needs a new proof; missing theory blocks the claim
   it affects), a passing B2 cannot carry `supported` on study evidence alone. B2 stays
   experimental unless R3 supplies the theory. B1 (in sample, finite parametric library) is a
   standard step: the bootstrap delta method on M-estimators. Ties in the selection loss between
   correct members share one limit and leave the influence curve unchanged, so they do not break
   it. B1 may be labeled by its reading.
2. **Warp-speed (R4, 8.4).** Giacomini, Politis and White pool one bootstrap draw per replicate,
   so every replicate gets the same pooled quantiles. That removes the sample-to-sample variation
   of the interval width, which is exactly M1's failure, and BCa's per-sample acceleration has no
   warp-speed analogue. As a gate it is a weaker design, and the best-option rule forbids it. It
   may serve as a screen only.
3. **Budget.** I found no cheaper design that loses nothing, so the full run is the design. The
   budget is understated, though. R = 2,000 gives a row pass of 0.934, but the cells hold about 48
   gated rows (2 cells × 2 intervals × 12 risks and RDs). The family rule (`FAMILY_WISE_PASS`
   0.95) needs a larger R. Re-size R with the shared rule and restate the CPU-h, which will exceed
   1,000.

## Minors

- **C1 text.** It says the score "held at about 60% of random times". `_off_grid_share` returns
  the share where the score holds: 0.40 in `targeting-readings.csv`, as 2.3 says. Fix the
  refusal text.
- **Drop-cross-term variant (5.1).** It is declared to "show the term matters at early times". On
  a Breslow grid, −(Σ c dΛ̂)² sums to O(Σ dΛ̂²) = O(1/n), which is negligible, so the variant will
  read the same as PV. Restate the prediction. The term is still needed for exactness, and T-a2 on
  the `PointLaw` (large jumps) is the right check.
- **Fits with `restricted_horizons=`.** The RMTL targets enlarge the walk, so the risk estimates
  of such a fit differ from those of a fit without them. Gate pointwise risks and RDs in the
  functionals cell, or say how the support rule labels them. Add `variance` and
  `restricted_horizons` to `MEASURED_DEFAULTS`, and read the event share at τ for an RMTL.
- **C5.** If the bootstrap interval ignores `variance=`, refusing only `"influence_curve"` is
  arbitrary. The Wald interval that "stands" (C6) does read it. Drop C5, or refuse the
  combination for a stated reason.
- **(d) and BCa.** With B = 200 the BCa endpoints are noisy. Measure the B that the docs will
  recommend, and do not take the sibling study's B by default.
- **(e) and C8.** C8's condition is stricter than `science.md`. Competing death intensities are
  further factors of the product-integral likelihood, each with its own orthogonal score
  subspace. The display (19) form and the display (13) product remainder carry over term by term.
  That is a natural extension, not a new theorem. Refuse only if R1 finds a step recorded as open
  or defective, and keep T-e1 and T-e2 on a competing-risk exact law as the check. T-e3 must state
  the within-time ordering of ℓ, a and d jumps on the integer grid, or the two EIFs need not
  coincide. Align the Summary ("after reading R1 and X70 (b2)") with 7.1 ("X70 (b2) merged").
- **Prototype weights.** The exploratory PV used Ŝ ŵ v̂, not the floored Ŝ Ŝ_c π̂ ŵ² v̂ of 2.1.3.
  The two are equal where the floor does not bind, which covers the base law, so the reading
  stands. Say so in 4.7.

## Nits

- 2.5: "h^{d_l}_t = 1{l = j} − E[Y | N^{d_l}(t) = 0, F_{t−}] for l ≠ j": drop "for l ≠ j".
- T-a2: "zero with one cause and continuous hazards" should read "negligible on a fine grid". With
  one cause, v = c² dΛ (1 − dΛ).

## Checks that pass (no finding)

- **The PV derivation (2.1.3), term by term.** E[M_a | A, L] = 0 kills the cross term with the
  plug-in part at the truth. At fitted nuisances the cross term is O(‖Λ̂ − Λ₀‖) and vanishes in
  the limit. The multinomial conditional covariance Y {Σ c_l² dΛ_l − (Σ c_l dΛ_l)²} is the right
  covariance across causes on a discrete grid, because a unit has one event. S(u⁻) S_c(u⁻) is
  right under event-first ordering. The floored weight enters squared, as it does in P_n D̂².
  Under uniformly consistent Λ̂, π̂ and Ŝ_c with positivity, the estimator is consistent for
  P₀D*², and the law's `efficiency_sd` is the same expression.
- **RD, log-RR and the band.** The RD adds the two arms' martingale terms (1{A=1}1{A=0} = 0). The
  log-RR uses λ = (1/ψ₁, −1/ψ₀). For linear functionals, combining c before squaring is right.
  Taking the band's correlation from the IC and its widths from the PV gives a positive
  semidefinite matrix with the same limit, so the band is asymptotically valid.
- **The (c) clever covariate.** The covariate of a grid-weighted target,
  1{l=j} W(u) − {Σ_{u_m ≥ u} ω_m F_j(u_m) − W(u) F_j(u)}/S(u), is correct. `_direction`
  (`_targeting.py:174-196`) already accumulates v_p at target indices by reverse cumulative sums,
  so weights ω generalize it directly. The covariance norm inverts a ridged covariance and
  tolerates the extra, correlated RMTL targets. The stopping rule, max_p |P_n D_p|/σ̂_p, covers
  them. T-c1 (Gateaux) and T-c3 (out of the direction but kept in the score) can fail. The
  refusal of untargeted functionals (C1, C2, 8.7) is right, and `contrast()` of targeted
  estimates is a delta-method step.
- **Part (b)** and the **linear-remainder verdict** (not exposed in any part).
- **Part (f)'s cells**, and the **budgets of 5.1, 5.2 and 5.4** (arithmetic checked).
- **The pass-probability table** reproduces `calibration_pass`.
- **The 260-draw evidence** is enough to nominate PV for M1 (paired coverage 0.923 to 0.954 on
  the same draws), given a held-out study. It is not enough to show PV is no worse at the gated
  times (B1).
- **Held-out design.** Only V1 and V2 are new laws, since V3 and V4 reuse the base law. The
  calibration band itself fails any variance off by more than 7%. The gap that remains is M1.
- **7.3.** Every shared-test and allow-list edit is needed, and none loosens a gate, margin or
  registered threshold. The one threshold that moves is the support floor in `result.py`, which
  M2 covers.

Verdict: amend then implement. Part (a)'s code starts only after B1's diagnosis and re-decision
and the M1 to M3 amendments. Part (c)'s weighted-target code and its tests may start now. Part (e)
waits for rev 2 as the plan says.
