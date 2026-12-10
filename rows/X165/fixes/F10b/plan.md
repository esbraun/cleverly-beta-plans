# X165-F10b plan, rev 1: 2-fold under-coverage of StructuralNestedMean

Status: draft for plan review (Opus high plan, 12-10). Split from F10 per the pilot gate
(rows/X165/fixes/F10/pilot-gate-review.md); F10 sets K from the 1- and 10-fold arms only.

## 1. Diagnosis

The pilot's 0.93-0.95 figures are *shipped* coverage (skew-t at max(Satterthwaite df, 5),
`ParameterEstimate.effective_df`). Wald coverage is about 0.88-0.93 on every arm; the skew-t fixes a
shared small-sample offset and the 2-fold defect sits on top of it.

Shipped coverage pooled by band (cells_extended, weighted by kept fits), bands 5-10/6-12/8-16/10-20:
glm_k2 .933/.935/.942/.942; spline_k2 .931/.934/.938/.940; gated arms .945-.956. Red-cell markers
(SE-ratio interval wholly below 0.93 or coverage upper end below 0.95): glm_k2 2 and 7 cells at
n=500; spline_k2 19 and 20 of 24 at n=500; gated arms 0-1.

Paired draws (reps.csv.gz; same data and fold seed; 10-fold k_eff in [5,20)):

- glm_k2 vs glm_k10, n=500, 10,239 pairs: error SD .358 vs .345; RMS SE .332 vs .332; median df 16.3
  vs 16.1; coverage .942 vs .951. The excess variance (.0088) equals the variance of the paired
  difference (.094^2): 2-fold adds noise orthogonal to the 10-fold estimate (split noise). n=2000:
  .946 vs .949.
- spline: n=500 .931 vs .948 with heavy tails (SD .754, robust SD .392: occasional 2-fold blow-ups);
  n=2000 .942 vs .948.
- Control glm_k1 vs glm_k10: difference SD .027, coverage .952 vs .951; split noise at 10 folds is
  negligible.

Mini-check (balanced law, n=500, band 5-10, 116 draws, 10 independent 2-fold splits per draw, GLM):
within-draw between-split variance 0.22 SE^2; error variance one split .239, mean of 10 splits .189,
10-fold .196; mean SE^2 .159 (2-fold) vs .160 (10-fold). The excess depends on the split, not the
data, and averaging over splits recovers 10-fold precision. Spline (product law, 105 draws):
between-split variance median 0.36 SE^2; error SD one split .473, median of 10 .422, 10-fold .445.
Small checks: mechanism only, no coverage claims.

Mechanism: at 2 folds each nuisance trains on n/2 rows, and the second-order remainder (propensity
error times outcome error, large in thin cells) depends on the split. The IC SE and the Satterthwaite
df (read from the same curve) cannot see it. `check_model` already says a check on one 2-fold split
rejects a correct model too often (Chernozhukov et al. 2018, §3.4).

Literature (Chernozhukov et al. 2018, read first-hand): Remark 3.1, K "may matter in small samples ...
moderate values of K, such as 4 or 5, work better than K=2"; §3.4 Definition 3.3, repeat over S splits,
median rule eq 3.14 "more robust to outliers".

Scope: the mechanism is generic to single-split few-fold cross-fitting; it bites hardest in thin SNMM
cells. No estimator ties n_folds to valid inference. LTMLE, SDR, IPSI and point TMLE offer `repeats`
with the median rule; the SNMM does not. No study measures 2-fold single-split coverage for the others
(D7).

## 2. Existing repeated cross-fitting

Reusable: `median_estimates` (inference/influence.py; eq 3.14 variance median_r{s_r^2+(t_r-t~)^2} on the
inference scale, curve from the central draw, reference_df the minimum over draws);
`median_covariance`, `median_derived`, `repeat_spread` (inference/results.py); `median_bands`
(multiplier.py); `CrossFitPlan.seeds()` (repeats=1 passes random_state through, bit-for-bit);
`refuse_after_repeats` / `repeats_refusal` (exceptions.py).

Evidence: T49/T50 measure repeats=3 at GLM nuisances where split displacement is <1% of SE;
C11.repeated admits it cannot see the split term (~0.2% of variance); AI, C05, G41 run repeats=5. No
study yet shows the spread term repairing an under-coverage; this would be the first.

Df gap: a median estimate's df and skew acceleration read only the central curve
(`_carrying_curve`, influence.py ~1420), ignoring the spread. The SNMM's own `_satterthwaite_df` adds a
between-split part 2b^2/(S-1). Recorded as a diagnostic (D5).

## 3. Candidates

- (a) Repeated cross-fitting with the median rule (`repeats` keyword, LTMLE layout). Attacks the cause,
  reuses tested code, resists blow-ups, matches the paper. Cost S x fit. eq 3.14 is conservative:
  reported variance ~ s^2 + 0.45 V_split vs true ~ Var(E[t|D]) + 1.57 V_split/S; spline mini-check
  reads 0.962 at S=10, inside [0.92, 0.98].
- (a') Mean over S splits with `_split_covariance`: the tighter rule for the averaged estimator, not
  robust to blow-ups, a second aggregation rule. Measured from the same fits as an alternative.
- (b) Between-fold spread on one split: one df, wrong target. Rejected.
- (c) Refuse single-split fits with few folds: removes an option without fixing it alone; right as a
  complement to (a), since the floor cannot repair an offset.
- (d) Examples: default is 10 folds, but the class docstring, the `snmm()` example and
  docs/user-guide/longitudinal-estimators.md show n_folds=2. Necessary, not sufficient.

Recommendation: (a)+(c)+(d), with (a') measured alongside (D1).

## 4. Implementation (tmle, new branch from main after the F10 PR lands)

structural.py:

- `__init__`: `repeats: int = 1` (>=1). repeats>1 with n_folds<=1 refuses. A single split with
  2 <= n_folds < `_MIN_SINGLE_SPLIT_FOLDS` refuses, as does repeats < `_MIN_REPEATS` at such fold
  counts (placeholders 5 and 10, set by the study, `CELL_INFORMATION_FLOOR` pattern). Message cites
  Chernozhukov et al. 2018 Remark 3.1 and §3.4; no audit ids.
- `fit`: data-level steps once (level refusal, `_refuse_weak_cells`, integrity); then per draw seed
  (spawned; repeats=1 passes through): `_folds` -> training-fold refusal -> learners -> nuisances ->
  stage -> positivity -> solve -> status -> estimates. Training-fold failure on a draw: redraw from
  the next spawned seed, cap 3S attempts, then refuse; record `redrawn` in diagnostics (D3). Combine
  with `median_estimates`. `classify_structural_fit` gains splitting ("cross_fitted", "repeated").
- `StructuralConfig.repeats`; `StructuralNestedMeanResult` copies LTMLE's repeated layout:
  `repeats` (per-draw results), `n_repeats`, `repeat_spread()`; covariance/contrast/derived/bands via
  the median helpers (keep the `has_t_reference` skip); `coefficients` and `blip(node)` from the
  median estimates; per-draw `psi_curve`, `folds`, `fitted_learners` refuse at top level through
  `refuse_after_repeats` unless defined on the median; `check_model` reuses the fit's R draws as its
  first splits; `refit` takes exactly R frozen entries; `save`/replayability serialize every draw;
  audit diagnostics/validate/assess/sensitivity and refuse single-draw operations via
  `repeats_refusal`; `snmm()` passes `repeats`.
- Support rows: add `G42.repeated` (splitting repeated) from the study's gated family, limits naming
  n_folds=2, repeats=10, median rule, GLM and spline, the cell-floor laws; 3-4 folds with repeats not
  measured. Existing G42 limits gain "single-split fits use five or more folds".
- Docs: longitudinal-estimators.md SNMM example to default folds plus a repeats paragraph;
  capabilities, api/methods, release notes; docstring examples drop n_folds=2; check the F10
  docs-waiver pages for fold advice.
- Tests: migrate ~25 SNMM n_folds=2 uses (test_structural_nested_mean 21, model_check 3, econml
  parity 1 to cv=5 on both sides, plus grep hits). New: (1) repeats=1 bit-for-bit; (2) repeated result
  == `median_estimates` of R frozen single refits; (3) nonzero witness: variance > median s_r^2
  strictly and equals hand-computed eq 3.14; (4) mutation control: dropping the displacement fails
  (3); (5) refusals; (6) refit with R frozen entries and check_model reuse; (7) classifier puts
  repeated fits on `G42.repeated`.

## 5. Study (tests/studies/snmm_split_repeats.py + _run.py)

Imports laws, bands, sizing, `cell_status`, `chosen_floor` from snmm_cell_floor.py without editing it.
Outputs tests/canonical/snmm_split_repeats/; design test tests/unit/test_snmm_split_repeats_design.py
(mutation control: an arm that ignores `repeats` must fail).

Arms (common draw seed across arms): gated glm_k2_r10, spline_k2_r10; reported glm_k10, spline_k10
(paired references, fresh-stream replicate of the F10 family); pilot-only glm_k3, glm_k5 single split
(set `_MIN_SINGLE_SPLIT_FOLDS`). Unfixed baseline: the registered pilot 2-fold cells, plus draw 0's
single-split interval as a paired in-study reading at no fit cost.

Laws r04, complement, three_level, product, additive, balanced; n=500 and 2,000; family bands 5-10,
6-12, 8-16, 10-20; boundary bands per F10 rev 6 if the walk descends.

Gates: (G1) floor re-read at n_folds=2: `cell_status` (99% CP inside [0.92, 0.98]) and `chosen_floor`
on the gated arms give K2, compared with F10's K10. (G2) offset fix, since an unfixed .935 arm can pass
G1: per arm x n, pooled over laws and bands, the paired coverage difference against the same-learner
10-fold arm has 99% lower end >= -0.005 (D4); witness: unfixed draw 0 must fail G2 at n=500 (pilot
gaps -.009 glm, -.017 spline). Training-fold redraws count toward `FOLD_LOSS`.

Reported columns: (a') mean-rule interval; between-split df; controls in own cells: independent-splits
(median s_r^2/S, must read SE ratio ~0.32) and no-spread (median s_r^2, must cover below the full
rule; nonzero witness). Per-repeat estimate/SE/df stored compactly for offline controls.

Sizing: pilot 400 kept per cell on its own stream; R by the arm-pooled predictive rule (smallest
multiple of 400 with family pass >= 0.95, primaries >= 1,000; in practice >= 1,200); fallback, top-up,
boundary confirmation on 3,000 disjoint draws per guide/studies.md.

Seeds (new, F10 uses 202612090x): PILOT 2026121001, PRIMARY 2026121002, TOPUP 2026121003,
BOUNDARY_CONFIRM 2026121004, DESIGN 2026121005, BOOTSTRAP 2026121006.

Cost (pilot per-fit seconds; ~3.7 s per draw, ~1.2 draws per kept fit, 48 cells per arm): pilot ~25
CPU-h; primary ~145 at R=2,400 (~72 at R=1,200); top-up + boundary ~10-15; total ~180 (~110). Two
runners in parallel. S=5 saves ~45 CPU-h but leaves more split noise; not recommended.

## 6. Open decisions for Eric (recommended first)

- D1 aggregation: median eq 3.14; switch to (a') only if the median fails G1 from above and (a')
  passes.
- D2 single split with few folds: refuse (vs silent automatic repeats=10); threshold 5 unless glm_k3
  reads like k10.
- D3 training-fold failures within repeats: capped redraw, recorded (refusing on any failure would
  refuse ~40% of fits near k_eff 5).
- D4 G2 margin: -0.005 (or -0.0025).
- D5 df of median estimates: keep the central-curve df; a library-wide between-split df only if the
  diagnostic shows a gain.
- D6 if K2 > K10: fold-dependent floor.
- D7 scope: SNMM only; follow-up audit of 2-fold single-split coverage in LTMLE, SDR, IPSI, TMLE,
  BlipProjection.
- D8 order: implement now; start the study after the F10 primary lands (K10 known, module frozen).

## 7. Risks

Median over-coverage in high-V_split cells ((a') is the fallback); data-driven spline blow-ups not
fixed by re-splitting (state as a learner limit); the refusal breaks ~25 tests, docs examples and
EconML parity at cv=2; a repeated 2-fold fit costs more than one 10-fold fit (docs say 10 folds is the
cheaper valid choice); dependence on F10's K and module; mini-checks are small.
