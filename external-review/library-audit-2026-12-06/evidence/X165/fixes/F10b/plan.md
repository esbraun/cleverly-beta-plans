# X165-F10b plan, rev 3: 2-fold under-coverage of StructuralNestedMean

Status: rev 2 after plan review 1 (plan-review-1.md: 0 blockers, 6 majors, 12 minors). Split from F10
per the pilot gate (external-review/library-audit-2026-12-06/evidence/X165/fixes/F10/pilot-gate-review.md); F10 sets K from the 1- and 10-fold
arms only. Rev 1 (Opus high) recommended repeated 2-fold cross-fitting plus a few-fold refusal;
rev 2 recommends the simpler complete fix (refuse single splits below 5 realized folds, measure
5-fold properly) and puts repeats to Eric as option B (card), see "What changed from rev 1".

## Rev 3: Eric chose B (card, 2026-12-10 17:52Z)

Eric chose option B: refuse single splits below 5 realized folds AND add repeated cross-fitting so
2- to 4-fold fits are valid with repeats. Section 4A and 4B both ship; section 5's B-only rows are
gated. Concretely:

- `repeats` keyword (default 1), median rule eq 3.14 via `median_estimates`; default S when the user
  asks for repeats is their value; the refusal at 2 <= realized folds < 5 names
  `repeats >= _MIN_REPEATS` (11, odd so one central draw; measured value) or n_folds >= 5.
- Gated arms: glm_k5, spline_k5 (single split) and glm_k2_r11, spline_k2_r11 (repeated). G1 and G2
  apply to each gated arm; the B conservative reading of section 5 applies to the r11 arms.
- Descriptives on the r11 fits, from stored per-repeat estimate/SE/df (no extra fits): no-spread
  rule (median s_r^2), mean rule (a'), between-split df. Deliberate-mutation witness (must fail G2 or
  the conservative-width rule): spread computed with the draw-0 curve's variance only (equivalent to
  an unfixed single split); a second witness, independent-splits variance median s_r^2/S, must read
  an SE ratio far below 1 and fail G1. Claim wording: the repair is credited to aggregation plus eq
  3.14 as reported; whether the spread term is needed is read from the no-spread descriptive.
- Support key gains a few-fold/repeat axis: `G42.repeated` covers 2-fold with repeats >= 11 (measured);
  repeated fits at 3-4 folds or 5+ folds fit (theory holds) but carry no support row until measured.
- Training-fold failures inside repeats: capped redraw (3S attempts), recorded per draw; coverage also
  reported conditional on no redraw (D3, recommended option, stated to Eric with this plan).
- Df of a median estimate stays the central-curve df (D5); the between-split df is a descriptive.
- Cost: ~110 CPU-h (A arms) + ~160 CPU-h (r11 arms at R=2,400, 11 fits per draw) = ~270 CPU-h total,
  before the cloud smoke resets the rate. Two or three runners in parallel.
- Implementation starts now on tmle `claude/x165-f10b`, branched from `claude/x165-f10` (c9da6c5a) so
  it builds on the F10 floor; it merges after the F10 PR. The study runs after the F10 primary lands
  (K10 known, module frozen).

## What changed from rev 1

| review finding | rev 2 |
| --- | --- |
| M1 refusal in `__init__`, misses realized folds, collides with per-split refits | refusal checks the realized `folds.n_folds` in `fit` and in `refit(frozen_folds=...)`; under option A no repeated fit exists, so internal per-split refits of a valid fit inherit >= 5 folds; option B lists every caller's protocol (section 4B) |
| M2 5-fold threshold unmeasured, never for spline | glm_k5 and spline_k5 single-split arms are GATED; glm_k3/spline_k3 reported |
| M3 noise is n-driven, not thin-cell | diagnosis restated; refusal is blanket (all cells) and justified by the pilot's thick-bin gap at n=500 (.948 vs .955); D7 raised |
| M4 spread term not shown to repair; controls cannot fail | under B the no-spread arm is a G2 descriptive and the claim is worded as aggregation + conservative insurance; witness is a deliberate mutation (spread about the mean / draw-0 curve) |
| M5 G1 not code-readable | G1 and G2 declared as predicates with failure outcomes (section 5) |
| M6 conservative reading undeclared | declared before the run (section 5) |
| minors m1-m12 | folded in: G2 binds at n=500 only; R from the predictive rule (no R=1,200 option); S=11 under B; df reference corrected; fold-failure rate 1.3%; support-key fold axis; full migration list by grep; cloud smoke sets the rate; review probes committed (review-probes/) |
| better options | stratified outer folds measured as a reported arm; label-only considered and rejected (refusing is the rule for unsupported compositions) |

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

Mini-check (rev 1 planner, script not kept; balanced law, n=500, band 5-10, 116 draws, 10 independent 2-fold splits per draw, GLM):
within-draw between-split variance 0.22 SE^2; error variance one split .239, mean of 10 splits .189,
10-fold .196; mean SE^2 .159 (2-fold) vs .160 (10-fold). The excess depends on the split, not the
data, and averaging over splits recovers 10-fold precision. Spline (product law, 105 draws):
between-split variance median 0.36 SE^2; error SD one split .473, median of 10 .422, 10-fold .445.
Small checks: mechanism only, no coverage claims.

Mechanism (corrected after review M3): at 2 folds each nuisance trains on n/2 rows, and the
second-order remainder depends on the split. The IC SE and the Satterthwaite df (read from the same
curve) cannot see it. The excess is n-driven, not thin-cell-driven: at n=500 the split variance
relative to SE^2 is flat (0.06-0.086) across k_eff 5-20 and the coverage gap persists in the thickest
bin (k_eff 12-20: .948 vs .955); at n=2000 it shrinks with k_eff (0.047 to 0.013). So a remedy keyed
to thin cells would miss it; the refusal must apply to every cell. `check_model` already says a check
on one 2-fold split rejects a correct model too often (Chernozhukov et al. 2018, §3.4).

Literature (Chernozhukov et al. 2018, read first-hand): Remark 3.1, K "may matter in small samples ...
moderate values of K, such as 4 or 5, work better than K=2"; §3.4 Definition 3.3, repeat over S splits,
median rule eq 3.14 "more robust to outliers".

Scope (D7): the mechanism is generic to single-split few-fold cross-fitting; it bites hardest in thin SNMM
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
(`_carrying_curve`, influence.py ~1420), ignoring the spread. `check_model`'s `_satterthwaite_df`
(not the coefficient df) adds a between-split part 2b^2/(S-1). Recorded as a diagnostic (D5).

## 3. Candidates

- (A) Refuse a single split with fewer than `_MIN_SINGLE_SPLIT_FOLDS` realized folds (placeholder 5,
  set by the study), and measure 5-fold single-split coverage for GLM and spline as gated arms. It
  matches Remark 3.1, removes the defective composition, keeps one aggregation rule, and leaves every
  per-split refit path unchanged (a valid fit already has >= 5 folds). The 10-fold default is the
  cheaper valid choice anyway (a repeated 2-fold fit costs ~10x a 2-fold fit, more than one 10-fold
  fit).
- (B) A plus repeated cross-fitting (`repeats`, median rule eq 3.14, LTMLE layout) so 2- to 4-fold
  fits become valid with repeats >= `_MIN_REPEATS`. Adds an option and precision for users who want
  few folds, at the cost of many interactions (review M1: check_model, placebo, learner assessment,
  refuters, planned refits, refit, bands, serialization, support key) and a study about 3x larger.
  The review's analysis suggests aggregation, not the spread term, does the repair, with eq 3.14 as
  conservative insurance.
- (A') Stratified outer folds on blip cell x treatment level: targets the cell-imbalance part of
  split noise and most fold-check failures; measured as a reported arm (spline_k2_strat, glm_k2_strat)
  so a cheaper valid 2-fold route is visible, not shipped by this row.
- Rejected: a between-fold spread correction on one split (one df, wrong target); labelling 2-fold as
  unsupported without refusing (a well-posed but unsupported composition is refused, per CLAUDE.md).
- (d) Examples, in both A and B: class docstring, `snmm()` example, docs pages showing n_folds=2.

Recommendation: A. It is a complete fix of the defect (the composition that under-covers is refused
with a named alternative, and the newly lowest allowed composition is measured with the worst
learner). B is better only if few-fold SNMM fits are a use case worth the interactions; that is a
goal choice for Eric (card). If B is chosen, rev 1's section 4/5 apply with the rev 2 corrections
below.

## 4. Implementation (tmle, new branch from main after the F10 PR lands)

4A (recommended):

- structural.py: module constant `_MIN_SINGLE_SPLIT_FOLDS = 5`. In `fit`, after `_folds` resolves
  (so a cluster-capped split is caught) and in `refit(frozen_folds=...)`, refuse when
  2 <= folds.n_folds < the constant, with a message naming n_folds >= 5 (or n_folds=1, in-sample) and
  citing Chernozhukov et al. 2018 Remark 3.1. n_folds=1 stays allowed (pilot glm_k1 at nominal). No
  audit ids. Internal per-split refits read the fit's own folds, so they never trip it; a unit test
  pins check_model, placebo and planned refits on a 5-fold fit.
- BlipProjection (blip.py) shares the cross-fit nuisance path? Check in implementation: if it reuses
  `StructuralNestedMean` folds, the refusal covers it; if it draws its own, record it under D7.
- Support rows: G42 limits gain "single-split fits use five or more folds (two-fold intervals
  under-cover: measured)"; the key needs no new axis because the refused compositions cannot reach it.
- Docs: longitudinal-estimators.md (4 hits), blip-projections.md, scope-and-refusals.md (add the
  refusal), structural-dynamic-effects.md, longitudinal/__init__.py, structural.py and blip.py
  docstring examples; release notes. Run docs-impact.
- Tests: migrate every SNMM few-fold use (grep 12-10: test_structural_nested_mean 24,
  _capability_sweep_support 34, test_plotting_result_matrix 5, test_keep_learners 5, test_threads_per_fit
  4, test_planned_refits 4, test_planned_fits_refit 4, test_plotting_x100 4, test_refute_sampled 3,
  test_refuter_input_reuse 3, test_structural_model_check 3, test_replicate_weights_longitudinal 3,
  test_refuter_draw_replay 2, test_eliminated_competing_law 2, test_structural_refutation,
  test_blip_projection_design, test_structural_econml_parity (cv=5 on both sides, same tolerances),
  test_estimator_contract, summary_fixtures/longitudinal_records) to n_folds=5 or 1, preferring 5 where
  the test exercises cross-fitting. New tests: refusal at requested 2-4; refusal when 10 requested and
  the cluster cap realizes 3; refusal on refit with 2-fold frozen folds; n_folds=1 and 5 accepted;
  mutation control: with the constant set to 2 the refusal test fails (pins the constant).

4B (if Eric picks B): rev 1 section 4 plus: refusal on realized folds in `fit`; S default 11 (odd,
single central draw); per-split refit protocol per caller (check_model reuses the R draws; placebo,
learner assessment, refuters and planned refits take R frozen entries or refuse via
`repeats_refusal`, listed in the implementation PR); top-level `folds`/`fitted_learners` refuse;
contrasts computed from per-draw contrasts (median of contrasts, documented: not the difference of
median levels); support key gains a repeat-count axis so unmeasured repeat/fold combos are refused;
unseeded repeated fits draw distinct partitions (test); round-trip serialization test.

## 5. Study (tests/studies/snmm_few_folds.py + _run.py)

Imports laws, bands, sizing, `cell_status`, `chosen_floor` from snmm_cell_floor.py without editing it
(the F10 primary runs on c9da6c5a). Outputs tests/canonical/snmm_few_folds/; design test
tests/unit/test_snmm_few_folds_design.py.

Arms (common draw seed across arms, paired):

| arm | role |
| --- | --- |
| glm_k5, spline_k5 (single split) | gated |
| glm_k10, spline_k10 | paired references (fresh stream; also replicate F10's family) |
| glm_k3, spline_k3 | reported (locates the threshold; if both pass G1 and G2 the constant could be 3, D2) |
| glm_k2_strat, spline_k2_strat | reported (option A') |
| glm_k2, spline_k2 | reported: the unfixed witness on a fresh stream |
| (B only) glm_k2_r11, spline_k2_r11, + no-spread descriptive and mutation witness | gated under B |

Laws r04, complement, three_level, product, additive, balanced; n=500 and 2,000; family bands 5-10,
6-12, 8-16, 10-20, re-centred on F10's chosen K; boundary bands per F10 rev 6 if the walk descends.

Gates (code-readable, in the module):

- G1 floor at 5 folds: `chosen_floor` over the gated arms' cells under the F10 cell rule (99% CP inside
  [0.92, 0.98], SE criteria as F10). Pass iff the chosen floor K5 <= K10 + one grid step (grid
  {5,6,8,10}) and every gated family cell at K5 passes. Fail outcome: if K5 is one step above K10,
  ship a fold-dependent floor (D6); if no grid K passes, raise `_MIN_SINGLE_SPLIT_FOLDS` to 10 (the
  study's 10-fold arms are the evidence) and record the 5-fold reading.
- G2 offset, n=500 only (at n=2000 the unfixed gap is about -.003, no witness, review m1): per gated
  arm, pooled over laws and bands, the paired coverage difference against the same-learner 10-fold
  arm has 99% lower end >= -0.005 (D4). Witness: the unfixed glm_k2/spline_k2 arms must fail G2 at
  n=500 (pilot gaps -.009 / -.017); if a witness passes, the study is inconclusive and stops for
  review.
- Conservative reading (declared now, review M6): under A no conservative rule is expected, so a cell
  above 0.98 is red, not accepted. Under B, eq 3.14 is conservative by about +0.3 V_split: a cell
  with coverage above 0.98 reads "conservative, accepted" iff its paired median interval width is at
  most 10% above the same-learner 10-fold arm's; otherwise red.
- Fold-check refusals count toward `FOLD_LOSS`; report coverage conditional on no refusal (~1.3% at
  2 folds in band 5-10, review m9).

Sizing: pilot 400 kept per cell on its own stream; R by the arm-pooled predictive rule (smallest
multiple of 400 with family pass >= 0.95, primaries >= 1,000), recorded before the primary; no
fixed alternative. Fallback, top-up, boundary confirmation per guide/studies.md. A cloud smoke sets
the per-fit rate before R is committed (review m11).

Seeds (new; F10 uses 202612090x): PILOT 2026121001, PRIMARY 2026121002, TOPUP 2026121003,
BOUNDARY_CONFIRM 2026121004, DESIGN 2026121005, BOOTSTRAP 2026121006.

Cost, option A (pilot per-fit seconds: glm .09-.145, spline .15-.45, 5-fold interpolated; ~0.7 s
overhead per draw; reported arms pilot-only): pilot ~15 CPU-h (all 10 arms); primary (4 arms) ~2.2 s
per draw x 1.2 x 48 cells x 2,400 ~ 85 CPU-h; top-up + boundary ~10. Total ~110 CPU-h. Option B adds
~145 CPU-h (rev 1 estimate). Mini-check and review probe scripts live in review-probes/ (m6).

## 6. Open decisions for Eric (recommended first)

- D0 (card) fix shape: A refuse single splits below 5 folds and measure 5-fold (recommended), or B
  also add repeated cross-fitting so 2-4-fold fits are valid.
- D2 threshold: 5 unless the 3-fold arms pass G1 and G2 for both learners (then 3).
- D4 G2 margin: -0.005.
- D6 if K5 > K10: fold-dependent floor.
- D7 scope (raised after review M3): the excess is n-driven and generic. SNMM is fixed here; the
  coordinator is asked to queue an audit of 2-fold single-split coverage at n=500 for LTMLE, SDR,
  IPSI, TMLE and BlipProjection (if it draws its own folds).
- D8 order: implement now; start the study after the F10 primary lands (K10 known, module frozen).
- B-only: D1 median rule, D3 capped redraw, D5 central-curve df (rev 1).

## 7. Risks

Spline k5 may fail in thin n=500 cells (then the threshold rises to 10, a learner limit stated in
the support row); the migration touches ~110 test call sites and the docs examples; EconML parity
moves to cv=5; dependence on F10's K and module; mini-checks are small (mechanism only).
