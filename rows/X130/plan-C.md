# X130 Learner-assessment tools: Part C plan (longitudinal fits)

Rev C1, 2026-12-03. This is the first draft. No Part C review exists yet, and the Opus plan review comes next.

Code is cited at cleverly-tmle main `ba0dfeb9` (the Part B merge, #982). Part A's plan is
`plan.md` rev 32, Part B's is `plan-B.md` rev B4, and Part A3's is `plan-A3.md` rev A3-6. Where
this file and `plan.md` sections 1, 3 to 8 disagree about Part C, this file governs. `plan.md`
sec. 1 says that Part C gives `LongitudinalPlasmodeLaw` learned node models. Rev 27 superseded
that: no learned-law piece ships before A3 lands, and section 1.4 below places the longitudinal
version of A3's design.

**Framing (Eric, 2026-11-30 and 2026-12-02).** The three principles hold. Users bring their own
nuisance estimators, own their validation, and use the library's tools to validate them. Every
check in Part C reads the user's fitted pipeline on the user's data. It reports a flag or a
reading, says what it cannot show, and never prints that a learner is adequate. `passed` is
`False` or `None`, never `True`; a learner check's `flagged` is `True` (a finding) or `False` /
`None` (no finding), and no finding is not a pass. The tools cover TMLE estimators only, and the
library certifies no learner. Part C adds no estimator and recalibrates no learner.

**What Part C is.** It is one cleverly-tmle PR with five pieces:

1. Lift the Part C gap (`_learner_refusals.py`, `_LATER_PARTS["longitudinal"] = "C"`). Then
   `result.diagnostics.learners()` and the subsample ladder run on `LTMLE` fits (survival,
   competing-risk, repeated-outcome and MSM fits, and the `SurvivalCTMLE`, `SurvivalDRTMLE` and
   analytic `RieszLTMLE` variants) and on `SDR` and `IPSI` fits. Every other case is refused
   with its reason (section 1.3).
2. Make the share refits longitudinal: one global **unit thinning** across every node, role,
   fold and pooled or long-format fit (section 2.2). The roles are outcome, pseudo-outcome,
   treatment, censoring and competing.
3. Extend calibration per node. Every sequential regression gets a tested slope. Today the
   longitudinal report keeps the untested `regression_slope` alone (`validation/nuisance.py:1530`).
   Categorical treatment nodes also get one-vs-rest slopes (section 2.3).
4. Add one new check, the **history calibration test** of each binary or categorical node
   mechanism (treatment, censoring, competing). It is a regression of the node's residual on a
   fixed basis of the node's full history, with an exact Monte Carlo null (section 2.4). It is
   the Bernoulli counterpart of Part B's coverage test. It exists because the shipped
   calibration slope cannot see a propensity fitted on a reduction of the history (probe:
   0 of 200 against 200 of 200, section 8).
5. Carry Part B's density coverage test and ratio balance check to the continuous and mixed
   nodes of longitudinal modified treatment policies, with the full history as the regressor set
   (section 2.5). Add the cumulative-weight readings (section 2.6).

**What Part C is not.** It adds no learned law and no plasmode, no recalibrator, and no verdict
that a nuisance is adequate. It does not cover the continuous-time TMLEs (`continuous_survival`,
`continuous_longitudinal`): `plan.md` sec. 1 assigns them to Part D, and `_LATER_PARTS` maps them
to `"D"`. It also does not cover the inverse-weight identities that X132 Part B owns (section 1.4).

## 0. Sources

### Cited

| ref | source | locator | recorded read in | what Part C takes |
| --- | --- | --- | --- | --- |
| DWHS | Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542); **arXiv v4** (2006.01366v4) and the JASA supplement read; the published main text was not obtained | Lemma 1 eq. (5), (6), p. 16; Theorem 3, p. 22; Lemma 2, pp. 22-23; Section 5.4, pp. 27-28 | `rows/Fix-9/sources.md` sec. 1, first-hand on Eric's machine 2026-11-13 (plans commit `7e5f4643`; the row is archived) | the remainder of a longitudinal MTP fit, `sum_t sum_{s>t} E[C'_{t,s} (r'_s - r_s)(m'_s - m_s) | ...]` with `C'_{t,s}` the product of the estimated ratios between `t` and `s`; Theorem 3's product-rate and **bounded-ratio** conditions; `tau + 1` multiply robust consistency; the classifier ratio. Cited at arXiv v4's numbering, as Fix-9 recorded it |
| L11 | Zhao, Dalmasso, Izbicki, Lee, UAI 2021, arXiv 2102.10473v6 | Thm. 1; Thm. 2, Cor. 1; sec. 3.1; Alg. 1, 3 | `sources.md` [L11] | Part B's coverage test, unchanged. Thm. 1's reduction argument motivates the full-history regressors of sections 2.4 and 2.5 |
| CGH | Czado, Gneiting and Held (2007 manuscript) | eqs. (1), (2), (B.1) | `sources-local.md` sec. 7 | the randomized PIT. This is only the alternative statistic named in section 2.4, not the shipped one |
| [7] | Politis and Romano (1994) | Thm. 2.1, Cor. 2.1 | `sources-local.md` sec. 1 | the ladder's two regimes. The unit is the panel unit, or the cluster |
| [10] | Gneiting, Balabdaoui, Raftery (2007) | Def. 1(a), Thm. 2 | `sources-local.md` sec. 4 | calibration is necessary, not sufficient, and only out-of-fold forecasts are tested |

Not taken from any source, and marked **[derivation]** where used:

- the static-regime form of the remainder (2.1);
- the out-of-fold pairing of a sequential regression with its fold's generated target (2.3);
- the history test's null and its reduction blind spot (2.4);
- the per-node balance identity on the rows at risk (2.5);
- the cumulative-ratio tail reading (2.6);
- unit thinning across nodes (2.2).

`validation-methods.md` restates each one with its conditions.

### Sources to read locally (not read; nothing in this plan rests on them)

1. **van der Laan and Gruber (2012)**, *Int. J. Biostat.* 8(1), "Targeted minimum loss based
   estimation of causal effects of multiple time point interventions". It is the static- and
   dynamic-regime LTMLE remainder. Section 2.1 states that form as a [derivation] from DWHS's
   Lemma 1 with indicator ratios. A read would let the docs cite it.
2. **Bang and Robins (2005)**, *Biometrics* 61(4): the sequential-regression construction and
   its double robustness.
3. **Luedtke, Sofrygin, van der Laan and Carone (2017)**, arXiv 1705.02459, "Sequential double
   robustness in right-censored longitudinal models". It is SDR's robustness, and it would tell
   whether its proof says anything about the sequential regressions' generated targets that
   section 2.3 should state.
4. **Kennedy (2019)**, *JASA* 114(526), incremental propensity score interventions. The plan
   takes IPSI's remainder shape (a squared propensity term, so a propensity error alone biases
   the estimate) from the code (`linear-remainder-audit.md` row "IPSI", citing
   `incremental.py:57-73`), not from the paper. The docs sentence in 6.2 waits for this read.
5. **Petersen, Porter, Gruber, Wang and van der Laan (2012)**, *SMMR* 21(1), on positivity
   diagnostics. It is prior art for the weight readings of 2.6. The plan claims nothing from it.
6. **Jackson (2016)**, *Epidemiology* 27(6), "Diagnostics for confounding of time-varying and
   other joint exposures". It is prior art for history-conditioned balance over time, and the
   docs should cite it beside the history test if it supports that use.
7. **The published JASA text of DWHS.** The published numbering of Lemma 1 and Theorem 3 is
   unverified (Fix-9 and `guide/science.md` note that arXiv and published numbering differ).
   The docs cite arXiv v4 until it is read.

## 1. Scope

### 1.1 Which longitudinal fits exist (from the code)

All of these have `assessment_family == "longitudinal"` (`longitudinal/estimator.py:2390`).
`_learner_refusals._fitted_method` reads `config.estimator` for this family.

| fit | `config.estimator` / `fitted_method` | role learners | notes |
| --- | --- | --- | --- |
| `LTMLE` (`estimator.py:10640`) | `tmle` | `outcome_learner`, `pseudo_learner` (defaults to the outcome library read as a regression), `treatment_learner`, `censoring_learner`, `competing_learner`; `joint_learner` (TDTransformer) | end of study, survival (`survival_model` iterated or `"hazard"`, which pools long-format hazard fits), competing risks, eliminated causes, repeated outcomes, `msm=`, categorical, continuous and mixed nodes (MTPs on the density or classifier route), clusters, weights, known mechanisms, held designs, learned regimens |
| `SurvivalCTMLE` (`collaborative.py:1617`) | `tmle` (inherits) | `outcome_learner` only; the treatment and censoring candidates are main-term logistic models fitted in house | every estimate is a point; `plugin_std_error` is kept as a diagnostic |
| `SurvivalDRTMLE` (`drift.py:1524`) | `tmle` (inherits) | outcome, treatment, censoring | kernel regressions on indices are fitted in house |
| `RieszLTMLE` (`riesz/longitudinal.py:764`) | `riesz_tmle` | as `LTMLE`, plus the representer (`AnalyticRepresenter` reads the mechanism; `DirectRiesz` learns it with no mechanism) | cross-fitting required |
| `SDR` (`estimator.py:11146`) | `sdr` | as `LTMLE` | no fluctuation; node regressions are fitted to the transform `phi_t` (DWHS eq. (4)), which can leave `[0, 1]` |
| `IPSI` (`estimator.py:11470`) | `ipsi` | as `LTMLE` | the tilt factor is bounded by the `delta`s by construction (`IPSINodeRow`, `validation/longitudinal.py:189-218`) |
| `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` | `gcomp`, `ipw`, `parametric_gformula` | | already `API_REDIRECTION` (`_learner_refusals.py:39-41`); unchanged |

Two things exist today and are reused:

- **What a fit stores.** It keeps `Mechanism` (`longitudinal/sequential.py:309-446`): the
  out-of-fold `treatment_observed`, `censoring_observed`, `competing_observed`, `densities` per
  continuous component, and `policy_numerators` (the ratio `r_t` at continuous nodes).
  It also keeps `SequentialStep` per regimen and node (`sequential.py:700-800`), whose `initial`
  is the stitched out-of-fold regression. On a cross-fitted fit, `regression_target` row `i`
  is "the target that row `i`'s held-out fold composed from that fold's untargeted prediction at
  the later node". SDR (`sdr.py:388`, `:417`) and IPSI (`ipsi.py:665`) store the held-out slice
  of their targets in the same field.
- **What the reports do.** `diagnostics.nuisance_models()` on a longitudinal fit
  (`validation/longitudinal.py:1457-1611`) gives tested binary reports for treatment, censoring,
  competing, hazard and a binary end outcome. A continuous end outcome and every pseudo-outcome
  regression get an untested `_continuous_report` (no `folds`). A multinomial node gets the log
  loss only. A continuous node gets the density's log loss only. `refit(data, frozen_folds=,
  frozen_seeds=)` exists (`estimator.py:9775-9810`). The scalar `subset` test runs as a reading
  (the SDR pilot, `plan.md` rev 13).

### 1.2 What ships in Part C

| fit or structure | calibration (2.3) | history test (2.4) | density / balance (2.5) | weight readings (2.6) | drift, overfit gap, swaps (2.2, 2.8) | ladder (2.7) |
| --- | --- | --- | --- | --- | --- | --- |
| `LTMLE` end of study, binary or categorical nodes | yes; tested sequential-regression slopes; one-vs-rest per level | each estimated treatment, censoring and competing node | none | drift movement of the log cumulative weight; existing stagewise diagnostics named | yes | yes |
| `LTMLE` continuous or mixed nodes (MTP) | as above | categorical factor of a mixed node | coverage per continuous node or dose factor (density route); balance per node (both routes); R-B10's atom refusal carried | Hill reading on each node ratio and on the cumulative ratio | yes | yes |
| `LTMLE` survival (iterated or hazard), competing, eliminated causes, repeated outcome, MSM | as above, plus hazard rows (already tested) | as above | as above | as above | yes; unit thinning on pooled and long-format fits | yes |
| `SDR` | as `LTMLE`; transform slopes only if the pilot holds their level (5.4, G4s) | as `LTMLE` | as `LTMLE` | as `LTMLE` | yes | yes |
| `IPSI` | as `LTMLE` | as `LTMLE` | none (no policy ratio) | none: the tilt factor is bounded by construction (R-C7) | yes | yes |
| `SurvivalCTMLE` | the outcome hazard rows | none: its candidates are in-house main-term models, read as estimator parts (R-C8) | none | none | yes, in units of `plugin_std_error`, which the reading names; the in-house selection reruns on all rows | refused (R-C9) |
| `SurvivalDRTMLE` | as `LTMLE` | as `LTMLE` | none | as `LTMLE` | yes; the in-house kernel regressions are not shrunk, which the reading says | yes |
| `RieszLTMLE` analytic | as `LTMLE` | as `LTMLE` | as `LTMLE` | as `LTMLE` | yes | yes |
| clustered fit (`id=`) | cluster sandwich (existing) | one row per cluster; refused below 100 clusters (R-B6's rule) | as Part B (2.2.3) | as above | whole clusters thinned (`groups` first, unchanged) | over clusters |
| weighted fit | weighted (existing) | refused (R-C5) | coverage refused (R-B7); balance weighted | weighted | yes | yes |

### 1.3 What is refused, with exact text

Every refusal is a `Refusal` from `_learner_refusals.py` or a `LearnerCheck` with
`status="refused"`. `planned_refits` raises the same record (Part A's rule).

**R-C1. Removed:** the longitudinal entry of `_LATER_PARTS`. `family_refusal("longitudinal")`
returns `None`, and `learner_tools_refusal` resolves each fit (R-C2 to R-C10).

**R-C2. Replicate-weight designs.** This is `IMPLEMENTATION_GAP`, roadmap X130, on a fit whose
data carry `replicates` (`longitudinal/data.py:594`). It uses `SAMPLING_DESIGN_CONDITION`'s
wording with "replicate weights" for the design: "`<what>` refuses a fit with a sampling design
(replicate weights): the share refits and the subsample reference treat the units as draws from
one law, and no derivation in X130 covers a design that fixed which units were sampled. The
learner tools for sampling designs are Part D of X130." The scalar `subset` keeps running as
today. Part B's R-B2 reason is unchanged.

**R-C3. Joint learner.** Drift, the overfit gap and the swaps are refused on a fit with
`joint_learner=` (a check status): "Refused: the Deep LTMLE joint learner trains one network for
every node and both mechanisms, so it has no per-role share to thin and no role to swap, and it
runs only cross-fitted. The ladder refits the whole fit and runs; calibration reads the network's
node predictions." This is `IMPLEMENTATION_GAP`, roadmap X130. A unit-thinned network would be a
change to estimator code (kind 3, `guide/x129-assessment.md`), which Part C does not make.

**R-C4. Direct Riesz representer.** On a `RieszLTMLE` fit with `DirectRiesz`, the history test
and the mechanism calibration rows report the existing omission (`REPRESENTER_OMISSION`), and
every check that refits is refused: "Refused: a direct representer is learned with no mechanism,
and the representer's learner is not a role the share refits wrap; no derivation in X130 says
what thinning it reads." This is `IMPLEMENTATION_GAP`, roadmap X130.

**R-C5. History test on a weighted fit** (a check status): "Refused: a weighted fit's mechanism
describes the weighted law, and the test's null redraws each row's label from its fitted
probability as one draw from the law the mechanism describes; no derivation here covers
observation weights." This is Part B's R-B7 reason. Calibration and the balance check run
weighted.

**R-C6. Learned regimen and other refits the estimator refuses.** Each check that refits reports
the estimator's own refusal before any refit: "Refused before any refit: `<the refusal's
message>`". The chain is `refuse_learned_regimen_result` (`estimator.py:9841`) for a learned
regimen. For the overfit gap it is the estimator's preflight on the switched configuration, for
example the cross-fitted refit of an in-sample continuous-outcome fit with no `q_bounds`
(`_refuse_unbounded_cross_fitted_scale`, `estimator.py:10515`, reached at `:7881`). This is Part
B's R-B9 pattern. The code step finds the longitudinal preflight hook that refuses without
fitting, or adds one. A check that fails after refits started would read `failed`, which is the
defect R-B9 fixed.

**R-C7. Weight readings on an IPSI fit** (an omission, not a raise): "No weight reading: an
incremental tilt's node factor lies between the smallest and largest ratio of its deltas by
construction, so its cumulative weight cannot be heavy-tailed." The existing `IPSINodeRow`
carries the factor's range.

**R-C8. History test on `SurvivalCTMLE`** (an omission): "No history test: the collaborative
fit's treatment and censoring models are main-term candidates the estimator selects and fits
itself, so they are parts of the estimator, not learners you chose." This is Part A's reading of
CTMLE's in-house candidates (`_ctmle_share_sentence`).

**R-C9. Ladder on `SurvivalCTMLE`** (a check status): "Refused: the fit reports point estimates
with no standard error, so the ladder has no reported standard error to compare its refits
against." The tuple `subset_fraction` raises the same record.

**R-C10. Density checks requested on a fit with no continuous node:** Part B's R-B8 text, with
"node" for "treatment". The default `checks=None` does not request them there.

Part B's R-B3 (in-sample density), R-B4 (classifier route, coverage), R-B5 (no policy, balance),
R-B6 (few clusters), R-B7 (weighted coverage) and R-B10 (atoms in a vector factor) apply per
node, with "node `t`" in their text.

Unchanged: the `API_REDIRECTION` of the three non-TMLE longitudinal methods and of the SNMM, and
the Part D gaps.

### 1.4 Out of scope, and where it goes

- **A longitudinal reassignment plasmode (A3's design over time).** A3 covers point binary
  treatments, and its study has not run. A longitudinal version would draw a new treatment
  trajectory from cross-fitted node models, impute the counterfactual outcome, and need its own
  first-order theory, frozen-error term and separating pilot. That is a different design from
  `LongitudinalPlasmodeLaw`'s frozen node models. It waits for A3's registration (Q2).
- **Inverse-weight calibration and the cumulative-product identity** are X132 Part B's
  (`rows/X132/scope.md`, "Parts"). It covers per-node inverse-weight calibration within score
  strata, tested balance with declared functions, and the cumulative-product identity for
  `LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `SDR` and `IPSI`. Part C's history test is a
  different null: it is unweighted and reads a residual given the full history. It is the
  Bernoulli case of the coverage test X130 Part B owns. The boundary is Q1.
- `continuous_survival` and `continuous_longitudinal` are Part D (`plan.md` sec. 1).
- A unit-thinned joint learner (R-C3).
- A residual-orthogonality test of the sequential regressions themselves, a regression of
  `target - Q_hat_t` on a basis of the history. Part A gave the point outcome regression only a
  calibration slope. A residual test for regressions with a continuous generated target has no
  exact null (no known conditional law to redraw from), and it would be a new tool for every
  family. It belongs in a row of its own, and section 7 lists it as a follow-up, not a Part C
  item.
- Any cut-off that turns a check into "adequate", and any recalibration.

## 2. Theory and design

None of these tools is an estimator. No influence curve changes, and the linear-remainder check
has nothing to add (`guide/science.md`). Each check states its null, what a flag means, and what
it cannot show.

### 2.1 Where nuisance errors enter a longitudinal estimate

For an MTP fit (continuous or categorical policy nodes) and for SDR, DWHS Lemma 1 gives the
remainder as `sum_t sum_{s > t} E[C'_{t,s} (r'_s - r_s)(m'_s - m_s) | A_t, H_t]`, with
`C'_{t,s} = prod_{t < u < s} r'_u` the product of the estimated ratios between the nodes. Theorem
3 asks for `sum_t ||r_hat_t - r_t|| ||m_t - m_t,0|| = o_P(n^-1/2)` and for `r` and `r_hat`
bounded by one constant. Lemma 2 gives consistency when, for some `k`, the regressions after `k`
and the ratios up to `k` are consistent.

**[derivation] Static and dynamic regimes.** With `r_s = 1{A_s = d_s(H_s)} / g_s(d_s | H_s)` (and
the retention factor in the denominator), the same telescoping gives one product per node:
the error of the cumulative weight up to that node times the error of that node's sequential
regression. The cumulative weight `prod_{u <= s} 1/g_u` multiplies node errors. So a
mechanism error at an early node is carried by every later node's weight, and a regression error
at a late node is read where the weights are largest. This is why every check reports per node.
Section 0, item 1, is the source that would let the docs cite this form.

**IPSI** (from the code's audit, not the paper; section 0, item 4). Every term carries the
propensity error, and one is squared. So a propensity error biases the estimate at second order
even when every regression is correct, and IPSI has no outcome-side protection against it. The
history test (2.4) reads exactly that nuisance, which is why the study prints IPSI's bias under
a history-reduced propensity (5.3, cell C1).

**What follows for the tools:**

1. A check of one nuisance can show a problem in that nuisance. It cannot show that the
   estimate is biased, because a product needs both factors.
2. The checks that refit (drift, the gap, the swaps, the ladder) read the whole sum's response.
3. Nothing here can show that a product is small, and no check prints that.

### 2.2 Share refits on a longitudinal fit: unit thinning across nodes

Part A's drift wraps each role learner in `_TrainingShare` (`learners/_training_share.py`)
through `_shared_estimator` (`validation/_learner_assessment.py:425-474`), whose roles are point
roles. Part C extends this in three steps.

1. **The longitudinal roles.** The share wraps `outcome_learner`, `pseudo_learner`,
   `treatment_learner`, `censoring_learner` and `competing_learner`, each with its task. An unset
   `pseudo_learner` falls back to the outcome library read as a regression (the estimator's own
   rule). It is resolved and then wrapped, as Part A resolves DR-TMLE's secondary learners
   before wrapping. An unset `competing_learner` uses the censoring learner, which is wrapped
   already.
2. **One kept set of units for the whole fit [derivation].** Every fit inside the longitudinal
   engine passes `units`, the panel unit of each training record, to `fit_learner` (the keyword
   Part B added, `learners/_fitting.py`). The sites are:
   - per-node fits on at-risk rows (`counter.cross` and `cross_fit_predictions` at
     `sequential.py:1919-1940`, `:3755-3770`);
   - pooled-over-node mechanism fits (`sequential.py:1903-1915`);
   - the long-format hazard fits (`pooled_hazards.py:272`, `hazard.py:1503`, `:1732`,
     `hazard_backward.py:861`);
   - the classifier ratio and the joint density at continuous and mixed nodes, which already
     route through Part B's code;
   - the in-house fits of `SurvivalDRTMLE` and `SurvivalCTMLE`, which are not shrunk (they are
     estimator parts) and so do not take it.

   `_TrainingShare` then applies Part B's Bernoulli unit thinning,
   `K = {u : keys[u] < share}` with `keys` from `default_rng(seed)`. Every node's fit, in every
   role and fold, trains on `K` intersected with its own rows. `groups` (clusters) still come
   first.
   - **Why one global set.** The quantity drift defines is "the nuisances lose a share `1 - f`
     of their training units" (`plan.md` sec. 2.3). Part A's per-fit draw stratifies within the
     label of each fit. On a panel it would keep a different random half of the units at each
     node and role. On a pooled or long-format fit it would keep partial units, whose dependent
     records carry more information than whole units: the record-thinning defect Part B fixed
     (`plan-B.md` 2.1, F1). With one `K`, the node-`t` regression and the node-`t+1` regression
     that composed its target were trained on the same units, as on the full fit.
   - **The padding rule** of Part B (an empty or one-class kept set keeps the smallest-key unit)
     applies per fit and is counted in the reading. Late nodes have few followers, and censoring
     and competing fits have few events, so padding is likelier on a panel than on a point fit,
     and the reading's count is what shows it.
   - Point fits pass no `units`, so Part A's and Part B's draws and studies are unchanged.
3. **What the refits read.** The refit reuses the fit's folds and seeds
   (`refit(..., frozen_folds=, frozen_seeds=)`) and its `random_state`. Part A's definition
   holds: `Delta(f) = E[psi_hat(f) | data] - psi_hat(1)`. To first order it is the change of the
   vanishing part of the remainder sum of 2.1 when every role learner loses a share of units.
   It does not see a nuisance that converges to the wrong function (`DRIFT_BLIND_SPOT`,
   unchanged). It is a reading with no flag, as in Part A.

**Movement entries.** Drift's `_predictions` gains these entries, each the RMS change between the
share refit and the fit, on the rows each array is defined on:

- each node's `log g_hat_t` at the observed treatment, on the rows at risk;
- the log retention;
- the competing factor;
- each regimen's pseudo-outcome predictions per node (`initial` on `trained_on`);
- at continuous nodes, `log r_hat_t`;
- the **log cumulative weight** of each regimen at its last node (`SequentialStep.clever`, on
  the followers).

The last entry is the drift reading of the cumulative weights (2.6).

**`SurvivalCTMLE` and `SurvivalDRTMLE`.** The share applies to their user learners. The in-house
selection or kernel regressions rerun on all rows, so drift includes their response to worse
initial fits. The reading says so, in the words of Part A's `_ctmle_share_sentence`.

**Cost.** One refit costs one fit. Drift makes 10 to 80 refits, the overfit gap 1, and the swaps
3 per alternative plus 3. Measured at `n = 1000` on law E (`T = 2`, section 8):

| pipeline | time per fit |
| --- | --- |
| `LTMLE` with GLM nuisances | 0.45 s |
| `LTMLE` with Part B's small Super Learner as the outcome and pseudo learner | 2.4 s |
| `LTMLE` with the default Super Learner in every slot | 95 s |
| `SDR` with GLM nuisances | 0.06 s |
| `SDR` with the small Super Learner | 2.3 s |

`plan_only=True` prints these counts before any refit. A drift run on a default-library fit
costs about two hours on one core. `methods-learners.md` says so and suggests `plan_only`
first.

### 2.3 Calibration per node

- **Unchanged.** The tested binary reports of treatment, censoring, competing, hazard and a
  binary end outcome remain (fold intercepts, cluster sandwich), as do the Bonferroni family and
  the reversed-slope finding of `_calibration_check`.
- **New: a tested slope on every sequential regression.** Every out-of-fold `outcome` and
  `pseudo_outcome` row of the longitudinal report gets `_continuous_report(..., folds=, cluster=)`,
  as the point outcome regression does (`_linear_recalibration`, one intercept per fold).
  - **The target is `regression_target`** when it is set (cross-fitted fits), not the targeted
    `pseudo_outcome`. This is what the report already scores, for the reason its comment gives
    (`validation/longitudinal.py:1530-1534`).
  - **[derivation] Why the pairing is out of fold.** On a cross-fitted fit, row `i` of fold `j`
    holds `initial_i = Q_hat_t^{(j)}(H_{t,i})`, the regression fitted on fold `j`'s training
    rows. It also holds `regression_target_i = Z_t^{(j)}(O_i)`, composed from fold `j`'s own
    later-node regression `Q_hat_{t+1}^{(j)}`, which is also fitted on those training rows.
    Neither was fitted on row `i`. Given fold `j`'s training rows, `Z_t^{(j)}` is a fixed
    function, and `Q_hat_t^{(j)}` estimates `E[Z_t^{(j)}(O) | H_t, followed]`. A slope with fold
    intercepts then tests that `Q_hat_t^{(j)}` is calibrated for the regression of its own
    fold's fixed target, on rows it never saw. This is the forecast-before-observation condition
    of [10] sec. 3.1. On an in-sample fit nothing is tested (the existing rule).
  - **What it reads.** It reads the scale of each node regression's predictions against what
    they predict. An overfit learner (too extreme, slope below 1) and an over-smoothed one
    (slope above 1) are visible. A regression that is calibrated but misses structure in the
    history is not visible (`cannot_show`, unchanged). A correct parametric recursion is
    calibrated by construction, so the test's level is read on one (5.3, cell C2).
  - **SDR's and IPSI's targets.** These are transforms with ratio-weighted residual terms
    (`sdr.py:370-375`). They can leave `[0, 1]`, and their tails follow the ratios'. The sandwich
    SE's normal reference is then less reliable. Part C tests them only if the pilot holds their
    level (G4s, declared before the pilot is read). Otherwise they keep the untested
    `regression_slope`, and the reading says why.
- **New: one-vs-rest slopes at a categorical node.** For each level `k`, a `_binary_report` of
  `1{A_t = k}` on `g_hat_t(k | H_t)` on the rows at risk. This is Part B's `_cell_reports` for
  the vector categorical factor, carried per node. Each slope joins the family.
- **The family grows.** On a fit with `T` nodes and `R` regimens, the calibration family holds
  up to `T` treatment and `T` censoring reports (one per level at a categorical node), plus
  `R x T` sequential-regression slopes. The critical value is Bonferroni over the tested reports,
  so a long panel's per-report threshold rises. The reading prints the family size, and the
  release notes say that `nuisance_models()` findings on longitudinal fits change with the new
  slopes.

### 2.4 The history test of a binary or categorical node mechanism [derivation]

**The gap it fills.** A longitudinal propensity is often fitted on a reduction of the history:
the current covariates only, a Markov lag, or a learner whose feature screen drops a time-varying
confounder. Such a `g_hat_t` equals `P(A_t = 1 | R(H_t))` for a reduction `R`. It is then
calibrated in the large, and its calibration slope is about 1. The probe (section 8: law E,
`n = 1000`, node 2, propensity without `L2`) found the slope test flagged it in 0 of 200 data
sets. This is L11 Thm. 1's case for a Bernoulli forecast: a forecast equal to the truth given a
reduction passes every check that only reads functions of the reduction.

**Statistic.** At node `t`, on the rows at risk, with label `A_i` (or `1{A_i = k}` for each
non-reference level `k`, or the retention indicator):

- the residual is `e_i = A_i - g_hat_t(H_{t,i})`, out of fold;
- `B(H_t)` is a fixed basis of **the node's full history**: every baseline covariate, every
  earlier treatment and time-varying covariate, and the node's own covariates. Categorical columns
  are one-hot and continuous ones standardized. It is built as Part B's coverage basis
  (intercept, a cubic B-spline with 4 interior degrees of freedom per continuous column,
  centred indicators), with the same fallbacks above `n / 20` columns.
- `S_t = (1/n_t) sum_i (P_B e)_i^2`, where `P_B` is the hat matrix of `B`. For a categorical
  node, the sum of `S_t` over the non-reference levels.

**Null and p-value.** Draw `M = 199` label vectors `A*_i ~ Bernoulli(g_hat_t,i)`, or
`Categorical(g_hat_t,i)`, independently. Recompute `S*` with the same `P_B` and the same
`g_hat`. Use Part B's tie-broken Monte Carlo p-value `(1 + #{S* > S} + V #{S* = S}) / (M + 1)`.

- **Exactness.** If `g_hat_t` equals the true node mechanism given `H_t`, the observed labels are
  independent draws from `g_hat_t,i` given the histories. `S` and the `S*` are then exchangeable,
  and the test at 5% has level exactly 0.05.
- **A learned mechanism never meets that null exactly.** As in Part B, a flag says the mechanism
  is miscalibrated given the history by more than this `n` can hide. At large `n` almost any
  learned mechanism is flagged. The study prints a valid adaptive pipeline's flag rate, and the
  docs quote it (5.3, C1).

**Why the full history and not the learner's inputs.** A residual regression on the learner's
own inputs inherits the reduction's blindness. The probe read 1 of 200 with the basis on
`(W1, W2, A1)`, against 200 of 200 with `L2` in the basis. A reduction is visible only through
the columns it drops, so the regressor set is the most the fit could have used. The basis is
additive, so a mechanism that misses only an interaction of two history columns is visible only
through its additive shadow. The reading says so, and `history_basis=` (a callable
`H -> B(H)`, fixed before the residuals are seen) replaces the basis. A user who believes the
true mechanism is Markov can pass a basis on the Markov history. The reading then states that
the test reads that belief, not the fit.

**Why unweighted.** The null needs no positivity and no inverse weights, so it stays exact when
`g_hat` is near 0 or 1. X132 Part B's inverse-weight calibration weights the same residual by
`1/g_hat` within score strata to gain power where the clever covariate is large (Q1). The two are
complementary, and the reading points to X132's when that ships.

**Family.** All tested node mechanisms of a fit form one family, Bonferroni over the nodes
(treatment, censoring and competing; every level of a categorical node counts as one node, with
its levels summed). `flagged` is `True` when any node's adjusted p-value is at most 0.05. The
reading prints each node's `S`, its adjusted p-value and the regressor set, and names the nodes
that flag. A node with a known mechanism, a held decision, no censored unit or a constant target
is skipped with the existing omission text.

**Clusters and weights.** One row per cluster, with Part B's 100-cluster floor and its text.
Weighted fits are refused (R-C5).

**`cannot_show`:** "A mechanism can pass and still be wrong in a direction this basis cannot
see, such as an interaction of history columns. The null is exact calibration given the
history, which a learned mechanism never meets: at a large n almost any learned mechanism is
flagged, and at a small n a poor one may pass. A flag says the node's mechanism is miscalibrated
given the history by more than this n can hide. Whether that moves the estimate depends on the
regressions as well (the remainder is a product), which drift and the swaps read."

**Alternative considered: the randomized PIT of a Bernoulli forecast (CGH) fed to Part B's
`coverage_test`.** It is exact too, and needs no new statistic. It adds the noise of `V` and
spreads the signal over nine `alpha`s, so it should have less power than the residual regression.
The pilot (5.4) runs both on the same fits, and the declaration keeps the residual statistic
unless the PIT form has at least its power. No study result has been read before this choice.

### 2.5 Continuous and mixed nodes

Part B's two checks apply per node, on the rows at risk at that node, and read the out-of-fold
objects the fit stores:

- **Coverage test** on `Mechanism.densities[(t, column)]` (density route), with Part B's PIT
  (randomized at atoms of a scalar node), basis, null and tie break. **The regressor set is the
  node's full history** (2.4's set). At a mixed node it also includes the components the chain
  rule conditions that factor on, as Part B's vector rule does. R-B3, R-B4, R-B6, R-B7 and R-B10
  apply per node.
- **Balance identity per node [derivation].** At node `t` with a deterministic policy component
  `d_t`, `r_t = g_t^{d} / g_t` is the ratio of the laws of `d_t(A_t, H_t)` and `A_t` given
  `H_t` (DWHS eq. (3) and p. 15 define `r_t`). The change of variables of `plan-B.md` 2.3 holds
  given `H_t`: `E[r_t h(A_t, H_t) | H_t] = E[h(d_t(A_t, H_t), H_t) | H_t]` for bounded `h`. The
  rows at risk at `t` are selected by events up to `t` (censoring and outcome events before the
  node), which are functions of `H_t`. So the identity holds on them:
  `E[1{at risk} (r_t h(A_t, H_t) - h(d_t(A_t, H_t), H_t))] = 0`. This is the conditional mean of
  a quantity that is zero given `H_t`, times an `H_t`-measurable indicator.

  The moments read `policy_numerators[plan][t]` (out of fold, either route) and `d_t` on the
  observed history (the plan's policy evaluated on the policy frame at `t`). Their default `h`
  are Part B's bounded set on `(A_t, H_t)`, with `H_t` the full history. The test is Part B's
  Bonferroni-`t` over every moment of every node. Part B's T7(c) blind spot carries: a ratio
  fitted on a reduction of `H_t` balances every function of the reduction.
- The identity is per node. It does not involve the cumulative product `C_{t,s}`, whose identity
  is X132 Part B's (1.4). A fit with `ratio_trim=` is read on its untrimmed ratios, and the
  reading names the trim, as Part B names `g_bounds`.

### 2.6 Cumulative weights and positivity (readings)

Sequential positivity is a property of the law and the regimen: `g_t(d_t | H_t) > 0` on
regimen-consistent histories, and the cumulative product shrinks with every node. A learner can
make it worse, through extreme predictions, but no learner check can show that the law satisfies
it. Part C adds readings, never a flag.

1. **The existing stagewise report is named.** `learners()` does not repeat `max_weight`,
   `effective_n` and `share_truncated` per regimen and node (`LongitudinalDiagnostics`,
   `validation/longitudinal.py:221-330`). Its summary carries one line per regimen: the node
   with the smallest effective sample size and the largest share truncated by `g_bounds`, with a
   pointer to `diagnostics.stagewise()`. The method name is confirmed in the code step.
   Truncation bias is a property of the estimator's setting, which no learner check reads. The
   line says so.
2. **Drift moves the log cumulative weight** (2.2). How far the weights move when the mechanisms
   lose half their training units reads their sensitivity to the learners.
3. **[derivation] On MTP and SDR fits, Part B's Hill tail-index reading per node ratio
   `r_hat_t`, and on the cumulative ratio at each node, `C_hat_{0,t} = prod_{u <= t} r_hat_u`,**
   over the followers at risk. The estimator, `q` and the 2.5 threshold are unchanged. The
   warning cites DWHS Theorem 3's bounded-ratio condition: "The cumulative ratio's estimated
   tail index at node `t` is `<a>`, near or below 2, where its second moment would be infinite.
   The fit's interval assumes bounded ratios (Díaz et al. 2023, Theorem 3), so it may be
   unreliable here; the balance test's normal reference is unreliable too." It is not computed
   on a static-regime fit (the cumulative weight is bounded by `g_bounds`, so every moment is
   finite and the estimate reads only the body) or on IPSI (R-C7).

   Part B measured the warning on true point ratios only. The study prints its rate on the
   fitted ratios of the continuous-node pipelines (5.3, C3) and the docs quote that rate. No
   rule reads it.

### 2.7 The subsample ladder on a longitudinal fit

`refute(..., tests=("subset",), subset_fraction=(...))` already draws whole units without
replacement and keeps their fold labels, with the reference `SE sqrt((n/m - 1) n/(n - 1))`
(`validation-methods.md`, "Longitudinal refutation"). Part C lifts the tuple refusal, so the
ladder runs with Part A's rungs. It draws over clusters on a clustered fit (`refute.py`'s cluster
path) and refuses R-C2 and R-C9. It stays a reading with no verdict, as everywhere. The study
measures what a rejection means through a separation rule (Part B's form, 5.3, C4).

The SDR pilot of `plan.md` rev 13 rejected a valid GLM pipeline in 0.127 of data sets at
`R = 20` (scalar subset). So the docs must say that a valid longitudinal pipeline reads ladder
rejections at a measured rate, and the study measures that rate at `R = 120`.

### 2.8 Overfit gap and swaps

- **Overfit gap.** It refits once with the other evaluation. A cross-fitted fit becomes
  `n_folds = 1`. An in-sample fit becomes `resolve_n_folds(5, n)` with the cluster cap, which is
  Part B's fix carried over. R-C6 covers the estimator's own refusals. Each nuisance's risk ratio
  reads the longitudinal report's per-node losses. The reading lists the five nodes with the
  largest ratio, and the full detail lists all of them.
- **Swaps.** `alternatives=` takes `outcome`, `pseudo`, `treatment`, `censoring` and `competing`.
  The defaults are Part A's (`GLM()` per role). On a fit whose `pseudo_learner` is unset, a
  swapped outcome learner also becomes the pseudo learner, which is the estimator's own fallback,
  and the reading says so. Three seeds each, plus the baseline.

### 2.9 The summary call

`result.diagnostics.learners(checks=None, *, estimand=None, alternatives=None, random_state=None,
plan_only=False, density_points=None, coverage_basis=None, balance_functions=None,
history_basis=None)`.

- `ALL_CHECKS` gains `"history"`. `checks=None` adds `"history"` on every longitudinal fit with
  an estimated binary or categorical node mechanism, and the dose checks where a node is
  continuous. None of these refits.
- Each check keeps its own 5% family, and the report says so (Part B, thread decision Q5).
- `plan_only=True` reports every refit count, per check.
- `LearnerAssessment.plot()` adds a panel of per-node history-test p-values and the PIT panels
  per continuous node.
- `_SEED_ORDER` appends `"history"` after the dose checks, so Part A's and Part B's seeds are
  unchanged.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_learner_refusals.py` | drop `"longitudinal"` from `_LATER_PARTS` (R-C1); R-C2's replicate-weight gap; `SurvivalCTMLE` (R-C9, ladder only), direct Riesz (R-C4) and joint learner (R-C3) records, resolved from the fit (not from `config.estimator`, which is `tmle` for all three) |
| `src/cleverly/learners/_training_share.py` | none (Part B's `units` path) |
| `src/cleverly/longitudinal/sequential.py`, `pooled_hazards.py`, `hazard.py`, `hazard_backward.py`, `_prefix.py`, `sdr.py`, `ipsi.py` | pass `units` (the panel unit index of each training record) beside `groups` at every learner fit (2.2) |
| `src/cleverly/validation/_learner_assessment.py` | longitudinal role table and `_shared_estimator` branch (pseudo-learner fallback); longitudinal `_predictions` entries; `_overfit_gap_check` longitudinal switch with R-C6 and the cluster cap; swap roles; the `history` check; per-node dispatch of `density` and `ratio_balance`; the weight-reading lines |
| `src/cleverly/validation/_density_checks.py` | `history_test` (residual statistic, Bernoulli and categorical redraw null, tie break, one row per cluster); the full-history regressor builder; the per-node at-risk mask in the balance moments; the cumulative-ratio Hill reading. Pure functions on arrays |
| `src/cleverly/validation/longitudinal.py` | `folds=` and `cluster=` to `_continuous_report` on sequential-regression rows (2.3); one-vs-rest reports at categorical nodes; an accessor for each node's full-history design |
| `src/cleverly/validation/refute.py` | the tuple `subset_fraction` runs on longitudinal fits (refusal through `learner_tools_refusal`, unchanged path) |
| `src/cleverly/assessment.py` | `learners` gains `history_basis`; the longitudinal capability row follows `learner_tools_refusal` |
| `src/cleverly/_summary/vocabulary.py` | the `history` label and the weight-reading line |
| `tests/docs_map.py`, `tests/tiers.py`, `tests/ci-budget.json` | the new design-test and study modules; the capability sweep keeps `learners: {"checks": ("calibration",)}` for the longitudinal cases, so its group stays within budget |

## 4. Tests (fast tier; each term that can vanish at the truth has a nonzero witness or a mutation control)

**T1. Refusals.**
- `learners()`, the capability row and the tuple ladder run on `LTMLE` (end of study, survival,
  competing, repeated, MSM), `SDR` and `IPSI`.
- R-C2 to R-C10 each raise or report their exact text, and `planned_refits` raises R-C2.
- The plotting-matrix expectations for the longitudinal cases change from the Part C gap to
  their run state.

**T2. Share-1 exactness.** A refit through the share wrapper at share 1.0 reproduces every
estimate and SE to `1e-12` on each configuration:
- `LTMLE` end of study, both survival models, competing, eliminated causes, repeated, MSM;
- a categorical node, a continuous node on both routes, a mixed node;
- clustered, weighted, known-mechanism and held designs;
- `SDR`, `IPSI`, `SurvivalCTMLE`, `SurvivalDRTMLE`, analytic `RieszLTMLE`.

Mutation: leaving `pseudo_learner` unwrapped on a fit that sets it makes T3's assertion fail for
the pseudo regressions.

**T3. Unit thinning across nodes.**
- At share 0.5, every learner fit in every role, node, fold and regimen trains on exactly `K`
  intersected with its rows. This includes the pooled mechanism, a long-format hazard fit
  (every record of each kept unit, none of a dropped one) and the continuous node's density.
- Mutation controls:
  - Part A's per-fit stratified draw fails the cross-node consistency assertion;
  - record-level thinning of the hazard fit keeps partial units and fails.
- Padding: a late node with 3 followers at share 0.2, on a seed that keeps none, keeps the
  smallest-key unit and is counted in the reading.
- Point fits: Part B's pinned digests of `_rows` are unchanged.

**T4. Sequential-regression slopes.**
- (a) On a cross-fitted `LTMLE`, the slope reads `regression_target`. Witness: on a law where
  the node fluctuation's `epsilon` is nonzero, the slope against `pseudo_outcome` (mutation)
  differs by more than `1e-3`.
- (b) On a constructed law with an exactly linear recursion and a correct GLM, over 20 seeds at
  `n = 4000`, every slope lies within 4 SE of 1. Mutation: predictions scaled by 1.5 about the
  fold mean give slopes within 4 SE of `1/1.5`.
- (c) In-sample fits test nothing.
- (d) The family size printed equals the count of tested reports.
- (e) One-vs-rest reports at a categorical node: a level model scaled toward uniform is flagged,
  and a correct one is not flagged on that seed.

**T5. History test.**
- (a) Level: on 2,000 seeds of Bernoulli labels drawn from a known `g` over a 4-column history,
  the 5% count lies in `[76, 126]`. The same holds for a three-level categorical label and on an
  indicator-only basis with ties.
- (b) The p-value is discrete uniform on `{k/200}` under the null (KS on 2,000 seeds).
- (c) **The reduction blind spot**, through `learners()` on law LC at `n = 1000`: P-gdrop is
  flagged in at least 0.9 of 60 seeds. With the basis restricted to the learner's inputs
  (mutation) and with the intercept-only basis, it is flagged at most at the 99% binomial upper
  bound for 5%.
- (d) Mutation: a null that redraws every label from the marginal rate instead of `g_hat_i`
  moves the level outside (a)'s range.
- (e) Censoring and competing nodes; skipped nodes carry their omission text; the one-row rule
  and R-B6's floor on a clustered fit.

**T6. Continuous nodes.**
- (a) The per-node coverage regressors include every earlier dose and covariate. A vector-node
  factor includes the earlier components.
- (b) Balance on an exact two-node Gaussian law with shift 0.5 at both nodes: the true ratios
  give `phi_bar` within 4 SE of 0 per default `h` over `10^5` units. Mutations:
  - the moments over all rows instead of the rows at risk, on a law with censoring after node 1,
    give `|z| > 20` on the `1` moment;
  - `h(A, H)` on the right side gives `|z| > 20` at shift 0.5 and changes nothing at shift 0.
- (c) The cumulative-ratio Hill reading fires in at least 150 of 200 on `Scale(1.5)` at both
  nodes and in at most 2 of 200 on the shift, at `n = 1000`.
- (d) R-B10 per mixed node.

**T7. Overfit gap.** An in-sample continuous-outcome fit without `q_bounds` reports R-C6 with the
estimator's message and refits nothing. Mutation: without the preflight, the check reads
`failed`. The cluster cap on a 3-cluster in-sample fit asks for 3 folds.

**T8. Drift movement.** Every new entry (log `g_hat_t`, log retention, competing, pseudo-outcome
per node, log ratio, log cumulative weight) is exactly 0 at share 1 and nonzero at 0.5.

**T9. Swaps.** The pseudo-learner fallback follows a swapped outcome learner, and the reading
says so. An explicit `pseudo` alternative overrides it.

**T10. Ladder.** A tuple `subset_fraction` runs on `LTMLE`, `SDR` and `IPSI` fits and over
clusters. The arithmetic witness: the stored SE scaled by 0.8 moves every `rho` by exactly 1.25.

**T11. Plot, summary and docs runtime.** The p-value and PIT panels draw. `summary()` carries
each check's `cannot_show`. The new user-guide example (an `LTMLE` with GLM learners, `T = 3`,
`n = 500`) runs in the fast tier with `checks=("calibration", "history")`.

## 5. Study: `learner-assessment-longitudinal`

This is a Python study on Part B's pattern (`tests/studies/learner_assessment_dose*.py`), with a
properties module, a rules module and a design test. It validates the tools, not the learners.
The publication policy is `reporting`, with gated rules read by the properties module. Failures
are not accountable (`FAILURE_BOUND = 0` on the property phase), and the primary phase carries
the record's bound.

The lessons of A3 and B are carried into the design as follows:

- **Pilot before declaration** (5.4), with stop rules declared before any result is read.
- **Every gate's pass probability** is computed at a declared per-sample rate, and the family
  is at least 0.95.
- **Every number** the docs or this plan's successor prints is written by declared properties
  code. No figure is computed by hand or by a probe.
- **The runner is crash-safe and sharded** (5.6).
- **Scope rows are capped** at the laws, `n` and `T` studied.
- **Every control** can show the failure it targets.

### 5.1 Laws

**LC** (end of study, `T = 3`, binary treatment, monotone censoring). Its truths are exact
because the law is linear-Gaussian. It is built on law E of the longitudinal refuter study,
with a third node and censoring.

- `W1 ~ N(0, 1)` and `W2 ~ Bernoulli(0.5)`, independent.
- For `t = 1, 2, 3`, with `L_0 = 0` and `A_0 = 0`:
  - `L_t = 0.4 L_{t-1} + 0.5 A_{t-1} + 0.3 W1 + N(0, 1)`;
  - `logit P(A_t = 1 | H_t) = -0.3 + 0.6 L_t + 0.4 L_{t-1} + 0.8 A_{t-1} - 0.3 W2`. The lag term
    means a learner that keeps only `L_t` and `A_{t-1}` is misspecified, not merely
    inefficient.
  - **Retention after node `t`:** `logit P(C_t = 1 | H_t, A_t) = 2.5 - 0.4 L_t + 0.3 A_t`,
    about 0.9 per node. A censored unit leaves.
- `Y = 0.5 W1 + 0.4 W2 + sum_t (0.4 L_t + 0.5 A_t) + N(0, 1)`. `q_bounds` is declared from the
  law's support, as law E's `(-12, 12)`, and checked on every draw.
- **Targets.** These are static `always` and `never` with no censoring. The node means under
  `always` are `E[L_t] = 0, 0.5, 0.7`, so `E[Y^always] = 0.2 + 0.4 x 1.2 + 1.5 =` **2.18**.
  Under `never` it is **0.20**, and the contrast is **1.98**. The design test recomputes these
  from the declared coefficients.
- Every sequential regression under a static regime is linear in the history, so a GLM recursion
  is correctly specified. The treatment and retention GLMs on the full history are correctly
  specified too.

**LM** (continuous nodes, `T = 2`, MTP).

- `W1 ~ N(0, 1)` and `W2 ~ Bernoulli(0.5)`;
- `A1 = 0.5 W1 + 0.4 W2 + N(0, 1)`;
- `L2 = 0.4 A1 + 0.3 W1 + N(0, 1)`;
- `A2 = 0.5 L2 + 0.3 A1 - 0.3 W2 + N(0, 1)`;
- `Y = A1 + A2 + 0.5 L2 + 0.5 W1 + N(0, 1)`.

The target is `Shift(0.5, cap=None)` at both nodes. Under it `A1` rises by 0.5, `L2` by 0.2 and
the natural `A2` by `0.5 x 0.2 + 0.3 x 0.5`, then by 0.5 more. So `E[Y^d] - E[Y] = 0.5 + 0.75 +
0.1 = 1.35` and `E[Y] = 0.19`, giving `psi =` **1.54**. The design test recomputes it. Each node's
true log ratio is linear in `a` and the history, so a logistic classifier on `[a, H_t]` represents
it, and `E[r_t^2] < infinity`.

The scope caps follow from these laws. The docs quote rates at `n = 1000` with `T = 3`
(binary) and `T = 2` (continuous), and on no other law or size.

### 5.2 Pipelines

Every pipeline is declared before the pilot reads results. A pipeline whose entry fails is
printed as of unestablished status, not retuned (Part A's rule). The default is cross-fitted
(5 folds). Status comes from direct simulation (`R = 2000` at `n = 1000`).

| pipeline | law | estimator | outcome and pseudo learner | mechanism | known status |
| --- | --- | --- | --- | --- | --- |
| P-ok | LC | `LTMLE` | GLM, gaussian (correct) | GLM treatment and censoring on the full history (correct) | valid; entry by Part A's band rule |
| P-ok-SDR | LC | `SDR` | as P-ok | as P-ok | valid; entry |
| P-ok-IPSI | LC | `IPSI`, odds x2 against the natural course | as P-ok | as P-ok | valid; entry |
| P-ok-SL | LC | `LTMLE` | Part B's small Super Learner (degree-2 GLM + 40 extra trees, 3 inner folds) | GLM, full history | valid adaptive witness; entry |
| P-gdrop | LC | `LTMLE` | as P-ok | treatment GLM **without `L_t`** at nodes 2 and 3 (a study-code transformer drops the column; the design test pins its index from the fit's recorded design names) | mechanism on a reduction; estimate consistent through the regressions (DR); status printed |
| P-gdrop-IPSI | LC | `IPSI` | as P-ok | as P-gdrop | printed: the IPSI bias of a history-reduced propensity (2.1) |
| P-overfit | LC | `LTMLE` | 1-nearest-neighbour regression, cross-fitted | as P-ok | regression slopes below 1 by construction; status printed |
| P-ins | LC | `LTMLE`, in sample | 50-tree random forest | as P-ok | SE short expected (Part B's analogue); status by direct simulation |
| P-slow | LC | `LTMLE` | `k`-nearest-neighbour, `k = round(n^0.3)` | as P-ok | Part A's P-slow entry, at `n = 1000` and 4000 |
| P-dok, P-ddrop | LM | `LTMLE`, density route | GLM (correct) | Part B's hazard learner on `[H_t, bins]`; P-ddrop drops `L2` at node 2 | density correct up to bins; reduced density |
| P-rok, P-rdrop | LM | `LTMLE`, classifier route | GLM | logistic on `[a, H_t]` (`C = 1e4`); P-rdrop drops `L2` at node 2 | ratio correct; reduced ratio |
| oracle | LC, LM | none | | the true node mechanisms, densities and ratios, fed to `_density_checks` directly | exact level (history, coverage); measured level (balance) |

### 5.3 Cells, rules and their probabilities (`n = 1000`, 200 data sets per pipeline unless stated)

**C1. History test (LC).** P-ok and P-gdrop through `learners(checks=("history", "calibration"))`,
P-ok-SL for a printed rate, and 1,000 oracle data sets through `history_test`. The family covers
the three treatment nodes and the three retention nodes, six node models (the design test pins
the count from the fit).

- **G1 level.** The oracle's family count is at most 69 of 1,000. Each node's null is exact, and
  Bonferroni keeps the family at or below 0.05, so `P(pass) >= 0.9965`.
- **G2 separation.** P-gdrop's count has a Clopper-Pearson lower bound of at least 0.80 (at
  least 172 of 200), and above P-ok's upper bound. Probe: 200 of 200 against 0 of 200 at node 2,
  in a re-implementation. The pilot measures it through the library. Pass probability about 1.00
  at the probe's rates, and 0.97 at a P-gdrop rate of 0.90.
- **G3 false-alarm cap.** P-ok's count is at most 19 of 200. At the declared per-sample rate of
  0.05, `P(pass) = 0.997`. Probe: 0 of 200.
- **K1, gated to fail.** The basis on the learner's own inputs, on P-gdrop's residuals, must fail
  G2 (probe 1 of 200). Probability about 1.
- **K2, gated to fail.** The intercept-only basis must fail G2 (probe 0 of 200). Probability
  about 1.
- **Printed:**
  - the calibration check's flag rate on P-gdrop. This is the slope's blind spot, and the probe
    read 0 of 200; the docs quote it beside G2;
  - P-ok-SL's history-test rate, which is the false-flag rate a valid adaptive pipeline reads;
  - per-node `S` distributions;
  - P-gdrop-IPSI's direct-simulation bias, against P-ok-IPSI's.

**C2. Sequential-regression slopes (LC).** P-ok's C1 fits (no new fits), plus P-ok-SDR and
P-overfit. The count is of data sets in which any sequential-regression slope is flagged (the
calibration family restricted to those rows).

- **G4 level.** P-ok's count is at most 19 of 200 at the declared rate of 0.05 (`P = 0.997`).
- **G4s level (SDR transforms).** P-ok-SDR's count is at most 19 of 200. **If the pilot reads
  more than 4 of 40, the transform slopes are withdrawn before the declaration** (2.3), and G4s
  leaves the family. This rule is declared now.
- **G5 separation.** P-overfit against P-ok, as G2. A 1-NN regression's out-of-fold predictions
  carry the full noise variance, so its slope is well below 1. The pilot measures it.
- **K3, gated to fail.** P-overfit's predictions recalibrated per fold by their own fitted slope
  must fail G5. This removes the target failure, so the rate should fall to about the level.
  Probability about 1.
- **Printed:** P-ok-SL's slope rates per node, and P-overfit's mean slope per node.

**C3. Continuous nodes (LM).** P-dok and P-ddrop with `checks=("density",)`. P-rok and P-rdrop,
plus P-dok's density-route ratios, with `checks=("ratio_balance",)`. 1,000 oracle data sets for
each test.

- **G6 coverage level.** The oracle's family count over both nodes is at most 69 of 1,000.
  The null is exact, so `P >= 0.9965`.
- **G7 coverage separation.** P-ddrop against P-dok, as G2. Part B's analogue (Q-drop) read 200
  of 200 against 32 of 200 for its valid density.
- **K4, gated to fail.** Regressors restricted to the node density's own inputs must fail G7.
- **G8 balance level.** The oracle's count is at most 69 of 1,000. Part B measured 0.0415 on its
  point law, and the pilot measures it on LM. `P >= 0.9965` at 0.05.
- **G9 balance separation.** P-rdrop against P-rok, as G2. Part B's analogue read 200 of 200
  against 11 of 200.
- **K5, gated to fail.** `H` on the learner's inputs must fail G9.
- **K6, gated to fail.** The right side read at `h(A, H)` must push the oracle count above 69
  (it rejects in every data set at shift 0.5).
- **Printed:**
  - the valid pipelines' flag rates, which the docs quote;
  - the Hill reading's rate on every fitted per-node and cumulative ratio, its false-warning
    rate on learned ratios whose truth has every moment;
  - the local tests.

**C4. Ladder (LC), the 0.7 rung only, 120 refits.** P-ins against P-ok-SL. Part B gated the top
rung only, and the small rung is a reading. Dropping it halves the cost.

- **G10 separation.** P-ins's count of `rho > 1` rejections has a CP lower bound above P-ok-SL's
  upper bound.
  - **Declared rule** (Part B's pre-study rule, tightened for the family): G10 stays gated only
    if its predictive pass probability at 200 data sets each is at least **0.98**. That is
    computed from the pilot's 40 data sets per pipeline, with Jeffreys posteriors and 40,000
    draws.
  - Otherwise it is printed, with both rates and their intervals, and the docs say that the
    declared valid pipeline itself reads `rho > 1` at its rate.
  - Neither learner is changed after the pilot.
- **G10' (exact).** The stored SE scaled by 0.8 moves every `rho` by exactly 1.25.
  Probability 1.
- **Printed:**
  - each pipeline's rates in both directions, with intervals;
  - the median and spread of `log rho`;
  - the direct-simulation SE ratio;
  - P-ok-SDR's rates on 100 data sets, which make the docs' SDR sentence.

**C5. Drift readings (LC).** P-ok and P-slow, up to 80 refits each. Readings only, as in Parts A
and B; unit thinning is checked exactly by T3. Printed:

- `Delta(1/2)` and `Delta(1/4)` with intervals;
- the share of data sets beyond `DRIFT_TAU`;
- the padding counts;
- the movement entries, including the log cumulative weight;
- P-slow's direct simulation at both sizes.

**Primary rows.** P-ok's `always` against `never` on 1,000 draws of LC. This is a sanity row
that no verdict reads.

**Seeds.** Every family draws from its own labelled stream (`stream_seed`): pilot, primary,
each cell, each direct simulation and the smoke. No stream reuses a probe seed (section 8 used
9000 to 9199 and 77000 to 88199).

**Family pass probability (declared rates; the design test recomputes it from the pilot).**

| item | probability of the required outcome | basis |
| --- | --- | --- |
| G1, G6, G8 | 0.9965 each | exact null (G1, G6); declared rate 0.05 (G8) |
| G3, G4, G4s | 0.997 each | declared per-sample false-alarm rate 0.05 |
| G2, G5, G7, G9 | about 1.00 each at the probe or Part B rates; the pilot replaces them | separation |
| G10 | at least 0.98 by its gating rule, else printed | pilot |
| G10' | 1 | arithmetic |
| K1 to K6 | about 1 each | probes, Part B |
| product | about **0.961** with G10 at its floor (0.9965^3 x 0.997^3 x 0.98); about 0.981 if G10 is printed | |

**Rule (declared now).** If the pilot-based product is below 0.95, the gate with the lowest pass
probability becomes printed. This is applied in the order G10, then G4s, and the declaration
records which. No threshold moves.

### 5.4 Pilot (before the declaration; about 7 CPU-h)

These are fresh `pilot` streams, run through the library at the plan's head. The pilot answers
three questions: whether each gated rule can pass, which statistic 2.4 ships, and what the
budget is.

| item | data sets | stop rule (declared before any result is read) |
| --- | --- | --- |
| C1: P-ok, P-gdrop, oracle; history test with the residual and the randomized-PIT statistic on the same fits | 40, 40, 400 | P-gdrop below 32 of 40, or the oracle outside `[8, 33]` of 400 (the 99.9% range for 0.05): stop and diagnose before any declaration |
| C2: P-ok, P-ok-SDR, P-overfit | 40 each | P-ok above 4 of 40: stop. P-ok-SDR above 4 of 40: withdraw the transform slopes (2.3). P-overfit below 32 of 40: stop |
| C3: P-dok, P-ddrop, P-rok, P-rdrop, oracles | 40 each, 400 oracle | as C1 |
| C4: P-ok-SL, P-ins at the 0.7 rung | 40 each | G10's gating rule (5.3) |
| direct simulations of P-ok, P-ok-SL, P-gdrop at `R = 400` | | an entry failure is a finding under the red-cell procedure, and its witness is not swapped without a new pilot reading (A3-6's rule) |
| timing of every pipeline at `T = 3` | | sets 5.5's rates |

A stop is a finding. It is recorded in this plan's next revision with its diagnosis. A law is
redesigned only for a defect in the law, never to widen a gap (`guide/studies.md`, red cells).

### 5.5 Budget and placement

The rates are the probe's at `T = 2`, scaled by 1.5 to `T = 3`: GLM `LTMLE` 0.7 s, small-SL 3.6
s, in-sample RF 0.4 s, 1-NN and `k`-NN about 1 s, LM density route about 1.5 s. The smoke
re-measures them.

| part | fits | CPU-h |
| --- | --- | --- |
| direct simulations, `R = 2000` (13 pipelines, about 14 s per draw in all) and P-slow at `n = 4000` (about 5 s) | about 28,000 | about 10.5 |
| primary, 1,000 draws | 1,000 | 0.2 |
| C1, C2, C3 fits (no refits) and oracle tests | about 2,400 | about 1 |
| C4 ladder: 200 x P-ok-SL x 120 x 3.6 s; 200 x P-ins x 120 x 0.4 s; 100 x P-ok-SDR x 120 x 0.1 s | about 60,000 | about 27 |
| C5 drift: 200 x (P-ok, P-slow) x up to 81 refits | about 32,400 | about 7.7 |
| smoke | | 1 |
| **total** | | **about 47**, plus or minus half, plus the 7 CPU-h pilot |

Part B projected 64 CPU-h and measured 33, so this estimate may also be high. Three quarters of
the cost is P-ok-SL in the ladder (Q3: about 25 CPU-h in all with the GLM P-ok as the ladder's
witness).

**Placement** (`guide/studies.md`, "Where a study runs"). There is no R phase. Cloud: four
shards of about 12 CPU-h, about 3 to 4 h each on 4-core runners plus 1 h to set up, so about 5
h to a pushed result. Local: the Study queue's wait plus 47 CPU-h at the laptop's latest
comparable rate. The recommendation is cloud, unless the local queue can start within an hour
without Eric. The brief states both estimates from the smoke.

### 5.6 Runner requirements (the A3 and B lessons)

- **Shards.** `regenerate.py --shard i/k` splits by cell and pipeline, with a declared
  assignment. Part B's driver had no shard option, which forced one runner.
- **Checkpoints.** The driver writes one checkpoint line per data set (jsonl, keyed by stream,
  pipeline and index). A relaunch skips finished keys, and the manifest records each shard's
  keys, the commit and the module hashes.
- **Combining.** `regenerate.py combine` merges the shards and refuses a missing or duplicated
  key.
- **The brief.** It follows `guide/studies.md`: the keepalive, checkpoint pushes to
  `<run branch>-ckpt`, the relaunch trap, and the push fallback.
- **The design test** reads every declared count, the budget, the seeds, each rule with a
  failing witness, and the family product.

## 6. Docs claims that wait for the study

Nothing below is written before the run's artifacts land. Each figure comes from the registered
properties. Each claim is labelled with its law, `n` and `T`, and claims are capped at what was
studied.

### 6.1 `methods-learners.md`, "Run the learner checks"

It gains a longitudinal subsection with these points:

- The checks read the user's pipeline per node. None says a learner is adequate. A flag is
  evidence of a problem in that nuisance, not of a biased estimate, because the remainder is a
  product (2.1).
- **The history test's measured rates on LC:**
  - P-gdrop's detection, with the calibration slope's rate on the same fits beside it (the
    slope cannot see a propensity fitted on a reduced history);
  - P-ok's and P-ok-SL's false-flag rates;
  - that a mechanism missing only an interaction of history columns may pass;
  - that a basis reflecting a Markov belief tests the belief.
- **The sequential-regression slopes:** what they read (scale), what they cannot read (missed
  structure), P-overfit's detection and P-ok's rate. Whether SDR's transforms are tested, per
  the pilot.
- **Continuous nodes:** the per-node coverage and balance rates on LM, and the Hill reading's
  measured false-warning rate on learned ratios.
- **The ladder:** P-ins's rate against P-ok-SL's and SDR's. A valid adaptive pipeline reads
  ladder rejections at its measured rate, so a rejection is a reading about the SE.
- **Drift:** per-node movement, including the cumulative weights. The cost of a default-library
  fit (2.2's table), and `plan_only=True` first.
- **What was not measured.** Survival (iterated and hazard), competing risks, repeated outcomes,
  MSM fits, clustered and weighted panels, `SurvivalCTMLE`, `SurvivalDRTMLE`, `RieszLTMLE`,
  longer panels and other `n`. The tools run on them, and exact unit tests check their wiring,
  but no rate is claimed.
- The IPSI sentence (a history-reduced propensity biases an IPSI estimate even with correct
  regressions) is quoted from the study's printed P-gdrop-IPSI row. Its mechanism sentence waits
  for the Kennedy (2019) read (section 0, item 4).

### 6.2 `validation-methods.md`, new section "Longitudinal learner checks"

It covers:

- unit thinning across nodes and why;
- the out-of-fold pairing of the sequential-regression slopes;
- the history test's statistic, its exact null, the reduction blind spot and why the basis is
  the full history;
- the per-node balance identity on the rows at risk;
- the cumulative-ratio tail reading and DWHS Theorem 3's condition (arXiv v4 numbering, stated);
- the static-regime remainder, marked as the library's derivation until source 1 is read;
- the refusal table.

### 6.3 Other pages

- **`refutation.md`:** the ladder on longitudinal fits.
- **`nuisance-learners.md`:** the tool list gains the history test.
- **`longitudinal-tmle.md`:** one pointer from its diagnostics section.
- **`scope-and-refusals.md`:** R-C2 to R-C10.
- **`evidence.md` and `method-evidence/learner-assessment-longitudinal.md`:** the study.
- **`roadmap.md`:** the X130 entry gets Part C's PR, and it names the follow-ups in 1.4.
- **Release notes:** the calibration family on longitudinal fits grows, so findings change.
- **The handoff:** it runs `python -m tests.docs_impact --worktree` and `nox -s docs`.

## 7. Open questions for Eric

Each has options and a recommendation. Work proceeds on the recommendation while a question is
open, except where a step cannot be undone.

**Q1. Where does the history test of the node mechanisms live?**
- (a) **Part C ships it** (recommended). It is the Bernoulli case of Part B's coverage test,
  which X130 owns. The probe shows the shipped slope is blind to a propensity on a reduced
  history (0 of 200 against 200 of 200). X132 Part B then adds the inverse-weight strata and the
  cumulative-product identity beside it, with no second residual test.
- (b) Leave it to X132 Part B. Part C ships the slopes and the refit tools only, and its docs
  state the blind spot until X132 lands.

The reason for (a): the gap is a measured blind spot of a check Part C extends, the test is
cheap and exact, and X132 is queued with no plan.

**Q2. Does a longitudinal reassignment plasmode belong in Part C?**
- (a) **No; it becomes a later part (C2)** after A3's study registers (recommended). It needs its
  own first-order theory over nodes, a frozen-error term and a separating pilot.
- (b) Yes. Part C waits for A3's registration and adds the design and its pilot (likely another
  60 to 100 CPU-h).

The reason for (a): Part C's checks do not depend on it, and A3's design is not yet validated
even at one node.

**Q3. Which valid pipeline does the ladder's separation gate compare against?**
- (a) **The adaptive P-ok-SL** (recommended; about 47 CPU-h in all). This is the false-alarm
  rate a user with a flexible pipeline sees.
- (b) The GLM P-ok (about 25 CPU-h). It is cheaper, but its rate describes a correctly specified
  parametric pipeline that few users run.

The reason for (a): Part B's pre-study showed that the declared adaptive witness's rate is the
one the docs must quote.

**Q4. What do the refit checks do on `SurvivalCTMLE` fits, which report points with no SE?**
- (a) **Drift, the gap and the swaps run in units of the plug-in diagnostic SE, which the reading
  names, and the ladder is refused** (recommended).
- (b) Refuse every refit check, and keep calibration only.

The reason for (a): Part A ran these checks on point CTMLE. Drift's movement and the swaps'
spread are informative without a reported SE, and only the ladder needs one.

## 8. Probes run for rev C1

The probes are in `rows/X130/c-probe/` (`probe.py`, `probe2.py`, `probe3.py`, `results.txt`).
They ran on 2026-12-03 in the cloud container (4 vCPU) at cleverly-tmle main `ba0dfeb9`, with
`OMP_NUM_THREADS=1`, on law E of the longitudinal refuter study (`T = 2`, `n = 1000`). They are
not study code and nothing in them is declared. They show two things: the history test's
premise, and the timing that sizes the budget.

The history test was a re-implementation in sklearn, not the library. It used an out-of-fold
logistic `g_hat_2` and 200 data sets:

| `g_hat_2` | basis | flagged at 5% |
| --- | --- | --- |
| oracle (true `g_2`) | full `H_2` | 11 / 200 |
| correct logistic | full `H_2` | 0 / 200 |
| without `L2` | full `H_2` | **200 / 200** |
| without `L2` | the learner's own inputs `(W1, W2, A1)` | 1 / 200 |
| without `L2` | intercept only | 0 / 200 |
| without `L2` | logistic calibration slope, `\|slope - 1\| / se > 1.96` (no fold intercepts) | **0 / 200** |
| without `W1` (coefficient 0.4) | full `H_2` | 183 / 200 |

Timing is in 2.2's table. The default Super Learner's 95 s per fit is why the study declares
Part B's small Super Learner as its adaptive witness.

## Remediation tables

None yet. Review C1 adds one.
