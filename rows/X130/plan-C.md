# X130 Learner-assessment tools: Part C plan (longitudinal fits)

Rev C2, 2026-12-03. This revision remediates plan review C1 (`plan-review-C1.md`, commit
`c31a2058`): 5 major, 13 minor and 6 nits, with S1 to S5 from the source reads. It also folds in
the first-hand reads of `sources-C.md` (plans #1278) and the coordinator's decisions on Q2, Q3
and Q4 (2026-12-03). Q1 is still with Eric, and work proceeds on Part C shipping the history
test. The table at the end records where each finding went.

Code is cited at cleverly-tmle main `ba0dfeb9` (the Part B merge, #982). The other parts' plans
are:

- Part A: `plan.md` rev 32;
- Part B: `plan-B.md` rev B4;
- Part A3: `plan-A3.md` rev A3-6.

Where this file and `plan.md` sections 1 and 3 to 8 disagree about Part C, this file governs.
`plan.md` sec. 1 says that Part C gives `LongitudinalPlasmodeLaw` learned node models. Rev 27
superseded that: no learned-law piece ships before A3 lands. Section 1.4 places the longitudinal
version of A3's design, which the coordinator has decided as a later part.

**Rev C2 in short.**

- **Theory.** Section 2.1 is rewritten from Luedtke Lemma 1 (LTMLE), Díaz Lemma 3 and Theorem 4
  (SDR), and Kennedy's Theorem 3 with its Lemmas 5 and 6 (IPSI). The sequential-regression
  slopes now carry different labels and readings on LTMLE and SDR fits (S1).
- **IPSI.** A fit whose every tilt has `delta = 1` refuses the refit checks, and its mechanism
  readings say they have no bearing on the estimate (S2). IPSI's truth is a declared Monte Carlo
  (m3).
- **Levels.** Both tested readings are now stated as conservative on cross-fitted parametric fits.
  The level gates that carry evidence are the adaptive pipelines', and a new adaptive mechanism
  pipeline, P-gSL, is added (M1).
- **Monte Carlo redraws** scale with the family size (M2).
- **The pseudo-learner wrap** follows the estimator's own predicate (M3).
- **The ladder** runs on `SurvivalCTMLE` with the plug-in clause (Q4, m7).
- **Budget:** about 50 CPU-h plus an 8 CPU-h pilot.

**Framing (Eric, 2026-11-30 and 2026-12-02).**

- The three principles hold: users bring their own nuisance estimators, own their validation,
  and use the library's tools to validate them.
- Every Part C check reads the user's fitted pipeline on the user's data. It reports a flag or a
  reading, says what it cannot show, and never prints that a learner is adequate.
- `passed` is `False` or `None`, never `True`. A learner check's `flagged` is `True` (a finding)
  or `False` or `None` (no finding), and no finding is not a pass.
- The tools cover TMLE estimators only, and the library certifies no learner.
- Part C adds no estimator and recalibrates no learner.

**What Part C is.** One cleverly-tmle PR, in five pieces:

1. **Lift the Part C gap** (`_learner_refusals.py`, `_LATER_PARTS["longitudinal"] = "C"`). Then
   `result.diagnostics.learners()` and the subsample ladder run on these fits:
   - `LTMLE`: survival, competing-risk, repeated-outcome and MSM fits, and the `SurvivalCTMLE`,
     `SurvivalDRTMLE` and analytic `RieszLTMLE` variants;
   - `SDR`;
   - `IPSI`.

   Every other case is refused with its reason (section 1.3).
2. **Make the share refits longitudinal.** One global unit thinning applies across every node,
   role, fold and pooled or long-format fit (section 2.2). The roles are outcome, pseudo-outcome,
   treatment, censoring and competing.
3. **Calibrate per node.** Every sequential regression gets a tested slope, with a reading that
   differs between LTMLE and SDR (section 2.3). Categorical nodes get one-vs-rest slopes.
4. **Add the history test** of each binary or categorical node mechanism (treatment, censoring,
   competing). It regresses the node's residual on a fixed basis of its history, with a
   Monte Carlo null that is exact for a mechanism fixed apart from the labels (section 2.4). It
   is the Bernoulli counterpart of Part B's coverage test. It exists because the shipped
   calibration slope cannot see a propensity fitted on a reduced history (probe: 0 of 200 against
   200 of 200, section 8).
5. **Carry Part B's density coverage and ratio balance checks** to continuous and mixed nodes,
   and add the cumulative-weight readings (sections 2.5 and 2.6).

**What Part C is not.** It adds:

- no learned law and no plasmode;
- no recalibrator;
- no verdict that a nuisance is adequate;
- no positivity flag.

It does not cover the continuous-time TMLEs (`continuous_survival`, `continuous_longitudinal`):
`plan.md` sec. 1 assigns them to Part D, and `_LATER_PARTS` maps them to `"D"`. It also does not
cover the inverse-weight identities that X132 Part B owns (section 1.4).

## 0. Sources

### Cited

All of the following were read first-hand and are recorded in `sources-C.md` (plans #1278),
unless the row says otherwise.

| ref | source | locator | what Part C takes |
| --- | --- | --- | --- |
| LSvdLC | Luedtke, Sofrygin, van der Laan and Carone, "Sequential double robustness in right-censored longitudinal models", arXiv 1705.02459v2 (no journal version found) | Section 3 (pp. 8-11); eq. (1), **Lemma 1** eq. (2)-(4), p. 12; Theorem 2, p. 12; Remark 8, pp. 18-19 | the LTMLE remainder per node: node `s`'s treatment error `(1 - pi_s/pihat_s)` times the **total** error `Qhat_s - Q_s` of node `s`'s regression, weighted by the product of the *estimated* earlier weights. LTMLE is DR for `Q_0` but not SDR (p. 11). Two printing slips: `SP.t` prints "`= 0`" for "`= 1`", and eq. (2)'s sum is printed from `s = t` where eq. (3) sums from `t + 1` |
| DWHS | Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542), 846-857, **typeset published article** | Lemma 1, eqs. (5)-(6), p. 851; **Theorem 3** (TMLE), p. 853; Lemma 2, p. 853; **Lemma 3**, eq. (7)-(8), and **Theorem 4** (sequential regression estimator, SDR), p. 854; p. 850 (no efficiency theory for policies that depend on `P`) | the MTP remainder, `sum_{s>t} E[C_{t,s}(r'_s - r_s)(m'_s - m_s) | ...]`. Theorem 3's product rate and bounded-ratio condition for the TMLE. Theorem 4's rate for SDR, `sum_t ||rhat_t - r_t|| ||mcheck_t - mcheck^dagger_t||`, where the outcome factor is the node regression's own error against the conditional expectation of the estimated pseudo-outcome, with the bounded-ratio condition repeated. IPSI is outside Theorems 2 to 4 |
| K19 | Kennedy (2019), *JASA* 114(526), 645-656; arXiv 1704.00211v3 and the JASA supplement (the typeset main text was not obtained; the supplement's numbering matches) | Theorem 2, p. 7; **Theorem 3**, p. 13, assumption 4; **Lemmas 5 and 6**, appendix pp. 7-10 | the IPSI remainder: outcome-by-treatment products over `s <= t`, treatment-by-treatment products `||pihat_s - pi_s|| ||pihat_t - pi_t||`, and the squared term `delta(delta - 1)(2a_t - 1)(pibar_t - pi_t)^2 / {...}`. Each `pihat_t` must converge faster than `n^-1/4`. At `delta = 1` the uncentred influence function is `Y` (`sources-C.md` sec. 4, [derivation], checked by review C1) |
| vdLG | van der Laan and Gruber (2012), *Int. J. Biostat.* 8(1), Art. 9 | Theorem 1, pp. 12-13; Section 3.6, p. 18 | the LTMLE algorithm and its efficient influence curve only. The paper states no remainder and no rate, so it is not cited for either |
| BR | Bang and Robins (2005), *Biometrics* 61 | p. 966-967 | the sequential-regression recursion, and double robustness over a union of **parametric** working models only |
| PPGWvdL | Petersen et al. (2012), *SMMR* 21(1) | Section 4, Section 7 | context only: inspect fitted probabilities, not only the weights. Sec. 7 says the longitudinal positivity check needs further work. Part C claims no threshold from it |
| J16 | Jackson (2016), *Epidemiology* 27(6) | Table 1, Diagnostics 1-3; Discussion | context only: what to tabulate over time (history-conditioned balance, cumulative weights). It gives no test, variance or threshold, so it is not prior art for the history test's null |
| L11 | Zhao, Dalmasso, Izbicki, Lee, UAI 2021 | Thm. 1; Thm. 2, Cor. 1; sec. 3.1; Alg. 1, 3 | Part B's coverage test, unchanged. Thm. 1's reduction argument motivates the history regressors of 2.4 and 2.5. Recorded in `sources.md` [L11] |
| CGH | Czado, Gneiting and Held (2007 manuscript) | eqs. (1), (2), (B.1) | the randomized PIT, which is only the alternative statistic of 2.4. Recorded in `sources-local.md` sec. 7 |
| [7] | Politis and Romano (1994) | Thm. 2.1, Cor. 2.1 | the ladder's regimes, with the panel unit or cluster as the unit. Recorded in `sources-local.md` sec. 1 |
| [10] | Gneiting, Balabdaoui, Raftery (2007) | Def. 1(a), Thm. 2 | calibration is necessary, not sufficient, and is tested out of fold. Recorded in `sources-local.md` sec. 4 |

Several steps are not from any source and are marked **[derivation]** where used. Each is
restated in `validation-methods.md` with its conditions.

- the out-of-fold pairing of a regression with its fold's target, and its carry-over (2.3);
- the history test's null, its behaviour under cross-fitting, and its reduction blind spot (2.4);
- the per-node balance identity on the rows at risk (2.5);
- unit thinning across nodes (2.2);
- the IPSI `delta = 1` identity, from K19 Theorem 2 as transcribed (2.1).

### Not obtained (nothing in this plan rests on them)

- The typeset JASA main text of K19. The arXiv and supplement numbering agree; the typeset
  wording and pages are unverified.
- A journal version of LSvdLC.
- Typeset pages of PPGWvdL and J16, and J16's eAppendix.

## 1. Scope

### 1.1 Which longitudinal fits exist (from the code)

All of these fits have `assessment_family == "longitudinal"` (`longitudinal/estimator.py:2390`).
`_learner_refusals._fitted_method` reads `config.estimator` for the family.

| fit | `config.estimator` / `fitted_method` | role learners | notes |
| --- | --- | --- | --- |
| `LTMLE` (`estimator.py:10640`) | `tmle` | `outcome_learner`; `pseudo_learner` (falls back to the outcome library read as a regression, `_pseudo_learner`, `estimator.py:6951-6959`); `treatment_learner`; `censoring_learner`; `competing_learner`; `joint_learner` (TDTransformer) | end of study, survival (iterated, or `survival_model="hazard"` with pooled long-format hazard fits), competing risks, eliminated causes, repeated outcomes, `msm=`; categorical, continuous and mixed nodes (MTPs on the density or classifier route); clusters, weights, known mechanisms, held designs, learned regimens, `markov_order` |
| `SurvivalCTMLE` (`collaborative.py:1617`) | `tmle` (inherited) | `outcome_learner` only; its treatment and censoring candidates are main-term logistic models fitted in house | every estimate is a point; `plugin_std_error` is a diagnostic |
| `SurvivalDRTMLE` (`drift.py:1524`) | `tmle` (inherited) | outcome, treatment, censoring | kernel regressions on indices are fitted in house |
| `RieszLTMLE` (`riesz/longitudinal.py:764`) | `riesz_tmle` | as `LTMLE`, plus the representer (`AnalyticRepresenter` reads the mechanism; `DirectRiesz` learns it without one) | cross-fitting required |
| `SDR` (`estimator.py:11146`) | `sdr` | as `LTMLE` | no fluctuation; node regressions fit the transform `phi_t` (DWHS eq. (4)), which can leave `[0, 1]` |
| `IPSI` (`estimator.py:11470`) | `ipsi` | as `LTMLE` | tilt factor `W_t <= max(delta, 1/delta)` (K19; `IPSINodeRow`, `validation/longitudinal.py:189-218`); the weight also carries `1{C_s = 1}/omega_s` (`ipsi.py:33-40`) |
| `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` | `gcomp`, `ipw`, `parametric_gformula` | | already `API_REDIRECTION`; unchanged |

**What a fit stores.**

- `Mechanism` (`sequential.py:309-446`) holds the out-of-fold `treatment_observed`,
  `censoring_observed`, `competing_observed`, `densities` and `policy_numerators`. The node
  factors are unbounded; `g_bounds` acts on the cumulative product only.
- `cumulative_with_unbounded` (`sequential.py:902-905`) gives the cumulative product before the
  bound.
- `SequentialStep` (`sequential.py:700-800`) keeps, per regimen and node, the stitched
  out-of-fold `initial`. On a cross-fitted fit, row `i` of its `regression_target` is composed
  by that row's held-out fold from the fold's own untargeted later-node prediction. SDR and IPSI
  store the held-out slice of their targets in the same field (`sdr.py:388`, `:417`;
  `ipsi.py:665`).

**What the reports do today.** `diagnostics.nuisance_models()` on a longitudinal fit
(`validation/longitudinal.py:1457-1611`) gives:

- tested binary reports for treatment, censoring, competing, hazard and a binary end outcome;
- an untested `_continuous_report` for a continuous end outcome and for every pseudo-outcome
  regression;
- the log loss only for a multinomial node, and the density's log loss only for a continuous
  node.

`refit(data, frozen_folds=, frozen_seeds=)` exists (`estimator.py:9775-9810`). The scalar
`subset` test runs as a reading, and on a fit with no reported SE it reads against the plug-in
spread, with the clause from `_plugin_reference_clause` (`refute.py:4665-4676`, `:4939`).

### 1.2 What ships in Part C

| fit or structure | calibration (2.3) | history test (2.4) | density / balance (2.5) | weight readings (2.6) | drift, overfit gap, swaps (2.2, 2.8) | ladder (2.7) |
| --- | --- | --- | --- | --- | --- | --- |
| `LTMLE` end of study, binary or categorical nodes | yes; tested regression-step slopes (LTMLE label, 2.3); one-vs-rest per level | each estimated treatment, censoring and competing node | none | drift movement of the unbounded log cumulative weight; the stagewise diagnostics named | yes | yes |
| `LTMLE` continuous or mixed nodes (MTP) | as above | categorical factor of a mixed node | coverage per continuous node or dose factor (density route); balance per node (both routes); R-B10 carried | Hill reading per node ratio and on the cumulative ratio, as a measured reading (2.6) | yes | yes |
| `LTMLE` survival (iterated or hazard), competing, eliminated causes, repeated, MSM | as above, plus hazard rows (tested already) | as above | as above | as above | yes; unit thinning on pooled and long-format fits; the pseudo learner is wrapped only where the estimator fits one (M3) | yes |
| `SDR` | SDR label (2.3); transform slopes tested only if the pilot holds their level (G4s) | as `LTMLE` | as `LTMLE` | as `LTMLE`, citing Theorem 4 | yes | yes |
| `IPSI`, some tilt with `delta != 1` | as `LTMLE`; the readings name assumption 4 of K19 Theorem 3 | as `LTMLE` | none (no policy ratio) | none (R-C7) | yes | yes |
| `IPSI`, every tilt at `delta = 1` | runs, marked as having no bearing on the estimate (R-C11) | same | none | none | refused (R-C11) | refused (R-C11) |
| `SurvivalCTMLE` | the outcome hazard rows | none (R-C8) | none | none | yes, in units of `plugin_std_error`, named; the in-house selection reruns on all rows | yes, against the plug-in spread with the scalar subset's clause, and no separation claim (Q4) |
| `SurvivalDRTMLE` | as `LTMLE` | as `LTMLE` | none | as `LTMLE` | yes; in-house kernel regressions not shrunk, which is said | yes |
| `RieszLTMLE`, analytic | as `LTMLE` | as `LTMLE` | as `LTMLE` | as `LTMLE` | yes | yes |
| clustered fit (`id=`) | cluster sandwich (existing) | one row per cluster, Part B's seeded rule; refused below 100 clusters (R-B6) | as Part B | as above | whole clusters thinned | over clusters |
| weighted fit | weighted (existing) | refused (R-C5) | coverage refused (R-B7); balance weighted | weighted | yes | yes |

### 1.3 What is refused, with exact text

Every refusal is a `Refusal` from `_learner_refusals.py` or a `LearnerCheck` with
`status="refused"`. `planned_refits` raises the same record (Part A's rule).

**R-C1. Removed.** The longitudinal entry of `_LATER_PARTS` goes. `family_refusal("longitudinal")`
returns `None`, and `learner_tools_refusal` resolves each fit.

**R-C2. Replicate-weight designs.** `IMPLEMENTATION_GAP`, roadmap X130, on data that carry
`replicates` (`longitudinal/data.py:594`). Text: "`<what>` refuses a fit with a sampling design
(replicate weights): the share refits and the subsample reference treat the units as draws from
one law, and no derivation in X130 covers a design that fixed which units were sampled. The
learner tools for sampling designs are Part D of X130." The scalar `subset` keeps running.

**R-C3. The joint learner.** On a fit with `joint_learner=`, drift, the overfit gap and the swaps
are refused, as a check status. Text: "Refused: the Deep LTMLE joint learner trains one network
for every node and both mechanisms, so it has no per-role share to thin and no role to swap, and
it runs only cross-fitted. The ladder refits the whole fit and runs; calibration reads the
network's node predictions." `IMPLEMENTATION_GAP`, X130.

**R-C4. A direct Riesz representer.** The mechanism rows report the existing
`REPRESENTER_OMISSION`. Every check that refits is refused: "Refused: a direct representer is
learned with no mechanism, and the representer's learner is not a role the share refits wrap;
no derivation in X130 says what thinning it reads." `IMPLEMENTATION_GAP`, X130.

**R-C5. The history test on a weighted fit**, as a check status: "Refused: a weighted fit's
mechanism describes the weighted law, and the test's null redraws each row's label from its
fitted probability as one draw from the law the mechanism describes; no derivation here covers
observation weights."

**R-C6. Refits the estimator refuses.** The reading is "Refused before any refit: `<the
refusal's message>`". The message comes from:

- `refuse_learned_regimen_result` (`estimator.py:9841`) for a learned regimen;
- for the overfit gap, the estimator's preflight on the switched configuration. An example is
  the cross-fitted refit of an in-sample continuous-outcome fit with no `q_bounds`
  (`_refuse_unbounded_cross_fitted_scale`, `estimator.py:10515`, reached at `:7881`).

This is Part B's R-B9 pattern. The code step finds the longitudinal preflight hook that refuses
without fitting, or adds one.

**R-C7. Weight readings on an IPSI fit** (an omission, not a raise; rewritten for m4 and S2):
"No weight reading: the incremental tilt's node factor is at most max(delta, 1/delta) by
construction (Kennedy 2019), and g_bounds bounds the cumulative product of the remaining factors,
censoring included, so the weight has every moment."

**R-C8. The history test on `SurvivalCTMLE`** (an omission): "No history test: the collaborative
fit's treatment and censoring models are main-term candidates the estimator selects and fits
itself, so they are parts of the estimator, not learners you chose."

**R-C9. Withdrawn in rev C2** (Q4, m7). The ladder runs on `SurvivalCTMLE` against the plug-in
spread, with `_plugin_reference_clause`'s text, exactly as the scalar subset does. It makes no
separation claim, and the docs say the study did not measure it. The number stays retired.

**R-C10. Density checks requested on a fit with no continuous node.** This is Part B's R-B8
text, with "node" for "treatment".

**R-C11. IPSI at `delta = 1`** (S2, new). On an IPSI fit whose every reported tilt has
`delta = 1`, or when `estimand=` names a parameter at `delta = 1`:

- **Drift, the overfit gap, the swaps and the ladder are refused** (`IMPLEMENTATION_GAP` is
  wrong here; the reason is `INVALID_DECLARATION`, since the request is well-posed but empty).
  Text: "Refused: the incremental estimate at delta = 1 is the sample mean of the outcome, and
  its influence function reads no nuisance (Kennedy 2019, Theorem 2), so no refit can move it."
- **Calibration and the history test run**, and each carries the line: "These readings describe
  the fitted nuisances; at delta = 1 they have no bearing on the estimate."
- The default `estimand` of `learners()` on an IPSI fit is the first reported parameter with
  `delta != 1`, and the reading names it. A contrast of a tilt against the natural course reads
  the tilt's nuisances.

Part B's per-node refusals also apply, with "node `t`" in their text:

- R-B3, in-sample density;
- R-B4, classifier route, coverage;
- R-B5, no policy, balance;
- R-B6, few clusters;
- R-B7, weighted coverage;
- R-B10, atoms.

Unchanged: the `API_REDIRECTION` of the three non-TMLE longitudinal methods and of the SNMM, and
the Part D gaps.

### 1.4 Out of scope, and where it goes

- **A longitudinal reassignment plasmode** (Q2, decided). It becomes a later part, C2, after A3's
  study registers. It needs first-order theory over nodes, a frozen-error term and a separating
  pilot. For IPSI, its truth would have to come from the generated law's own treatment models,
  because the estimand depends on `pi` (`sources-C.md` sec. 4).
- **Inverse-weight calibration and the cumulative-product identity** belong to X132 Part B. Q1
  (Eric) settles where the per-node unweighted moment lives. Rev C2 drafts the X132 scope note on
  the recommended answer: X132 Part B reuses Part C's history basis and family for its per-node
  tested balance, which is the inverse-weighted form of the same moments under the same null, so
  that two families do not test one null. The note is added to `rows/X132/scope.md` in this
  commit, marked pending Eric.
- `continuous_survival` and `continuous_longitudinal` are Part D.
- A unit-thinned joint learner (R-C3).
- **A residual-orthogonality test of the sequential regressions.** A continuous generated target
  has no exact null, so this is a follow-up row, not a Part C item.
- **A longitudinal positivity bootstrap** (PPGWvdL sec. 4.1). Its authors say the longitudinal
  case needs further work (sec. 7).
- Any cut-off that turns a check into "adequate", and any recalibration.

## 2. Theory and design

None of these tools is an estimator. No influence curve changes, and the linear-remainder check
has nothing to add. Each check states its null, what a flag means, and what it cannot show.

### 2.1 Where nuisance errors enter each estimate (S1, S2, S4)

The three estimators have three different remainders. Each check's reading names the one for
its fit (`sources-C.md`, closing table).

- **LTMLE (static or dynamic regime; LSvdLC Lemma 1, eq. (1)-(3), p. 12).** The top-level
  remainder is

  `sum_s E[ prod_{r < s} (A_r / pihat_r) (1 - pi_s / pihat_s) (Qhat_s - Q_s) ]`.

  - At each node it is node `s`'s treatment error times the **total** error of node `s`'s
    outcome regression, weighted by the product of the *estimated* earlier weights.
  - The total error `Qhat_s - Q_s` carries every later node's error through the targets.
  - Earlier nodes enter a term only through their estimated weights, not their errors.
  - So a late regression error propagates into every earlier node's total error, and the
    earlier estimated weights amplify each term.
  - DWHS Lemma 1 (p. 851) gives the same decomposition for MTPs, and Theorem 3 (p. 853) asks for
    the product rate and for `r_t` and `rhat_t` bounded by one constant. For a static regime,
    that is positivity of the true and the estimated mechanism.
  - Per LSvdLC p. 11, LTMLE is doubly robust for `Q_0` but not sequentially doubly robust.
- **SDR (DWHS Lemma 3 and Theorem 4, p. 854).** The rate condition is
  `sum_t ||rhat_t - r_t|| ||mcheck_t - mcheck^dagger_t|| = o_P(n^-1/2)`, with the bounded-ratio
  condition repeated. The outcome factor is the node regression's **own** error against the
  conditional expectation of the estimated pseudo-outcome, not the total error.
- **IPSI (K19 Theorem 3, assumption 4, p. 13; Lemmas 5 and 6, appendix pp. 7-10).**
  - The rate condition includes `||pihat_s - pi_s|| ||pihat_t - pi_t|| = o_P(n^-1/2)` for
    `s <= t`, so each propensity must converge faster than `n^-1/4`.
  - Lemma 6 shows a squared propensity term with factor `delta(delta - 1)`.
  - A propensity error alone therefore biases the estimate at second order, even with every
    outcome regression exact, and IPSI has no outcome-side protection against it.
  - IPSI is outside DWHS Theorems 2 to 4, because its policy depends on `P` (DWHS p. 850).
  - **[derivation] At `delta = 1`**, `W_t = 1` and `V_t = 0` in K19 Theorem 2, so the
    uncentred influence function is `Y` for any nuisance fit and the remainder is exactly zero
    (R-C11).

**What follows for the tools.**

1. A check of one nuisance can show a problem in that nuisance. It cannot show that the estimate
   is biased, because each term is a product, except IPSI's squared propensity term. On IPSI,
   the history test reads the nuisance whose own rate assumption 4 constrains, and the reading
   says so.
2. A node-level reading is reported per node because the terms are per node, and because late
   regression errors and large earlier weights both concentrate at particular nodes.
3. The refit checks (drift, the gap, the swaps, the ladder) read the whole sum's response.
4. Nothing here can show that a product is small, and no check says so.

### 2.2 Share refits on a longitudinal fit: unit thinning across nodes

Part A's drift wraps each role learner in `_TrainingShare` through `_shared_estimator`
(`_learner_assessment.py:425-474`). Every role gets the same seed, so the keys are shared.

1. **Roles.** The share wraps `outcome_learner`, `treatment_learner`, `censoring_learner` and
   `competing_learner`, plus `pseudo_learner` under the rule below.
   - **`pseudo_learner` (M3).** Wrap it only when the estimator will fit a pseudo regression.
     A set `pseudo_learner` is wrapped as it is. An unset one is wrapped only where the
     estimator's own predicate says a pseudo regression is fitted, the one `refuse_hazard_design`
     reads (`hazard.py:5028-5075`, H6). In that case the fallback is resolved and wrapped. On a
     hazard fit without covariates measured after baseline it stays unset, because the estimator
     refuses an explicit one there, and the wrapped outcome learner serves.
   - An unset `competing_learner` uses the censoring learner, which is wrapped already.
2. **One kept set of units [derivation].** Every learner fit in the engine passes `units`, the
   panel unit of each training record, to `fit_learner` (the keyword Part B added). The sites
   are:
   - per-node fits on at-risk rows (`sequential.py:1919-1940`, `:3755-3770`);
   - pooled-over-node mechanism fits (`:1903-1915`);
   - long-format hazard fits (`pooled_hazards.py:272`; `hazard.py:1503`, `:1732`;
     `hazard_backward.py:861`);
   - the classifier ratio and the joint density, through Part B's code;
   - `SurvivalDRTMLE`'s and `SurvivalCTMLE`'s in-house fits are estimator parts and are not
     shrunk.

   `_TrainingShare` applies Part B's Bernoulli unit thinning, `K = {u : keys[u] < share}`. Every
   node's fit, in every role and fold, trains on `K` intersected with its own rows. `groups`
   (clusters) still come first.
   - **Why one global set.** Drift's definition is that the nuisances lose a share `1 - f` of
     their training *units*. Part A's per-fit stratified draw would keep a different half of
     the units at each node. On a pooled or long-format fit it would keep partial units, which is
     Part B's F1 defect. With one `K`, a node-`t` regression and the node-`t+1` regression that
     composed its target train on the same units, as on the full fit.
   - Part B's padding rule applies per fit and is counted in the reading. Late nodes and
     event-sparse censoring fits make padding likelier than on a point fit.
   - Point fits pass no `units`, so Parts A and B are unchanged.
3. **What the refits read.** Each refit reuses the fit's folds, seeds and `random_state`.
   `Delta(f) = E[psi_hat(f) | data] - psi_hat(1)` is, to first order, the change of the vanishing
   part of 2.1's remainder when every role learner loses a share of its units. It is blind to a
   nuisance that converges to the wrong function. It is a reading with no flag.

**Movement entries.** Each is the RMS change from the fit, on the rows where it is defined:

- each node's `log g_hat_t` at the observed treatment;
- the log retention and the competing factor;
- each regimen's node regressions (`initial` on `trained_on`);
- `log r_hat_t` at continuous nodes;
- **the log cumulative weight per regimen at its last node, read before the bound** (m6:
  `Mechanism.cumulative_with_unbounded`; `SequentialStep.clever` is after `g_bounds`, which binds
  on LC). The reading names `g_bounds` and the share of followers it bounds.

**The two collaborative and drift-corrected variants.** On `SurvivalCTMLE` and `SurvivalDRTMLE`,
the share applies to the user learners. The in-house selection or kernel regressions rerun on all
rows, so drift includes their response, and the reading says so. On `SurvivalCTMLE` the readings
are in units of `plugin_std_error`, and say so (Q4).

**Cost.** Measured at `n = 1000` on law E, on one core at `T = 2` (section 8):

| fit | seconds per fit |
| --- | --- |
| GLM `LTMLE` | 0.45 |
| `LTMLE` with Part B's small Super Learner | 2.4 |
| default Super Learner in every slot | 95 |
| GLM `SDR` | 0.06 |
| `SDR` with the small Super Learner | 2.3 |

At 80 drift refits, a default-library fit takes about 2.1 h. `plan_only=True` prints every count,
and `methods-learners.md` says to run it first.

### 2.3 Calibration per node (S1, M1, m1)

**Unchanged:**

- the tested binary reports of treatment, censoring, competing, hazard and a binary end outcome,
  with fold intercepts and the cluster sandwich;
- the Bonferroni family over every tested report;
- the reversed-slope finding.

**New: a tested slope on every sequential regression.** Every out-of-fold `outcome` and
`pseudo_outcome` row gets `_continuous_report(..., folds=, cluster=)`, against `regression_target`
on cross-fitted fits.

- **[derivation] The pairing, and its carry-over (m1).** Row `i` of fold `j` holds two values:
  `Q_hat_t^{(j)}(H_{t,i})` and `Z_t^{(j)}(O_i)`. The target is composed from fold `j`'s
  later-node regression `Q_hat_{t+1}^{(j)}`. Neither was fitted on row `i`, so the score pairs
  out-of-sample values.
  - **The training rows differ.** On fold `j`'s training rows, `Z^{(j)}` is
    `Q_hat_{t+1}^{(j)}` evaluated on the rows it was fitted to
    (`_untargeted_recursion_in_fold`, `sequential.py:5620-5680`). `Q_hat_t^{(j)}` therefore
    regresses *in-sample* values of the later-node fit, and is scored against out-of-sample
    values.
  - **So a flag can come from a later node.** When `Q_hat_{t+1}` interpolates its training rows
    (extra trees, 1-NN), a node-`t` slope can flag with a correct node-`t` learner, because node
    `t + 1` overfits. The reading says so: "a slope flag at node `t` can come from overfitting at
    a later node; read the later nodes' slopes first."
- **What it reads differs by estimator (S1), with different labels and `measured` texts.**
  - **LTMLE: `regression step[t]`.** "The calibration slope of node `t`'s regression against
    its own fold's composed target: one regression step. The error that enters the remainder
    at node `t` is the node's total error, which also carries every later node's error through
    the target (Luedtke et al., Lemma 1); this slope does not read that total."
  - **SDR: `regression[t]`.** "The calibration slope of node `t`'s regression against its
    estimated pseudo-outcome: the regression's own error, the outcome factor of the rate
    condition (Díaz et al. 2023, Lemma 3 and Theorem 4)." IPSI's node regressions get the SDR
    wording, with K19 as the citation.
- **What the slope sees.** It reads the scale of the predictions: an overfit learner reads below
  1, an over-smoothed one above 1. Missed structure is invisible (`cannot_show`, unchanged).
- **[derivation] Cross-fitting makes it conservative (M1).** For a cross-fitted parametric
  regression, the training score equations of the other folds make the stitched residuals
  nearly orthogonal to the model's own regressors. The out-of-fold slope is then attenuated
  (mean 0.944 at 155 rows) and its sandwich SE too wide. Review C1's probe (`slope.py`, a correct
  linear model, `p = 6`, 5 folds) measured an empirical SD of 0.028 against a sandwich SE of
  0.085 at 155 rows, with `|z| > 1.96` in 0.0005. So a correct parametric recursion reads far
  below nominal size. That is stated in the reading and in `validation-methods.md`, and the level
  that carries evidence is an adaptive pipeline's (5.3, G4a).
- **SDR's and IPSI's transform targets** can leave `[0, 1]`. They are tested only if the pilot
  holds their level (G4s, declared before the pilot is read). Otherwise they keep the untested
  `regression_slope`, and the reading says why.

**New: one-vs-rest slopes at a categorical node.** Each level gets a `_binary_report` on the rows
at risk. This is Part B's `_cell_reports` carried per node.

**The family.** The calibration family is Bonferroni over *all* tested reports of the fit
(m10): mechanisms, levels and regression slopes. The reading prints the family size, and the
release notes say that `nuisance_models()` findings on longitudinal fits change.

### 2.4 The history test of a binary or categorical node mechanism [derivation]

**The gap it fills.** A longitudinal propensity is often fitted on a reduction of the history: the
current covariates only, a Markov lag, or a learner whose screen drops a time-varying confounder.
Such a `g_hat_t` equals `P(A_t = 1 | R(H_t))`. It is calibrated in the large, and its slope is
about 1. In the probe (law E, `n = 1000`, node 2, propensity without `L2`) the slope test flagged
it in 0 of 200 data sets. This is L11 Thm. 1's case for a Bernoulli forecast.

**Statistic.** At node `t`, on the rows at risk:

- the label is `A_i`, or `1{A_i = k}` per non-reference level, or the retention indicator;
- the out-of-fold residual is `e_i = A_i - g_hat_t(H_{t,i})`;
- `B(H_t)` is Part B's fixed coverage basis (intercept; a cubic B-spline with 4 interior degrees
  of freedom per continuous column; centred indicators), with its fallbacks above `n / 20`
  columns, built on **the node's history window** (below);
- the statistic is `S_t = (1/n_t) sum_i (P_B e)_i^2`, summed over levels at a categorical node.

**History window (m2).** The window depends on the data's declaration:

- **Default:** the window the data declare. On data with `markov_order` this is the declared
  window (`LongitudinalData.markov_order`, `data.py:587-590`, `:1398-1440`), and otherwise the
  full history (every baseline covariate, earlier treatment and time-varying covariate, and the
  node's own covariates).
  - Reason: `markov_order` is a declared model restriction that the estimator relies on. The
    test then reads the learner *given* the restriction, and the reading says: "Under the
    declared markov_order this test reads your learner given that restriction; it does not test
    the restriction."
- **`history_basis="full"`** reads the full history even under `markov_order`. The reading then
  says that a flag may mean the declared restriction fails.
- **A callable `history_basis`** (`H -> B(H)`, fixed before the residuals are seen) replaces the
  basis.

**Null and p-value (M2).**

- Draw `M` label vectors `A*_i ~ Bernoulli(g_hat_t,i)` (or `Categorical`) independently, and
  recompute `S*` with the same `P_B` and `g_hat`.
- The p-value is Part B's tie-broken `(1 + #{S* > S} + V #{S* = S}) / (M + 1)`.
- `M + 1 = max(200, ceil(20 k / 0.05))` for a family of `k` node models. The smallest adjusted
  p-value is then at most `0.05 / 20`, so the family can flag at any `k`. That gives
  `M + 1 = 2400` at `k = 6` (law LC).
- The redraws are one projection each. `P_B` is applied to an `n_t x M` block, in chunks of 256
  draws to bound memory.
- `plan_only` prints `M` and the projections per node (n3).
- The same rule sets `M` for the per-node coverage family of 2.5.

**What the null means [derivation] (M1).**

- **When it is exact.** If `g_hat_t` is the true node mechanism and is fixed apart from the
  labels, `S` and the `S*` are exchangeable, and the test at 5% has level exactly 0.05.
- **Cross-fitted parametric mechanisms read conservatively.** The other folds' training score
  equations make the stitched residuals nearly orthogonal to the model's own regressors, so the
  observed `S` loses about `dim(model)` of its `dim(B)` chi-square components while the redraws
  keep all of them. Review C1 (`hist.py`, law E node 2, 11 basis columns) measured a mean
  `nS / nS*` of 0.50 for the correct out-of-fold logistic against 0.99 for the oracle. A correct
  GLM mechanism is therefore flagged far less than 5% of the time, and it loses power in the
  directions its model spans.
- **Adaptive mechanisms do the opposite.** A slower-rate learner's estimation error adds to `S`,
  so its flag rate rises with `n`. At large `n` almost any learned mechanism is flagged.
- **What a flag says.** The node's mechanism is miscalibrated given the history window by more
  than this `n` can hide. The study measures an adaptive mechanism's false-flag rate (P-gSL,
  5.3), and the docs quote it.

**Why the history, not the learner's inputs.** A residual regression on the learner's own inputs
inherits the reduction's blindness: the probe read 1 of 200 that way against 200 of 200 with
`L2`. The basis is additive, so a mechanism that misses only an interaction is visible only
through its additive shadow, and the reading says so.

**Why unweighted.** The null needs no positivity, so it stays exact near 0 and 1. X132 Part B's
inverse-weighted moments, `(A - pi_hat) h(H) / pi_hat`, test the same null with weight on small
scores. The draft X132 note (1.4) has X132 reuse this basis and family rather than open a second
family.

**On IPSI.** The reading adds: "On an incremental fit the propensity's own error enters the
remainder squared and through products across nodes (Kennedy 2019, Theorem 3, assumption 4), so
this test reads the nuisance whose rate that assumption constrains." At `delta = 1` the reading
adds R-C11's line instead.

**Family.** Bonferroni over the tested node models. A categorical node counts once, with its
levels summed. `flagged` is `True` when any adjusted p-value is at most 0.05. The reading names
the flagged nodes and prints each node's `S`, adjusted p-value and regressor set. Known, held,
uncensored-node and constant-target nodes are skipped with their omission text.

**Clusters and weights (n4).**

- On a clustered fit, one row per cluster is chosen uniformly within the cluster, from the
  check's seed stream (Part B's rule).
- Part B's 100-cluster floor applies.
- Weighted fits are refused (R-C5).

**`cannot_show`:** "A mechanism can pass and still be wrong in a direction this basis cannot see,
such as an interaction of history columns. A cross-fitted parametric mechanism reads
conservatively here and cannot be flagged in the directions its own model spans. A learned
mechanism never meets the null exactly: at a large n almost any learned mechanism is flagged, and
at a small n a poor one may pass. A flag says the node's mechanism is miscalibrated given the
history by more than this n can hide. Whether that moves the estimate depends on the regressions
as well, except for an incremental fit's squared propensity term; drift and the swaps read the
estimate's response."

**Alternative: the randomized PIT of a Bernoulli forecast (CGH) fed to `coverage_test`.** The
pilot (5.4) runs it on the same fits. The residual statistic is kept unless the PIT form has at
least its power.

### 2.5 Continuous and mixed nodes

Part B's two checks apply per node, on the rows at risk:

- **Coverage test** on `Mechanism.densities[(t, column)]`, with Part B's PIT, basis, null and tie
  break.
  - The regressors are 2.4's history window. At a mixed node they also include the components
    the chain rule conditions on.
  - `M` follows 2.4's family rule (M2).
  - R-B3, R-B4, R-B6, R-B7 and R-B10 apply per node.
- **Balance identity per node [derivation].** With `r_t = g_t^d / g_t` (DWHS p. 850), the change
  of variables of `plan-B.md` 2.3 holds given `H_t`. The rows at risk at `t` are selected by
  `H_t`-measurable events. So
  `E[1{at risk} (r_t h(A_t, H_t) - h(d_t(A_t, H_t), H_t))] = 0`.
  - The moments read `policy_numerators[plan][t]` and `d_t` on the observed history.
  - The default `h` is Part B's bounded set on `(A_t, H_t)`.
  - The rule is Part B's Bonferroni-`t` over every moment of every node.
  - Part B's reduced-ratio blind spot carries.
- **The cumulative product `C_{t,s}`'s identity is X132 Part B's.** A fit with `ratio_trim=` is
  read on its untrimmed ratios, and the reading names the trim.

### 2.6 Cumulative weights and positivity (readings only; S1, S5, m5)

Sequential positivity is a property of the law and the regimen, required of a product over nodes
(PPGWvdL sec. 7). A learner can make the weights more extreme, but no learner check can show that
the law satisfies positivity. Part C adds readings and no flag. PPGWvdL and J16 are context: they
say what to inspect and tabulate, and Part C claims no threshold from either.

1. **The stagewise report is named.** `learners()` prints, per regimen, the node with the
   smallest effective sample size and the largest share truncated by `g_bounds`, with a pointer
   to the stagewise diagnostics (`LongitudinalDiagnostics`). The line says that truncation bias
   is the estimator setting's and that no learner check reads it.
2. **Drift moves the unbounded log cumulative weight** (2.2).
3. **On MTP and SDR fits, Part B's Hill reading** per node ratio `r_hat_t`, and on the cumulative
   ratio `C_hat_{0,t} = prod_{u <= t} r_hat_u` over the followers at risk. It is reworded as a
   measured reading (m5), because a product of ratios with every moment finite reads a low tail
   index more often as `T` grows. On the true `Shift(0.5)` cumulative ratio, review C1 measured
   rates of 0.000, 0.005 and 0.136 at 1, 2 and 3 nodes (`hill.py`, 4,000 data sets at
   `n = 1000`). The text is:

   > "The cumulative ratio's estimated tail index at node `t` is `<a>`. The fit's interval
   > assumes ratios bounded by one constant (Díaz et al. 2023, Theorem 3 for the TMLE,
   > Theorem 4 for SDR). A low estimate says the largest cumulative ratios dominate; at this
   > panel length, a product of ratios with every moment finite reads below 2.5 at the rate
   > the documentation gives."

   - Per-node readings keep Part B's text, with the theorem named by estimator.
   - No reading claims an infinite moment.
   - It is not computed on a static-regime fit, whose weights are bounded by `g_bounds`, or on
     IPSI (R-C7).
   - The design test recomputes the true-ratio rates at `T = 1, 2, 3`. C3 prints the fitted
     rates.

### 2.7 The subsample ladder on a longitudinal fit

`refute(..., tests=("subset",), subset_fraction=(...))` draws whole units, or clusters, keeps
their fold labels, and uses the reference `SE sqrt((n/m - 1) n/(n - 1))`.

- Part C lifts the tuple refusal, so the ladder runs with Part A's rungs.
- It refuses R-C2, and R-C11 at `delta = 1`.
- On `SurvivalCTMLE` it reads against the plug-in spread with the scalar subset's clause (Q4),
  with no separation claim.
- It stays a reading. The study measures what a rejection means through Part B's separation rule
  (5.3, C4). The docs' ladder sentence says the valid pipeline has an adaptive outcome regression
  "with a GLM mechanism" (Q3).

### 2.8 Overfit gap and swaps

- **Overfit gap.** One refit with the other evaluation: `n_folds = 1` for a cross-fitted fit, and
  for an in-sample one `resolve_n_folds(5, n)` with the cluster cap. R-C6 covers the estimator's
  refusals. The risk ratios read the per-node losses, with the five largest in the reading and
  all of them in the full detail.
- **Swaps.** `alternatives=` takes `outcome`, `pseudo`, `treatment`, `censoring` and `competing`,
  and defaults to Part A's `GLM()` per role.
  - Where the fit leaves `pseudo_learner` unset and the estimator fits a pseudo regression, a
    swapped outcome learner also serves as the pseudo learner, as the estimator's fallback does,
    and the reading says so.
  - Where the estimator fits none (2.2, M3), a `pseudo` alternative is refused with the
    estimator's text.
  - Three seeds per set, plus the baseline.

### 2.9 The summary call

`result.diagnostics.learners(checks=None, *, estimand=None, alternatives=None, random_state=None,
plan_only=False, density_points=None, coverage_basis=None, balance_functions=None,
history_basis=None)`.

- `ALL_CHECKS` gains `"history"`. `checks=None` adds it on every longitudinal fit with an
  estimated binary or categorical node mechanism, and adds the dose checks at continuous nodes.
  None of these refits.
- Each check keeps its own 5% family, and the report says so.
- `plan_only=True` prints the refit counts and the history and coverage redraw counts.
- `plot()` adds per-node history p-values and the per-node PIT panels.
- `_SEED_ORDER` appends `"history"` after the dose checks, so Part A's and Part B's seeds are
  unchanged.

## 3. Code

| file | change |
| --- | --- |
| `validation/_learner_refusals.py` | drop `"longitudinal"` from `_LATER_PARTS`; R-C2, R-C3, R-C4 and R-C11, resolved from the fit (R-C3 and R-C4 are `tmle` or `riesz_tmle` under `config.estimator`, and R-C11 reads the tilts) |
| `longitudinal/sequential.py`, `pooled_hazards.py`, `hazard.py`, `hazard_backward.py`, `_prefix.py`, `sdr.py`, `ipsi.py` | pass `units` beside `groups` at every learner fit |
| `longitudinal/estimator.py` | expose the pseudo-regression predicate `refuse_hazard_design` reads (M3); a refusal-only preflight for the switched configuration (R-C6) if none exists |
| `validation/_learner_assessment.py` | longitudinal role table and the `_shared_estimator` branch (the pseudo rule); `_predictions` entries (the unbounded cumulative weight); the overfit-gap switch with R-C6 and the cluster cap; swap roles; the `history` check; per-node dispatch of `density` and `ratio_balance`; the weight-reading lines; the IPSI estimand default and R-C11 lines |
| `validation/_density_checks.py` | `history_test` (residual statistic, Bernoulli and categorical redraws in chunks, tie break, one row per cluster, `M` by family size); the window-aware regressor builder; per-node at-risk balance moments; the cumulative-ratio Hill reading; `M` by family size for coverage |
| `validation/longitudinal.py` | `folds=` and `cluster=` on sequential-regression rows, with the LTMLE and SDR names; one-vs-rest reports; an accessor for each node's history design (full and window) |
| `validation/refute.py` | the tuple `subset_fraction` on longitudinal fits; `SurvivalCTMLE` through `_plugin_reference_clause` |
| `assessment.py`, `_summary/vocabulary.py` | `history_basis`; labels `history`, `regression step[t]` (LTMLE), `regression[t]` (SDR, IPSI) |
| `tests/docs_map.py`, `tests/tiers.py`, `tests/ci-budget.json` | the design test and study modules; the capability sweep keeps `learners: {"checks": ("calibration",)}` |

## 4. Tests (fast tier; each term that can vanish at the truth has a nonzero witness or a mutation control)

**T1. Refusals.**

- `learners()`, the capability row and the tuple ladder run on `LTMLE` (each variant), `SDR`,
  `IPSI`, and `SurvivalCTMLE`. The `SurvivalCTMLE` ladder carries the plug-in clause.
- R-C2 to R-C8, R-C10 and R-C11 report their exact text, and `planned_refits` raises R-C2.
- **R-C11.**
  - An IPSI fit with only `delta = 1`: the refit checks are refused, and the mechanism readings
    carry the no-bearing line.
  - A fit with `delta = 2` and `1`: the default estimand is the `delta = 2` parameter.
    `estimand=` at `delta = 1` refuses.
  - Nonzero witness: drift's `Delta` at `delta = 1`, computed by bypassing the refusal, is
    exactly 0 to `1e-12`; at `delta = 2` it is nonzero.

**T2. Share-1 exactness.** Every estimate and SE is reproduced to `1e-12` on:

- `LTMLE` end of study, both survival models, **a hazard design with no covariate after baseline
  (M3)**, competing, eliminated causes, repeated outcomes, MSM;
- categorical nodes, continuous nodes on both routes, mixed nodes;
- clustered, weighted, known-mechanism, held and `markov_order` designs;
- `SDR`, `IPSI`, `SurvivalCTMLE`, `SurvivalDRTMLE`, analytic `RieszLTMLE`.

Mutations:

- wrapping a resolved pseudo fallback on the no-covariate hazard design raises the estimator's
  H6 refusal;
- an unwrapped explicit `pseudo_learner` fails T3.

**T3. Unit thinning across nodes.** At share 0.5, every learner fit trains on `K` intersected
with its rows, including the pooled mechanism, a long-format hazard fit and a continuous density.

- Mutations: Part A's per-fit draw fails cross-node consistency, and record thinning keeps
  partial units.
- Padding: a late node with 3 followers.
- Point fits keep Part B's `_rows` digests.

**T4. Regression-step slopes.**

- (a) The slope reads `regression_target`. Witness: where the fluctuation's `epsilon` is nonzero,
  reading `pseudo_outcome` instead differs by more than `1e-3`.
- (b) On an exactly linear recursion at `n = 4000`, an **in-sample-free oracle** (the true
  regression, fixed apart from the data) gives slopes within 4 SE of 1 over 20 seeds. Mutation:
  predictions scaled by 1.5 give `1/1.5`.
- (c) On the same law, the cross-fitted correct GLM reads an SE at least twice its empirical SD
  over 200 seeds. This pins M1's conservative direction, so a change that removed it would fail.
- (d) The label and `measured` text are `regression step[t]` on `LTMLE` and `regression[t]` on
  `SDR` and `IPSI`.
- (e) Carry-over witness: with a 1-NN learner at the last node only, the node-1 slope moves away
  from 1 while the node-1 learner is the correct GLM.
- (f) In-sample fits test nothing, and the family size equals the tested count.
- (g) One-vs-rest slopes at a categorical node: a level scaled toward uniform is flagged.

**T5. History test.**

- (a) Level with a *fixed* known `g`: 2,000 seeds, with the 5% count in `[76, 126]`, for
  Bernoulli labels, three levels, and an indicator-only basis.
- (b) The p-value is discrete uniform on `{k/(M+1)}`.
- (c) **The reduction blind spot**, through `learners()` on LC: P-gdrop is flagged in at least
  0.9 of 60 seeds. The own-input basis and the intercept-only basis (mutations) are flagged at
  most at the 99% upper bound for 5%.
- (d) Mutation: redrawing from the marginal rate moves the level out of range.
- (e) **Cross-fitting conservativeness (M1):** a cross-fitted correct logistic gives a mean
  `nS / nS*` below 0.8 over 100 seeds, against 0.9 to 1.1 for the oracle.
- (f) **A 20-node family can flag (M2).** A synthetic 20-node fit with one grossly wrong node
  flags it. With `M + 1 = 200` (mutation) it cannot.
- (g) **`markov_order` (m2).** Data with `markov_order=1` and a lag-2 dependence in the true
  mechanism: the default window does not flag a learner that is correct given the window; with
  `history_basis="full"` the same fit is flagged in at least 0.9 of 60 seeds.
- (h) Censoring and competing nodes; skipped-node omissions; the seeded one-row rule and the
  100-cluster floor.

**T6. Continuous nodes.**

- (a) The coverage regressors include earlier doses and covariates.
- (b) Balance on an exact two-node Gaussian law:
  - mutation: all rows instead of the at-risk rows gives `|z| > 20`;
  - mutation: `h(A, H)` on the right side gives `|z| > 20` at shift 0.5 and changes nothing at 0.
- (c) The cumulative-ratio Hill reading, at `n = 1000` and `T = 2`:
  - `Scale(1.5)` at both nodes: at least 150 of 200;
  - the shift: **at most 5 of 200** (m5; the design test also computes the declared seeds'
    value).
- (d) R-B10 per mixed node.
- (e) The coverage family's `M` follows the family size.

**T7. Overfit gap.**

- An in-sample continuous-outcome fit without `q_bounds` reports R-C6 and refits nothing.
  Mutation: it reads `failed`.
- A 3-cluster in-sample fit asks for 3 folds.

**T8. Drift movement.** Every new entry is exactly 0 at share 1 and nonzero at 0.5. Witness for
m6: on LC, the unbounded cumulative weight's movement is nonzero on a seed where the bounded one
reads 0.

**T9. Swaps.**

- The pseudo fallback follows a swapped outcome learner where a pseudo regression is fitted.
- A `pseudo` alternative on the no-covariate hazard design is refused with the estimator's text.
- An explicit `pseudo` alternative overrides the fallback.

**T10. Ladder.**

- It runs on `LTMLE`, `SDR`, `IPSI` and `SurvivalCTMLE` (with the plug-in clause), and over
  clusters.
- An SE scaled by 0.8 moves `rho` by exactly 1.25.

**T11. Plot, summary and docs runtime.**

- The panels draw.
- `summary()` carries each check's `cannot_show`.
- The user-guide example (`LTMLE`, GLM, `T = 3`, `n = 500`) runs with
  `checks=("calibration", "history")`.

## 5. Study: `learner-assessment-longitudinal`

This is a Python study on Part B's pattern (`tests/studies/learner_assessment_dose*.py`): a
properties module, a rules module and a design test.

- It validates the tools, not the learners.
- It is `reporting`, with gated rules read by the properties module.
- Failures are not accountable (`FAILURE_BOUND = 0`) on the property phase. The primary phase
  carries the record's bound.

The A3 and B lessons are built in:

- the pilot comes first, with stop rules (5.4);
- every gate's probability is computed at a declared per-sample rate, with a pessimistic column,
  and the family is at least 0.95;
- **every printed reading has a declared properties column, and the design test asserts each
  one (m11)**;
- the runner is crash-safe and sharded (5.6);
- scope rows are capped at the laws, `n` and `T` studied;
- every control can show its failure.

### 5.1 Laws

**LC** (end of study, `T = 3`, binary treatment, monotone censoring). It is linear-Gaussian, so
the static-regime truths are exact.

- `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(0.5)`.
- For `t = 1, 2, 3`, with `L_0 = 0` and `A_0 = 0`:
  - `L_t = 0.4 L_{t-1} + 0.5 A_{t-1} + 0.3 W1 + N(0, 1)`;
  - `logit P(A_t = 1 | H_t) = -0.3 + 0.6 L_t + 0.4 L_{t-1} + 0.8 A_{t-1} - 0.3 W2`;
  - retention after node `t`: `logit P(C_t = 1 | H_t, A_t) = 2.5 - 0.4 L_t + 0.3 A_t`.
- `Y = 0.5 W1 + 0.4 W2 + sum_t (0.4 L_t + 0.5 A_t) + N(0, 1)`, with `q_bounds = (-12, 12)`,
  checked on every draw. Review C1 found `P(|Y| > 12) = 0` in `2e6` draws, with SD 2.03.

**LC targets.**

- **Static.** `E[Y^always] =` **2.18**, `E[Y^never] =` **0.20**, contrast **1.98**. Review C1's
  Monte Carlo gave 2.1815 and 0.2008.
- **IPSI (m3).** Odds ×2 against the natural course, with no censoring. The truth is a **declared
  Monte Carlo** under the true law: stream `ipsi_truth`, `10^7` draws of the full trajectory with
  `A_t ~ Bernoulli(q_t)`, `q_t = 2 pi_t / (2 pi_t + 1 - pi_t)`. The Monte Carlo SE must be below
  0.01 of the estimate's SD at `n = 1000`, and the design test asserts it from the declared draws.
  The truth's variance enters the readings as the refuter plasmode's Monte Carlo truth does. The
  natural-course value `E[Y]` comes from the same draws. The design test recomputes both. (Review
  C1 recorded about 213 censored units by the end, so the law's censoring is not part of the IPSI
  truth: the target intervenes on it.)

**LC specification and positivity.** Every static-regime sequential regression is linear in the
history, so a GLM recursion is correctly specified, and the treatment and retention GLMs on the
full history are correct. Review C1 found 155 `always` followers at node 3 (minimum 122) and 201
`never` (minimum 168). The smallest cumulative `g` is about `1e-4`, so `g_bounds` binds, which is
why drift reads the unbounded weight.

**LM** (continuous nodes, `T = 2`, MTP).

- `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(0.5)`;
- `A1 = 0.5 W1 + 0.4 W2 + N(0, 1)`;
- `L2 = 0.4 A1 + 0.3 W1 + N(0, 1)`;
- `A2 = 0.5 L2 + 0.3 A1 - 0.3 W2 + N(0, 1)`;
- `Y = A1 + A2 + 0.5 L2 + 0.5 W1 + N(0, 1)`.

The target is `Shift(0.5, cap=None)` at both nodes, with `psi =` **1.54**: `E[Y] = 0.19` and a
shift effect of 1.35, checked by review C1. **`q_bounds = (-15, 15)`** (n1) is checked on every
draw, and the design test computes `P(|Y| > 15)` at `10^6` draws and asserts it is below `1e-6`.
Each node's log ratio is linear in `a` and the history.

**Scope caps.** Rates are quoted at `n = 1000`, with `T = 3` (binary) and `T = 2` (continuous),
and nowhere else.

### 5.2 Pipelines

All pipelines are declared before the pilot reads results. A failed entry is printed as of
unestablished status, never retuned. The default is cross-fitted with 5 folds. Status comes from
direct simulation (`R = 2000` at `n = 1000`).

| pipeline | law | estimator | outcome and pseudo learner | mechanism | known status |
| --- | --- | --- | --- | --- | --- |
| P-ok | LC | `LTMLE` | GLM, gaussian (correct) | GLM treatment and censoring on the full history (correct) | valid; entry |
| P-ok-SDR | LC | `SDR` | as P-ok | as P-ok | valid; entry |
| P-ok-IPSI | LC | `IPSI`, odds ×2 against the natural course | as P-ok | as P-ok | valid; entry against the declared Monte Carlo truth |
| P-ok-SL | LC | `LTMLE` | Part B's small Super Learner (degree-2 GLM + 40 extra trees, 3 inner folds) | GLM, full history | valid adaptive *outcome* witness, with a GLM mechanism; entry |
| **P-gSL** (M1, new) | LC | `LTMLE` | as P-ok | adaptive treatment and censoring learner: a Super Learner of a degree-2 logistic on the full history and a shallow regularized booster (`HistGradientBoostingClassifier(max_depth=2, learning_rate=0.05, max_iter=200, l2_regularization=1.0)`), 3 inner folds | valid adaptive *mechanism* witness; entry |
| P-gdrop | LC | `LTMLE` | as P-ok | treatment GLM **without `L_t`** at nodes 2 and 3, by a study-code transformer that finds its node from the design's column count. The design test pins the node-2 and node-3 indices and that the **node-1 design is untouched** (n2) | reduced mechanism; estimate consistent through the regressions; status printed |
| P-gdrop-IPSI | LC | `IPSI` | as P-ok | as P-gdrop | printed: IPSI's bias under a reduced propensity |
| P-overfit | LC | `LTMLE` | 1-NN regression, cross-fitted, at every node | as P-ok | slopes below 1; status printed |
| P-overfit-last (m1, new) | LC | `LTMLE` | 1-NN as `outcome_learner` (the last node), GLM as `pseudo_learner` | as P-ok | the carry-over arm; printed |
| P-ins | LC | `LTMLE`, in sample | 50-tree random forest | as P-ok | SE short expected; direct simulation |
| P-slow | LC | `LTMLE` | `k`-NN, `k = round(n^0.3)` | as P-ok | Part A's P-slow entry, `n = 1000` and 4000 |
| P-dok, P-ddrop | LM | `LTMLE`, density route | GLM | Part B's hazard learner on `[H_t, bins]`; P-ddrop drops `L2` at node 2 | density correct up to bins; reduced |
| P-rok, P-rdrop | LM | `LTMLE`, classifier route | GLM | logistic on `[a, H_t]` (`C = 1e4`); P-rdrop drops `L2` at node 2 | ratio correct; reduced |
| oracle | LC, LM | none | | true node mechanisms, densities and ratios, fed to `_density_checks` | exact level (fixed `g`) |

P-gSL's booster follows `guide/studies.md`'s rule that a bare booster is miscalibrated below
10,000 rows: it is shallow and regularized, and it sits inside a Super Learner beside a degree-2
logistic. If its entry fails, it is printed as of unestablished status, and its gate (G3a) is
printed rather than gated.

### 5.3 Cells, rules and their probabilities (`n = 1000`, 200 data sets per pipeline unless stated)

**C1. History test (LC).** P-ok, P-gSL and P-gdrop through
`learners(checks=("history", "calibration"))`, plus 1,000 oracle data sets through
`history_test`. The family is six node models (three treatment, three retention), so
`M + 1 = 2400`.

- **G1 level (m9).** The oracle's *unadjusted* 5% count at one declared node (node 2, treatment)
  lies in `[33, 69]` of 1,000. This is two-sided, with an exact null for a fixed `g`:
  `P = 0.993`. The oracle's family count is printed against its exact family rate, which the
  design test computes from `k` and `M`.
- **G2 separation.** P-gdrop's count has a CP lower bound of at least 0.80 (at least 172 of 200)
  and above P-gSL's upper bound. P-gSL, not P-ok, is the comparison: it is the realistic valid
  mechanism, and P-ok reads conservatively by construction. Probe: 200 of 200 at node 2.
- **G3a, the adaptive false-flag cap (M1, m10).** P-gSL's count is at most `c3`.
  - `c3` is the smallest count with predictive `P(X <= c3) >= 0.995` at 200 data sets, under
    the Jeffreys posterior from the pilot's 40 P-gSL data sets (A3's method).
  - If `c3 > 100`, the gate is printed instead. A cap above half the data sets constrains
    nothing.
  - The cap guards against a change between the pilot and the run. The docs quote P-gSL's
    measured rate as what a valid adaptive mechanism reads.
- **G3, conservative corner (printed, out of the family).** P-ok's count, expected about 0
  (2.4).
- **Controls, gated to fail:**
  - **K1:** the own-input basis on P-gdrop must fail G2 (probe 1 of 200). Probability about 1.
  - **K2:** the intercept-only basis must fail G2 (probe 0 of 200). Probability about 1.
- **Printed:**
  - the calibration slope's flag rate on P-gdrop, the blind spot the docs quote;
  - P-gSL's mechanism-slope rates;
  - per-node `S / S*` distributions for P-ok, P-gSL and the oracle;
  - P-gdrop-IPSI's bias against P-ok-IPSI's;
  - the randomized-PIT alternative's rates (5.4's choice).

**C2. Regression-step slopes (LC).** P-ok's and P-gSL's C1 fits (no new fits), plus P-ok-SL's
C4 fits (the same data sets' base fit), P-ok-SDR, P-overfit and P-overfit-last. The count is of
data sets in which any sequential-regression slope is flagged, under the whole-family Bonferroni
critical value (m10).

- **G4a, the adaptive false-flag cap (M1).** P-ok-SL's count is at most `c4`, by G3a's rule from
  the pilot's 40 data sets.
- **G4s level.** P-ok-SDR's count is at most 19 of 200 (declared rate 0.05: `P = 0.997`; 0.982
  at 0.06). If the pilot reads more than 4 of 40, the transform slopes are withdrawn before the
  declaration and G4s leaves the family (declared now).
- **G4, conservative corner (printed, out of the family).** P-ok's count.
- **G5 separation.** P-overfit against P-ok-SL, as G2.
- **K3, gated to fail (m8).** Each study data set's P-overfit predictions are recalibrated per
  node by a slope fitted on an **independent** LC draw from stream `k3`, with P-overfit fitted on
  it, and the result must fail G5. The rate falls to near level only if the check reads scale.
  Cost: 200 extra fits.
- **Printed:**
  - P-overfit-last's per-node slopes (the carry-over the docs quote);
  - P-ok-SL's per-node slopes;
  - the slope SE against the slope's spread across data sets, per pipeline (M1's conservative
    gap).

**C3. Continuous nodes (LM).** P-dok and P-ddrop with `checks=("density",)`; P-rok and P-rdrop,
plus P-dok's density-route ratios, with `checks=("ratio_balance",)`; 1,000 oracle data sets per
test.

- **G6 coverage level.** The oracle's unadjusted 5% count at node 2 lies in `[33, 69]` (two-sided,
  exact null, `P = 0.993`). The family count is printed (m9's form).
- **G7 coverage separation.** P-ddrop against P-dok, as G2.
- **K4, gated to fail.** Regressors restricted to the density's inputs must fail G7.
- **G8 balance level.** The oracle's family count is at most 69 of 1,000. `P = 0.9965` at 0.05,
  and 0.895 at 0.06.
- **G9 balance separation.** P-rdrop against P-rok.
- **K5, gated to fail.** `H` on the learner's inputs must fail G9.
- **K6, gated to fail.** The right side read at `h(A, H)` must push the oracle count above 69.
- **Printed:**
  - the valid pipelines' flag rates;
  - the Hill reading's rate on every fitted per-node and cumulative ratio, beside the design
    test's true-ratio rates at `T = 1, 2, 3`;
  - the local tests.

**C4. Ladder (LC), 0.7 rung, 120 refits.** P-ins against P-ok-SL (Q3).

- **G10 separation.** Gated only if the pilot's predictive pass probability at 200 each is
  **at least 0.99** (raised from 0.98 so that the family clears 0.95). Otherwise it is printed,
  and the docs say the valid pipeline reads `rho > 1` at its rate. No learner changes after the
  pilot.
- **G10' (exact).** An SE scaled by 0.8 moves `rho` by 1.25. Probability 1.
- **Printed:**
  - rates in both directions;
  - `log rho`;
  - the direct-simulation SE ratio;
  - P-ok-SDR on 100 data sets.

**C5. Drift readings (LC).** P-ok and P-slow, up to 80 refits each. Printed:

- `Delta(1/2)` and `Delta(1/4)`;
- the share beyond `DRIFT_TAU`;
- the padding counts;
- the movement entries, including the unbounded log cumulative weight;
- P-slow's direct simulation at both sizes.

**Primary.** P-ok's `always` against `never` on 1,000 draws of LC, a sanity row.

**Seeds.** Each family has its own labelled stream: pilot, primary, cells, `k3`, `ipsi_truth`,
the direct simulations and the smoke. No stream reuses a probe seed.

**Family pass probability (m10).** The design test recomputes it from the pilot.

| item | at the declared rates | pessimistic (sandwich-based gates at 0.06) | basis |
| --- | --- | --- | --- |
| G1, G6 | 0.993 each | 0.993 each | exact null, two-sided at one node |
| G8 | 0.9965 | 0.895 | Bonferroni-`t` balance; Part B measured 0.0415 on its law |
| G4s | 0.997 | 0.982 | sandwich slope on transforms |
| G3a, G4a | 0.995 each | 0.995 each | Jeffreys predictive by construction |
| G2, G5, G7, G9 | about 1.00 each | about 1.00 | probes, Part B, the pilot |
| G10 | at least 0.99, else printed | same | pilot |
| G10', K1 to K6 | 1, about 1 | same | |
| **product** | **about 0.960** (0.970 with G10 printed) | **about 0.85** | |

**Rule (declared now).** If the pilot-based product is below 0.95, gates become printed, lowest
pass probability first, until it reaches 0.95. Under the pessimistic column that would be G8 and
then G4s, giving about 0.96. The declaration records which gates were printed. No cap or
threshold moves.

### 5.4 Pilot (before the declaration; about 8 CPU-h)

The pilot uses fresh `pilot` streams, through the library at the plan's head. It sets the
adaptive caps (G3a, G4a), G10's gating, the 2.4 statistic and the rates.

**Stop ranges.** Each is the 99.9% binomial range at the family or node rate the design test
derives from `k` and `M` (M2). The per-node unadjusted range at 400 oracle draws and 0.05 is
`[7, 36]`.

| item | data sets | stop rule (declared before any result is read) |
| --- | --- | --- |
| C1: P-ok, P-gSL, P-gdrop, oracle; residual and randomized-PIT statistics on the same fits | 40, 40, 40, 400 | P-gdrop below 32 of 40, or the oracle's node-2 count outside `[7, 36]` of 400: stop. P-gSL sets `c3` |
| C2: P-ok, P-ok-SL, P-ok-SDR, P-overfit, P-overfit-last, K3's companion fits | 40 each | P-ok-SDR above 4 of 40: withdraw the transform slopes. P-overfit below 32 of 40: stop. P-ok-SL sets `c4` |
| C3: P-dok, P-ddrop, P-rok, P-rdrop, oracles | 40 each, 400 | as C1 |
| C4: P-ok-SL, P-ins at the 0.7 rung | 40 each | G10's gating rule |
| direct simulations of P-ok, P-ok-SL, P-gSL, P-gdrop, P-ok-IPSI at `R = 400` | | an entry failure is a finding (red-cell procedure); no witness swap without a new pilot reading |
| timing of every pipeline at `T = 3` | | sets 5.5's rates |

A stop is a finding, recorded with its diagnosis in the next revision. A law changes only for a
defect, never to widen a gap.

### 5.5 Budget and placement

**Rates.** These are the probe rates scaled by 1.5 to `T = 3`, and the smoke re-measures them:

| pipeline | seconds per fit |
| --- | --- |
| GLM `LTMLE` | 0.7 |
| P-ok-SL | 3.6 |
| P-gSL (assumed) | 4.5 |
| P-ins | 0.4 |
| `k`-NN and 1-NN | about 1 |
| LM density route | about 1.5 |

| part | CPU-h |
| --- | --- |
| direct simulations, `R = 2000`: 14 pipelines (P-gSL added, about 18.5 s per draw in all) and P-slow at `n = 4000` | about 13 |
| primary, 1,000 draws | 0.2 |
| C1 to C3 fits, including P-gSL, P-overfit-last and K3's companions; oracle tests with `M + 1 = 2400` redraws (projections, minutes) | about 1.5 |
| C4 ladder: P-ok-SL 24, P-ins 2.7, SDR 0.3 | about 27 |
| C5 drift | about 7.7 |
| IPSI Monte Carlo truth (`10^7` trajectories, vectorized) | under 0.1 |
| smoke | 1 |
| **total** | **about 50**, plus or minus half; pilot about 8 |

Part B ran at half its projection. Placement: cloud, four shards of about 12.5 CPU-h, about 5 h
to a pushed result. Local: the queue's wait plus 50 CPU-h. The brief states both estimates from
the smoke.

### 5.6 Runner requirements

- **Shards.** `regenerate.py --shard i/k`, by cell and pipeline, with a declared assignment. Part
  B's driver had no shard option.
- **Checkpoints.** One line per data set (jsonl, keyed by stream, pipeline and index). A relaunch
  skips finished keys. The manifest records the keys, the commit and the module hashes.
- **Combining.** `regenerate.py combine` merges the shards and refuses a missing or duplicated
  key.
- **The brief** follows `guide/studies.md`: keepalive, checkpoint pushes to `<run branch>-ckpt`,
  the relaunch trap, the push fallback.
- **The design test** asserts:
  - every declared count, the budget, the seeds and the truths (including the IPSI Monte Carlo
    and its SE);
  - each rule with a failing witness;
  - the family product;
  - **that each "Printed:" item of 5.3 has a properties column the declared run writes (m11).**

## 6. Docs claims that wait for the study

Nothing below is written before the run's artifacts land. Each figure comes from registered
properties and is labelled with its law, `n` and `T`, and capped at what was studied.

### 6.1 `methods-learners.md`, "Run the learner checks"

It gains a longitudinal subsection:

- **Per node, no verdict.** The checks read the user's pipeline per node, and none says a learner
  is adequate. A flag is evidence of a problem in that nuisance, not of a biased estimate,
  because each remainder term is a product, except IPSI's squared propensity term.
- **The history test:**
  - P-gdrop's detection, with the calibration slope's rate on the same fits beside it;
  - **P-gSL's false-flag rate, the rate a valid adaptive mechanism reads** (M1; the P-ok-SL
    history rate is withdrawn);
  - that a correct cross-fitted parametric mechanism reads conservatively;
  - interactions may pass;
  - the `markov_order` rule.
- **Regression-step slopes:**
  - on LTMLE they read one regression step, not the total node error that enters the remainder;
  - on SDR they read the error the rate condition multiplies;
  - P-overfit's detection, and P-overfit-last's carry-over;
  - P-ok-SL's false-flag rate;
  - whether SDR's transforms are tested.
- **IPSI.** The propensity's error enters squared and through products across nodes (Kennedy
  2019, Theorem 3), so each propensity must converge faster than `n^-1/4`. P-gdrop-IPSI's
  measured bias is quoted. At `delta = 1` no learner check can show anything about the estimate
  (S2; this sentence no longer waits on a read).
- **Continuous nodes.** Coverage and balance rates on LM, and the Hill reading's fitted and
  true-ratio rates by panel length.
- **The ladder.** P-ins's rate against the valid pipeline's, described as "an adaptive outcome
  regression with a GLM mechanism" (Q3), and SDR's rate. A rejection is a reading about the SE.
  On `SurvivalCTMLE` the ladder reads the plug-in spread, which the study did not measure.
- **Drift.** Per-node movement and the unbounded cumulative weights. The cost of a
  default-library fit, and `plan_only=True` first.
- **Not measured.** Survival, competing risks, repeated outcomes, MSM, clustered and weighted
  panels, `SurvivalCTMLE`, `SurvivalDRTMLE`, `RieszLTMLE`, longer panels and other `n`. The
  tools run there, with wiring checked by exact unit tests, and no rate is claimed.

### 6.2 `validation-methods.md`, new section "Longitudinal learner checks"

It covers:

- unit thinning across nodes and the pseudo-learner rule;
- the per-estimator remainders, with LSvdLC Lemma 1 for LTMLE, DWHS Lemma 3 and Theorem 4 (JASA
  p. 854) for SDR, and K19 Theorem 3 with Lemmas 5 and 6 for IPSI;
- the out-of-fold pairing, its carry-over, and the conservative reading under cross-fitting;
- the history test's statistic, its null and when it is exact, `M` by family size, the history
  window, and the blind spot;
- the per-node balance identity;
- the cumulative-ratio reading, with DWHS Theorem 3 (p. 853) and Theorem 4 (p. 854);
- R-C11's identity;
- the refusal table;
- Petersen et al. and Jackson cited as context for what to inspect and tabulate, with no
  threshold.

### 6.3 Other pages

- **`refutation.md`:** the ladder on longitudinal fits.
- **`nuisance-learners.md`:** the history test in the tool list.
- **`longitudinal-tmle.md`:** a pointer.
- **`scope-and-refusals.md`:** R-C2 to R-C11.
- **`evidence.md`** and **`method-evidence/learner-assessment-longitudinal.md`**.
- **`roadmap.md`:** the X130 entry with Part C's PR, and the follow-ups of 1.4, including Part C2.
- **Release notes:** the calibration family grows on longitudinal fits.
- **The handoff:** `python -m tests.docs_impact --worktree` and `nox -s docs`.

## 7. Open questions and decisions

**Decided by the coordinator (2026-12-03):**

- **Q2.** The longitudinal plasmode is a later part, C2, after A3 registers (1.4).
- **Q3.** The ladder compares against the adaptive P-ok-SL. The docs say "with a GLM mechanism"
  (2.7, 6.1).
- **Q4.** On `SurvivalCTMLE`, drift, the gap and the swaps run in plug-in SE units. The ladder
  runs with the existing plug-in clause, as the scalar subset does, with no refusal and no
  separation claim. No theory reason against it was found: the clause already states what the
  plug-in spread means, and the ladder adds rungs without a verdict.

**Open, for Eric. Q1: where does the history test of the node mechanisms live?**

- (a) **Part C ships it** (recommended; the coordinator has asked Eric to confirm, and work
  proceeds on it). It is the Bernoulli case of the coverage test X130 Part B owns. The shipped
  slope is blind to a reduced history (0 of 200 against 200 of 200). X132 Part B then reuses Part
  C's basis and family for its per-node tested balance (the draft note in `rows/X132/scope.md`),
  and adds the inverse-weight strata and the cumulative-product identity.
- (b) Leave it to X132 Part B. Part C ships the slopes and the refit tools, and its docs state
  the blind spot until X132 lands.

## 8. Probes

**Rev C1** (`rows/X130/c-probe/`; law E, `T = 2`, `n = 1000`, a sklearn re-implementation, 200
data sets):

| `g_hat_2` | basis | flagged at 5% |
| --- | --- | --- |
| oracle | full `H_2` | 11 / 200 |
| correct logistic, out of fold | full | 0 / 200 (conservative, 2.4) |
| without `L2` | full | **200 / 200** |
| without `L2` | the learner's own inputs | 1 / 200 |
| without `L2` | intercept only | 0 / 200 |
| without `L2` | logistic calibration slope | **0 / 200** |
| without `W1` | full | 183 / 200 |

**Review C1** (`rows/X130/c-review1/`):

- LC's truths and follower counts;
- the history test's `nS / nS*` of 0.50 for a cross-fitted correct logistic against 0.99 for the
  oracle, and P-gdrop at `p = 1/200` in 0.97;
- the slope's SD of 0.028 against an SE of 0.085 at 155 rows;
- the Hill rates of 0.000, 0.005 and 0.136 at 1, 2 and 3 nodes.

Timing is in 2.2's table.

## Remediation of plan review C1

| finding | where it went |
| --- | --- |
| M1, conservative levels; no adaptive mechanism witness | 2.3 and 2.4 state the cross-fitting effect. P-gSL added (5.2). The adaptive caps G3a and G4a, set by the pilot's Jeffreys predictive, replace G3 and G4 in the family, and G3 and G4 are printed corners. The P-ok-SL history rate is withdrawn (5.3, 6.1). T4(c) and T5(e) pin the direction |
| M2, `M = 199` against Bonferroni | `M + 1 = max(200, ceil(20k/0.05))` for history and coverage (2.4, 2.5). G1, G6 and the pilot ranges are derived from `k` and `M`. T5(f) checks that a 20-node family can flag |
| M3, the pseudo wrap crashes hazard fits | wrapped only where the estimator fits a pseudo regression (2.2), with the swaps' rule (2.8). T2 and T9 add the no-covariate hazard design |
| S1, per-estimator remainders and slope labels | 2.1 rewritten (LSvdLC Lemma 1; DWHS Lemma 3 and Theorem 4; K19). 2.3 gives `regression step[t]` (LTMLE) and `regression[t]` (SDR, IPSI) with different `measured` texts. 2.6 cites Theorem 3 for the TMLE and Theorem 4 for SDR. T4(d) |
| S2, IPSI at `delta = 1`; Kennedy citations | R-C11 (refit checks refused; mechanism readings marked); IPSI's default estimand; T1. 2.1 and 2.4 cite K19 Theorem 3 assumption 4 and Lemmas 5 and 6. R-C7 cites `W_t <= max(delta, 1/delta)`. 6.1's IPSI sentence is unblocked |
| S3, DWHS published locators | section 0 uses the JASA pages; the old "read locally" item 7 is deleted; 6.2 cites the JASA pages |
| S4, vdLG and BR | cited only for the algorithm and influence curve (vdLG) and the recursion with parametric union-model DR (BR); LSvdLC's printing slips noted in section 0 |
| S5, Petersen and Jackson | context only (0, 2.6, 6.2); no positivity flag; Jackson not cited as prior art for the test |
| m1, carry-over | 2.3 states it, and the reading says so. P-overfit-last arm (5.2, C2), T4(e) |
| m2, `markov_order` | history window rule and `history_basis="full"` (2.4), T5(g) |
| m3, IPSI truth | declared Monte Carlo, `10^7` draws, SE below 0.01 of the estimate SD, recomputed by the design test (5.1) |
| m4, R-C7 on censored IPSI | reworded with `g_bounds` on the remaining product (1.3) |
| m5, Hill growth with `T` | reworded as a measured reading with true-ratio rates by `T` (2.6); T6(c) cap 5 of 200 |
| m6, the bounded weight in drift | `cumulative_with_unbounded`, with the bound named (2.2), T8 witness |
| m7, R-C9 | withdrawn; the ladder runs with the plug-in clause (Q4) |
| m8, K3 tautological | recalibration slope from an independent draw (5.3 C2) |
| m9, G1 one-sided at family level | G1 and G6 two-sided on one node's unadjusted count; family counts printed |
| m10, rates and the pessimistic column | 0.05 kept for nominal-level caps; pessimistic 0.06 column; adaptive caps by Jeffreys predictive; G4's Bonferroni is over the whole calibration family; G10's floor raised to 0.99 so the family clears 0.95 |
| m11, printed readings bound to columns | the design test asserts a properties column per printed item (5.6) |
| n1, LM `q_bounds` | `(-15, 15)`, checked per draw (5.1) |
| n2, P-gdrop node-1 design | pinned by the design test (5.2) |
| n3, redraw cost | chunked projections; `plan_only` prints `M` (2.4, 2.9) |
| n4, which cluster row | seeded uniform choice, Part B's rule (2.4) |
| n5, drift cost wording | "on one core at `T = 2`, about 2.1 h" (2.2) |
