# X158-F2 study declaration: the continuous-dose MSM on the integral

Rev 9, 2026-12-09 (Rev 8 plus review 6's fixes: R = 4,000 at n = 8,000, R = 1,600 for the
wrong-outcome cells, the corrected pilot table and memory text; see [Rev 9 changes](#rev-9-changes)
and [Rev 8 changes](#rev-8-changes)). Status: declared pending design review 7
(guide/studies.md step 2). Code: cleverly-tmle branch `claude/x158-f2` at
`bdd6024ebc9b917bb77bd923e47668befbe294fb` (part A plus the weighted fluctuation and the memory
model, implementation review done and fixed; Rev 9's replication counts). Study:
`canonical-stratified-incremental-msm` (`tests/studies/canonical_stratified_incremental_msm.py`,
`tests/studies/stratified_incremental_msm_properties.py`), law L2 of
`tests/studies/stratified_alternating_law.py`. The study stays `publication_policy="reporting"`
(`canonical_stratified_incremental_msm.py:243`).

## What moves and why

Part A changes the continuous-dose estimand from a trapezoid sum over `doses=` to the integral
over `[doses[0], doses[-1]]` ([plan.md](plan.md)). Two things follow for this study.

- **The L2 truths moved** (committed on the branch with a law test): the identity truths are
  unchanged to 1e-12 (the identity model is correctly specified inside each stratum); the logit
  truths move by up to 8e-4; `l2_efficiency_sd` moves under both links. The fast tier's
  `test_method_evidence.py::TestPropertyTruthsAreTheDeclaredLawsOwn` is red on the committed
  `continuous_logit_*` truths until they are regenerated.
- **The rows are uncalibrated.** X158-F1 (#1030, merged and in the branch) withdrew the interval on `T16.dose_*`: the
  only dose cells are bias-only robustness cells. A licensed interval needs calibration cells.

## Part 1: regenerate the existing dose cells (no declaration change)

`double_robustness/continuous_<link>_<scope>_<term>__outcome_correct`, both links, marginal and
the three strata, both terms: 16 cells, n = 2,000, R = 2,000, the declared seeds
(`stream_seed(STUDY, "property_sample", "double_robustness", "continuous_<link>", r)`), the
declared fit (`fit_dose`: in sample, `DoseInteraction(link)`, the pooled-design `logistic()`
hazard, 6 density bins, strata `V`), the declared union-model rule. Only the estimand and truths change.
`nodes_per_piece` is the default, 4.

## Part 2: the dose calibration family (new, declared now)

**Family** `interval_calibration`, configuration `dose_<link>_n<n>`, cells
`dose_<link>_n<n>_<scope>_<term>__correctly_specified` (the shared default positive kind; the
hazard below contains the law's binned density):

- links `identity` (outcome `Yc`) and `logit` (outcome `Yd`); scopes `marginal`, `v0`, `v1`, `v2`;
  terms `intercept`, `a`: 8 cells per link and n;
- n = 8,000, R = 4,000: 8 gating cells per link (the licence reads these alone);
- n = 2,000, R = 2,000: 8 cells per link in `DIAGNOSTIC_ROLE` (`property_verdicts.py:2200`,
  precedent `mtp_density_tails_properties.py:1010`), reported in the row's `limits`, never
  gating; their `calibration_controls` cells are diagnostic too: the module re-roles them to
  `DIAGNOSTIC_ROLE` (diagnostic rows reach neither the failure accounting,
  `property_failures.py:3153`, nor the differential, so the shared control clauses need no
  scoping); the n = 2,000 cells also get a reading from `calibration_reading_verdicts`, which is
  reported;
- 4 configurations of one fit per replicate (every cell of a configuration reads that fit);
- seeds `stream_seed(STUDY, "property_sample", "interval_calibration", "dose_<link>_n<n>",
  1,000 + id)` for replicate ids 0 to R - 1 (the ids stay 0 to R - 1, as `indexed_noise` and
  `_noise_size` require; the offset goes in the `PropertyCell` seed root, as `seed_offset` does in
  `drtmle_properties.py`). Earlier pilots used indexes 0 to 149 of this stream; the last pilot
  used the separate `property_pilot` stream;
- the fit: in sample (`cross_fit=False`), the correct outcome regression `DoseInteraction(link)`
  (`(A, W, V, A V)`, linear or logistic), strata `V`, `nodes_per_piece=4`, `max_iter=100`,
  `tol=1e-10`, `simultaneous=False`, `random_state=0`, default density bins, and the hazard
  `IntervalNormalHazard(edges=bin_edges(D, default_density_bins(n)))` (added to
  `stratified_incremental_msm_properties.py`; code in `pilots/ichazard_final.py`): the
  interval-censored normal location model. A record of bin `j` with covariates `x` has hazard
  `[Phi(u_{j+1}) - Phi(u_j)] / [1 - Phi(u_j)]` with `u = (e - b0 - b1 W - b2 V) / s`, open-ended
  outer bins, fit by maximum likelihood of the pooled Bernoulli records (BFGS on
  `(b0, b1, b2, log s)`, analytic gradient, `gtol` 1e-8; `V` numeric because the law's mean is
  linear in `V`). It contains the law's binned density, so the arm is correctly specified in the
  binned sense (the library's densities are binned hazards; no library learner contains the
  smooth density, which is why the guide's "correctly specified arm" is met in this sense). Its
  learner family is `donsker`, as `DoseInteraction`'s is.
- readings and rules: the guide's calibration rule through the shared `calibration_verdicts`
  (`property_verdicts.py:1474`) and `calibration_reading_verdicts` (`:1343-1390`), the reading
  run on a sub-summary of the `dose_*` rows only (as `mtp_density_tails_properties.py` runs
  `calibration_verdicts` on a gated copy; the L1 rows then carry the helper's NaN reading), so the existing L1 `__correctly_specified` cells keep their committed narration
  (the X8-owned `logit_v2_a` shortfall included): coverage of the 95%
  Wald interval and the SE ratio with the study's margins. **Red-cell readings:** the pilot
  diagnosed no departure, so the guide's conservative reading has no precondition here: any
  n = 8,000 reading other than calibrated ("conservative", "finite_sample" or "defect suspect")
  is a red cell to diagnose, with its owner named, and leaves the row point-only. The chance of each
  reading per cell at R = 4,000, at true ratios of 0.99, 1.00, 1.02 and 1.10, is computed and stated by
  the design test (below). The n = 2,000 cells' readings are diagnostic. Controls through
  `calibration_controls`, called once per n with that n as `calibration_n` (own names and
  seeds): the shrunken-SE control (`SHRUNKEN_SE_FACTOR`) and the noise control sized by
  `l2_efficiency_sd` (the integral's). Review 2 measured the fitted SE times `sqrt(n)` within
  0.96 to 1.03 of `l2_efficiency_sd` in every cell, so both controls land at SE ratios near
  0.70, far outside the band.
- per-fit records: `result.extra["msm_quadrature"]["shift"]` (pilot: at most 1e-14) and the
  hazard's `converged_`; readings: the share of fits with a shift above 0.05 and of fits not
  converged, reported. A fit that reports not converged is kept and counted, not dropped. (The
  pilots ran `gtol` 1e-9, under which 139 to 150 of 150 fits per arm reported converged, every
  other one stopping at a gradient of 1.0e-9 to 1.8e-9; at the declared 1e-8, 300 of 300 fits at
  n = 2,000 converged, with hazards within 5e-7 of the 1e-9 fits.)

**Wrong-outcome robustness cells** (bias only, coverage not expected): family
`double_robustness`, configuration `dose_wrong_<link>`, cells
`dose_<link>_<scope>_<term>__treatment_correct` (slopes gated, intercepts diagnostic, below):
the outcome regression on `(A, W)` only (omits `V`
and `A V`), the hazard above (correct), n = 2,000, R = 1,600, seeds
`stream_seed(STUDY, "property_sample", "double_robustness", "dose_wrong_<link>", r)`, the study's
union-model bias rule. Double robustness says the density alone carries the slope. **Its
control:** the untargeted initial projection (`initial_projection`,
`stratified_incremental_msm_properties.py:586`; it takes a stratum, so the marginal control
projects on all rows, as the pilot did) on the same fits must fail the bias rule, except the
logit v1 slope control, which is a `DIAGNOSTIC_ROLE` reading (its projection is only about 0.17
TMLE-SD off: it fails the rule on its own SD, but the wrong outcome model is nearly right in that
stratum, so its failure would not show that the positive's rule catches a bias of that size). The control
cells are
`dose_<link>_<scope>_<term>__untargeted`, one per positive (slopes and intercepts); each reads
the TMLE fit's SE, as `control_row` does, which the union SE screen (0.1, 10) reads (800-draw pilot 1.19
to 4.91); the slope controls gate (except logit v1) and the intercept controls are readings,
like their positives. A gated control that fails to fail invalidates the family: the row stays
point-only, its `limits` sentence names the family as inconclusive, and the cause is diagnosed.
The module sets `passed` and `property_passed` on every diagnostic row of the family,
intercepts and reading controls included, which `test_method_evidence.py:1340` requires and
`apply_shared_verdicts` leaves False.
**Claim and failure action.** These cells join `T16.dose_<link>`'s double-robustness evidence
beside the regenerated part 1 cells: the row's bias claim under a wrong outcome regression. A
red positive enters `SHORTFALLS` with a named owner, which takes the row's Wald kind with it
(and so the licence). The gated cells are the slopes, which carry the dose effect the row
claims; the intercepts are `DIAGNOSTIC_ROLE` readings in the same family (the 800-draw pilot of the
weighted fit puts the logit v2 intercept at bias +0.13 SD, 95% CI [0.06, 0.20], against a
remainder of +0.01, and the other intercepts within 0.07 SD; the Rev 7 pilot's identity v2
intercept at +0.18 SD read -0.03 here; the run reports them; the pilot computed the analytic first-order remainder per fit, and the run
records it per fit as `remainder` beside the estimate; the summary column `remainder_reading`
is its mean in own-SD units, through `extra_columns`, as mtp's `remainder_reading` is). Because rows key no coefficient,
`T16.dose_<link>` gains a `limits` sentence: the wrong-outcome bias claim covers the MSM's
slopes; the intercepts are readings, with their measured bias; and the logit v1 slope has no
gated control, because the wrong outcome model is already nearly right in that stratum, so its
pass does not show double robustness there.

## Pilots and what each cell can show

Three hazards were piloted, paired draw by draw with a true-density arm (scripts in `pilots/`):

- the registered dose study's `hazard_learner(2)` sieve inflated the reported SE in V = 2 by 9 to
  13% at n = 2,000 and 13 to 19% at n = 8,000, not shrinking with n;
- a per-cell cubic in the bin index (`cand.py`) still inflated V = 1 by 2 to 3.6% at n = 8,000
  (review 2) and collapsed in the sparse cell (W = 0, V = 2) at n = 2,000;
- **the interval-normal hazard** (150 paired draws per link at n = 8,000 and n = 2,000, stream
  `property_pilot`): its fitted bin probabilities converge at root-n (worst-cell total variation
  times `sqrt(n)` 0.81, 0.93, 0.78 at n = 2,000, 8,000, 32,000; a `-0.4 V^2` mutation stays at
  0.11, so the check has power); against the true density on the same draws, SE and SD agree
  within 0.5% at n = 8,000 and 1% at n = 2,000 in every cell, and the calibration ratio
  `(SE_h/SE_t)/(SD_h/SD_t)` is 0.994 to 1.001 at n = 8,000 (worst identity v0 slope 0.994, CI
  [0.989, 0.999]); 1/g-weighted density error halves as n quadruples in every stratum (V = 2:
  0.031 to 0.015); in 300 fits at n = 2,000 the sparse cell's density ratio stayed in [0.67,
  1.42]; 300 of 300 converged.

Sizes and pass probability:

- Coverage MCSE is about 0.0034 at R = 4,000; the SE ratio's SD is about 0.0114 at a ratio of 1.
- R = 4,000 so the family floor holds at the ratios the weighted fit actually shows: at a true
  ratio of 1.00 in every cell the 16 gating cells pass together with about 0.996; at the 16
  measured weighted-versus-Rev 7 shifts (`WEIGHTED_SHIFTS` in the design test, 0.998 to 1.014,
  from the n = 8,000 paired pilot) applied to a true 1.00 the product is about 0.978, where
  R = 3,600 gives 0.951, on the floor. **The design test asserts** the 16-cell product at a true
  1.00 is at least 0.95 at the SD the rule's own MCSE gives at R = 4,000, asserts the product at
  the measured shifts is at least 0.95, and states the per-link products and each
  reading's chance at true ratios of 0.99, 1.00, 1.02 and 1.10 (products over positively
  correlated cells, so slightly low). The design test is
  `tests/unit/test_stratified_alternating_design.py`, which already holds the dose truths test;
  it also holds a containment check: the hazard at the law's true parameters reproduces the binned law to 1e-12, and a
  `-0.4 V^2` mean is not contained (its mutation control).
- **The TMLE itself at n = 8,000, logit** (true-density arm, 450 draws): SE ratios 0.976 to
  1.011 (MCSE about 0.03), pooled SD of z 1.006, coverage 0.950; the first 150 draws' slope
  shortfall (0.87 to 0.92) was noise (draws 150 to 449 read 1.03 to 1.07). The hazard arm
  matches it on the same 270 draws (calibration ratio 0.998 to 1.001, MCSE 0.001 to 0.002).
  Each cell is within 1 MCSE of 1, so the designed pass probability is the one at a true ratio of
  1.00 (above). The plug-in at the pilot's point estimates
  reads 0.77 per link, pulled down by their MCSE, which is close to the band's half-width; the
  residual risk is one red cell from the band's tightness, read through the guide's red-cell
  readings.
- **The TMLE itself at n = 8,000, identity** (true-density arm, 450 draws): SE ratios 0.961 to
  1.038 (MCSE about 0.032 to 0.037), every cell within about 1.2 MCSE of 1; pooled SD of z
  1.002, coverage 0.950. The first 150 draws' v1 intercept at 1.138 was noise (0.987 over 450).
  The hazard arm matches it on its 150 paired draws (calibration ratio 0.994 to 1.001). The
  plug-in at these point estimates reads 0.12 per link (logit: 0.77), driven by Monte Carlo
  error in two cells: v0 intercept 1.038 (1.15 MCSE above 1) and v2 intercept 0.961 (1.05 MCSE
  below). The residual risk for identity is the same as for logit: about one red cell from the
  band's tightness if a cell's true ratio sits near 0.97 or 1.03, which the pilot cannot rule out
  at its MCSE.
- **The TMLE substitution gap is present here, with finite moments** (review 1, oracle sims): at
  n = 2,000 the TMLE's SE ratio is 1.5 to 3% below the paired one-step on slope cells; at
  n = 8,000 the cost is 0.5% or less. It vanishes as 1/sqrt(n); n = 2,000 is diagnostic.
- The law: `D | W, V ~ N(0.5 W - 0.4 V, 1)`, W and V discrete on {0, 1, 2}, the range
  `[-1.25, 1.25]`; `1/g` is at most 31.5 on the range and every moment of the weights is finite.
  Population Kish of `1/g` per stratum: 570, 391, 255 at n = 2,000; 2,279, 1,564, 1,018 at
  n = 8,000.
- **Wrong-outcome pilot** (weighted fit, 800 fits per link, `property_pilot` stream; Rev 9
  changes item 3): bias/SD within 2.8 MCSE (0.035) of the analytic first-order remainder (at
  most 0.04 SD) in every slope cell, the identity v2 slope the largest (-0.059 against +0.040); predictive family pass of the 8 slope cells 0.975 at
  R = 1,600. The slope controls' bias is 2.4 to 29 own-SD beyond 0 except logit v1 slope (0.59
  own-SD, about 0.17 TMLE-SD; it fails the rule at every planned R, but the wrong outcome model
  is nearly right in that stratum, so its failure would not show that the positive's rule
  catches a bias of that size: it stays a reading). The intercept controls
  (readings) run 1.44 to 15.4 own-SD. Every fit converged (1,600 of 1,600).

**Licensing rule (declared now).** Rows key neither n nor coefficient, and one red cell in a
row's configuration makes its whole Wald kind experimental (`SHORTFALLS`,
`_support_rows.py:2727-2737`). So per link: `T16.dose_<link>` regains a licensed Wald interval
only if all 8 of its n = 8,000 cells and their controls pass. The row's `cells=` are
`interval_calibration/dose_<link>_n8000`, `double_robustness/continuous_<link>` and
`double_robustness/dose_wrong_<link>`. X158-F1 (#1030) already separated `T16.dose_logit` from
the L1 cell and its X8 `SHORTFALLS` entry, and the F2 branch contains it. The row then says "calibrated at
n = 8,000", as T39 does (`_support_rows.py:880-882`), with a `limits` sentence giving the
n = 2,000 readings and naming both learners (the regenerated part 1 cells use the pooled
`logistic()` hazard with 6 bins; the calibration family uses the interval-normal hazard). An
n = 8,000 red, read through the guide's red-cell readings, leaves the row point-only (X158-F1)
with the red cell's owner named.

## Runtime

Measured in the pilot (2 processes, one BLAS thread): interval-normal hazard 15.2 s per fit at
n = 8,000 logit, 11.3 s identity, 2.4 s and 1.8 s at n = 2,000 (the ML fit itself 0.1 to 0.7 s).
Peak RSS about 1.6 GB per worker at n = 8,000 under Rev 7 (review 2); about 2.4 GB measured
under Rev 8's weighted fluctuation (four concurrent workers, n = 8,000 logit). The memory guard
(below) refuses a fit whose modelled peak exceeds its budget, and its model is deliberately
above the measured peak: 2.84 to 3.27 GiB per fit at n = 8,000 (about 3.6 GB at most; the
quadrature arm count follows each draw's bin edges, 780 to 900 arms in 300 sampled draws, under
either link) and about 0.5 GiB at n = 2,000. With `max_memory_bytes` unset the budget is the free memory when the fit
starts, so the runner sizes its worker count at 3.4 GB of available memory per worker (brief),
which keeps every concurrent fit inside the guard. Per-fit time is unchanged: 15 to 16 s at
n = 8,000 logit with four workers.

| part | fits | core-hours |
| --- | --- | --- |
| regenerate `continuous_*` (6 bins, n = 2,000) | 2 x 2,000 | about 2 |
| calibration n = 2,000 | 2 x 2,000 | about 2.5 |
| calibration n = 8,000 | 2 x 4,000 | about 30 |
| wrong-outcome, n = 2,000 | 2 x 1,600 | about 2 |

About 36 core-hours plus load for these cells. The rest of the study's regeneration (the
primary run, the L1 property cells, and the npcausal R phase, which runs only locally) is
placed by the runner brief under "Where a study runs". A cloud runner for these cells, hourly
checkpoints pushed to the branch, resume from checkpoints after a restart, foreground polling
(project instructions).

**Implementation note.** The study's dispatch (`_draw`, `_cells_of`, `_fit_replication`,
`stratified_incremental_msm_properties.py:644-700`) keys L2 on the `continuous` prefix; the
`dose_*` configurations join it. The hazard needs the fit's edges before the fit; the driver
computes them with `bin_edges(D, default_density_bins(n))`, and a check per fit asserts the
fitted density's edges equal them.

## Rev 8 changes

What changed in the code since Rev 7's commit (`66c91ff627`), and what it does to this study.

1. **Weighted fluctuation.** The continuous-dose MSM's targeting step now fits along h_phi with
   weights w/g and scores with H = h_phi/g (`docs/technical-reference/msm-projections.md` on the
   branch), so the plug-in node move is bounded where g is small. epsilon is in h_phi
   coordinates. The solver tests cover the one-step walk, the ruled solver and the bounded
   solver; each fails when its solver ignores the fitting form. On the calibration cells the
   estimates move by less than half an SE and the SE ratios shift by 0.2 to 1.4% (pilots below);
   Rev 9 raises R at n = 8,000 to hold the family floor at those shifts. On the wrong-outcome
   cells the logit slope biases moved by more than noise (Rev 9 below).
2. **Standard-error residual.** The influence curve keeps the targeted residual Y - Q* (checked
   against the branch code: `msm_coefficients` in `src/cleverly/inference/influence.py` builds
   the curve from `H (Y - Q*)` with `Q*` the targeted fit passed in as `targeted`, not from the
   initial fit's residual). It centres
   the curve when Q is wrong and g is right, which the wrong-outcome cells exercise; on L2 the
   weights are bounded (at most 31.5), so the variance is finite. (X158-F6's dose-curve estimator
   decided its own residual separately; its owner revisits that there.)
3. **Memory guard.** `TMLE` with a continuous-dose MSM and `DoseResponseTMLE` take
   `max_memory_bytes`; the model `continuous_msm_memory(n, arms, terms, strata, fold)` was
   calibrated on traced peaks (ratio 0.60 to 0.85, stable across n). With `max_memory_bytes`
   unset the budget is the free memory at fit start, so concurrent workers share it: the model
   puts a fit at 2.84 to 3.27 GiB at n = 8,000 (varying by draw, not by link), and the brief sizes the
   worker count at 3.4 GB of available memory per worker so no fit is refused.
4. **Void partial results.** Checkpoints on `claude/x158-f2-ckpt` were written at `66c91ff627`
   and are void: the resume key includes the git state, and the runner starts fresh at the new
   commit. Do not merge or reuse that branch; the row thread deletes it after the run.

**Paired pilots** (`pilots/weighted/`; dedicated seeds `stream_seed(STUDY, "property_pilot",
"weighted_fluctuation_f2", link, r)`, disjoint from every declared stream; the old fit at
`66c91ff627`, the new one at the branch head, same draws). Reading in `pilots/weighted/reading.txt`.

| n | R per link | max \|new - old\| / SE over all 8 MSM coefficients | SE new / old | sd/se new vs old | coverage new vs old |
| --- | --- | --- | --- | --- | --- |
| 2,000 | 200 | 0.570 (identity), 0.630 (logit) | 1.0009 to 1.0124 | mixed: smaller in most cells (e.g. msm[a] 0.920 vs 0.941 identity), larger in some | differ by up to 3 to 4 draws |
| 8,000 | 150 | 0.230 (identity), 0.302 (logit) | 1.0002 to 1.0025 | new larger in 2 of 16 | equal within 1 draw |

So the weighted fit is calibrated about as well as the Rev 7 fit, but its SE is up to 1.2% larger
at n = 2,000 and the ratio shifts at n = 8,000 (`WEIGHTED_SHIFTS`) cost the Rev 7 sizing its
margin: R = 3,600 gives a family pass of 0.951 at them. Rev 9 raises R to 4,000 (0.978). Every
fit converged (`conv` 700 of 700). The pilot draws reuse replicate index r across the two n (the
stream does not key n); each n is read on its own, so this only correlates the two readings.
The reading scripts `read.py` and `read8k.py` take the pilot directory as an argument (the
paths `/tmp/x158pilot` in their usage lines are where the pilot ran; the committed files are
beside them).

## Rev 9 changes

Review 6 (2026-12-09) found two blockers in the brief (no done marker; logs written inside the
output directory, which `parts.py` refuses), the memory guard's budget under concurrency, the
family floor at the weighted shifts, an unread shift in the wrong-outcome cells, and the run key's
library versions. All are fixed:

1. **Brief**: a done marker written only when `part.json` reads complete; logs beside, not in,
   the output directory; worker count from available memory at 3.4 GB per worker; library
   versions recorded at setup, and local assembly runs with the same versions (the run key
   includes them and `--into-scratch` refuses a different key).
2. **n = 8,000 calibration**: R = 4,000 (above), in code (`DOSE_CALIBRATION_REPLICATES`) and the
   design test, seeds unchanged (ids 0 to 3,999 of the same stream).
3. **Wrong-outcome cells**: R = 1,600 (was 1,200). Review 6 read a paired shift in the logit
   slope biases at 200 draws (v0 slope -0.132 own-SD, paired shift -0.068, SE 0.027). 600 more
   draws of the weighted fit per link (same `property_pilot` stream, r = 200 to 799;
   `pilots/weighted/w-new-*.jsonl`, the first 200 paired with the Rev 7 fit in `w-old-*.jsonl`, read by `wrong_read800.py` and `wrong_sizing.py`) put
   every slope bias within 1.7 MCSE of 0 (MCSE 0.035): identity -0.010, +0.028, -0.006, -0.059;
   logit -0.033, -0.005, -0.033, +0.034 (marginal, v0, v1, v2). The 200-draw shift was noise.
   The predictive pass probability of the 8 gating slope cells (pilot uncertainty and the
   empirical correlations included) is 0.964 and 0.986 per link at R = 1,200, 0.951 together,
   on the floor; at R = 1,600 it is 0.981 and 0.994, 0.975 together. R = 1,600 is declared.
4. **Text**: the pilot table, the "sampling noise only" claim, the memory text and the stale
   #1030 lines corrected; the residual stated as checked against the code.

## Settled in design reviews 1 to 4

- In-sample fitting is right: `point_row` keys `splitting=("in_sample",)`, `Q` is a fixed
  parametric model, and the hazard is fit without `Y`.
- The n = 2,000 cells in `DIAGNOSTIC_ROLE` inside `interval_calibration` have a precedent.
- The regenerated part 1 cells and the new family are separate families with separate claims.
- lbfgs/BFGS convergence and the quadrature shift are clean.

## Design review record

Review 7 (Rev 9, 2026-12-09): ready to run; no blocker or major. Its minors (memory range per
draw, the worker-count rule for small machines, the remainder wording, the reading-control
rationale and `limits` sentence, the SE-screen range) are folded in, and the code comments it
named are fixed at `bdd6024e`. Its nit that the wrong-outcome sizing is pinned only by the
plans scripts stands: the row thread re-reads it from the run's own results.

Review 6 (Rev 8, 2026-12-09): two blockers and four majors (above), fixed in Rev 9.

Reviews 1 to 5 (2026-12-07). Review 5: one major (the family floor at R = 3,200), fixed by
R = 3,600, and wording minors, all folded in Rev 7.
