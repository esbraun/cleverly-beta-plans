# X310 plan: two-fold single-split coverage at n = 500

Rev 5, 2026-12-21

Base: cleverly-tmle main `fbfcb136`. Origin: X165-F10b decision D7
(`external-review/library-audit-2026-12-06/evidence/X165/fixes/F10b/plan.md`, sections 1 and 6).

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey, Robins (2018), Econometrics Journal 21(1), C1-C68 | Remark 3.1; Section 3.4, Definition 3.3, eq. (3.14) (read first-hand by X165-F10b, cited in its plan section 1) | K is fixed in the theory; in small samples K = 4 or 5 works better than K = 2. Repeated splits with the median rule and the split-adjusted variance. |
| X165-F10 pilot gate review | `.../X165/fixes/F10/pilot-gate-review.md` | Paired 2-fold against 10-fold SNMM fits at n = 500: true error SD 0.359 vs 0.345 (GLM) and 0.650 vs 0.367 (spline) with the same reported SE and df; shipped coverage 0.942 vs 0.953 and 0.933 vs 0.949. |
| X165-F10b plan and decision records | `.../X165/fixes/F10b/plan.md` sections 1-3, 5, 6; `plan-decision-records.md` sections 0 and 4 | Mechanism, the gates (G2 pooled per arm over laws and bands, margin -0.005), the fix Eric chose for the SNMM (option B), the distinct-split rule. |

No new paper is needed for this revision. A fix beyond X165's shape would have its sources read
first-hand before the revision that adopts it.

## 1. Scope

**Question.** For each of `TMLE` (point ATE), `LTMLE`, `SDR`, `IPSI` and `BlipProjection`: at
n = 500, does one outer split of two folds report intervals that cover at their level, and how
much split-to-split noise does it carry that its SE cannot see, against five and ten folds on the
same draws?

**Why it matters now.** All five accept `n_folds=2` with one split (`BlipProjection` has no
`repeats` at all, `longitudinal/blip.py:935-960`). The docstring examples of `TMLE` and
`BlipProjection` use it (`estimators/tmle.py:71`, `longitudinal/blip.py:904`), as do
`learners/kept.py`, `longitudinal/drift.py`, `longitudinal/__init__.py`, `_curve_assessment.py`
and several docs pages. No support key of these estimators holds a fold count: only the repeated
structural key has `outer_folds` (`_support.py:1036-1050`, `:2887-2894`); the point key holds
`("cross_fitted", "repeated")` and no count (`_support.py:2683-2686`). So a fit at 2, 3 or 4 folds
reads the label its other axes reach, on evidence measured at 5 or 10 folds and at n of 1,000 to
8,000.

**What ships in every outcome: a fold-count axis.** A new key option `single_split_folds`
(not the structural `OUTER_FOLDS`, which stays exact) holds the realized fold count of a single
cross-fitted split. It sits in `RANGE_OPTIONS` with an at-least reading in `option_covered`
(`_support.py:1064-1122`): a row measured at K covers a single-split fit with at least K realized
folds. Scope:

- on single-split cross-fitted keys with pooled targeting (point `cv_evaluation=False`, the
  sequential estimators, `BlipProjection`) only;
- not on in-sample keys (`n_folds=1`), which are unchanged;
- fold-targeted CV-TMLE keys (`cv_evaluation=True`) take an exact-match option
  `evaluation_folds`, so rows T03.binary and T04 (`support_cases.py:507-528`, measured at 2)
  cover two-fold fits only: fold targeting's behaviour worsens as validation folds shrink, so no
  range transfers;
- the point fold-targeted scheme (`targeting_scheme="fold"`, `cv_evaluation=False`,
  `_support.py:2108-2110`) also takes `evaluation_folds` (exact); this narrows the
  `cv_evaluation=True` rows measured at 10 folds (`support_cases.py:491`, `:602`) to 10-fold fits,
  listed as a narrowing in the rev 6 enumeration;
- repeated sequential keys (`("cross_fitted", "repeated")`, `_support.py:2683-2686`) take
  `OUTER_FOLDS` (exact) and `REPEATS` (at least, odd: the median needs a central split) as the
  structural key does, and so do repeated point keys (`(scheme, "repeated")`,
  `_support.py:2196-2198`), whose estimates are medians too (`src/cleverly/estimators/tmle.py:5828`,
  `:9252-9253`); a learned-rule repeated value, the one mean-combined point estimate (`:5829`), gets
  an at-least repeats reading without parity under its own option name if the rev 6 enumeration
  finds such a row; the existing repeated rows key at the values their studies fitted (K = 5,
  `repeats=3`).

The license for "at least K" is the training-size argument for pooled targeting: each nuisance
trains on n(K-1)/K rows, which increases in K, so the second-order remainder and its split noise
do not grow with K. The study's r ordering (r_2, r_5, r_10) checks it with a stated power
(section 5.2); it is not the license. Each existing row takes the fold count its registered study
fitted (enumerated in plan rev 6 from the declarations). A fit below every measured K reads
`experimental`. The fold count is a property of the estimator's split, not of a learner, so the
nuisance standard (guide/science.md point 2) is not engaged. Point keys hold no unit count, so
the limits of a row extended by this study say that n = 500 is the smallest n measured and that
smaller n carries a larger split term (X165: r fell from about 0.05 at 500 to 0.013 at 2,000).

**Then, per estimator, by the gated study (section 5.2):**

The outcome is a partition, read on the *deciding* arms of the estimator: an adaptive arm decides
when it reaches the rate (section 5); a correctly specified arm always decides. The *K gates* on
k2 are G-r, its robust twin, the blow-up clause, G-shift and G1-relative (section 5.2).

- *Undetermined* (no arm decides; it cannot occur while every estimator keeps a correctly
  specified arm, and is kept for completeness): no row extends, so two-fold fits read `experimental` through
  the axis; the arm is fixed (stronger library, re-piloted) and rerun under a new declaration
  before the row closes.
- *K defect* (any K gate fails on a deciding arm, with the split-noise mechanism diagnosed rather
  than a design bug): the refusal branch below.
- *Design bug* (a gate fails because the study measures the wrong thing): fixed within the row
  and rerun under a new declaration that records what changed and why.
- *n defect, no K defect* (every K gate passes, and G0, or G1 on the k2 or k5 cells, fails on a
  deciding arm): as below.
- *No defect* (every K gate, G0, and G1 on the k2 and k5 cells pass on every deciding arm): its
  rows extend to
  `single_split_folds >= 2` with this study as evidence, and their limits name the law, the arms,
  the fold counts and n = 500 as the smallest n measured; an adaptive arm that did not decide is
  named there as off-rate.
- *n defect, no K defect*: K adds no measured split noise beyond what k10 shows, but the
  interval at n = 500 is not calibrated (G0 on k10, or G1 on k2 or k5, fails). The rows take `single_split_folds >= 2` at their own registered n and do not claim
  n = 500; G1 on k2 is read relative to k10. The k10 failure is diagnosed in this row: a defect is
  fixed here (project rule: fix within the row); a finite-sample red with no defect follows the
  red-cell rule of `guide/studies.md` (owner in the roadmap's Red-cell owners table).
- *K defect*: the composition is refused, following X165's shape so the library
  keeps one rule. One split with 2 to 4 realized folds refuses, in `fit` and in
  `refit(frozen_folds=...)`, through a shared helper that also carries X165's distinct-split rule
  (`structural.py:3235`, `_too_few_partitions`). The alternatives the message names are measured
  by the same study: 5 folds with one split, and 2 folds with 11 repeats where the estimator offers
  repeats. Refusing versus extending rows is a goal choice that went to Eric as a card for the
  SNMM, so it goes to him again with the study's numbers, recommending X165's option B.
- *A defect on the adaptive arm only*: the same refusal. No label may read the learner class
  (nuisance standard point 2), so one rule covers every learner.

**Refusal text (if needed).** "A single cross-fitted split with {k} folds under-covers at small n:
its interval cannot see the split-to-split noise of nuisances fitted on fewer rows (measured in
study {slug}; Chernozhukov et al. 2018, Remark 3.1). Pass n_folds >= 5, or repeats >= 11 with
n_folds >= 2, or n_folds=1 for in-sample nuisances." `BlipProjection`'s text omits the repeats
alternative.

**Reach of a refusal** (built in plan rev 6 from a grep of every fold-resolution site; the
starting list at `fbfcb136`):

| class or route | reached how | treatment |
| --- | --- | --- |
| `TMLE`, pooled targeting, `cv_evaluation=False` | `TMLE.fit` and `split_plan` (`tmle.py:1389-1391`, `:2785`) | in the study |
| `TMLE`, fold-targeted CV-TMLE, `cv_evaluation=True` | same | registered two-fold cells T03.binary and T04 (`support_cases.py:507-528`, study `fold-targeted-cvtmle` at n = 1,000, `N_FOLDS = 2`): measured, so excluded from the refusal and keyed at `outer_folds = 2` |
| `LTMLE`, `SDR`, `IPSI` (`_SequentialEstimator`) | `_SequentialEstimator` fold resolution | in the study |
| `SurvivalDRTMLE` (`longitudinal/drift.py:1543`), `SurvivalCTMLE` (`longitudinal/collaborative.py:1790`) | subclass `LTMLE` | Q1 |
| `BlipProjection` | its own partition (`blip.py:1673-1681`), `refit` (`blip.py:1743-1749`) | in the study |
| Other cross-fitted TMLE-family estimators with `n_folds`: C-TMLE, DR-TMLE, mediation, `ContinuousSurvivalTMLE` (`survival/engine.py:653`), `ContinuousLongitudinalTMLE` (`survival/longitudinal.py:628`), ATMLE, dose-response, MTP point shifts | own fold resolution | Q1; the fold axis applies to their keys in any case |

## 2. Theory

No new estimator, estimand or interval. With K folds each nuisance trains on n(K-1)/K rows. The
second-order remainder R2 = O_p(||g_hat - g|| ||Q_hat - Q||) (and its sequential analogues) is
o_p(n^-1/2) for any fixed K, so the asymptotics do not separate K = 2 from K = 10. In finite
samples R2 depends on the split. Its split-to-split variance adds to the estimator's variance but
not to the influence-curve SE, which is computed from one curve; training on fewer rows can also
move R2's mean (read separately, section 5.2). Define, per cell,
r_K = E[Var_split(psi_hat_K | data)] / E[SE_K^2], with SE_K the K-fold fit's own reported SE.
A Wald interval then covers about 2 Phi(1.96 / sqrt(1 + r_K)) - 1: 0.945 at r = 0.04, 0.943 at
r = 0.06, 0.938 at r = 0.10. The shipped intervals are not all Wald (some are skew-t at an
effective df); the formula is the guide for the r threshold, and coverage of the shipped interval
is read directly as well. X165 measured r_2 of about 0.06 to 0.09 (GLM) and 0.36 (spline) on SNMM
laws at n = 500, and r_10 near zero.

**Linear-remainder check.** Not applicable: the row ships no new interval. A refusal or a key
axis changes no remainder.

## 3. Code

| what | where (at `fbfcb136`) |
| --- | --- |
| `TMLE` `n_folds=10`, `repeats=1` | `src/cleverly/estimators/tmle.py:1815-1817` |
| `LTMLE`, `SDR`, `IPSI` `n_folds=10`, `repeats` | `src/cleverly/longitudinal/estimator.py:11896`, `:12237`, `:12564`; base `:6543`, `:6564` |
| `BlipProjection` own folds, `n_folds=10`, `learner_folds=5`, no `repeats` | `src/cleverly/longitudinal/blip.py:945-946`, `:1673-1681`, `:1743-1749` |
| SNMM few-fold refusal and distinct-split rule to share | `src/cleverly/longitudinal/structural.py:218`, `:3118-3150`, `:3232-3235`, `:3276` |
| Split axes, structural key only; point key | `src/cleverly/_support.py:1036-1050`, `:2683-2686`, `:2887-2894`; `option_covered` `:1064` |
| Known mechanisms | sequential: `LongitudinalData.known_mechanisms` (read by `_known_factors`, `longitudinal/estimator.py:1996-2021`); point: `TMLE.fit(treatment_probabilities=...)` (`src/cleverly/estimators/tmle.py:2451`), which reaches `data.with_known_mechanism` (`:4066`) |

The key axis is a new option name with its own reading in `option_covered`; `options_covered`
(`:1126-1151`) needs the same names on fit and row, so every row of an affected key family gains
the option in the same change. A refusal, if needed, lives in
one helper in `learners/crossfit.py` that the SNMM moves to as well.

## 4. Tests

The key axis ships in every outcome, so its tests do too:

- A fit at 2, 3, 4 and 10 realized folds against rows at 5 and 10: covered exactly when the fit's
  count is at least the row's; a cluster-capped split keys at its realized count; `n_folds=1` keys
  carry no fold option; `cv_evaluation=True` at 2 folds reads T03.binary/T04 and at 3 folds reads
  no row; a repeated fit with `repeats=3` reads the K = 5 repeated row only at 5 folds.
- Mutation control: with the range reading replaced by equality, or the axis dropped from a key,
  a test fails.

If a refusal ships: refusal at realized folds 2, 3 and 4 in `fit`, `refit(frozen_folds=...)` and
`TMLE`'s `split_plan` route, for each class in the reach table including subclasses; acceptance at
5 folds, at `n_folds=1`, and at 2 folds with `repeats=11`; the distinct-split rule; internal
per-split refits of a valid fit never tripped (check_model, placebo, generated refuters, planned
refits, learner assessment), one test per caller; mutation controls (refusal removed; floor at 3).
Every call site with 2 to 4 folds and one split for a refused estimator migrates (grep list in
rev 6).

## 5. Studies

### Laws and arms (both stages)

Each estimator gets a correctly specified arm and an adaptive arm whose learner is read for
reaching the rate on its law (`guide/studies.md`, "Nuisances in estimator studies"). Arm learners
are study declarations and reach no key or label.

| estimator | correctly specified arm | adaptive arm |
| --- | --- | --- |
| `TMLE` (`cross_fit=True`, pooled targeting, `cv_evaluation=False`; ATE, `truth["ate"]`) | `make_binary_outcome`: logistic treatment and outcome in main terms; `cleverly.learners.GLM(binomial)` for both, the outcome learner receiving A (the unpenalized MLE) | `make_nonlinear_bounded` (four normal covariates with `sin`, `tanh` and `abs` terms, `synthetic.py:726-740`), `q_bounds=(0, 1)`; library L-pt below; exact g and Q in closed form from the law's functions |
| `LTMLE`, `SDR` (`ate_regimen[always vs never]`, `ey_regimen[always]`) | finite-support law `tests/discrete_law_longitudinal.py`, `law.CellMeans` for outcome and mechanisms: correctly specified (saturated), not exact on a random draw. A saturated cell fit meets empty or near-empty cells more often in a 250-row fold than in a 450-row one (smallest outcome cell mass 0.0059, smallest `C2` cell 0.0078), and a `C2` cell estimated at 0 is truncated at `g_bounds`. That is part of the fewer-training-rows effect under study, so it stays in, declared, and its shares (empty-cell predictions, truncated factors) are reported per K beside r | `make_longitudinal(censoring=True)` (`tanh(L2)` in the outcome, `datasets/longitudinal.py:150-170`); library L-long below; exact g and censoring in closed form, node-2 Q in closed form, node-1 Q by Gauss-Hermite quadrature over `L2` (40 nodes, checked against Monte Carlo in the design test) |
| `IPSI` (`Incremental(2.0)` at both nodes, the mean and its contrast with the natural course) | the same finite-support law (16 outcome cells, binary W), `law.CellMeans` for every nuisance, correctly specified (saturated); truths from the existing oracle `tests/discrete_law_longitudinal_ipsi.py` (`functional_binary`, `TRUTH`, plans `"double"` and `"natural"`, `:77-88`, `:252-255`). The share of read predictions in cells empty in the training fold (about 1.8% at 250 rows against 0.4% at 450, plan review 3 M4) is part of the fewer-training-rows effect under study, declared, and reported per K and per draw | `make_longitudinal(censoring=True)` with `IPSI`; library L-long; truths by Monte Carlo under the tilted law with common random numbers for the tilted and natural-course plans (10^7 units, MC SE of the contrast at most 2e-4, pinned in the design test). The study copies the law's conditionals into its law module and a test pins its draws against `make_longitudinal` at fixed seeds, since the dataset's constants are private (`datasets/longitudinal.py:143-147`); the exact node-1 conditional under the tilt is the Gauss-Hermite integral over `L2` of sum over a2 of q(a2 given H2) Q2(a2, H2), q the tilted treatment probability |
| `BlipProjection` (every reported coefficient) | law P (`tests/studies/blip_projection_laws.py`), saturated fits, the `p_cf` scene's configuration (`blip_projection.py:43`) | law N with `study_super_learner()` (`blip_projection.py:527`) and its `nuisance_errors` (`:673`) |

Libraries (study declarations): **L-pt**, a Super Learner of main-terms GLM, degree-2 GLM (pairwise
products and squares), a cubic spline GAM (knots at quartiles) and a shallow regularized booster
(depth 2, learning rate 0.05, early stopping; `guide/studies.md`, "Design rules": no bare
`HistGradientBoostingClassifier` below 10,000 rows), as classifier and regressor. **L-long**, the
same library at every node and for the pseudo-outcome regressions.

**Rate reading (pilot, reported; and gated study, declared).** For each adaptive arm, the held-out
RMSE of g (and censoring) and of Q against the exact conditionals, at 250 and 450 training rows.
The arm "reaches the rate" when its remainder bound at 250 training rows is at most a fifth of an
SE, B <= 0.2 sigma_hat / sqrt(n) (sigma_hat the k10 fits' influence-curve SD), and the ratio of
each RMSE at 250 to 450 rows is at least (450/250)^(1/4) = 1.16. B uses the weighted error of the
doubly robust remainder: for `TMLE`, the RMSE of (g_hat - g) / g_hat at the target arm times the Q
RMSE; for the sequential estimators and `BlipProjection`, the sum over nodes of the RMSE of
(G_hat - G) / G_hat, G the cumulative treatment-and-censoring factor of the regimen up to the node,
times that node's Q RMSE; for `IPSI`, the RMSE of the tilted ratio q_hat / g_hat - q / g in place
of the inverse factor. An arm that misses is off-rate: it does not decide (section 1). Plan rev 6 then picks a
stronger library for it, and that arm is re-piloted before the gated run.

The rev 6 smoke checks each correctly specified arm reproduces its truth with exact nuisances at
large n.

### Fits per draw (common data, separate partitions)

`random_state` seeds both the outer partition and the learners; each arm and split has its own
named seed, so arms share the draw's data and not a partition. The pairing is by draw. Both stages
fit, per draw: k10 at two single splits (s0, s1); k5 at two single splits (s0, s1); k2 at five
single splits (s0 to s4). The gated study adds k2_r11 (one fit, `repeats=11`, not for
`BlipProjection`); the pilot times it on 20 draws only. Nuisance-error readings use the s0 fits.

### 5.1 Pilot P (descriptive, gates nothing)

Scratch driver in `rows/X310/pilot/` at a pinned cleverly-tmle commit, run by a Sonnet runner.
R = 300 draws per estimator x arm at n = 500. It reports, per estimator x arm x estimand:

1. k10 calibration first: SE ratio (error SD over RMS SE) with a bootstrap 99% interval and
   shipped coverage, so the design review sees the n = 500 reference before sizing; the same for
   k2 and k5 beside it.
2. r_2, r_5 and r_10 with bootstrap 95% intervals over draws (r_K: mean within-draw split variance
   of the K-fold estimates over mean squared SE of those fits), and the robust companion rr_K
   (below) for each.
3. The paired mean shift mean(psi_k2 - psi_k10) / mean SE with a 95% interval.
4. Blow-ups (|psi_hat - truth| / SE > 5) on k2 s0 and k10 s0, paired by draw, with the
   discordant-pair counts, and the k10 baseline rate pooled over s0 and s1. The baseline is
   coarse at R = 300; rev 6 sizes the clause at the pilot's 95% upper bound of that rate.
5. The rate reading, the empty-cell and truncation shares per K (per draw for `IPSI`), fit
   failures and refusals.
6. Seconds per fit per arm; discordance of k2 s0 against k10 s0 coverage (reported only).
7. The empirical distribution of standardized k2 split deviations ((psi_k2,s - mean_s) / SE),
   saved for the controls of the gated study.

The pilot saves one record per draw x fit x estimand (draw seed, K, split, psi, SE, df, interval,
truth, label, realized folds, nuisance RMSE ingredients per node), so rev 6's whole-family
simulation can resample from it.

Robust companion rr_K: with m splits per draw, the median within each draw of the pairwise
squared differences (psi_i - psi_j)^2 / 2, scaled by a constant c_m (calibrated by simulation for
Gaussian splits so it estimates the split variance there), averaged across draws by a 10%
trimmed mean, over the mean of SE^2; the same construction for K = 2, 5 and 10. The trimmed mean
is close to linear across draws, so heterogeneous split variance moves rr_2 and rr_10 alike; the
design test checks that |E(rr_2 - rr_10)| <= 0.005 when both arms share the pilot's distribution of
per-draw variance; on a miss, rr is reported only and G-r alone gates.

### 5.2 Gated study G (declared in plan rev 6, after the pilot)

A registered study, working slug `two-fold-single-split`, one record per estimator family at
n = 500. Arms k10, k5, k2 and k2_r11 on both arms of every estimator, common draws.

- **G0 (reference).** G1 below on the k10 arm. Its outcome feeds the outcome rule (section 1); it
  is not a K verdict.
- **G-r (primary, per estimand).** For every estimand of the estimator x arm, the 99% upper bound
  of r_2 - r_10 is at most 0.04 (Wald coverage loss at most 0.005), with the family read as the
  maximum over estimands and its bound from a draw-level bootstrap of that maximum. The same with
  rr in place of r. The same pair of gates on r_5 - r_10 for the k5 arm.
- **Blow-up clause.** Paired per draw (k2 s0 against k10 s0): pass when the one-sided 99% upper
  bound (no continuity correction) from the Newcombe paired score interval of the difference in blow-up rates (Newcombe 1998, Stat Med
  17:2635, method 10; unconditional, so it does not treat the discordant rate as known) is at most
  0.005 (the same coverage budget as G-r). The design test checks its level at the margin by
  simulation, including the worst case of a k10 rate near 0, and keeps it at most 0.01; if the
  check fails, the exact unconditional bound (Berger-Boos style, maximised over the nuisance
  discordant rate) replaces it. "The R this clause needs" is the smallest R at which it passes
  with probability at least 0.95 at a zero difference and the pilot's upper baseline rate. If it exceeds 1.5 times the R the other gates need, the clause becomes a reported
  reading and G-r (not the robust twin, which ignores tails) carries the tail; the blow-up
  can-fail control must then also fail G-r.
- **G-shift (per estimand).** The 99% interval of mean(psi_k2 - psi_k10) / SE lies inside
  [-0.1, 0.1].
- **G1 (calibration of the shipped interval).** On every k2, k5 and r11 cell: the SE-ratio rule
  (99% bootstrap interval inside [0.93, 1.07]) and the coverage clauses of `guide/studies.md`
  "Red cells", declared before the run; the conservative reading applies to r11 cells only, as in
  X165. Part of the no-defect condition (section 1).
- **G1-relative (a K gate).** Per estimand, the paired draw-level bootstrap 99% interval of the
  ratio of the k2 SE ratio to the k10 SE ratio lies inside [0.93, 1.07]: the k2 interval is as
  well calibrated as the k10 one, whatever n does to both.
- **G2 (reported only).** Pooled paired coverage difference k2 s0 minus k10 s0 per estimator x
  arm with its 99% interval. No gate, no control, no role in sizing.
- **Fold ordering check.** For each adjacent pair (r_5 against r_2, r_10 against r_5) per
  estimator x arm, a one-sided test at level 0.01 of "the larger K has the larger r"; the design
  test states each test's power at a reversal of 0.02. A rejection makes that estimator's axis
  exact-match.
- **Outcome per estimator.** The partition of section 1. In the K-defect branch the k5 arm must
  pass the K gates and G1, and the r11 arm (one fit a draw, so no r) the blow-up clause, G-shift,
  G1-relative (each against k10) and G1, to be the named alternatives.
- **Controls, on their own seed streams, built from the k10 s0 fit plus constructed noise drawn
  from the pilot's standardized k2 split-deviation distribution (item 7), five pseudo-splits a
  draw.**
  - The controls fit k10 s0 and s1 on their own draws and inject noise at r_10_c + delta, r_10_c
    the r_10 measured on that control draw set, so the gated difference is delta.
  - *Can pass:* delta = 0.02, no shift: must pass G-r, the robust twin and G-shift, each with power
    at least 0.95 at the declared R. The blow-up clause's pass control is the A/A pair k10 s1
    against k10 s0 (real fits, the k10 tail rate on both sides).
  - *Can fail (G-r and robust twin):* delta = 0.06: must fail both.
  - *Can fail (blow-up clause):* 1% of pseudo-splits at 8 SE: must fail it.
  - *Can fail (G-shift):* 0.15 SE added to the k10 s0 estimate: must fail it.
  - Each can-fail control with power at least 0.90 in the design test.
  - *Known-g arm* (reported G1 control): `TMLE` through `fit(treatment_probabilities=...)`;
    `LTMLE`, `SDR` and `IPSI` through `LongitudinalData.known_mechanisms`; not available for
    `BlipProjection`. It still carries split noise through Q.
- **Sizing.** R per estimator x arm so that, at r_2 - r_10 = 0.02 (or the pilot's estimate if
  larger, capped at 0.03; the pass probability above the cap is reported), a zero blow-up
  difference at the pilot's upper baseline rate, a zero shift and SE ratios of 1 (the pilot's k10
  value in the n-defect case), the probability that every gate of the family passes is at least
  0.95. The design test computes it by simulating the whole family from the pilot's dispersion,
  including the bootstrap of the maximum over estimands (biased upward when estimands share r),
  with each can-fail control's power at that R. Plan rev 6 states R and CPU-hours.
- **Seeds.** A named stream per estimator, arm and control.

Design review (Opus, `guide/step-prompts.md` section 7) runs on plan rev 6 before any gated run.
Placement follows `guide/studies.md` "Where a study runs".

## 6. Plots and assessment

No estimator, engine, target, estimand or result class is added. The key axis changes labels
only: every operation that reads a fit's support (summary, `support()`, plots that mark
experimental estimates, `planned_fits`) sees the new axis through the key, with no other change;
the support report test of each estimator covers it. If a refusal ships, every operation that
refits with the fit's folds or new folds is checked (`refit`, `check_model`, placebo and generated
refuters, planned refits and `planned_fits`, learner assessment, `keep_learners`, serialization);
a refused fit has no result, so no plot changes. The KINDS sweep
(`tests/unit/_capability_sweep_support.py`) and the plot result matrix gain no kind; their
two-fold call sites migrate if refused.

## 7. Docs

Every outcome: each estimator's method-evidence page and row limits name the measured fold
counts; `docs/user-guide/scope-and-refusals.md` or the support-label page says that the fold count
reaches the label. With a refusal: the refusal, and every example showing `n_folds=2`
(`estimators/tmle.py`, `longitudinal/blip.py`, `longitudinal/__init__.py`,
`longitudinal/estimator.py`, `longitudinal/drift.py`, `learners/kept.py`, `_curve_assessment.py`,
`docs/user-guide/longitudinal*.md`, `methods-learners.md`,
`technical-reference/blip-projections.md`, `technical-reference/adaptive-iptw.md`, the plots and
separable-effects notebooks), and the release notes. `python -m tests.docs_impact` lists the rest.

## 8. Order of work

1. Plan review 5 (narrow) of this revision; remediate until clean.
2. Pilot driver in `rows/X310/pilot/`, smoked here with two draws per cell; runner brief; the
   coordinator starts a Sonnet runner.
3. Read the pilot; plan rev 6 with the gated study's declaration, sizing, rows' fold counts and
   the reach grep.
4. Study design review (Opus); remediate until clean.
5. cleverly-tmle `claude/x310-two-fold`: declaration, design test, key axis; implementation
   review.
6. Gated runs (runner threads); read; card to Eric if any estimator has a defect; refusal if
   chosen; register; docs review; PR; merge.

Dependencies: none blocking. A change that moves registered studies' records (a refusal that
reaches a registered cell) joins the consolidated re-run Eric set on 2026-12-20 instead of
running on its own; the X310 study is new evidence, not a re-run.

## 9. Open questions (recommended answer first)

- **Q1 reach.** The key axis applies to every cross-fitted TMLE-family estimator's key in this
  row, so no estimator keeps a supported route at an unmeasured fold count; rows without a
  two-fold measurement then label two-fold fits `experimental` instead of `supported`. The gated
  study measures the five named estimators only. `SurvivalDRTMLE` and `SurvivalCTMLE` inherit
  `LTMLE`'s fold resolution: under a refusal they refuse 2 to 4 folds too (the conservative
  direction, unmeasured either way), and under the axis their two-fold fits read
  `experimental`.
- **Q2 fix shape on a defect.** X165's option B, put to Eric on a card with the study numbers.
- **Q3 a variance correction instead of a refusal.** No: one split's influence curve carries no
  information about the split-to-split term (X165-F10b plan section 3, "Rejected"); repeats are
  the estimator of that term.
- **Q4 reference arm.** Ten folds, the default, with five folds measured beside it.
