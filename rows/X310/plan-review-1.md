Plan review 1 of rev 1 (plans commit e9f5681720f295c9fc4095b4302ea49ca6cf7777)

Reviewed against cleverly-tmle `fbfcb136`. Sources read: `rows/X310/plan.md`, `scope.md`,
X165 `F10/pilot-gate-review.md`, `F10b/plan.md` sections 1-3, 5 and 6, `F10b/plan-decision-records.md`
sections 0 and 2.5, `guide/studies.md` (Red cells, Sizing, Design rules, Nuisances in estimator
studies), `guide/science.md` (Theory and comparators, nuisance standard, linear-remainder check),
cleverly-tmle `CLAUDE.md`.

Code claims that check out: `TMLE` `n_folds=10`, `repeats=1` (`estimators/tmle.py:1815-1817`);
docstring examples with `n_folds=2` (`estimators/tmle.py:71`, `longitudinal/blip.py:904`); `LTMLE`,
`SDR`, `IPSI` `n_folds=10` (`longitudinal/estimator.py:11896`, `:12237`, `:12564`; base `:6543`),
each with `repeats` (`:11919`, `:12259`, `:12583`; base `:6564`); `BlipProjection` `n_folds=10`,
`learner_folds=5` (`blip.py:945-946`), its own partition (`blip.py:1673-1681`) and a single
`frozen_folds` refit (`blip.py:1743-1749`); the SNMM refusal (`structural.py:218`, `:3118-3150`);
the split axes on the structural key only (`_support.py:1036-1050`, `:2887-2894`); the point key
carries `("cross_fitted", "repeated")` but no fold count (`_support.py:2683-2686`). The truths the
pilot names exist (`make_binary_outcome` returns `ate`; `make_longitudinal` returns
`ate_regimen[always vs never]` and `ey_regimen[always]`, `datasets/longitudinal.py:420-433`;
`RepeatedOutcomeLaw.tilt_counterfactual`, `tests/studies/ltmle_repeated_law.py:803`;
`LAW_N.truths()`, `tests/studies/blip_projection_laws.py:230-232`).

## Blockers

**B1. The "GLM arm (correct)" is misspecified for LTMLE, SDR and BlipProjection, and the adaptive
arms do not reach the rate on two of the four laws, so neither arm isolates the split-noise
mechanism.**

Evidence.
- `make_longitudinal`'s outcome has a `tanh(L2)` term "so a `glm` nuisance learner here is
  misspecified rather than accidentally exact" (`datasets/longitudinal.py:150-170`). The node-1
  sequential regression integrates the node-2 regression over `L2 ~ N(0.6 W1 + 0.9 A1, 1)`, so no
  main-terms logistic model holds it either. The registered cross-fitted LTMLE study says so:
  "The sequential regressions stay misspecified on both sides"
  (`tests/studies/canonical_ltmle_crossfit.py:200-206`).
- Law N has `sin(pi W1)` and `W1^2` in `A2`, `W1^2` in `C1`, and the interactions
  `A1 W2`, `A2 L2`, `L2 A1 A2` and `A2 sin(pi W1)` in `Y` (`blip_projection_laws.py:101-160`).
  Main-terms `GLM(binomial)` is wrong for the treatment, the censoring and the outcome. The blip
  study's own learned cell adds the squares "which law N's mechanisms and outcome need"
  (`blip_projection.py:64-75`).
- With `g` right and `Q` wrong (LTMLE, SDR), or both wrong (Blip on law N), the remainder
  `(g_hat - g)(Q_hat - Q)` is first order in the error of `g_hat`, not second order. The arm's
  SE ratio, coverage and k2-minus-k10 contrast then mix misspecification with split noise.
  `guide/studies.md` ("Nuisances in estimator studies") requires a correctly specified arm that
  gates. These arms cannot do that job.
- Additive spline logistic misses law N's `Y` interactions, so it does not reach the rate there.
  On the IPSI law every column is discrete (`W` in {0, 1, 2}, binary nodes:
  `datasets/longitudinal.py:1189-1196`). A `SplineTransformer` on a 0/1 column gives a degenerate
  basis, and the main-terms quasibinomial GLM is already correct for treatment and censoring
  (`canonical_ipsi_repeated.py:25-27`), so that arm adds nothing adaptive. On the IPSI arm,
  `CellMeansBackoff` falls back to a GLM on cells it has not seen (`ltmle_repeated_properties.py:437-447`).
  A 250-row training fold leaves many more cells unseen than a 450-row fold does, so the two-fold
  arm fits a different effective outcome learner than the ten-fold arm. K changes the learner as
  well as the split.

Fix. For each estimator, name a law and a learner per nuisance (including every sequential or
pseudo-outcome regression) that is exactly correct, and state the argument in the plan.
- LTMLE and SDR: the finite-support law `tests/discrete_law_longitudinal.py` with `law.CellMeans`,
  as `ltmle_crossfit_properties.py:200-221` already does. Check that the cells stay populated in a
  250-row training fold at n = 500, or report the share of backed-off predictions per arm.
- BlipProjection: law P with saturated fits for the correct arm (the `p_cf` scene's
  configuration). For the adaptive arm on law N, use the declared study Super Learner
  (`study_super_learner`, with `nuisance_errors` against the exact conditionals), which is the
  learner already shown to reach the rate there.
- IPSI: drop the spline arm. Replace it with an adaptive learner on a law with a continuous
  covariate, or argue that the discrete law has no separate rate regime and run one arm. Report
  the backoff share per arm.
- Keep `make_longitudinal` with GLM only as a reported misspecified-Q arm, if at all.

**B2. G2 (per-cell paired non-inferiority at -0.005) cannot pass at any feasible R, so the
"no defect" branch is unreachable and the study decides by imprecision.**

Evidence. X165's G2 was pooled over laws and bands per arm (`F10b/plan.md` section 5: "per gated
arm, pooled over laws and bands"), which was 24 cells x 7,200, about 173,000 pairs per arm
(`plan-decision-records.md:44-48`). Even so, the real witness `glm_k2` failed only narrowly (-0.0064,
low end -0.0073). Plan 5.2 applies G2 to every estimator x law x arm x estimand cell and cites
"about 7,200 kept fits a cell" as the analogue, which is not the same quantity.

Arithmetic. At a true difference of 0, a cell passes with probability
`Phi(0.005/se - 2.576)`, where `se` is about `sqrt(p_disc / R)`. X165's GLM pair has a
paired-difference SD of 0.094 against an SE of 0.33, which gives a discordance of about 0.04-0.05.
Then:
- one cell at 0.95 needs `se <= 0.0012`, so R is about 30,000;
- a family of about 20 to 30 cells at 0.95 needs `se <= 0.0009`, so R is about 50,000 to 60,000;
- the spline arms' discordance, with X165's two-fold blow-ups, is higher still.

At a true gap of -0.002 (r about 0.017, practically harmless), no R in reach passes. Section 1
then routes every G2 failure in which "the diagnosis finds the split-noise mechanism" to refusal,
and split noise is present at any K. So the decision is refusal by default, not by measurement.

Fix. Gate the quantity the mechanism acts through. Make r (section 2) the primary gate:
- pass when the 99% upper bound of `r_2 - r_10` is at most 0.04, which is a predicted coverage
  loss of at most 0.005;
- read r with S >= 5 two-fold splits per draw, which is far more efficient per draw than
  coverage discordance;
- add a robust (MAD-based) companion and a declared tail rule, because of the blow-ups;
- add a paired mean-shift bound, `|mean(psi_k2 - psi_k10)| / SE` (m7), since r cannot see bias.

Keep coverage G2 as a supporting gate, pooled over estimands and laws within estimator x arm, as
X165 did. In the design test, give the pass probability at the pilot's r and the R it needs. If
the row deliberately chooses "refuse unless shown non-inferior", it must say so, give the designed
chance of each outcome, and put that goal choice on Eric's card. It cannot leave it implicit.

## Majors

**M1. The pilot flag points the wrong way and is underpowered at the boundary.**

Evidence. Section 5.1 flags only when the lower 95% end of `r_2 - r_10` exceeds 0.04. With the
claimed SE of 0.006, a true r of 0.05 (coverage about 0.944, a gap past the G2 margin) is flagged
less than half the time. An unflagged estimator goes to the gated study without `*_k5` or
`*_k2_r11` arms. If its k2 cell then fails, the fix is unmeasured and a second study is needed.

The SE of 0.006 also assumes Gaussian split dispersion. X165's spline two-fold fits had an error
SD of 0.754 against a robust SD of 0.392 (`F10b/plan.md` section 1). With tails that heavy, a
300-draw variance estimate and its bootstrap interval are unreliable.

Fix. Include the fix arms (`*_k5`, and `*_k2_r11` where `repeats` exists) for every estimator in
the gated study, whatever the flag. If the flag stays, make it conservative: flag when the 95%
*upper* end exceeds 0.04, or the point estimate exceeds 0.02. Report the robust r and the count of
blow-ups (|z| > 5) per arm, and compute the SE of r from the pilot rather than from X165's values.

**M2. The ten-fold reference is not known to be calibrated at n = 500, so G1 on the k2 cells
cannot attribute a failure to the fold count.**

Evidence. The registered evidence for these estimators sits at larger n:
- LTMLE: n = 2,000 (`canonical_ltmle_crossfit.py:40`);
- SDR: n = 2,000 (`canonical_longitudinal_sdr.py:156`);
- IPSI: n = 8,000 (`canonical_ipsi_repeated.py:31`, where X19 needed 24,000);
- BlipProjection: n = 4,000 (`blip_projection.py:132`), with a ladder at 1,000 and 2,000.

X165 found that its own ten-fold references fail the SE band at n = 500 in thin cells
(`plan-decision-records.md`, section 0 table). Non-structural keys hold no unit count. `UNITS`
is a structural option only (`_support.py:1042-1050`, `:2894`), so an n = 500 fit already reads
labels from n of 2,000 or more. A k5 fix arm on such an estimator fails G1 for a reason that has
nothing to do with K.

Fix.
- Read G1 on the k10 arms too, and declare the reading in advance: if k10 fails G1 at n = 500,
  the defect is n, not K. It is recorded as a defect found along the way (`guide/science.md`),
  given an owner and a row, and the K question is then decided by the r and G2 contrasts alone.
- Have the pilot report k10 calibration first, so the design review sees the n = 500 situation
  before sizing.

**M3. The refusal's reach is not stated, and it would refuse a registered two-fold TMLE
composition.**

Evidence.
- `support_cases.py:507-528` (T03.binary, T04) are fold-targeted CV-TMLE cells with
  `n_folds=2, cv_evaluation=True`, measured at n = 1,000 (`fold_targeted_cvtmle.py:37-40`,
  `N_FOLDS = 2`). Plan section 1 calls them "learned rules". A refusal in `TMLE.fit` at fewer than
  5 realized folds would refuse a supported, registered composition.
- `SurvivalDRTMLE` (`longitudinal/drift.py:1543`) and `SurvivalCTMLE`
  (`longitudinal/collaborative.py:1790`) subclass `LTMLE`, so they inherit any refusal placed in
  `LTMLE` or `_SequentialEstimator`.
- `TMLE` also takes its splits from `split_plan` (`tmle.py:1389-1391`, `:2785`), which plan
  section 4 does not test.

Fix. List the refusal's reach by class and composition, including subclasses, survival panels,
MSMs, learned regimens and `split_plan`, from a grep of the fold-resolution sites. For
`cv_evaluation=True`:
- read its registered rows' two-fold calibration;
- either carve it out, citing those rows and the reason fold-targeted evaluation is exempt, or
  bring it into the study as a cell.

Add `split_plan` and subclass cases to the section 4 tests.

**M4. Acceptance criterion 3 (no `supported` at an unmeasured fold count) is not met in the
no-defect branch.**

Evidence. The no-defect outcome changes only limits text. Keys still hold no fold count
(`_support.py:2683-2686`), so 3- and 4-fold fits, and 5- to 9-fold fits for TMLE, IPSI and Blip
(evidence at 10, or at 5 for LTMLE and SDR), read `supported` with no study at that K. Fixed-K
asymptotics do not order finite-sample r over K, so bracketing 2 and 10 is not theory.

Fix. Either add an `outer_folds` option to these estimators' keys, so a fit at an unmeasured K
falls outside the rows (the fold count is not a learner, so nuisance standard point 2 is not
engaged), or add reported k3 and k5 arms and state in the limits which K each row covers and why.
Prefer the key axis: it makes criterion 3 hold by construction.

**M5. The controls do not show what they claim.**

Evidence.
- The oracle-nuisance arm cannot be built as written. Only treatment and censoring mechanisms
  can be declared known: `_known_factors` (`longitudinal/estimator.py:2009-2021`) and TMLE's
  `with_known_mechanism` (`tmle.py:4066`). `BlipProjection` accepts none.
- A study learner that returns the true Q would make the k2 and k10 fits nearly identical, so the
  arm would pass G2 with zero discordance. That says nothing about whether G2 can pass at
  realistic discordance.
- The SE x 0.94 witness is applied to the k2 arm, which may already carry a gap. It induces about
  -0.015, three times the margin, so its failure is assured and says nothing about sensitivity at
  the margin.

Fix.
- *Can-pass control with known zero gap and matched discordance:* an A/A pair of two independent
  k10 splits (s0 against s1, already fitted). Better still, a constructed "noise-and-widen" arm:
  the k10 estimate plus independent N(0, r̂ SE^2) noise, reported with SE x sqrt(1 + r̂). It has
  the k2 arm's discordance and is calibrated by construction.
- *Can-fail control at the margin:* apply the SE mutation to that A/A reference, so the mutation
  is the only gap, at a size just past the margin (SE x 0.975, about -0.006 to -0.007). Require
  power of at least 0.90 in the design test.
- Keep a known-g arm (TMLE, LTMLE, SDR, IPSI) as a reported G1 positive control. Say that it
  still carries split noise through Q.

## Minors

**m1.** Section 1 calls `support_cases.py:513,524` "learned rules". They are fold-targeted CV-TMLE
(see M3).

**m2.** "Every one of the five accepts `n_folds=2` with `repeats=1`": `BlipProjection` has no
`repeats` (`blip.py:935-960`). The refusal text template names `repeats >= 11` unconditionally.
Give Blip's text its own alternative (`n_folds >= 5` or `n_folds=1`).

**m3.** The shared helper in section 3 should carry the distinct-split rule as well as the floor
(`structural.py`, `_too_few_partitions`, `:3235`). Without it, `repeats >= 11` over
identical partitions (few clusters, small n) passes with no spread.

**m4.** Section 2: at r = 0.10 the formula gives 0.938, not 0.937. State which SE^2 enters r (the
k2 fit's own, or k10's).

**m5.** TMLE GLM arm: sklearn `LogisticRegression` defaults to an L2 penalty with C = 1, which is
not the logistic MLE. Use `penalty=None` or the library GLM. State that the outcome learner
receives A. Read `truth["ate"]`, not `sample_ate`.

**m6.** Name the TMLE composition fitted: `cross_fit=True`, pooled `targeting_scheme`,
`cv_evaluation=False`, and the interval kind (Wald or skew-t at an effective df). X165's figures
were skew-t shipped coverage (`F10b/plan.md` section 1). The section 2 formula is Wald, so say
which interval each estimator ships.

**m7.** Add a reading of the paired mean shift `mean(psi_k2 - psi_k10) / SE` per cell. Training on
n/2 can move the remainder's mean as well as its spread, and r cannot see a mean shift.

**m8.** The section 1 and Q1 list of other cross-fitted estimators is incomplete: it omits
`SurvivalDRTMLE`, `SurvivalCTMLE`, `ContinuousSurvivalTMLE` (`survival/engine.py:653`) and
`ContinuousLongitudinalTMLE` (`survival/longitudinal.py:628`). Build the list from a grep of
`n_folds` constructors. The section 7 docs list misses `learners/kept.py`,
`longitudinal/drift.py`, `_curve_assessment.py` and `docs/technical-reference/adaptive-iptw.md`,
which all show `n_folds=2`.

**m9.** The n = 2,000 adaptive rung of 150 draws has no stated reading or decision use. Say what it
decides (for example, whether r shrinks with n as at X165, 0.047 to 0.013), or drop it.

**m10.** CRN: state that `random_state` seeds both the fold draw and the learners, and that k2 s0
and k10 s0 share only the data, not a partition. The pairing is by draw, which is what the paired
readings need.

## Verdict

revise

## Remediation (plan rev 2)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| B1 | yes | 5 "Laws and arms" | exact correct arms (finite-support law + CellMeans for LTMLE/SDR, saturated CellMeans outcome for IPSI, law P saturated for Blip, unpenalized GLM for TMLE); adaptive arms on nonlinear laws with the study Super Learner and nuisance errors; IPSI adaptive arm on `make_longitudinal` with Monte Carlo truths; empty-cell shares reported |
| B2 | yes | 5.2 | primary gate G-r on r_2 - r_10 (99% upper bound <= 0.04) with robust companion and blow-up test; G-shift; G2 pooled per estimator x arm, supporting only |
| M1 | yes | 5.1, 5.2 | no pilot flag; fix arms (k5, k2_r11) on every estimator; robust r, blow-up counts and SE of r from the pilot |
| M2 | yes | 5.1 item 1, 5.2 G0 | k10 calibration read first in the pilot and gated as G0, with a declared n-defect reading |
| M3 | yes | 1 "Reach of a refusal", 4 | reach table; fold-targeted CV-TMLE two-fold cells excluded and keyed at 2; `split_plan` and subclass tests; SurvivalDRTMLE/SurvivalCTMLE get correct-arm cells (Q1) |
| M4 | yes | 1, 3, 4, 9 Q1 | `outer_folds` key axis in every outcome, range reading "at least K", backed by a declared monotone reading |
| M5 | yes | 5.2 controls | A/A pair and noise-and-widen arm (can pass); unwidened noise arm and SE x 0.975 on the A/A reference (can fail); known-g arm as reported G1 control; no full-oracle arm |
| m1 | yes | 1 | |
| m2 | yes | 1 | Blip refusal text omits repeats |
| m3 | yes | 1, 3 | helper carries the distinct-split rule |
| m4 | yes | 2 | 0.938; r uses the K-fold fit's own SE |
| m5 | yes | 5 table | `cleverly.learners.GLM`, outcome learner receives A, `truth["ate"]` |
| m6 | yes | 2, 5 table | TMLE composition named; shipped interval read directly, Wald formula as the guide |
| m7 | yes | 5.1 item 3, 5.2 G-shift | |
| m8 | yes | 1, 7 | list completed; grep in rev 3 |
| m9 | yes | 5.1 | n = 2,000 rung dropped |
| m10 | yes | 5 "Fits per draw" | |
