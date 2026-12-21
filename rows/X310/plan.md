# X310 plan: two-fold single-split coverage at n = 500

Rev 2, 2026-12-21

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

**What ships in every outcome: a fold-count axis.** These estimators' support keys gain an
`outer_folds` option holding the realized fold count of a single split, read as a range option:
a row measured at K covers a fit with at least K realized folds. Each existing row takes the
fold count its registered study fitted (enumerated in plan rev 3 from the declarations). A fit
below every measured K then falls outside the rows and reads `experimental`. The fold count is a
property of the estimator's split, not of a learner, so the nuisance standard (guide/science.md
point 2) is not engaged. The "at least K" reading rests on the study measuring r at 2, 5 and 10
folds and finding it non-increasing in K on every cell (a declared reading, section 5.2); if a
cell shows r rising with K, the axis becomes exact-match for that estimator.

**Then, per estimator, by the gated study (section 5.2):**

- *No defect at two folds* (primary gate passes on both arms, the k10 reference calibrates): its
  rows extend to `outer_folds >= 2` at n = 500 with this study as evidence, and their limits name
  the law, the arms and the fold counts measured.
- *Defect at two folds* (the primary gate fails and the diagnosis finds the split-noise
  mechanism, not a design bug): the composition is refused, following X165's shape so the library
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

**Reach of a refusal** (built in plan rev 3 from a grep of every fold-resolution site; the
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
| Known mechanisms | `_known_factors` (`longitudinal/estimator.py:2009-2021`), `TMLE.with_known_mechanism` (`tmle.py:4066`) |

The key axis reuses `OUTER_FOLDS` with a new range reading (fit at least the row's count) in
`option_covered`, and the structural key keeps its exact reading. A refusal, if needed, lives in
one helper in `learners/crossfit.py` that the SNMM moves to as well.

## 4. Tests

The key axis ships in every outcome, so its tests do too:

- A fit at 2, 3, 4 and 10 realized folds against rows at 5 and 10: covered exactly when the fit's
  count is at least the row's; a cluster-capped split keys at its realized count; `n_folds=1` keys
  as in-sample, unchanged; the fold-targeted CV-TMLE two-fold rows still cover their cells.
- Mutation control: with the range reading replaced by equality, or the axis dropped from a key,
  a test fails.

If a refusal ships: refusal at realized folds 2, 3 and 4 in `fit`, `refit(frozen_folds=...)` and
`TMLE`'s `split_plan` route, for each class in the reach table including subclasses; acceptance at
5 folds, at `n_folds=1`, and at 2 folds with `repeats=11`; the distinct-split rule; internal
per-split refits of a valid fit never tripped (check_model, placebo, generated refuters, planned
refits, learner assessment), one test per caller; mutation controls (refusal removed; floor at 3).
Every call site with 2 to 4 folds and one split for a refused estimator migrates (grep list in
rev 3).

## 5. Studies

### Laws and arms (both stages)

Each estimator gets a correctly specified arm, exact for every nuisance including the sequential
and pseudo-outcome regressions, and an adaptive arm whose learner reaches the rate on its law
(`guide/studies.md`, "Nuisances in estimator studies"). Arm learners are study declarations and
reach no key or label.

| estimator | correct arm: law, learners, why exact | adaptive arm: law, learner |
| --- | --- | --- |
| `TMLE` (`cross_fit=True`, pooled targeting, `cv_evaluation=False`; ATE, `truth["ate"]`) | `make_binary_outcome`: logistic treatment and outcome in main terms; `cleverly.learners.GLM(binomial)` for both, the outcome learner receiving A (the unpenalized MLE, not sklearn's default L2 penalty) | a law with nonlinear g and Q and a bounded outcome (`make_nonlinear_bounded`, `q_bounds=(0, 1)`), study Super Learner (degree-2 GLM, splines, shallow booster) with `nuisance_errors` against the exact conditionals |
| `LTMLE`, `SDR` (`ate_regimen[always vs never]`, `ey_regimen[always]`) | finite-support law of `tests/discrete_law_longitudinal.py` with `law.CellMeans` for outcome and mechanisms, saturated and so exact, as `ltmle_crossfit_properties.py:200-221`; report the share of predictions in cells empty in the training fold per arm | `make_longitudinal(censoring=True)` (its `tanh(L2)` term makes main-terms GLM wrong, `datasets/longitudinal.py:150-170`), the study Super Learner with `nuisance_errors` |
| `IPSI` (`Incremental(2.0)` mean at the last horizon, its contrast with the natural course) | `make_longitudinal_repeated` law (`tests/studies/ltmle_repeated_law.py`, truths by `tilt_counterfactual` `:803`); quasibinomial GLM for treatment and censoring (correct, `canonical_ipsi_repeated.py:25-27`); saturated `CellMeans` outcome, not `CellMeansBackoff` (whose fallback depends on K, `ltmle_repeated_properties.py:437-447`); report the empty-cell share | `make_longitudinal` with `IPSI`, the study Super Learner; truths by Monte Carlo under the tilted law (10^7 draws, MC SE at most 2e-4, computed and pinned in the design test) |
| `BlipProjection` (every reported coefficient) | law P (`tests/studies/blip_projection_laws.py`), saturated fits, the `p_cf` scene's configuration (`blip_projection.py:43`) | law N, `study_super_learner()` (`blip_projection.py:527`) with `nuisance_errors` (`:673`) |

The rev 3 smoke checks every correct arm reproduces its truth with exact nuisances at large n and
reports the empty-cell shares at n = 500 under 2-fold training (250 rows).

### Fits per draw (common data, separate partitions)

`random_state` seeds both the outer partition and the learners; each arm and split uses its own
named seed, so arms share the draw's data and not a partition. The pairing is by draw.

- k10: two single splits (s0, s1);
- k5: one single split (s0);
- k2: five single splits (s0 to s4);
- k2_r11: one fit with `repeats=11` (not for `BlipProjection`).

### 5.1 Pilot P (descriptive, gates nothing)

Scratch driver in `rows/X310/pilot/` at a pinned cleverly-tmle commit; a Sonnet runner runs it.
R = 300 draws per estimator x arm at n = 500, every fit above except k2_r11 (timed on 20 draws
only). It reports, per estimator x arm x estimand:

1. k10 calibration first: SE ratio (error SD over RMS SE) with a bootstrap 99% interval, shipped
   coverage, so the design review sees the n = 500 reference before sizing (M2).
2. r_2, r_5 and r_10 (r_10 from (a - b)^2 / 2 of the two k10 splits; r_5 from the k5 fit against
   k10 s0 is not a within-K variance, so r_5 is read in the gated study, which adds a second k5
   split), each with a bootstrap 95% interval over draws, a robust companion (the within-draw
   split variance replaced by the squared MAD of the five k2 estimates times 1.4826^2), and the
   count of blow-ups (|psi_hat - truth| / SE > 5) per arm.
3. The paired mean shift mean(psi_k2 - psi_k10) / mean SE with a 95% interval.
4. Discordance of k2 s0 against k10 s0 coverage (for G2 sizing), and the fit failures and
   refusals per arm.
5. Seconds per fit per arm, for the brief's budget.

No flag is read from the pilot: every estimator runs the gated study with the fix arms.

### 5.2 Gated study G (declared in plan rev 3, after the pilot)

A registered study, working slug `two-fold-single-split`, one record per estimator family at
n = 500. Arms `*_k10` (two splits), `*_k5` (two splits), `*_k2` (five splits), `*_k2_r11` where
offered, on the correct and adaptive arms of every estimator, on common draws.

- **G0 (reference).** G1 below on the k10 arm, declared: if k10 fails at n = 500, that is an
  n defect, not a K defect. It is fixed in this row where the cause is found (guide/science.md,
  "Defects found along the way"), and the K decision is then taken from G-r and G-shift alone.
- **G-r (primary, per estimator x arm, pooled over its estimands).** Pass when the 99% upper
  bound of r_2 - r_10 is at most 0.04 (a predicted coverage loss of at most 0.005), and the robust
  companion's 99% upper bound is at most 0.04, and blow-ups in k2 are not more frequent than in
  k10 (one-sided exact test at 0.01). The same gate on r_5 - r_10 for the k5 arm.
- **G-shift.** The 99% interval of mean(psi_k2 - psi_k10) / SE lies inside [-0.1, 0.1] (a mean
  shift of 0.1 SE moves Wald coverage by under 0.001).
- **G1 (calibration of the shipped interval).** On every k2, k5 and r11 cell: the SE-ratio rule
  (99% bootstrap interval inside [0.93, 1.07]) and the coverage clauses of `guide/studies.md`
  "Red cells", declared before the run; the conservative reading applies to r11 cells only, as in
  X165.
- **G2 (supporting).** Shipped coverage, k2 s0 minus k10 s0, pooled over estimands and laws within
  estimator x arm as X165 did: the lower end of the paired 99% interval at least -0.005. A per-cell
  G2 cannot pass at reachable R (plan review 1, B2), so it is not read per cell.
- **Monotone reading (for the key axis).** r_2 >= r_5 >= r_10 up to their 95% intervals on every
  estimator x arm; a violation makes that estimator's axis exact-match (section 1).
- **Outcome per estimator.** G0, G-r, G-shift and G1 pass on k2 for both arms: no defect. Any of
  G-r, G-shift or G1 fails on k2 with the mechanism diagnosed: defect, refuse, and the k5 and r11
  arms must pass G-r, G-shift and G1 to be the named alternatives.
- **Controls, on their own seed streams.**
  - *Can pass:* an A/A pair, k10 s0 against k10 s1, read through G-r (r = 0 by construction up to
    r_10) and G2; and a noise-and-widen arm, the k10 s0 estimate plus independent
    N(0, r_hat SE^2) noise per split with SE x sqrt(1 + r_hat), r_hat the pilot's r_2: it has the k2
    arm's discordance and is calibrated, so it must pass G1 and G2.
  - *Can fail:* the same constructed arm without the widening at r = 0.06 must fail G-r; the A/A
    reference with SE x 0.975 (a gap of about -0.006 to -0.007, just past the margin) must fail
    G2. Each with power at least 0.90 in the design test.
  - *Known-g arm* (`TMLE`, `LTMLE`, `SDR`, `IPSI`, exact treatment and censoring through
    `with_known_mechanism` or `_known_factors`): reported G1 positive control; it still carries
    split noise through Q.
- **Sizing.** R per estimator x arm by the predictive rule from the pilot's dispersion of r and of
  the SE ratio, family-wise pass probability at least 0.95 with no defect, computed in the design
  test, with the power of each can-fail control at that R. Plan rev 3 states R and CPU-hours.
- **Seeds.** A named stream per estimator, arm and control.

Design review (Opus, `guide/step-prompts.md` section 7) runs on plan rev 3 before any gated run.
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

1. Plan review 2 (narrow) of this revision; remediate until clean.
2. Pilot driver in `rows/X310/pilot/`, smoked here with two draws per cell; runner brief; the
   coordinator starts a Sonnet runner.
3. Read the pilot; plan rev 3 with the gated study's declaration, sizing, rows' fold counts and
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
  study measures the five named estimators. `SurvivalDRTMLE` and `SurvivalCTMLE` inherit
  `LTMLE`'s fold resolution and get one correct-arm cell each in the gated study, so a refusal
  that reaches them is measured. The other estimators get no study cells here.
- **Q2 fix shape on a defect.** X165's option B, put to Eric on a card with the study numbers.
- **Q3 a variance correction instead of a refusal.** No: one split's influence curve carries no
  information about the split-to-split term (X165-F10b plan section 3, "Rejected"); repeats are
  the estimator of that term.
- **Q4 reference arm.** Ten folds, the default, with five folds measured beside it.
