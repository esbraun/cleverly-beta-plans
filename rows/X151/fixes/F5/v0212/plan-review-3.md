# Review 3 of the X151-F5 0.2.12 plan (confirming review of rev 3)

Reviewer: Opus confirming review, 2026-12-20. Subject: `plan.md` rev 3 at plans `8613ed30587`
(branch `claude/x151-f5-v0212-plan`), against `plan-review-2.md` and its remediation table.
Library: `claude/x151-f18-calibrated-g` at `8e45c131`. Everything here is cheap. It uses exact
trace expectations, a 4,000- and a 20,000-replicate toy Monte Carlo, binomial power sums, one
profiled `drtmle_known` fit, and reads of `red_cells.CLAIMS["X151-F5"]`, the few-cluster
`pilot-timing.csv` files and the probe outputs. The scripts are summarized at the end.

**Verdict: needs a rev 4.** There are no blockers. Review 2's three majors are resolved as theory
and as rules. Rev 3 adds two new majors. One is the block C cost on which card O-1 asks for a go.
The other is the power of the sparse-arm witness, which is an eligibility gate. Both edits are
local: 4.2, 5.3, 5.5, 5.8, 7 and O-1. The theory of 4.3 stands, with should-fix edits to its
edges (count floor, df floor and constant weights).

Counts: **0 blockers, 2 majors, 7 should-fix, 6 minors.**

## 1. Review-2 findings

| finding | status | note |
| --- | --- | --- |
| N-1 (a) c_S for the clustered term and K1 | **resolved** | c_S verified as the Satterthwaite df (below). Consequence for weighted clustered fits: S3-3 |
| N-1 (b) df cap and heavy-weight cells | **resolved as a rule**; edges open | `W_heavy`, `W_heavy_cl` and the df-cap witness were added. The library's df floor of 5, the clustered fit with c_S < 2, the Q-term share and constant weights are S3-2 and S3-3 |
| N-1 (c) exact weighted factor | **resolved**, verified to 1e-16 | see 1.1 |
| N-2 block C | **partly open** | law coverage and the J grid are resolved. The jackknife move is acceptable with edits (S3-5). The re-cost is not right (M3-1) |
| N-3 the selection objective | **resolved** | card O-5. The dev figures re-read from `out/sel2_160.txt` agree (1.0044, 1.0104, 1.0120, 1.0135; "within 0.01, larger b" lands on b = 0) |
| S-new-1 the unit of (i) | resolved | see m3-5 for a resolution limit on I1 |
| S-new-2 the C2 witness | resolved for the trace witness | the "library's own fluctuation" witness, as worded, fails 69% of the time (S3-4) |
| S-new-3 registered cost cap | resolved | 5.6 (d), 28 core-hours |
| S-new-4 block C bars | resolved for the few-cluster bars | the sparse-arm witness bar is M3-2 |
| S-new-5 regime contrasts | resolved | labelled when rows are shared; a witness is listed |
| S-new-6 held reuse | resolved | disclosed; scale cells forecast from fresh pilots alone; "read once more" |
| S-new-7 longitudinal | resolved | card O-6 |
| S-new-8 HC2 naming | resolved | |
| S-new-9 ATT under C2/C3 | resolved | R_a excludes the Q-term and the P(A = 1) term; the witness has a mutation control |
| m-new-1 to m-new-4 | resolved | |

### 1.1 N-1: numerical check of the factor, the count and the df

On review 2's three n = 400 designs (exact traces, `r3a.py`):

| design | A | B | (1 + B)/(1 − 2A + B) | E[HC3]/E[HC0] | E[JK]/E[HC0] | 1/(1 − 2A + B) − Var(ε̂)/E[HC0] | c_S | 1/B | today 1 + 2/c_S |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w independent of h | 0.0282 | 0.0175 | 1.0587 | 1.0587 | 1.0560 | 0 | 4.66 | 57.0 | 1.430 |
| w rising with h | 0.0206 | 0.0138 | 1.0424 | 1.0424 | 1.0398 | 2e-16 | 25.9 | 72.3 | 1.077 |
| w falling with h | 0.0069 | 0.0076 | 1.0140 | 1.0141 | 1.0115 | 0 | 41.8 | 132.4 | 1.048 |

- The b = 0 factor is within 0.0001 of E[HC3]/E[HC0] and within 0.0027 of the refit jackknife, as
  4.3 says. The b = −1 factor equals Var(ε̂)/E[HC0] exactly. The identity
  E[HC0] = σ²(T/S²)(1 − 2A + B) is exact, which I checked by hand and by trace.
- c_S is the Satterthwaite df of HC0. On the first design, 2E[HC0]²/Var(HC0) over 20,000 noise
  draws is 4.65, against c_S = 4.66 (`r3b.py`).
- At w ≡ 1, A = B = 1/vs(h) to machine precision, so m = (c + 1 + b)/(c − 1). On a clustered fit
  this also holds with the library's count. `arm_variance_share` sums h² within clusters
  (`influence.py:1166-1173`), so A = B = Σ_g ℓ_g² = 1/vs_cl. Under independent errors,
  E[CR0] = (σ²/S)(1 − 1/vs_cl) exactly, so the cluster form is the exact unbiased level as well.
- At heavy weights (n = 40, log-sd 2, A = 0.41) the b = 0 factor reads 2.57, against
  E[JK]/E[HC0] = 2.81 and E[HC3]/E[HC0] = 2.89. b = 0 is the jackknife level only to first order
  (m3-1). It stays above the unbiased level, so this is not a validity problem.
- The df cap at c_S − 1 on weighted fits is consistent with this count. The edges are in S3-2
  and S3-3.

### 1.2 The unweighted change

(c + 1 + b)/(c − 1) − (1 + (2 + b)/c) = (2 + b)/(c(c − 1)), verified symbolically and numerically:
0.0053 at c = 20 and 0.1 at c = 5 (b = 0), as 4.3 says. The statement is correct, but it
understates the change where it matters most. Block C's factor count is cluster-level, so
c_fac ≤ J. The shift is 0.33 at c_fac = 3 and 1.0 at c_fac = 2. The form is also singular at
c = 1. Today's form is bounded. See S3-1.

### 1.3 The witness design (5.2)

| witness | verdict |
| --- | --- |
| C2 trace, moderate design, 0.005 | sound. Mutations to 1 + 2/vs(h) (miss 0.043), 1 + 2(2A − B) (0.019), today's 1 + 2/c_S (0.37), a dropped numerator (0.018) and (1 + A) in the numerator (0.011) all fail. The first-order 1 + 2A passes it (0.0023), which is expected at moderate weights and is caught by the heavy b = −1 witness if the factor shares code across b |
| b = −1 exact, moderate and heavy | sound. It is an algebraic identity, so it tests that A and B are computed as defined |
| C2 library fluctuation, refit jackknife within 0.005 | **unsatisfiable as worded** if it reads one draw (S3-4) |
| df cap | needs c_S − 1 > 5 on an unclustered fit, because of the library's floor (S3-2) |
| C3, regime contrasts, ATT | sound, with nonzero witnesses and mutation controls |
| K1 | sound. Add "zero on every weighted fit under the cap" (S3-3) |
| continuity at 40 | under-specified (m3-3) |
| 4.2 sparse-arm few-cluster witness (C-e) | **low power** (M3-2) |

## 2. New findings

### Majors

#### M3-1. Block C is under-costed twice, and the DRTMLE replay risk is not held by the descoping order

1. **C-c's strata laws fit two options.** `options_of` returns `("stratum_row",
   "stratum_cluster")` on a strata law (`few_cluster_point_estimands.py:369-374`). The study's
   `pilot-timing.csv` reads 2.26-2.38 s a draw per option, over all four families. The three-arm
   laws read 1.59-1.79 s. Only the plain option on the share and crd laws matches 5.8's 0.9 s main
   fit (0.43-1.08 s). With 5.8's 0.5 s of replays per option, C-c is about 46 core-hours, not 23.
   Block C is then about 79 at full size, over its cap of 65, before the DRTMLE question. O-1's
   "full size, about 107" is about 130, over its own cap of 125.
2. **A DRTMLE variant replay costs about a fit, not 0.025 s.** One profiled `drtmle_known` fit
   (equal10, J = 10) spends 1.20 of 1.46 s (82%) in `_targeted_draw` → `solve_with_reduction` →
   `drtmle._fit_reduced`, the reduced regressions refitted inside the targeting loop. D-F18-2's
   replay design, which 5.3 follows, "only re-runs targeting, the calibration and the interval"
   (`d1_select.py:10-11`). For TMLE that is cheap. For DRTMLE it is most of the fit. There are about
   105,000 `drtmle_known` family-draws in block C: C-a 19,200; C-b 14,400 (its ladder starts at 8,
   `few_cluster_arm_means.py:117`); C-c about 64,800 over 9 law-options × 6 J; C-e about 7,200.
   At 5 replays of about 0.63 s each (0.8 s × 0.82, minus 0.025), that adds **about 75-110
   core-hours**. The upper end assumes six variants (S3-6).
3. **The descoping order cannot absorb it.** Steps 1-4 save about 22 core-hours at 5.8's per-draw
   costs, or about 35 re-costed. After step 4, 5.8 has no rule for block C. Every other block
   "stops for a decision", but block C only descopes.

**Fix.**
- Time a `drtmle_known` replay in 5b, before the smoke and before O-1 goes to Eric. It takes a
  minute.
- Restrict `drtmle_known` on block C to the variants its readings use. For example, use raw and
  k20, and read step 3's k_min re-read on C through the TMLE families. Otherwise build a replay
  that skips the reduced-regression refits where the calibrated propensity does not enter them.
- Re-cost C-c with the strata and three-arm timings.
- Add a final descoping step or a stop-for-decision rule for block C.
- Restate O-1's figures.

#### M3-2. The sparse-arm few-cluster witness fails a calibrated candidate most of the time at the n it reads

4.2 and 5.6 (c) make the witness an eligibility gate: a candidate is eligible only if the 99%
Clopper-Pearson lower end is at least 0.92, with n ≥ 200, on the arm mean and on the ATE. That bar
is "pass only if". Every other dev validity bar of 5.5 is "fail only if" (Eric 2026-12-19 23:50Z).
Here is its power against a candidate whose true coverage is right:

| supported n | coverage point needed | P(pass), true 0.95 | true 0.94 | true 0.93 |
| --- | --- | --- | --- | --- |
| 200 | 0.970 | 0.12 | 0.04 | 0.01 |
| 600 | 0.948 | 0.62 | 0.22 | 0.04 |
| 1,200 | 0.940 | 0.95 | 0.53 | 0.09 |
| 1,800 | 0.937 | 0.995 | 0.74 | 0.14 |

The text does not say whether the bar is read per J or pooled over J ∈ {6, 10, 20}. Per J and
estimand, at the 600 dev draws a (law, J) gets (at most half supported at J = 6 without the
2,400-draw top-up), a calibrated candidate passes all six readings with probability well under
0.1. The over-wide bracket K0 passes easily, because its shown coverage is high. So the gate
removes exactly the candidates that would clear I1 and keeps today's over-width. Rule (i) and
O-2 then decide on a choice set that the gate has already biased. The 0.92 claim belongs to the
registered run at N ≥ 2,000. A 600-draw dev block cannot demonstrate it.

**Fix.** Read the witness in the 5.5 form: fail only if the one-sided 95% upper bound is below 0.94.
Or read it as B-1 does: a dev plug-in probability of at least 0.90 that the registered bar passes
at a stated N. Pool it per estimand over J, report each J, and state the power at the n expected.

### Should-fix

- **S3-1. The exact factor needs a count floor, and block C needs its shift quantified.**
  (c + 1 + b)/(c − 1) and 1/(1 − 2A + B) are unbounded as c → 1, or as one row or cluster takes
  all the leverage. With today's `LEVERAGE_FACTOR_COUNT_MIN = 1.01` (`influence.py:1447`), m is
  201 at the floor, against today's 2.98. On cluster counts it is 3.0 against 2.0 at c_fac = 2,
  and 2.0 against 1.67 at 3. Few-cluster fits sit there: c_fac ≤ J, and J = 4-6 is I1's worst
  band. Set a floor, or a label, for c (or 1 − 2A + B) below a stated value, and witness it at the
  floor. Report the shift's distribution on block C's records. The plan's "0.1 at c = 5" is the
  wrong summary there.
- **S3-2. The edges of the df cap.**
  - (a) Unclustered estimates read `max(df, 5)` (`influence.py:1909-1932`). The cap at c_S − 1
    therefore binds only when c_S > 6. `W_heavy`'s design range, c_S of 5-15, partly sits under
    the floor. The 5a witness must use c_S − 1 > 5, or state the floor.
  - (b) Clustered estimates read `min(reference_df, df)` with no floor. A heavy-weight cluster sum
    can have c_S < 2, which gives t below 1 df: t.975(1.03) = 11.9, and t(0.05) is effectively
    infinite. Floor it or label it.
  - (c) c_S is the df of the residual part. The cap applies it to the whole variance, including the
    plug-in Q-term and the P(A = 1) term, whose df are of order n. The Satterthwaite df of the sum
    is about c_S/s_R², where s_R is the residual share. The cap is therefore a conservative bound,
    not the derived df. R_a is already recorded, so the derived combination costs nothing.
    Either use it or call the cap a bound.
  - (d) For a contrast, say which c_S caps the df. Is it the minimum over the arms, as for c_lab?
- **S3-3. Constant weights and weighted clustered fits.**
  - **Constant weights.** Under 4.3, `weights = np.ones(n)` gives a different interval from no
    weights: t(vs(h) − 1) against t(c_lab − 1). At vs = 20 and c_lab = 60 that is 2.093 against
    2.001, 4.6% wider. Constant weights are the mask that can vanish. Add the invariance witness,
    and either make the unweighted cap a candidate (it is exact on S′ and can win only where the
    uncapped forms fail) or define "weighted" as non-constant and state the discontinuity.
  - **Weighted clustered fits.** With df_ref capped at c_S − 1, K1 = κ(1/c_S − 1/(df_ref + 1))₊
    is identically zero on every weighted fit, while K0 and T add their term on top of the capped
    t. That prices the t twice, which is what K1 exists to prevent. State it, and either fix the
    weighted clustered term at K1 whatever shape is selected, or say why not. `W_heavy_cl` will
    otherwise separate the shapes for this reason alone.
- **S3-4. The "library's own fluctuation" witness is noisy.** On the moderate design, a
  single-draw refit jackknife over HC0 has an SD of 0.0089 around a mean of 1.0516, the mean of
  the ratios. It falls within 0.005 of the b = 0 factor 1.0587 in 31% of draws (`r3b.py`). State
  the witness as an expectation over a stated number of noise draws: 2,000 gives a standard error
  of about 0.0002. Use the ratio of means, not the mean of ratios, with a tolerance set from its
  Monte Carlo SE. If the harness's fluctuation is logistic, the target is its own expectation, not
  the linear trace.
- **S3-5. The jackknife keys moved to Regen: acceptable, with three edits.** They stay in
  `CLAIMS["X151-F5"]`, so they are owned, not orphaned. No candidate selects the jackknife, and
  their S7 verdict moves only through the reference, which block C reads. But:
  - (a) The cost reason is overstated about threefold. `few_cluster_floor_stacked/pilot-timing.csv`
    reads `jackknife_seconds` 0.21-0.27 s a family at J = 10 and 0.40-0.48 at J = 20. The
    0.7-0.9 s the plan cites is the J = 30-39 range. Fitting the jackknife on C-a's four
    stacked families at J ∈ {10, 15, 20, 30} costs about 4-5 core-hours.
  - (b) Nothing says what happens to these keys, or to the other Regen keys (I2, I3, I14, I15), if
    they are still red after step 7. Declare it: re-declare under F5 with the new record, or route
    them.
  - (c) If the jackknife is not fitted, an unpaired point forecast of each gain is free. R1s does
    not move point estimates, so the committed jackknife coverage stands. Set it against block C's
    reference coverage, and name the forecast as unpaired.
- **S3-6. The variant list omits k1.** 5.3 says the blocks replay raw, known, k5, k10 and k20 "as
  `d1_select.py` does". `d1_select.VARIANTS` also has k1 (`d1_select.py:56-57`), and 5.6 step 3
  re-reads k ∈ {1, 5, 10, 20} on S′, W and C. Add k1, which raises the replay cost by 6/5 and
  matters for DRTMLE (M3-1), or drop k = 1 from step 3 on C.
- **S3-7. The owned-clause readings read only the clause that is red now.** C2 with the cap moves
  width from the SE into the t quantile. An SE-ratio clause does not see the quantile. I6's cells
  are calibration cells, and the registry gates their coverage on both sides
  (`Margins.calibration_coverage = (0.92, 0.98)`, `evidence/registry.py`). For I6 and I7, read
  every clause the owning verdict gates, and record c_S on block H's cells. A candidate could then
  "clear" I6 on the SE while turning it red on coverage.

### Minors

- **m3-1.** "b = 0 is the jackknife level" (4.1, O-5) holds to first order. At A = 0.41 it reads
  2.57 against the jackknife's 2.81. Say "to first order".
- **m3-2.** Write the clustered A, B and c_S out. The library sums h² (w²h²) within clusters.
  "Kish count of w·h (cluster sums)" reads as sums of w·h, which is a different count.
- **m3-3.** The continuity witness should hold the data fixed and toggle F1's reference, for
  example by moving `FEW_CLUSTER_THRESHOLD`. It should also give the tolerance as a number. Moving
  from 39 to 40 clusters changes the data, which swamps the effect.
- **m3-4.** The point-estimands binary kinds (att, atc, rr, or, paf, par) are also read on the arm
  laws, because `BINARY_LAWS` includes `ARM_MEAN_LAWS` (`few_cluster_point_estimands.py:84-88`).
  C-b reads only `arm_mean` there, so 2 of the 7 laws behind those floors are missing. Report the
  kinds from C-b's fits, which costs no extra fit.
- **m3-5.** Rule (i) counts a red as cleared only when every clause forecast reaches 0.90. If
  J ≤ 6 does not clear (5.6 step 6), I1 counts zero for every candidate, and (i) cannot rank on
  I1 at J ≥ 7. Either count I1 by J-band, or say that (ii) decides it.
- **m3-6.** C-b's `drtmle_known` is not fitted at J = 4 and 6. Its ladder starts at 8, so 5.8
  slightly overstates C-b. Fold this into M3-1's re-cost.

## 3. Block C, costs and cards

- **Law coverage.** Resolved. C-a and C-b cover the floor-stacked, floor-tmle and arm-means laws.
  C-c lists the seven point-estimands laws by kind and matches `few_cluster_point_estimands.py`
  (m3-4 is the one gap). C-d and C-e match the fold-variance keys (J 4, 8, 10, 12, 20).
- **J grid.** Verified against the ledger. Arm-means has 21 keys at J = 5 and 36 at J = 7 (57),
  and 52 at J = 9. Floor-stacked has 12 at J = 5 and 7, and 6 at J = 9. Floor-tmle has 14 at
  J = 9 and none at 5 or 7. J = 30 has 8 keys (2 + 1 + 5), and J = 39 has none in C-a or C-b.
  Band forecasts for J = 5 and 7 are acceptable and named.
- **Jackknife keys to Regen.** Acceptable. They stay owned by X151-F5, but the cost reason must be
  corrected and their disposition declared (S3-5).
- **Arithmetic.** The 5.8 lines sum to 107.2 core-hours, and the caps to 125.2. 5c is 94 (cap
  112). The descoping steps sum to 22.3, and step 3's 5.3 is right counted after step 1. All are
  consistent. The inputs are not (M3-1). The re-costed full size is about 130, plus 75-110 if
  DRTMLE replays re-run targeting.
- **DRTMLE replay risk.** Not handled. The plan names the risk, but its remedy, the descoping
  order, is too small and has no rule after step 4 (M3-1).
- **Cards.** O-1 to O-6 cover the owner choices in the body. O-5's and O-6's recommendations are
  consistent with 4.1, 5.6 and 2.1. O-4's disclosure is in place. Two owner-facing gaps remain:
  - O-1's figures are wrong (M3-1). If block C still exceeds its cap after descoping, O-1 needs an
    option or a declared rule for that case.
  - The unweighted df cap (S3-3) is a theory-versus-evidence choice. Read it as a candidate. If
    the plan keeps it out by fiat, it should be put to Eric.

  Nothing else in the body is an owner choice.

## Scripts

All are in the reviewer's scratchpad. They are short and listed here in outline.

- `r3a.py`: review 2's three n = 400 designs and three heavy designs of `m2.py`'s generator. Exact
  E[HC0], E[HC3], the refit jackknife and Var(ε̂) by traces. It computes the plan's
  (1 + B)/(1 − 2A + B), 1/(1 − 2A + B), c_S, 1/B and today's 1 + 2/c_S, and asserts the
  unweighted identity (c + 1 + b)/(c − 1) − 1 − (2 + b)/c = (2 + b)/(c(c − 1)).
- `r3b.py`: on the first design, 4,000 noise draws of the single-draw JK/HC0 (mean 1.0516, SD
  0.0089, P(within 0.005 of 1.0587) = 0.31), and 20,000 draws of HC0 for its Satterthwaite df
  (4.65 against c_S = 4.66).
- Witness power: `scipy.stats.beta.ppf(0.005, k, n − k + 1) ≥ 0.92` solved for k, and
  `binom.sf` at 0.93-0.95.
- Profile: `cProfile` over `few_cluster_arm_means.fit_estimates("drtmle_known", ...)` on
  equal10 J = 10. `_targeted_draw` takes 1.196 of 1.456 s.
- Ledger: `red_cells.CLAIMS["X151-F5"]` counted by study, kind and J. Timing:
  `tests/canonical/few_cluster_{floor_stacked,floor_tmle,point_estimands}/pilot-timing.csv`.

## Remediation (plan rev 4)

| finding | adopted or rejected | section changed | reason, where not adopted as written |
| --- | --- | --- | --- |
| M3-1 | adopted, redesigned | 5.2, 5.3, 5.8, 7, 9 (O-1), 10 | Measured (`probes/timing4.py`, about 2 core-minutes): a `drtmle_known` fit is 0.75 s plain and 3.56 s an option on a strata law, with targeting 84-95% of it. A strata draw with both options is 7.7 s before replays. Known-g families do not need a replay at all: R1s does not calibrate a declared mechanism, and their SE is identical with calibration on and off (`known_check.py`, ratio exactly 1). So `drtmle_known` costs one fit a draw. Strata `drtmle_known` runs dev-only at four J (saves 19). Re-costed from the measured times: C about 62 (cap 70), step 5 about 113 (cap 130), descoped about 79 (cap 92). Descoping now has four steps (about 33 saved). Past the last step C does not start and O-1 returns to Eric; during the run every block stops at its cap |
| M3-2 | adopted | 4.2, 5.5 | Fail only if the one-sided 95% upper bound of shown coverage, pooled over J per estimand, is below 0.94; each J is reported. At pooled n of 1,200-1,800: P(fail) under 0.001 at a true 0.95, and 0.84-0.95 at 0.92 |
| S3-1 | adopted | 4.3, 5.2 | Count floor at c = 2 (1 − 2A + B < 1/2): labelled, with m and df held at c = 2. The block C shift is quantified with `cshift.py`. At b = 0 the median SE rises 7.7-11.6% at J = 4, 3.7-5.3% at J = 6, and 2% or less at J ≥ 10. c < 2 occurs on 1-9% of J = 4 fits |
| S3-2 (a) | adopted | 4.3, 5.2, 5.3 | The witness uses c_S ≈ 10; `W_heavy` is designed with c_S of 8-15 |
| S3-2 (b) | adopted | 4.3 | The count floor holds the clustered df at 1 or more |
| S3-2 (c) | adopted as a bound | 4.3, 5.2, 10 | The cap is called a conservative bound, like the factor, which also applies to the whole variance. 5d reports s_R and c_S/s_R². Switching to the derived df alone, while m stays a bound, would be inconsistent, and both together would narrow every interval with no evidence read yet |
| S3-2 (d) | adopted | 4.3 | A contrast's df is capped at the minimum c_S over its arms (a bound); the Satterthwaite combination is reported |
| S3-3 constant weights | adopted | 4.3, 5.2 | Weights that are all equal read as unweighted, with an invariance witness. The scope of the unweighted cap is now a **selection candidate** ("weighted fits" or "every fit"), as the coordinator asked, not a card |
| S3-3 weighted clustered | adopted | 4.3, 5.2, 5.6 | Inside the cap's scope the clustered term is K1 whatever the shape, with a mutation witness |
| S3-4 | adopted | 5.2 | 2,000 noise draws, ratio of means against E[JK]/E[HC0] = 1.0560 on a linear fluctuation. The tolerance is 0.001, about 5 Monte Carlo SEs, so a correct implementation passes with probability above 1 − 1e-6 |
| S3-5 | adopted | 2, 5.3 | Cost corrected to 4-5 core-hours. The jackknife is still not fitted: no candidate selects it, and a free unpaired forecast is named. The disposition of any key still red after step 7 (re-declare or route by the S-6 rule) is declared in section 2 for every Regen key |
| S3-6 | adopted | 5.3 | S′ and W replay six variants including k1. C and H replay raw, k1, k5 and k10 on estimated families, and none on known-g ones. The cost is counted |
| S3-7 | adopted | 5.3, 5.4, 5.5, 5.6 | Every clause of each owning verdict is read, including I6's two-sided coverage (0.92, 0.98); c_S is recorded on block H; a red clears only if every clause forecasts at least 0.90 |
| m3-1 | adopted in the body | 4.1 | "To first order" is stated in 4.1, which also says O-5's label means it so. The O-5 card text is unchanged, because it is out with Eric and this finding does not change its consequence |
| m3-2 | adopted | 4.3 | ℓ, q, A, B and c_S written out, with cluster sums |
| m3-3 | adopted | 5.2 | The data are held fixed and `FEW_CLUSTER_THRESHOLD` is toggled; tolerance 0.5%, while K0's jump of about 3% fails it |
| m3-4 | adopted | 5.3 | C-b reports the binary kinds from its fits |
| m3-5 | adopted | 5.6 | I1 counts once per J-band |
| m3-6 | adopted | 5.3, 5.8 | The C-b ladders are used in the cost |
