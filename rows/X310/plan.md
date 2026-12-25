# X310 plan: two-fold single-split coverage at n = 500

Where the study declaration departs from this plan: [declaration.md](declaration.md).

Rev 8, 2026-12-22 (rev 5 was reviewed clean before the pilot; section 5.1 says what the pilot and
`plan-review-6.md` changed; rev 8 folds `plan-review-7.md`)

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
  listed as a narrowing in the declaration-time enumeration;
- repeated sequential keys (`("cross_fitted", "repeated")`, `_support.py:2683-2686`) take
  `OUTER_FOLDS` (exact) and `REPEATS` (at least, odd: the median needs a central split) as the
  structural key does, and so do repeated point keys (`(scheme, "repeated")`,
  `_support.py:2196-2198`), whose estimates are medians too (`src/cleverly/estimators/tmle.py:5828`,
  `:9252-9253`); a learned-rule repeated value, the one mean-combined point estimate (`:5829`), gets
  an at-least repeats reading without parity under its own option name if the declaration-time enumeration
  finds such a row; the existing repeated rows key at the values their studies fitted (K = 5,
  `repeats=3`).

The license for "at least K" is the training-size argument for pooled targeting: each nuisance
trains on n(K-1)/K rows, which increases in K, so the second-order remainder and its split noise
do not grow with K. The fold-ordering check (section 5.2) tests it; it is not the license. **The fold
count of an existing row** is read claim by claim: for each claim its label makes (at least the
interval calibration), the smallest realized count among the passing cells that carry that claim;
the row takes the largest of these over its claims, so no claim is licensed below where it was
measured. A cell's count is the smallest K such that at least 99% of its fits realized K or fewer, not the one requested,
because design strata cap T59's five requested folds at two or three. `fold-counts.md` lists the
counts of all 224 cross-fitted rows from the declarations; the declaration branch traces which claim
each cell of a mixed row carries (T03.binary, T59) and checks each value against the committed
artifact. Rows with cells below five: T04, T03.binary, G48, G49, G50 (points only),
T-point-shift-learned-density and the replicate-weight T59 rows. A fit below every measured K reads
`experimental`. The fold count is a property of the estimator's split, not of a learner, so the
nuisance standard (guide/science.md point 2) is not engaged. Point keys hold no unit count, so
the limits of a row extended by this study say that n = 500 is the smallest n measured and that
smaller n carries a larger split term (X165: r fell from about 0.05 at 500 to 0.013 at 2,000).

**Then, per estimator, by the gated study (section 5.2):**

The gates return *pass*, *defect* or *undetermined* (section 5.2). k2 and k5 are read separately, and
calibration is a third, separate reading, so every state has exactly one outcome. A design test
enumerates every state of the k2 gates, the clause, the k5 gates, withheld shares, calibration, fold
ordering and early stops, and asserts that.

**Two-fold outcome of an estimator: the first line that holds, over its cells.**

| # | condition at k2 | outcome |
| --- | --- | --- |
| 1 | the study measured the wrong thing (diagnosed) | *Design bug*: fix in the row, rerun under a new declaration that records what changed and why |
| 2 | blow-up defect in some cell, or a G-v or G-shift defect in a cell whose coverage clause reads *under-covers* | *K defect*: Eric's card, recommending refusal |
| 3 | a G-v or G-shift defect in a cell whose clause reads *undetermined* after the last look | *Not shown to cover*: Eric's card, recommending refusal |
| 4 | a G-v or G-shift defect, and the clause reads *covers* in every such cell | *K sensitivity*: Eric's card, recommending no refusal; the rows stay at their measured counts and two-fold fits read `experimental` |
| 5 | any k2 gate undetermined, or line 6 without a k5 pass in every cell | *Undetermined*: no refusal, rows stay, two-fold fits read `experimental` |
| 6 | every K gate passes in every cell | *No K defect*: the pointwise interval claim extends to `single_split_folds >= 2`, subject to the readings below |

- **What line 6 extends.** Keys whose interval kind is the pointwise Wald, t or skew-t interval this
  study reads. Bootstrap and simultaneous-band kinds keep the count they were measured at (for
  example `G02`, full-refit bootstrap at 5; `T02.binary`, bands at 10); a row that mixes kinds is
  split or carries the value per kind. The declaration-time enumeration lists them. If the fold-ordering
  check rejects, the extension is to the measured counts only (2, 5 and 10, exact).
- **Withheld SEs.** A share above 1% at K (99% lower bound at the cell's last look; k10 counts for
  both K) turns a pass at that K into undetermined and never cancels a defect. The card states the
  share.
- **k5 reading.** The same gates on k5, over the estimator's cells, first that holds. *Defect*, any gate in
  any cell: a refusal message does not name five folds, and the estimator's rows measured at five folds go on
  Eric's card. *Undetermined*, any gate in any cell: the message does not name five folds, and those rows stay
  as they are. *Pass*, every gate in every cell: the message may name five folds.
- **Calibration reading (G0 on k10, G1 on k2 and k5), carried by every outcome.** Per estimand and K, the
  first line that holds; a cell, and then the estimator, takes its worst, in the order calibrated,
  conservative, over-conservative, K effect, n defect:
  1. *Calibrated*: SE ratio interval inside [0.93, 1.07], and the 99% coverage interval's lower end at or above
     0.92 (over-coverage alone is no defect).
  2. *Conservative*: the guide's conservative reading, if declared.
  3. *Over-conservative*: any other miss whose SE ratio interval ends above 1.07, with the coverage
     interval's lower end at or above 0.92. Diagnosed; not an n defect.
  4. At k10, anything else: *n defect*. Diagnosed in this row, and a code defect is fixed here. One that meets
     the guide's finite-sample-red rule with no defect found gets its owner row.
  5. At k2 or k5, anything else: *K effect* if the same estimand's k10 is on lines 1 to 3, reported beside
     the gates and never as an n defect; otherwise part of the *n defect*.

  Lines 1 and 2: the limits name n = 500 as the smallest n measured, with the size of any conservatism.
  Lines 3 to 5: outcome line 6 extends the rows at their own registered n and does not claim n = 500.
  `blip:cs` A1 (0.924 at k10, 0.952 at n = 2,000) is expected on line 4 if the cell stops at 12,000 draws
  (chance about 0.8 at a true 0.924) and on line 1 at 48,000 (about 0.76). On line 4 it claims no
  finite-sample-red owner row unless it meets that rule's coverage condition; on line 1 the limits state
  its coverage. Over-conservative is the
  likeliest k10 reading of some `ipsi:ad` (0.75) and `blip:ad` (0.87) estimand; the declaration states each
  reading's chance per cell.
- **Refusal shape, if Eric chooses it.** X165's option B, so the library keeps one rule: one split
  with 2 to 4 realized folds refuses, in `fit` and in `refit(frozen_folds=...)`, through a shared
  helper that also carries X165's distinct-split rule (`structural.py:3235`,
  `_too_few_partitions`). It names only alternatives this study measured clean, so its text is a template. Rows whose own
  passing evidence is at two to four folds (listed above) go on the same card: T59's two folds are a
  cap set by the design strata, so the recommendation exempts a count capped by the design and keeps
  those rows.
- One rule covers every learner, whichever arm shows the defect: no label may read the learner class
  (nuisance standard point 2).
- **Limits of every extended row, and the user-guide passage on fold counts,** state r_2 (how far the
  answer moves with the seed) and the k2 to k10 error-variance ratio, and recommend ten folds or
  repeats. Neither breaks validity, so neither is gated.

**Refusal text (if needed).** "A single cross-fitted split with {k} folds under-covers at small n:
its interval cannot see the split-to-split noise of nuisances fitted on fewer rows (measured in
study {slug}; Chernozhukov et al. 2018, Remark 3.1). Pass {measured_folds}, or {measured_repeats}, or n_folds=1 for in-sample nuisances." (`n_folds >= 5` on a k5
pass, else `n_folds >= 10`; `repeats >= 11 with n_folds >= 2` when k2_r11 reads clean, else that alternative is omitted.) `BlipProjection`'s text omits the repeats
alternative.

**Reach of a refusal** (every fold-resolution site at `fbfcb136` is in `fold-counts.md`, table 2;
the groups):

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
samples K moves the error's variance, its mean and the reported SE.

*What the SE misses.* Given the training folds, a fold's estimate is a mean of independent terms,
and the influence-curve SE estimates its variance at the fitted nuisances. Worse nuisances raise
that variance and the SE together, so part of the split noise is already in the SE. What is not is
the movement of the remainder's conditional mean from split to split and the dependence between
folds. The split variance r_K = E[Var_split(psi_hat_K | data)] / E[SE_K^2] counts both parts, so it
overstates the loss (pilot: `blip:ad` has r_2 of 0.11 to 0.21 and no loss of calibration).
Coverage is a statement about z = (psi_hat - psi) / SE, so the measure is

    excess^z_K = Var(z_K) / Var(z_10) - 1.

A Wald interval calibrated at k10 covers about 2 Phi(1.96 / sqrt(1 + excess^z)) - 1 at K: 0.945 at
0.04, 0.943 at 0.06, 0.938 at 0.10. A ratio of error variance to mean SE^2 is not a substitute: a few
exploding SEs lower it while coverage falls (`IPSI` on law S: -0.48 against an excess^z of +0.18). The
shipped intervals are not all Wald (t or skew-t references), so the formula guides the margin and
shipped coverage is read directly as well.

*Bias.* For the curve D_0 at the exact nuisances, P_n D_0 - psi has mean zero and needs only the
data, so the mean of (psi_hat - psi) - (P_n D_0 - psi) is an unbiased, low-noise estimate of the
estimator's whole bias (remainder, targeting leftover, bounds, estimated Gram matrix).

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
| `LTMLE`, `SDR` (`ate_regimen[always vs never]`, `ey_regimen[always]`) | finite law S (below) and, reported only, the present finite-support law `tests/discrete_law_longitudinal.py`; `law.CellMeans` for outcome and mechanisms: correctly specified (saturated), not exact on a random draw. A saturated cell fit meets empty or near-empty cells more often in a 250-row fold than in a 450-row one (smallest outcome cell mass 0.0059, smallest `C2` cell 0.0078), and a `C2` cell estimated at 0 is truncated at `g_bounds`. That is part of the fewer-training-rows effect under study, so it stays in, declared, and its shares (empty-cell predictions, truncated factors) are reported per K beside r | `make_longitudinal(censoring=True)` (`tanh(L2)` in the outcome, `datasets/longitudinal.py:150-170`); library L-long below; exact g and censoring in closed form, node-2 Q in closed form, node-1 Q by Gauss-Hermite quadrature over `L2` (40 nodes, checked against Monte Carlo in the design test) |
| `IPSI` (`Incremental(2.0)` at both nodes, the mean and its contrast with the natural course) | the same two finite laws (16 outcome cells, binary W), `law.CellMeans` for every nuisance, correctly specified (saturated); truths from the existing oracle `tests/discrete_law_longitudinal_ipsi.py` (`functional_binary`, `TRUTH`, plans `"double"` and `"natural"`, `:77-88`, `:252-255`). The share of read predictions in cells empty in the training fold (about 1.8% at 250 rows against 0.4% at 450, plan review 3 M4) is part of the fewer-training-rows effect under study, declared, and reported per K and per draw | `make_longitudinal(censoring=True)` with `IPSI`; library L-long; truths by a product Gauss-Hermite rule (48 nodes an axis; it reproduces the static truths exactly and a 2e6-unit Monte Carlo within one MC SE; pinned in the design test). The study copies the law's conditionals into its law module and a test pins its draws against `make_longitudinal` at fixed seeds, since the dataset's constants are private (`datasets/longitudinal.py:143-147`); the exact node-1 conditional under the tilt is the Gauss-Hermite integral over `L2` of sum over a2 of q(a2 given H2) Q2(a2, H2), q the tilted treatment probability |
| `BlipProjection` (every reported coefficient) | law P (`tests/studies/blip_projection_laws.py`), saturated fits, the `p_cf` scene's configuration (`blip_projection.py:43`) | law N with `study_super_learner()` (`blip_projection.py:527`) and its `nuisance_errors` (`:673`) |

**Finite law S.** The present law with its treatment and `L2` tables moved to 0.5 + 0.4 (p - 0.5)
(so 0.4 to 0.6), its retention tables to 1 - 0.4 (1 - p) (0.8 and 0.9) and the outcome table kept.
On the present law LTMLE and SDR withhold the SE of 12% to 23% of k10 fits and 44% to 58% of k2 fits,
so coverage across K is conditional on an event that depends on K. S is the least supported of six
candidates whose withheld share is at most 1% at every K. It tests split noise and sparse cells more
than confounding, which is weak on it (unadjusted contrast 0.126 against 0.1375); its smallest outcome
cell expects 7 rows in a 250-row fold. The screen read the withheld share and
nothing else (`pilot/x310_law_screen.py`, `pilot/results/law-screen.md`). The present law stays as
a reported stress cell; its withheld shares go into the rows' limits.

Libraries (study declarations, as the pilot driver has them): **L-pt**, a Super Learner of a
main-terms GLM, a ridge-penalized degree-2 GLM, a ridge-penalized cubic spline GAM (knots at
quartiles) and a depth-2, learning-rate 0.05, early-stopped booster at 32 bins, as classifier and
regressor. The penalties keep members from separating at 250 rows; 32 bins keep the booster the
same learner at 250 and 450 rows. **L-long**, the same library at every node and for the
pseudo-outcome regressions.

**Deciding cells (frozen here, before the gated run on new seeds).** Every correctly specified cell
(law S for `LTMLE`, `SDR` and `IPSI`) decides. An adaptive cell decides when it is in the bias
regime: at k10 the 99% interval of its bias is inside 0.2 SE for every estimand. All five meet it on
the pilot (`pilot/results/bias.md`; the widest reach is 0.133 SE), so **all ten cells decide**.

- This replaces rev 5's rate reading. Its bound B multiplies two error norms and was 0.42 to 1.87 SE
  at 450 rows (`BlipProjection`: about 100), while the measured bias is at most 0.083 SE. It also
  read the arm at 250 rows, where a K defect would show.
- It is a criterion on bias alone. The remainder's SD is 0.10 to 0.44 SE at k10; its effect on
  calibration is what G-v reads. The RMSE ratios between 250 and 450 rows are reported only.
- An arm easy at 450 rows is likely easy at 250, so the verdict covers such laws and learners, and
  the limits say so.
- The criterion was chosen after B had failed on the same pilot. The gated draws report the same
  reading again.
- Withheld shares are always reported; section 1 says what a share above 1% does.

### Fits per draw (common data, separate partitions)

`random_state` seeds both the outer partition and the learners; each arm and split has its own
named seed, so arms share the draw's data and not a partition. The pairing is by draw. The pilot
fitted k10 and k5 at two splits and k2 at five. The gated study fits k10 at one split (s0), k5 at one
and k2 at five: per CPU-hour this is within a few percent of the best allocation for `excess` in
every adaptive cell but `blip:ad`, where two k2 splits are 8% better, on rev 6's error-variance measure (`pilot/results/allocation.md`).
A cell with k10 s1 as an A/A arm is named under Controls.

### 5.1 Pilot P (done; descriptive, gated nothing)

300 draws per estimator x arm at n = 500 at `fbfcb136`; driver `pilot/x310_pilot.py`, readings in
`pilot/results/`. Three of 27,000 single-split fits refused. What it showed, with 99% draw-level bootstraps:

| cell | r_2 | worst `excess` (99% upper bound) | k2 - k10 shift / SE, largest | k10 coverage, range |
| --- | --- | --- | --- | --- |
| tmle:cs | 0.069 | +0.011 (0.053) | +0.015 [-0.006, +0.036] | 0.960 |
| tmle:ad | 0.141 | +0.052 (0.141) | -0.095 [-0.135, -0.058] | 0.962 |
| ltmle:ad | 0.193, 0.197 | +0.080 (0.168) | -0.061 [-0.099, -0.026] | 0.950, 0.955 |
| sdr:ad | 0.231, 0.278 | +0.146 (0.255) | -0.067 [-0.108, -0.023] | 0.943, 0.950 |
| ipsi:ad | 0.032, 0.105 | +0.097 (0.158) | +0.061 [+0.037, +0.087] | 0.962, 0.965 |
| blip:cs | 0.297 to 0.352 | +0.011 (0.138) | -0.050 [-0.112, +0.011] | 0.883 to 0.953 |
| blip:ad | 0.114 to 0.210 | +0.001 (0.076) | -0.026 [-0.066, +0.013] | 0.942 to 0.960 |

The table's `excess` is rev 6's measure, on error variance over mean SE^2. On excess^z
(`pilot/results/zvar.md`) the k2 values are +0.037 `tmle:ad`, +0.034 `ltmle:ad`, +0.118 `sdr:ad`, +0.090
`ipsi:ad`, +0.032 `blip:ad` and +0.005 or less in `tmle:cs` and `blip:cs` (worst estimand, SE 0.02 to
0.05).

What changed after the pilot, all of it with pilot data seen: the variance gate reads excess^z and not
r (rev 6 used `excess`; its review showed that `excess` hides a loss); deciding cells read measured bias
and not B; the finite law; three-way verdicts with two looks; the coverage clause; the outcome table.
No margin moved. The gated run uses new seeds.

*Law S has been read.* Review 6 ran 300 scratch draws on it (own seeds, `results/law-s-probe-rows.csv.gz`)
after it was frozen: k2 excess^z is +0.16 to +0.20 for `LTMLE`, +0.26 to +0.32 for `SDR` and +0.10 to +0.18
for `IPSI`, with coverage 0.01 to 0.02 lower than at k10. The law does not change because of this.

*Calibration at k10.* `blip:cs` covered the A1 intercept at 0.883 in the pilot. On 700 new draws it covers
0.924 at n = 500, 0.930 at 1,000 (400 draws) and 0.952 at 2,000 (250), with no bias, an SE ratio near 1
and misses on both sides alike: a small-sample tail effect that fades with n, not a K effect and
no sign of a code defect. `ipsi:ad` and two `blip:ad` coefficients are conservative (SE over SD 1.06 to
1.11). Against the exact-nuisance curve's SD (6,000 draws, `x310_bias.py`'s curves), the k10
mean SE is 1.00 and 1.01 times it for `ipsi:ad`, so that SE is right and the pilot's low error SD is chance;
for `blip:ad` it is 1.08 to 1.09 on all five coefficients, a real, mild conservatism. The declaration states
its cause before it declares the conservative reading for that arm; `ipsi:ad` does not get one.

### 5.2 Gated study G

A registered study, working slug `two-fold-single-split`, one record per estimator family at
n = 500, on new seeds. Ten deciding cells, and the three present-law stress cells, reported only.

**Verdicts and looks.** Each cell is read at R_max/4 and at R_max draws, at one-sided levels 0.002 and
0.008 (sum 0.01, a Bonferroni split, so no assumption on the correlation of looks). A gate with
margin m returns *pass* when its upper bound at the look's level is at most m, *defect* when its lower
bound is above m, and otherwise goes on; after the last look it is *undetermined*. A verdict once
given is kept. A cell stops at the first look when every gate has a verdict and, if G-v or G-shift
returned defect, the coverage clause has one too. Calibration is read on the draws the cell has, at least 2,500.
Error bound: 0.01 per gate and side, so up to about 0.05 in a cell with several gates at their
margins. A true excess^z between about 0.03 and 0.05 mostly ends undetermined at the full cost, by design. No
other stop, extension or peek is allowed; every look is written to the record.

- **G-v (primary).** excess^z_2, the maximum over the cell's estimands, margin 0.04 (rev 5's coverage
  budget of 0.005). Draw-level bootstrap with a fixed seed, the within-draw splits averaged. Pass bound: the
  percentile of the bootstrap maximum at 50,000 resamples. Defect bound: per estimand on the log
  ratio, estimate less z times the bootstrap SE, Holm over estimands (the percentile bound runs at up
  to 3.7 times its level on that side). The design test checks both levels on a law with rare extreme
  SEs. The same gate on excess^z_5 for k5.
- **Blow-up clause.** |z| > 5, k2 (the indicator averaged over its five splits) less k10, margin 0.005.
  Bounds: a cluster-robust paired score interval by draw. Its design test checks the level at the
  margin, including a k10 rate near 0, and replaces it with an exact unconditional bound on k2 s0 against
  k10 s0 if it exceeds the nominal level. No event at all passes from about 1,650 draws at level 0.002.
- **G-shift (per estimand).** mean(psi_k2 - psi_k10) / SE, margins -0.1 and 0.1: pass when every interval is
  inside, defect when one is wholly outside (Holm over estimands).
- **Coverage clause.** Read in the cell that has the G-v or G-shift defect, per estimand, k2 averaged
  over its splits, bootstrap by draw at the look's level. *Covers*: the lower bound of cov(k2) - cov(k10) is
  at least -0.01 and that of cov(k2) at least 0.93, for every estimand. *Under-covers*: either upper
  bound is below its limit for some estimand (Holm); a miss of the
  0.93 part counts only if that same estimand's paired part does not cover, since k10 may be as low. If no miss
  counts and the clause does not read *covers*, it is undetermined. The -0.01 is the loss at an
  excess^z of about 0.085; 0.93 is one point above the guide's floor. Both only set which recommendation Eric's
  card carries, since every such defect goes to him with the coverage numbers.
- **G0 and G1 (calibration of the shipped interval), on k10 and on k2, k5.** The SE ratio is mean SE
  over error SD, the repo's orientation: 99% bootstrap interval inside [0.93, 1.07]; and the coverage
  clause of the calibration reading in section 1, with the conservative reading for all
  calibration cells of an arm alike once the diagnosis above allows it.
- **Reported only.** r_2 and its robust twin; rev 6's `excess` with the mean and median SE^2 ratios; the bias of
  every K (P_n D_0 stored per draw) and the remainder's SD; the RMSE ratios; empty-cell, truncated and
  withheld shares; the present-law stress cells.
- **Fold ordering.** Per cell and estimand (Holm), a one-sided test at 0.01 at the cell's last look, on the draws
  where both arms were fitted, that
  excess^z_5 exceeds excess^z_2, and that zero (k10) exceeds excess^z_5 by more than 0.04. A rejection makes that estimator's
  axis exact-match. The design test states its power at a reversal of 0.04.
  **Amended 2026-12-24, after the reading (Eric):** the reversal in `blip:cs` does not make the G66 rows exact. They keep "at least". It lies between two and five folds, those rows were measured at
  five and ten, and five and ten agree.
- **Conditional stage.** For an estimator on outcome lines 2 or 3, k2_r11 (one fit, `repeats=11`; not
  `BlipProjection`) runs on its cells' first-look draws and is read once at 0.01 on the K gates against
  k10 and on G1. It exists to name the refusal's alternative, so it runs only then, or after the card if Eric chooses refusal on
  line 4.
- **Run order.** The `cs` cells first (a few CPU-hours each). An adaptive cell of an estimator
  already on line 2 stops k2 at its first look, with its coverage reported, and goes on with k10 and k5
  alone until k5 has a verdict, since five folds is the refusal's main alternative.

**Controls**, on their own seed streams, read once at level 0.01. A constructed control is built from the
*k10 s1* fit, so its noise against k10 s0 is that of two real fits, with its SE as measured.

A pseudo-split set is five values a draw: psi_k10,s1 plus SE times sqrt(delta Var(z_10)) times a
standardized k2 split deviation. One deviation vector is drawn whole across estimands, independently of
the draw, from the pilot's rows, or for law S from the probe's rows (`results/law-s-probe-rows.csv.gz`).

| control | cells | draws | must return |
| --- | --- | --- | --- |
| A/A pair, k10 s1 against k10 s0 | `tmle:cs`, `ltmle:cs`, `sdr:cs`, `ipsi:cs` (law S), `blip:cs`, `tmle:ad` | 14,000 (`tmle:ad` 4,000) | pass on G-v, blow-up and G-shift |
| pseudo-splits, delta = 0.08 | the same | the same | defect on G-v |
| delta = 0.10, with the SE of 0.2% of fits multiplied by 30 | `ipsi:cs`, `tmle:cs` | 14,000 | defect on G-v |
| real can-fail: k2 against k10 on the present law, over draws where k10 s0 and at least one k2 split report an SE (about 70%) | `sdr:cs` | 14,000 | defect on the G-v statistic (the withheld rule does not apply to a control) |
| 2% of pseudo-splits moved by 8 SE | `tmle:cs` | 14,000 | defect on the blow-up clause |
| 0.15 SE added | `tmle:cs`, `ltmle:cs` | 14,000 | defect on G-shift |

Review 7 computed power of at least 0.98 for each from pilot and probe rows. The design test
recomputes it and raises a control's draws before the run if it falls below 0.95. `tmle:ad`'s controls cost about
29 CPU-hours, the others a few.
*Known-g arm* (reported G1 control): as rev 5, `fit(treatment_probabilities=...)` and
`LongitudinalData.known_mechanisms`.

**Sizing.** R_max passes G-v on a cell's worst estimand with probability at least 0.95 at a true excess^z of
0.02 (level 0.008), rounded up for the family (`results/zvar.md`, last column).

| cell | draws needed, worst estimand | looks (draws) | CPU-s a draw | CPU-hours, first look / both |
| --- | --- | --- | --- | --- |
| tmle:ad | 17,100 | 5,000 / 20,000 | 31 | 43 / 172 |
| ltmle:ad | 11,700 | 4,000 / 16,000 | 79 | 88 / 351 |
| sdr:ad | 16,900 | 5,000 / 20,000 | 110 | 153 / 611 |
| ipsi:ad | 7,800 | 2,500 / 10,000 | 126 | 88 / 350 |
| blip:ad | 19,100 | 6,000 / 24,000 | 124 | 207 / 827 |
| every `cs` cell | 3,600 to 39,600 | 12,000 / 48,000 | under 1 | under 3 / 13 |

First looks cost about 580 CPU-hours over the five adaptive cells, the worst case about 2,310. If `LTMLE`,
`SDR` and `IPSI` land on line 2 from their `cs` cells, as the law S probe suggests, their second looks need k10 and
k5 only and the worst case is about 1,930. At the pilot's point values `tmle:ad`, `ltmle:ad` and `blip:ad` most
likely end undetermined after both looks.

*Chance of each verdict.* Known before the run: `tmle:ad`'s pilot shift is -0.095 SE, so at 20,000 draws its G-shift
is predicted to pass with probability about 0.51, return defect 0.27 and stay undetermined 0.22. The
margin stays. A shift of 0.1 SE costs about 0.001 of coverage, so a defect there should reach line 4. The design
test simulates every cell's whole family with both looks from the pilot's and the probe's records, and reports the
probability of each outcome line at a true excess^z of 0, 0.02, 0.04 and 0.08 and at the pilot's values.

**Seeds.** A named stream per estimator, arm and control; a look continues the same stream.

Design review (Opus, `guide/step-prompts.md` section 7) runs on this plan before any gated run (review 6: revise; folded into rev 7; review 7: revise, folded into rev 8; a confirmation review of rev 8 left one clause, fixed as it prescribed. The declaration gets its own review).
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

1. Done: plan reviews 1 to 5.
2. Done: pilot driver, runners, shards.
3. Done: pilot read; this revision; `fold-counts.md`.
4. Study design review (Opus); remediate until clean.
5. cleverly-tmle `claude/x310-two-fold`: diagnose the conservative `ipsi:ad` and `blip:ad` cells;
   declaration, design test, key axis; implementation review.
6. Gated runs, one look at a time (runner threads); read; card to Eric if any estimator has a defect; refusal if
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
