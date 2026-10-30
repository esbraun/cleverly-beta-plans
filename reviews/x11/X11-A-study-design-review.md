# X11 PR A study design review: `learned-rule-compositions`

Reviewed: `X11-A-study-design.md` against `X11-plan.md` rev 2.1 sections 2.1 and 3, the
implementation review, and cleverly-tmle `claude/project-thread-6siw1b` at 544435c
(`tests/studies/learned_rule_compositions*.py`, `_learned_rule_compositions_law.py`, the run form,
the design and seed tests, `property_verdicts.py`, `mtp_study_tools.py`). No study was run. The
checks below used the existing pilot rows in the session scratchpad (`pilot/`, 600 draws per
property cell on the throwaway record, and `pilot2/`, 4,000 draws per positive) and a handful of
single fits.

## Verdict: APPROVE WITH CHANGES

The design is sound and every gated verdict is well powered at the declared budgets. Finding 1
must be fixed before the registered run, because it adds cells to the property module whose rows
the run writes. Finding 2 must be decided before registration, and before the run only if the
chosen fix adds a cell. The rest can land before registration without touching the run.

## What I checked and found correct

**Positives.** Each `__declared` cell reads the 99% SE-ratio interval against [0.93, 1.07] and the
exact coverage interval against [0.92, 0.98], on the error `estimate - truth`. A truth bug cannot
hide in them. Scoring the weighted fit on the unweighted value would move the truth by 0.045 (0.599
against 0.555), about three SDs, and coverage would collapse. Ignoring clusters in the clustered
positive gives an SE ratio of 0.67. The few-cluster positive reads the fit's own t interval: I
confirmed `reference_df = 20` and a half-width of 2.0860 SE, which is t(0.975, 20).

**Derived controls.** The shrunken-SE control (factor 0.70) and the noise control (one unit, SE
ratio read below the band because `calibration_efficiency_ratio=False`) land at 0.689 to 0.709 and
0.703 to 0.712 on the 4,000-draw pilot. At R = 8,400 the interval half-width is about 0.02, so
both clear 0.93 by a wide margin. They are instrument checks, not checks of the compositions, as
in every study that uses them.

**Noise scale.** The cluster-level value 1.021125 is the right scale. The noise control is meant
to add one unit of the estimator's own sampling SD, so that the expected ratio is about
1/sqrt(2) in every cell. The pilot's sqrt(n) times the error SD is 1.0107 for `clustered`, which
matches 1.0211 and not the row SD 0.674. The row SD would still fail the band (about 0.84), but the
control would then mean something different in that cell than in the other two. The covariance
formula is correct. Two rows of a cluster share only u, and A is drawn independently of u, so
Cov(D_i, D_j) = Var_u E[D | u] = E_u[m(u)^2] with m as `cluster_covariance` writes it. The ICC of
0.144 and the zero-effect witness are pinned.

**Row-variance control (W-l4).** `row_variance_se` equals the reported SE of an unclustered fit on
the same rows exactly (0.0152917 both, n = 2,000). On the clustered fit it gives 0.01524 against
the clustered 0.02315. Pilot SE ratio 0.671, coverage 0.808. It answers to "SE ratio below band",
which it clears by a wide margin. The plan says "under-covers", and the coverage is there to
publish.

**`targeting_necessity` at 2,655.** On the 600-draw pilot the targeted arm's standardized bias is
0.03 and the untargeted arm's is 1.51 own SDs, with a displacement of 1.20 against the threshold
0.5. Equivalence power and discrimination power at 2,655 are both above 0.9999.

**Primary at 4,000.** The coverage floor reads a lower bound of about 0.938 at pilot coverage 0.947
and bias equivalence at standardized bias up to 0.044. Safe.

**D1, per-arm sizing.** Sound, and not a cheaper rule in the bad sense. The arm-pooled rule models
arms as exchangeable draws of one estimator and predicts each arm from the pooled mean plus a
between-arm spread. Here the four positives are four settings, each with its own 4,000-draw pilot,
so the pooled model reads real between-setting differences as noise and ignores what each pilot
measured. The per-arm predictive (each ratio normal around its own pilot value with SD
c/sqrt(2P)) is the flat-prior posterior for independent arms. I reproduced it: per cell 0.9987,
0.9870, 0.9939, 0.9697, family-wise 0.9501 at 8,400 and 0.9434 at 8,000. It is also conservative
in its spread constant. Bootstrapping the pilot rows at R = 8,400 gives an implied c of 1.00, 0.92,
1.00 and 0.98 for the four cells, against the model's 1.0692, even at J = 30, where the reported
SE has a coefficient of variation of 0.136. Coverage is not binding: the 99% Clopper-Pearson
half-width at 8,400 is about 0.006, and the lowest pilot coverage is 0.941 (`clustered_few`).

**Truth harness.** The 64-node Gauss-Hermite marginal matches adaptive quadrature to 6e-14 at three
points. The weighted value E[w Q]/E[w] of the rule 1{W1 > 0} is 0.59920 by the grid and 0.59911 by
4 million Monte Carlo draws (MC SE about 2e-4). The rule check reads the weights: refitting each
fold unweighted on a weighted fit disagrees with the fit's rule on 89 of 2,000 validation rows, so
`HarnessMismatch` would fire. The 1/V fold average matches the report, and the folds are equal
(200 rows; 20 or 3 clusters per fold).

**Seeds and failures.** The streams are named and per study. No compositions sample seed equals an
RM30 or boundary seed. The 48,255 compositions fold seeds are distinct. No pilot seed
(`SeedSequence([20263099, k, i])`) equals a compositions seed. Two pilot seeds equal RM30 property
seeds, which does not touch this study. The seed and design tests pass (27 passed). Failure
accounting follows RM30: the row-variance control and both necessity arms are in `_cells_of`, so a
lost draw is lost to every cell it writes. The noise is indexed by replicate.

**D3.** df = min(J - 2, J - V) = min(28, 20) = 20 at J = 30 and V = 10, as the pilot records on
every draw.

## Findings

### 1. MAJOR: the few-cluster positive has no control that must fail

- **Location:** `tests/studies/learned_rule_compositions_properties.py`, `CALIBRATION_LABELS`,
  `DERIVED_CELLS`, `generate_property_rows`, and `PROPERTY_CELLS` in
  `learned_rule_compositions.py`.
- **Problem:** `clustered_few__declared` is a gated calibration positive, and nothing beside it must
  fail. `method-benchmarking.md` (step 3 of adding a study, and "coverage or standard-error
  calibration includes deliberately invalid inference") and plan section 3 ("Every calibration
  claim has a deliberately invalid inference control") both require one. Its instrument is also
  the noisiest of the four (SE coefficient of variation 0.136), so it is the cell where showing
  that the instrument resolves at R = 8,400 matters most. The normal-reference interval is not a
  usable control: its pilot coverage is 0.927, which straddles the band's lower edge.
- **Fix:** derive the shrunken-SE and noise controls for `clustered_few` with a second
  `calibration_controls` call (`calibration_n=1_020`). Size the noise by the cluster-level SD at
  m = 34, sqrt(Var D + 33 Cov), which is about 1.616 from the pinned ICC (pilot sqrt(n) times the
  error SD: 1.636). Pin it in `test_learned_rule_compositions_design.py` next to the other three.
  Pass the t(0.975, 20) critical value for the recomputed `covered` column, or say that these
  verdicts read the SE ratio only. No extra fit is needed. Expected ratios are about 0.685
  (shrunken) and 0.69 (noise). Do this before the run, because it changes the cells the property
  module writes.

### 2. MAJOR: D2 extends the supported label to unequal cluster sizes without evidence

- **Location:** design record D2; `src/cleverly/_support.py:point_key`; plan section 5 decision 2.
- **Problem:** D2 registers one clustered row with a limit sentence. Because `SupportKey` has no
  cluster-size axis, that row will give the supported label to learned-rule fits with unequal
  cluster sizes. This study draws equal sizes only (200 of 10, 30 of 34). The cited T10 precedent
  does not carry over: `T10.fold_evaluated` rests on `clustered-unequal-cvtmle`, which has unequal
  cells and measured the ratio bias (0.13 SD at 200 clusters in 5 folds). Plan decision 2 says
  unequal sizes stay experimental. So D2 changes a plan decision and makes a claim no artifact
  backs (CLAUDE.md, theory and comparators: missing evidence blocks the claim it affects).
- **Fix:** choose one, and record the choice with the plan owner before registration.
  (a) Add a key qualifier such as `unequal_clusters`, set from the realized sizes, so the
  registered row matches equal sizes only. This is the cleanest fix and does not change the run.
  (b) Add an unequal-size cell (non-informative and informative sizes) to this study. This changes
  the run, so it must be decided before the run.
  (c) Amend decision 2 in the plan and state on the row that unequal-size learned-rule fits rest on
  the T10 ratio-bias evidence plus this study's equal-size cells. This is the weakest option.

### 3. MINOR: the compositions harness and the row-variance control have no unit witnesses

- **Location:** `tests/studies/_learned_rule_compositions_law.py` (`qbar0` for clusters,
  `rule_value` with weights, `harness`, `row_variance_se`). The only tests are the design
  constants.
- **Problem:** RM30's harness has its own tests (`TestTheHarness`), and this one has none. The
  current code is right (see above), but nothing stops a regression. The row-variance control is
  the cell where a wrong helper would fail for the wrong reason: an SE that is too small for any
  cause also lands below the band.
- **Fix:** before registration, add to a unit file: the Gauss-Hermite marginal against
  `scipy.integrate.quad`, and against `base.qbar0` at `SIGMA_U = 0`; the weighted `rule_value`
  against a direct weighted sum, and against `base.rule_value` at w = 1; the harness on a small
  weighted and a small clustered fit (`rows_checked == n`), with the unweighted-refit mutation that
  must raise `HarnessMismatch`; and `row_variance_se` equal to the SE of the same rows fitted
  without `id=`. Unit tests are not in the study's module list, so this does not touch the run.

### 4. MINOR: the per-arm sizing rule lives only in a test, using private names

- **Location:** `tests/unit/test_learned_rule_compositions_design.py::_per_arm_pass` uses
  `tools._GH_X`, `tools._GH_W`; the `mtp_study_tools` docstring describes the arm-pooled rule only.
- **Problem:** D1 is a second declared sizing rule, and the next study with distinct settings will
  copy it. Family-wise 0.9501 sits right at the 0.95 target, so the rule's exact form decides R.
- **Fix:** move it into `mtp_study_tools` as a public, documented helper (for example
  `per_arm_replicates(ratios, pilot)`). Its docstring should say when each rule applies: arms of
  one estimator are exchangeable, and distinct settings with their own pilots are not. Note that
  the bootstrap of the pilot rows gives an implied c of at most 1.00 against the model's 1.0692.
  Have the design test call the helper.

### 5. NIT: one sample seed is shared by the two clustered positives

- **Location:** `tests/unit/test_learned_rule_study_harness.py::test_no_smoke_sample_seed_is_declared`
  (comment); rule L3 in `_learned_rule_law.seed_labels`.
- **Problem:** seed 131090356 is drawn by both `clustered__declared` and `clustered_few__declared`.
  Rule L3 keys on the scenario label, and these two labels are the same law at two cluster sizes.
  The comment says "scenarios that draw different laws". The effect is negligible: the two draws
  share their first 1,020 W1 values and nothing else.
- **Fix:** correct the comment ("the same law at two cluster sizes"), or key rule L3 by the RM30
  law. Either is acceptable. The seeds should not move after this review.

### 6. NIT: the `bound:` claims are asymptotic SDs, not efficiency bounds

- **Location:** `EFFICIENCY_BOUNDS` and `tests/studies/evidence/claims.py` (the `bound:` name,
  described there as the SD of an efficient influence curve).
- **Problem:** the values are the SD of the declared estimator at the limit rule. For `clustered`
  that is the cluster-level SD of the row-level curve, which is not a semiparametric efficiency
  bound for clustered data. The RM30 precedent uses the same field, so this is a wording matter.
- **Fix:** on the evidence page, call these the asymptotic SD at the limit rule, as the module
  comment already does.

### 7. NIT: the necessity positive is not a calibration claim

- **Problem:** with `drop_w1_learner()`, the fold-targeted positive's 600-draw pilot shows SE ratio
  0.929 and coverage 0.925. Only bias is gated there, and 600 draws do not resolve the ratio.
- **Fix:** publish these figures descriptively at most. The evidence page should not read them as
  calibration under a misspecified outcome model.

### 8. NIT: the pilot ran on a different runtime from rule L7

- **Problem:** the pilots ran on Python 3.13.17, numpy 2.5.4, scipy 1.18.1, pandas 3.1.0 and
  sklearn 1.9.1. The declared run uses 3.13.7, 2.4.6, 1.18.0, 3.0.5 and 1.9.0. That is fine for
  sizing, but the record should say so. The 0.24 s per fit figure may not carry over.
- **Fix:** add one line on the pilot runtime to the design record.

## Plan witnesses

| witness | status |
| --- | --- |
| W-l4 row-variance under-coverage | present as `clustered__row_variance_control` (SE-ratio rule; pilot coverage 0.808) |
| fold-targeting necessity with `drop_w1_learner()` | present, powered at 2,655 |
| weights coverage control | none, as R1 decided; W-k1, W-k4 and W-k5 are unit tests |
| ICC on the curve scale | declared (0.144) and pinned, with a zero-effect witness |
| few-cluster property cell, n = 1,020 | present; no control (finding 1) |
| equal sizes supported, unequal experimental | not implementable as written; D2 needs a decision (finding 2) |
