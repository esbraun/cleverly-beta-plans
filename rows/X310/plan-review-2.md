Plan review 2 of rev 2 (plans commit 626b1f6f)

Narrow repeat review. Read: `plan-review-1.md` and its remediation table,
`git diff e9f56817 626b1f6f -- rows/X310/plan.md`, and rev 2 sections 1, 3, 4 and 5 (the
sections the fixes touched). Code claims checked against cleverly-tmle `fbfcb136`. Unchanged
work (sections 0, 2 theory, 6, 7, 8) is not re-reviewed.

Fixes that hold: m1, m2, m3, m4, m6, m7, m9, m10 as written. M1 (no pilot flag, fix arms on
every estimator) holds. B2's change of primary quantity to r is the right move: at a true
`r_2 - r_10` of 0.02 the 99% upper bound reaches 0.04 with power 0.95 once its SE is about 0.005.
With five k2 splits, the per-draw SD of the r estimate is about 0.7 r under Gaussian splits, plus
the spread across draws, so R in the low hundreds is enough for the mean-based clause. G-r is
estimable and can pass without a defect. The findings below concern its companions, its pooling,
the arms that feed it and the key axis.

Claims checked true: `make_nonlinear_bounded` (`datasets/synthetic.py:749`, `q_bounds=(0, 1)`
from the law); `tests/discrete_law_longitudinal.py` `CellMeans` (`:579`); `study_super_learner`
(`tests/studies/blip_projection.py:527`) and `nuisance_errors` (`:673`); the `p_cf` scene (`:43`)
and law P's saturated configuration (`:578-582`: CellMeans outcome, main-terms GLM mechanisms);
`tilt_counterfactual` (`ltmle_repeated_law.py:803`); `_too_few_partitions`
(`structural.py:3235`); the `n_folds=2` examples in `longitudinal/__init__.py:9`,
`_curve_assessment.py:142`, `learners/kept.py:152` and `longitudinal/drift.py:1652`; the
subclasses (`drift.py:1543`, `collaborative.py:1790`).

## Blockers

**B1. The IPSI correct arm (saturated `CellMeans` outcome on the repeated law at the last
horizon) is not correctly specified in effect at 250 training rows. The B1 fix made this arm
worse than rev 1's.**

Evidence.
- At horizon 3, the IPSI outcome regression reads `ipsi_history_columns(3)` =
  `[W, A1, Y1, L2, A2, Y2, L3]` plus `A3` (`ltmle_repeated_law.py:333-355`). `W` takes 3 values
  and every later node is binary (`datasets/longitudinal.py:1189-1196`), so the design has
  3 x 2^7 = 384 cells. Censoring then thins them.
- A two-fold training fold has at most 250 rows, so most cells are empty or hold one row.
  `CellMeans` predicts the training mean on an unseen cell (`discrete_law_longitudinal.py:585-590`,
  `:624-629`). Under a tilt, the estimator predicts at both arms of every held-out row, so that
  fallback is read (same docstring).
- That fallback is the failure `CellMeansBackoff` was written to fix: the declared run at
  5728c3ce missed its own limits because of it (`ltmle_repeated_properties.py:437-447`). The
  registered IPSI study needed n = 8,000 with a backoff, and X19 needed 24,000 with saturated
  cells (`canonical_ipsi_repeated.py:25-36`).
- Rev 1's objection was that the effective learner changes with K. It applies here with more
  force: the share of fallback predictions differs by an order of magnitude between 250-row and
  450-row folds.

Fix. Give IPSI a correct arm whose saturated design is small enough for 250 rows. Two options:
- run IPSI on `tests/discrete_law_longitudinal.py` (16 outcome cells, binary `W`), with a
  Monte Carlo or enumerated tilted truth;
- use the repeated law at horizon 1 or 2, with the cell occupancy computed.

In either case, put a pre-declared ceiling on the fallback share at 250 rows (for example 1%
of read predictions) in the design test. Over the ceiling, the arm is not run as "correct".

## Majors

**M1. The LTMLE/SDR correct arm's mechanisms are not exact, and the cited precedent says why.**

Evidence. Plan 5 says `law.CellMeans` for outcome and mechanisms, "as
`ltmle_crossfit_properties.py:200-221`". That passage does the opposite. It replaces CellMeans
mechanisms with `KnownDiscreteMechanism`, because "a saturated cell fit can meet an empty cell
there, which makes a mechanism that is correct by construction into one that is correct except
where it is undefined".

The plan's "exact" also holds only on an exactly realized frame
(`discrete_law_longitudinal.py:1-20`), not on a random n = 500 draw. On this law's tables, the
smallest outcome cell has mass 0.0059 and the smallest `C2` cell 0.0078. In a 250-row fold that
gives about 0.78 empty outcome cells and 3.8 cells with at most two rows. A 450-row fold gives
0.19 and 1.7.

A `C2` cell with two rows gives an estimate of 0 with probability 0.06 to 0.25, so a clever
covariate is truncated at `g_bounds`. These effects differ by K, which is again rev 1's B1
objection.

Fix.
- Call the arm "correctly specified (saturated)", not "exact".
- Either take the mechanisms from `KnownDiscreteMechanism` as the precedent does (Q is then
  the only fitted nuisance, which overlaps the known-g control), or keep `CellMeans`
  mechanisms and declare the reading. The degenerate-cell and truncation shares per K are part
  of the fewer-training-rows effect being measured, and they are reported beside r.
- Correct the citation.

**M2. The adaptive arms' learners and nuisance-error readings do not exist for three of the four
laws, and no arm checks that it reaches the rate.**

Evidence.
- `study_super_learner` is law N's library: the squares of law N's continuous columns, and
  spline knots at -0.5, 0 and 0.5 for `W1 ~ U(-1, 1)` (`blip_projection.py:64-75`, `:527-535`).
- `nuisance_errors` exists for law N (`blip_projection.py:673`), for Deep LTMLE's own law
  (`deep_ltmle_crossfit.py:685`) and for the learner-assessment laws. None exists for
  `make_nonlinear_bounded`, for `make_longitudinal`, or for IPSI's tilted sequential regressions
  on `make_longitudinal`.
- The exact node-1 regression of `make_longitudinal` integrates the `tanh(L2)` outcome over the
  normal `L2`, so there is no closed form. The plan does not say how it is computed.
- "Reaches the rate" is asserted, not read.

Fix.
- Name the library per law: the TMLE law has four normal covariates with `sin`, `tanh` and
  `|.|` terms (`synthetic.py:726-740`).
- Name the exact-conditional computation per law and nuisance: quadrature over `L2`, and a
  tilted recursion for IPSI.
- Add a pilot reading of nuisance RMSE at 250 and 450 training rows per arm, with a declared
  rule for "reaches the rate" (for example, a product of g and Q errors below `n^-1/2` at
  n = 500, or the error ratio consistent with `n^-1/4` or faster).

**M3. G-r is pooled over estimands, its tail clause passes by non-rejection, and the "no defect"
point it is sized at is undefined.**

Evidence and fix.
- *Pooling.* "Per estimator x arm, pooled over its estimands" lets one estimand fail and still
  pass. With five Blip coefficients at r = 0.01 and one at 0.10, the pool reads about 0.025 and
  passes, while that coefficient's Wald coverage is 0.938 (section 2). The outcome is per
  estimator, so the gate should read the worst estimand. Gate each estimand's `r_2 - r_10`
  (multiplicity-adjusted, or max over estimands with a bootstrap of the max). Per-estimand R is
  about the same as pooled R, because pooling over correlated estimands buys little.
- *Blow-up clause.* "Not more frequent than in k10 (one-sided exact test at 0.01)" passes when
  the test fails to reject. It passes more easily the smaller R is, so a tail defect passes by
  imprecision.
  - k2 has five fits per draw and k10 two, which are clustered within the draw, so an exact
    test on fit counts is not valid.
  - Fix: compare k2 s0 with k10 s0 per draw (paired), and pass when the 99% upper bound of
    the paired difference in blow-up rate is at most a declared rate. The rate could be 0.002,
    which is the coverage cost of blow-ups at that rate. Size R for it.
- *Sizing point.* "Family-wise pass probability at least 0.95 with no defect" names no true
  value. Declare it: for example, the pass probability at `r_2 - r_10 = 0.02`, and at the
  pilot's estimate if that is larger. B2's fix asked for the pass probability at the pilot's r.

**M4. The controls do not show the G-r targets.**

Evidence.
- The G-r can-pass control is vacuous. "An A/A pair, k10 s0 against k10 s1, read through G-r
  (r = 0 by construction up to r_10)" compares r_10 with itself. It has neither the k2 arm's
  dispersion nor its heavier tails, so it cannot show that G-r passes at a harmless r.
- The noise-and-widen arm is read only through G1 and G2, not G-r.
- The robust companion, the blow-up clause and G-shift have no control.

Fix.
- *Can pass (G-r):* the k10 s0 estimate plus independent noise per pseudo-split at
  `r = 0.02`, unwidened, drawn from the pilot's empirical k2 split-deviation distribution so
  that it carries the tails. It must pass G-r, the robust companion and the blow-up clause,
  each with power at least 0.95.
- *Can fail (G-r):* the existing arm at 0.06 is fine.
- *Can fail (robust companion, blow-up clause):* add a contaminated-noise arm (say 1% of
  pseudo-splits at 8 SE).
- *Can fail (G-shift):* add 0.15 SE to the k10 s0 estimate.

**M5. G2's role contradicts its control and the sizing.**

Evidence.
- G2 is "supporting" and is absent from the outcome rule.
- The can-pass control still "must pass G1 and G2", and sizing is "family-wise pass
  probability" for the run.
- Pooled G2 passes at a true gap of 0 only when the SE of the paired difference is at most
  about 0.0012. At X165's discordance of 0.04-0.05 that needs about 30,000 pairs per estimator
  x arm. With 2 to 6 correlated estimands, that is several thousand draws or more.
- The R that G-r and G1 need is far lower. At that R the noise-and-widen control fails G2,
  which then reads as a control failure.
- G2's can-fail (SE x 0.975 on the A/A reference) fails with probability at least 0.9 at any R:
  a non-inferiority gate whose true gap lies past the margin fails whenever the bound lands
  below it. So it shows nothing about sensitivity.

Fix. Make G2 reported only, with no control and no sizing role, or size for it and state the R.
Do not do both halves.

**M6. G0's failure is the expected case for several estimators, and the outcome rule has no
branch for it.**

Evidence.
- IPSI's registered n is 8,000, and X19 needed 24,000 (`canonical_ipsi_repeated.py:31-35`).
- BlipProjection's own size rule moved law P-family cells off n = 4,000 because of "a
  finite-sample variance term of the saturated fits in small cells … not a defect"
  (`blip_projection.py:136-147`). Law P at n = 500 will show it more strongly.
- X165's ten-fold references failed at n = 500 in thin cells.
- G0 says a k10 failure "is fixed in this row where the cause is found". That is open-ended,
  and for Blip it contradicts that study's own reading that this is not a defect.
- The outcome rule requires G0 and G1 on k2 for "no defect", and the defect branch is "any of
  G-r, G-shift or G1 fails". With G0 failing and G-r and G-shift passing, G1 on k2 fails for
  an n reason. The plan then routes that case either to refusal by mistake or to no branch.

Fix.
- Add a third outcome: G0 fails and G-r and G-shift pass. Then K adds no measured split noise.
  The rows take `outer_folds >= 2` at their own registered n, and n = 500 is not claimed.
- Replace "fixed in this row" with "recorded as a defect found along the way with an owner
  row, unless the cause is a K-independent bug found in this row".
- Read G1 on k2 relative to k10 in that branch.

**M7. The `outer_folds` key axis cannot be built as described, and its range reading is not
scoped to what the study measures.**

Evidence.
- `option_covered` dispatches on the option name alone (`_support.py:1064-1122`), and
  `options_covered` requires the same names on fit and row (`:1126-1151`). "Reuse `OUTER_FOLDS`
  with a range reading, the structural key keeping its exact reading" (plan 3) cannot be
  written without key context. The structural key uses the same name (`_support.py:2890`).
- *Repeated keys.* The point key's repeated value is `("cross_fitted", "repeated")` with no
  count (`_support.py:2683-2686`). The plan does not say whether repeated fits carry the axis.
  If the k2_r11 arm registers rows, a k2 fit with `repeats=3` reads them, which is criterion 3
  again. The existing repeated row is at K = 5 with `repeats=3`
  (`support_cases.py`, repeated_crossfit).
- *In-sample keys.* "`n_folds=1` keys as in-sample, unchanged" is right only if in-sample keys
  carry no `outer_folds`. Plan 1 says every existing row "takes the fold count its registered
  study fitted", which would give in-sample rows 1.
- *Fold-targeted rows.* T03.binary and T04 (`support_cases.py:507-528`) keyed at 2 under "at
  least K" cover `cv_evaluation=True` fits at every K from 3 up, including fold targeting on
  100-row validation folds at n = 1,000. None of that is measured. The study measures
  `cv_evaluation=False` only, and fold targeting's finite-sample behaviour worsens as
  validation folds shrink, so the monotone reading does not transfer.
- *Monotone reading.* "r_2 ≥ r_5 ≥ r_10 up to their 95% intervals" passes by non-rejection.
  Near r = 0 it is uninformative. It says nothing above K = 10.

Fix.
- Use a new option name (for example `single_split_folds`) in `RANGE_OPTIONS` with an
  at-least reading. Leave the structural `OUTER_FOLDS` exact.
- Put the new option on single-split cross-fitted keys only: not on in-sample keys, and not on
  repeated keys. Give repeated point keys `OUTER_FOLDS` and `REPEATS` as the structural key
  has them, or have the refusal require `repeats >= 11` there.
- Read `cv_evaluation=True` rows exact-match.
- Ground the range reading in the training-size argument (each nuisance trains on n(K-1)/K
  rows, which increases in K) for pooled targeting. Use the study's r ordering as a check with
  a stated power, not as the license.

## Minors

**m1. r_5 is read inconsistently.** 5.1 item 2 lists r_5 among the pilot's reported quantities
with an interval, then says the pilot cannot read it. "Fits per draw", which applies to both
stages, gives k5 one split, while 5.2 gives it two. Without a pilot r_5 dispersion, k5's G-r
cannot be sized. Fix: fit two k5 splits in the pilot (one extra fit per draw), read r_5 there,
and make the fits-per-draw list stage-specific.

**m2. Robust companion calibration.** The MAD of five values times 1.4826 underestimates the SD
at small n (the small-sample factor at n = 5 is about 1.2), so the robust r_2 is biased low by
about 30%. The plan defines no robust r_10 for two splits, so robust `r_2 - r_10` subtracts
estimators with different biases. Fix: calibrate the constant by simulation in the design test,
and use the same construction for both K (for example, a calibrated median of pairwise squared
differences).

**m3. IPSI Monte Carlo truth.** With independent draws, a contrast with the natural course has a
MC SE of about 0.5 sqrt(2/10^7), roughly 2.2e-4, which is above the stated 2e-4 ceiling. Fix: use
common random numbers for the two plans. Also say how the forward simulation reads
`make_longitudinal`'s conditionals, which are private module constants
(`datasets/longitudinal.py:143-147`).

**m4. "At n = 500" cannot be keyed.** Point keys hold no unit count (`UNITS` is
structural-only), so "rows extend to `outer_folds >= 2` at n = 500" also covers two-fold fits at
n = 100. State in the limits that n = 500 is the smallest measured n, and that smaller n has a
larger r (X165: 0.047 at 500 to 0.013 at larger n).

**m5. The survival subclasses' cells are undefined.** Q1 gives `SurvivalDRTMLE` and
`SurvivalCTMLE` "one correct-arm cell each", but the laws-and-arms table has no row for them: no
law, learner or truth. Add them or drop the promise.

**m6. Code citation.** `tmle.py:4066` is a call to `data.with_known_mechanism` inside the fit
path, not a `TMLE.with_known_mechanism` method. Cite the data method and the TMLE argument that
reaches it (`treatment_probabilities`).

**m7. Known-g arm for SDR and IPSI.** Name the argument by which `_known_factors` is reached from
the public API for each estimator. If one of them cannot declare a known mechanism, the arm is
not available there; say so.

## Verdict

revise

## Remediation (plan rev 3)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| B1 | yes | 5 table (IPSI) | IPSI correct arm on the finite-support law (16 outcome cells) with enumerated tilted truths and a declared 1% empty-cell ceiling at 250 rows |
| M1 | yes | 5 table (LTMLE/SDR) | renamed "correctly specified (saturated)"; CellMeans mechanisms kept, the degenerate-cell and truncation shares declared part of the measured effect and reported per K; citation corrected |
| M2 | yes | 5 "Libraries", "Rate reading", table | libraries L-pt and L-long named; exact conditionals per law (closed forms, Gauss-Hermite for node-1 Q, MC with CRN for IPSI); declared rate rule; off-rate arms do not decide |
| M3 | yes | 5.2 G-r, blow-up clause, sizing | per estimand, max over estimands with draw-level bootstrap; paired blow-up difference with upper bound 0.002; sizing point r = 0.02 (or the pilot's estimate below 0.04) |
| M4 | yes | 5.2 controls | constructed-noise controls from the pilot's empirical split deviations: can pass at r = 0.02, can fail at 0.06, contaminated arm for the blow-up clause, shift arm for G-shift |
| M5 | yes | 5.2 G2 | reported only: no gate, control or sizing role |
| M6 | yes | 1 outcomes, 5.2 G0 | n-defect branch added; k10 failure diagnosed in this row: defects fixed here (project rule), finite-sample reds by the guide's red-cell rule |
| M7 | yes | 1, 3, 4 | new option `single_split_folds` (at least) on single-split pooled keys only; `evaluation_folds` exact for `cv_evaluation=True`; repeated keys take `OUTER_FOLDS` and `REPEATS`; in-sample keys unchanged; license is the training-size argument, the r ordering a check with stated power |
| m1 | yes | 5 "Fits per draw", 5.1 | two k5 splits in both stages |
| m2 | yes | 5.1 | robust companion rr_K: median of pairwise squared differences, constant calibrated by simulation per m, same construction for every K |
| m3 | yes | 5 table (IPSI adaptive) | CRN; law copied into the study's law module with a pinning test |
| m4 | yes | 1 | limits say n = 500 is the smallest n measured |
| m5 | yes | 9 Q1 | survival subclass cells dropped; their reach stated |
| m6 | yes | 3 | citation corrected |
| m7 | yes | 5.2 controls | known-g route named per estimator; not available for BlipProjection |
