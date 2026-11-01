# X11 wave 2 plan: learned-policy follow-ups (rev 2.1)

Rev 2.1 applies the rev 2 re-review (APPROVE WITH CHANGES, R1 to R4; section 11). Rev 2 applies `reviews/x11/X11-wave2-plan-review.md` (REQUEST CHANGES, 9 MAJOR, 3 MINOR, 2 NIT).
Section 11 maps each finding to its fix. Wave 1 (g, h, i, k, l, m, n and X28) merged as PRs
#529 to #533 and #535. Wave-2 order follows `X11-plan.md` section 5 decision 7, with (j) split
from (b). Inputs: `X11-plan.md` rev 2.1, `reviews/x11/X11-source-reads.md` ("SR (x)"), the wave-1
reviews, main at d2a7fe7. Every PR keeps the project cycle (implementation, implementation review,
remediation, study design review, Sonnet runner, post-run reading, registration, PR, green CI,
admin merge). No PR opens before its Python study passes and is committed.

## 0. Where main stands (d2a7fe7)

`refuse_learned_rule_composition` (`interventions/learned.py`) checks 13 rows. Wave-2 rows: 2
(another axis, `reference=`, arm estimands; (c)), 4 (more than two arms; (d)), 6
(`intermediate=`; (j)), 9 (`cross_fit=False` or one fold; (a)), 10 (`cv_evaluation=False`; (e)).
Wave-1 rows re-checked: 7 (estimated weights, (k2)), 8 (strata with `id=`, X28), 11
(`repeats > 1` with `id=`, (i2)), 12 (bootstrap, F27), 13 (unweighted blip learner under weights).
Texts naming a wave-2 part: `LEARNED_RULE_REMEDY`, `LEARNED_RULE_CONFIGURATION`, `tmle.py:461`,
`:3388`, `:3928`, `crossfit.py:113`, `_strata.py:557`, `interventions/base.py:675`.

Engine facts used below, each checked on main:
- `RegimeSet.values` is `(n, arms, regimes)`.
- One pooled $\varepsilon$ serves both reports. It solves the pooled score, not each fold's.
- `result.extra["learned_rule"]` is built only when `cv_detail` exists (`tmle.py:2153`), which
  is never under `cross_fit=False` or under the stacked report without fold targeting.
- `_combine_repeats` already takes the mean for any learned-rule fit (`tmle.py:2363`, `:4963`).
- `fit_nuisances(fold_plug_in_rules=True)` raises for a non-binary treatment, an intermediate or
  a companion (`_nuisance.py:2088`).
- `cleverly.datasets.learned_rule_truth` (`datasets/treatment_rules.py`) averages fold values
  with weight $1/V$.
- `TMLE._axis` returns `"learned_rule"` whenever `learned_rule=` is set (`tmle.py:3617`), so the
  key gives family P11 alone.
- `learner_family` (`_support.py:461`) reads only the exact classes `LogisticRegression`,
  `LinearRegression` and `GLM` as parametric, or a class marked `cleverly_learner_family`. A
  `Pipeline`, such as the studies' `outcome_learner()`, reads adaptive.
- `LTMLE` combines repeats by the median (`median_estimates`). Each fold runs its own untargeted
  backward recursion on its training rows (`_fit_regimen_crossfit`), and one pooled fluctuation
  runs per node.
- The CDE runs on the fold-evaluated engine (no refusal in `tmle.py` or `composite.py`). Its only
  support row (`T30`) and both CDE studies are in sample with missing outcomes.

Shared study rules (wave-1 lessons):
- Every primary cell has n >= 1,000.
- Budgets follow the per-arm predictive rule: the smallest multiple of 400 replicates with
  family-wise pass probability >= 0.95, from pilots of >= 4,000 draws at the declared size.
- Each study gets its own named seed streams.
- Each calibration claim has a deliberately invalid inference control that must fail, checked
  for power in the pilot. A bias control (the untargeted plug-in) does not stand in for it.
- Laws, thresholds, controls and any key change conditional on a cell are declared before the
  run.
- A law chosen for its margin is disclosed with a weak-margin diagnostic cell.
- Truth reuses `_learned_rule_law.py` (refit per replication, rule L4) unless stated otherwise.

## 1. Summary

| part | ships | theory | PR | study |
| --- | --- | --- | --- | --- |
| (e) | `cv_evaluation=False`, stacked report | polle Alg 4; JCI Thm 6 with weights $W_v/W$ | F1 | `learned-rule-stacked` |
| (a) | `cross_fit=False`, the full-sample rule's value | JCI Thm 5 (Donsker) | F2 | `learned-rule-in-sample` |
| (c) | learned rule beside known regimes, contrasts | joint asymptotic linearity (package step) | G | `learned-rule-contrast` |
| (d) | more than two arms, argmax plug-in rule | polle Sec 3.1 to 3.4; JCI Thm 6 | H | `learned-rule-arms` |
| (f) | value of the optimal rule (`OptimalRuleValue`) | JCI Sec 7.2 last paragraph | I | `learned-rule-optimal-value` |
| (j) | learned $A$ rule with $Z$ held at each level | JCI Sec 2 class D, Thm 6; IJB Sec 4 | J | `learned-rule-intermediate` |
| (b) | learned two-node longitudinal regimen | JCI Thm 1, Thm 6, App B; IJB 2.2, 3.2 | K0, K | `learned-regimen-ltmle` |

New residual parts (each PR adds its own as it deletes the delivered part):
- (c2): another parameter axis, and the simultaneous band of a learned-rule fit with known
  regimes.
- (d2): rule learners with more than two arms.
- (f2b): the AoS online estimator.
- (f3): the optimal value with `weights=` (the tilted-law optimum), with strata, and in
  contrasts.
- (j2): rule learners with `intermediate=`.
- (b2): more than two nodes, and the compositions §8 refuses.

## 2. Part (e): the stacked report (PR F1)

**Built, estimand.** `cv_evaluation=False` on a learned-rule fit. One pooled $\varepsilon$ over
the validation rows with unit fluctuation weights. Report $\hat\psi = \sum_v (W_v/W)\psi^*_{nv}$,
where $W_v$ is fold $v$'s weight mass ($n_v$ without weights). Target
$\tilde\psi^{s}_{0n} = \sum_v (W_v/W)\Psi_{d_{nv}}(P_0)$, the fold-average target at equal masses.

**Source and licence.** polle Alg 4 (SR (e)) gives the $n_m/N$ weighting and the centring at the
pooled estimate for the doubly robust score. Under one pooled $\varepsilon$ the plug-in equals
the one-step with $Q^*$. Asymptotic linearity follows from JCI Thm 6 with weights $W_v/W$ in
place of $1/J$; this is the package's step, since the proof does not use the weights. C1 to C6
are unchanged.

Variance: $n^{-2}\sum_i (Z_i-\hat\psi)^2$, and with `weights=` its weighted form
$W^{-2}\sum_i w_i^2 (Z_i-\hat\psi_w)^2$ (the form W-e2's weighted case reads), with $Z_i = H_i(Y_i-\bar Q^*_i)+\bar Q^*_i$. Write
$\psi_v$ for fold $v$'s plug-in mean and $s_v = n_v^{-1}\sum_{i\in v}H_i(Y_i-\bar Q^*_i)$. Then

$$\textstyle\sum_i (Z_i-\hat\psi)^2 = \sum_i D_i^2 + 2\sum_v n_v(\psi_v-\hat\psi)s_v + \sum_v n_v(\psi_v-\hat\psi)^2,$$

with $D_i = Z_i - \psi_{v(i)}$ the fold-evaluated curve. Only $\sum_v n_v s_v = 0$ holds, so the
cross term can be negative. The stacked variance is not conservative at finite n. Both extra
terms are $o_P(1)$ under C3.

Motivation for the contract: with outcome-dependent cluster sizes the stacked point carries a
smaller ratio bias (`cv-tmle.md`). At 200 clusters in 5 folds the bias is 0.02 SD, against 0.13
SD for the fold-evaluated point.

**Code.**
- `learned_rule_scheme_refusal` drops the `not cv_evaluation` branch.
- Build the learned-rule record for every scheme from the nuisances and the targeted fit, not
  from `cv_detail`. Under the stacked scheme each fold's mean of $\bar Q^*$ over its validation
  rows enters the record as descriptive, and the docstrings of `LearnedRuleSplit.estimate` and
  `.fold_estimates` say so per scheme.
- `fold_weights` returns $W_v/W$.
- `learned_rule_truth` takes the scheme's fold weights. A fold-evaluated fit keeps $1/V$. Tested
  on an unequal `split_plan`.
- Repeats: the mean already applies (`_combine_repeats`). The new work is the variance of the
  averaged stacked curve, $n^{-2}\sum_i\bar\phi_i^2$, with each split's curve centred at its own
  pooled estimate.
- `refuse_empty_stratum_folds` loses its `learned_rule` case. The `tmle.py:3928` and `cv-tmle.md`
  remedies name the stacked report again.
- `_support.py`: the `stacked` scheme keys the fit. `unequal_clusters` stays on the stacked key
  unless the declared cluster cell passes. That rule is declared before the run.

**Refusals.**
- Row 10 goes.
- Re-check, mean rule: stacked fits with `repeats > 1` report the mean (W-e3).
- `repeats > 1` with `id=` keeps row 11.
- Stacked with strata is admitted experimental. Stratum $s$ targets
  $\sum_v (W_{v,s}/W_s)\Psi_{s,d_{nv}}(P_0)$. The PR checks that the shipped stratified
  fluctuation solves each stratum's pooled score under that weighting (witness W-e4).
- Row 8 stays for every scheme.
- Stacked with fold targeting is admitted experimental. Each fold's $\varepsilon_v$ sets
  $s_v = 0$, so the cross term vanishes. The target is $\tilde\psi^{s}_{0n}$ (witness in W-e1).

**Witnesses.**
- W-e1 (identity): on one draw whose fold rules differ and whose $s_v \ne 0$, both extra terms are
  rebuilt and the variance difference matches to solver tolerance. A mutation that drops the cross
  term fails. Under fold targeting the cross term is 0 to tolerance.
- W-e2 (weighting, mutation): an unequal `split_plan`, unweighted and weighted, gives a point of
  $\sum_v (W_v/W)\psi^*_{nv}$. The $1/V$ mutation differs by a declared amount.
- W-e3 (aggregation): `repeats=4` reports the mean of four single-split fits. The median mutation
  differs on a declared draw.
- W-e4 (strata): each stratum's pooled score is solved under the stacked stratum weights.

**Study** (`learned-rule-stacked`).
- Truth: the harness with the fold weights $W_v/W$.
- Cells:
  - `non_exceptional` rows at n = 2,000. The folds are equal, so this cell measures the centring.
  - 200 clusters whose size increases with the cluster random effect $b_j$ (sizes about 5 to
    15, n about 2,000). The size dependence and the ICC are declared on the curve scale. The
    fold-evaluated ratio bias at this J and V is rebuilt by the method of
    `test_fold_evaluated_ratio_bias.py` before the run.
- Reporting row: the fold-evaluated fit on the same draws, to publish the bias difference.
- Controls that must fail: the row-level variance in the cluster cell, and SE × 0.8
  (`noise_control`) in the rows cell, both pilot-checked.

**Docs.** "Learned rules" gains a subsection "The stacked report". Also: `cv-tmle.md` "The
refusals a caller can meet", removal of roadmap X11 (e), `_support_rows.py`, the method-evidence
page, `index.md` row 27 and the prose ledger.

## 3. Part (a): one rule fitted on all rows (PR F2)

**Built, estimand.** `cross_fit=False`. $d_n$ is the plug-in rule of the outcome regression fitted
on every row, or a rule learner's rule on every row. The target is $\Psi_{d_n}(P_0)$ (SR (a)). It
is neither the fold average nor the optimal value. The estimator is the shipped in-sample regime
TMLE at $d = d_n$, solving $P_n D^*(d_n, Q^*_n, g_n) = 0$, with the mean squared curve as variance.

**Source and licence.** JCI Sec 6, Thm 5. Conditions added to the table for this scheme:
- C3a: $d_n \to d_1$ fixed, and $P_0\{D^*_n - D^*(d_1, Q_{d_1}, g_0)\}^2 \to 0$. The paper
  prints $O_P(1)$; the proof needs convergence to 0.
- C5a: $D^*(d_n, Q^*_n, g_n)$ lies in a $P_0$-Donsker class w.p. to 1. This covers $g_n$ and the
  rule class, and it replaces C5.
- C4a: the remainder $R_1$ is the product remainder $o_P(n^{-1/2})$ (the C4 first branch). It is
  0 with known $g$, and conservative with $g$ an MLE in a correct model (Cor 2).

The non-exceptional law is not assumed. Nothing is missing for the claim, and C5a is uncheckable,
which the label handles.

**Label (option C).** Under the `in_sample` scheme only, the key gains `outcome_learner_family`
and `treatment_learner_family`, plus `rule_learner_family` under a rule learner, all through
`learner_family`, following `_adaptive_iptw_learners`. Cross-fitted learned-rule keys are
unchanged, so the wave-1 rows (`T24`, `T37.*`, `T38`, the (g) and (m) rows) keep matching their
studies' `Pipeline` fits; a unit test fits one wave-1 study configuration and asserts its row. The study row covers parametric families only, where C5a holds. An
adaptive in-sample fit reads experimental and warns that the interval needs a Donsker class and
that cross-fitting removes that condition. Because a `Pipeline` reads adaptive, the study declares
its outcome learner as a class marked `cleverly_learner_family = "parametric"`: the interaction
design followed by `LogisticRegression`, fixed dimension, no selection.

**Code.**
- `learned_rule_scheme_refusal` drops the `not cross_fit` branch. `cross_fit=True` with
  `n_folds < 2` keeps the shared refusal (`crossfit.py:323`).
- `learned_rule_treat` and `fold_rules` take one pseudo-fold ($n \times 1$).
- The record holds one pseudo-fold, built as in §2.
- `TARGET_KIND` is per scheme: "full-sample data-adaptive value".
- A rule learner runs its inner cross-fit over all rows.
- Every remedy that offers an in-sample fit to a learned-rule caller names the change of target:
  `LEARNED_RULE_REMEDY`, `_LEARNED_RULE_METHOD_CLAUSE`, `_in_sample_offer`, `tmle.py:461` and
  `:3388`. The wording is "fit the value of the full-sample rule with cross_fit=False, a
  different target", never a bare "fit in sample".

**Refusals.**
- Row 9 goes.
- Re-check, one fold with `weights=`, `id=` or `strata=`: each is admitted experimental. With
  weights the rule reads the weights as in (k). With clusters the shipped in-sample cluster
  variance and the F28 $t$ reference apply; this is a natural extension from iid rows. With
  strata, one rule is read stratum by stratum.
- Rows 7, 8 and 12 stay. `repeats` keeps its shared refusal without splits.
- Omitted-variable bound: at $V = 1$ the combined representer is the known-regime representer at
  $d_n$. No fold rule reads its training rows, so the (n) reason for withholding limits does not
  apply. The limits run, under C5a, and read with the fit's label.

**Witnesses.**
- W-a1 (reduction): a stub whose blip sign is $\mathrm{sign}(W_1)$ equals
  `TMLE(interventions=[Rule(1{W1>0}, rule_kind="known")], cross_fit=False)` in point and SE.
- W-a2 (rule, mutation): each row's rule is the sign of the full-sample blip. The mutation that
  reads cross-fitted predictions changes a declared share.
- W-a3 (target distinction): on a fixed draw the full-sample rule and at least one fold rule
  disagree on a declared share of grid points, and the fold-rule harness is refused by rule L4.
- W-a4 (known $g$ enters $H$): with `treatment_probabilities=`, a mutation that substitutes the
  estimated $g$ moves the point by a declared amount on a fixed draw.

**Study** (`learned-rule-in-sample`).
- Truth: refit the full-sample rule and integrate it on the grid. Rule L4 checks every row.
- Cells: `non_exceptional` and `misspecified_limit` at n = 2,000, with the marked parametric
  learner.
- Controls that must fail:
  - The interpolating learner fitted in sample: `DecisionTreeClassifier(min_samples_leaf=1)`
    inside a declared wrapper learner whose `predict_proba` clips to [0.01, 0.99]. `q_bounds`
    is not used, because a binary outcome refuses it (`TMLE._scaler`). Its curve understates
    the variance. The pilot counts errors and warnings. A control that fails by crashing is
    replaced before declaration.
  - SE × 0.8 (`noise_control`).
- Bias control: the untargeted plug-in with `drop_w1_learner()`.

**Docs.** "Learned rules" gains a subsection "One rule fitted on all rows", with C3a, C4a and C5a
and the label rule. Also: removal of roadmap X11 (a), `cv-tmle.md` remedies, `_support_rows.py`,
the evidence page, `index.md` row 27 and the ledger.

## 4. Part (c): contrasts with known regimes (PR G)

**Built, estimand.** `learned_rule=` beside `interventions=` of known regimes, and `reference=`.
The learned rule is one more column of the fit's `RegimeSet`, on the same folds. Known regime $K$
targets $\Psi_K(P_0)$, and the contrast targets $\tilde\psi_{0n}-\Psi_K(P_0)$.
- A static arm is `Static(a)`. Arm-axis estimands stay refused, with that spelling as the remedy.
- `reference=` may name the learned rule. The contrasts are then $\Psi_K-\tilde\psi_{0n}$, with
  the same curve up to sign.
- Under `repeats > 1`, every regime of a learned-rule fit reports the mean over splits, so a
  known regime reports the mean here and the median when fitted alone. The contract says so.

**Source and licence.** No source states a joint result (SR (c)). The package's step: each
estimator is asymptotically linear with a fixed curve (Thm 6 / Cor 3 for the learned rule, the
regime TMLE for $K$). The stack is therefore jointly normal with covariance $P_0[\phi\phi^\top]$,
and the contrast's curve is $D_L - D_K$ on the same folds. Software precedent: polle JSS Sec 5.1
and 6.

Under the C4 first branch the contrast variance is consistent. On the Cor 3 route ($g$ an MLE in
a correct model, $\bar Q$ misspecified), each true curve is $D_j-\Pi(D_j\mid T_g)$. The
projection is linear, so the contrast's true curve is $(D_L-D_K)-\Pi(D_L-D_K\mid T_g)$, whose
variance is at most $\mathrm{Var}(D_L-D_K)$. The reported contrast variance is therefore
conservative on the same route. The PR checks that Cor 3's $D_g$ has this projection form. If it
does, the `misspecified_limit` cell is gated. If not, the cell reports, with the reason "Cor 3's
$D_g$ form differs".

**Code.**
- `learned_rule_configuration_refusal` lets `interventions=` and `reference=` pass. `policies=`,
  `incremental=` and `msm=` refuse with (c2). Arm estimands refuse with the `Static` remedy.
- `_regimes` concatenates the learned column with `RegimeSet.evaluate(self.interventions)`, and
  `fold_rules` and the margin stay on the learned column. `_reference_regime` and the parameter
  names follow.
- Key: a qualifier `known_regimes`, so the wave-1 rows `T24`, `T37.*` and `T38` never cover a
  contrast fit. G registers its own rows.
- The simultaneous band of such a fit refuses by name with (c2). `tmle.py:2214` is reached
  without strata after this PR, and its comment is updated.
- Frozen-rule replays, `simulated_confounding` and the refute tests carry the known columns, or
  each refuses the composition by name.
- The omitted-variable bound of a contrast refuses (added to (n2)). The bound of each value runs.

**Refusals.**
- Row 2 narrows to (c2) and arm estimands.
- Re-check, contrast beside `repeats > 1`: both sides take the mean (W-c3).
- With `id=` and `repeats > 1`, row 11 stays.
- Weights, clusters, fold targeting, strata and the stacked report read experimental through
  `known_regimes`.

**Witnesses.**
- W-c1 (identity): the contrast point is the learned point minus the known point, and the
  contrast variance is $V^{-2}\sum_v n_v^{-2}\sum_{i\in v}(D_{L,i}-D_{K,i})^2$, rebuilt in the
  test.
- W-c2 (reduction): with the `sign(W1)` stub, the contrast against `Static(1)` equals the shipped
  contrast of `Rule(1{W1>0})` and `Static(1)` on the same `split_plan`.
- W-c3 (aggregation): `repeats=4` gives the mean of four single-split contrasts.
- W-c4 (covariance, nonzero): on a draw, the joint SE differs from both $|se_L-se_K|$ and
  $\sqrt{se_L^2+se_K^2}$ by declared factors. A fold-misaligned mutation changes the SE.
- W-c5 (scores): each regime's fold-average score is solved in the joint fluctuation.

**Study** (`learned-rule-contrast`).
- Truth: the refit truth minus $\Psi_K$ by quadrature.
- Cells at n = 2,000:
  - `non_exceptional` against `Static(1)` and against `Static(0)`.
  - `misspecified_limit` against `Static(1)`, gated or reporting per the $D_g$ check.
- Invalid inference control that must fail: $|se_L-se_K|$ (correlation 1), pilot-checked for
  under-coverage power.
- Bias control: the untargeted contrast with `drop_w1_learner()`.
- Diagnostic: the independent SE (expected to over-cover).

**Docs.** "Learned rules" gains "Contrasts with known regimes". Also: row 2, removal of roadmap
(c) and addition of (c2), the X11 intro sentence on "another axis", F27, `_support_rows.py`, the
evidence page, `index.md` row 27 and the ledger.

## 5. Part (d): more than two arms (PR H)

**Built, estimand.** $K > 2$ arms. The plug-in rule is
$d_{nv}(w)=\arg\max_a\bar Q_{nv}(a,w)$, with ties to the lowest arm code (polle 1.6.7; this
reduces to the binary $1\{\text{blip}>0\}$). $H_i = 1\{A_i=d_i\}/g(A_i\mid W_i)$.

**Source and licence.** polle Thm 3.1, the curve of Sec 3.4 under a limiting policy, and the
positivity condition (SR (d)). JCI Thm 6 uses $A$ only through the rule class. C3 for argmax: the
learner's limit $\bar Q_1$ has no tie between its top two arms on a set of positive mass. The
sources are silent on multi-arm exceptional laws, so this form is the package's step. The blip and
classification losses are binary only, so they refuse with (d2).

**Code.**
- `_data_refusal` row 4 goes.
- `fit_nuisances(fold_plug_in_rules=True)` (`_nuisance.py:2088`) accepts a categorical treatment
  and returns $n\times V$ arm indices (`int8`) for every fit.
- `_blip` becomes argmax plus the top-two gap. `check_fold_rules` follows, and
  `_learned_rule_regimes` is one-hot over $K$.
- `treated_shares` becomes per-arm shares, and `blip_quantiles` becomes the top-two gap.
- `FrozenLearnedRule.treat` holds arm codes. `_simulated_confounding_learned.py` follows.
- `omitted_variable.py` refuses $K > 2$ (added to (n2)).
- `RULE_CLASS` gains the tie text.

**Refusals.** Row 4 goes. New row: `loss != "plug_in"` with $K > 2$ (d2). Weights, clusters,
strata, fold targeting, repeats, the stacked report and (c) contrasts read experimental.

**Witnesses.**
- W-d1 (reduction): two levels declared categorical give the binary fit bit for bit.
- W-d2 (nonzero): the per-arm shares of each cell's learner limit come from population quadrature
  of that limit. An index shift fails.
- W-d3 (ties, mutation): a stub with exact ties assigns the lowest code, and the last-code
  mutation differs.
- W-d4 (reduction): the stub argmax equals `Rule(..., rule_kind="known")` on three arms on the
  fold-evaluated regime path. The PR first confirms that the path runs for three arms.

**Study** (`learned-rule-arms`).
- Law: three arms. $g_0$ is multinomial logit with every arm probability >= 0.15, and the
  declared treatment learner is a correct multinomial `LogisticRegression`. $\bar Q_0$ is
  logistic with arm-specific blips.
- For each cell, the learner's population limit is computed (as wave-1 W-k1 did) and the per-arm
  shares and the top-two gap distribution of that limit are declared.
- Cells at n = 2,000: a correct outcome learner; a learner missing a quadratic term, with $g$
  correct (the Cor 3 route), whose limit is checked for no positive-mass tie and no lost arm.
- Weak-margin diagnostics for both cells.
- Controls: SE × 0.8 (invalid inference, must fail); the untargeted plug-in with a
  $W_1$-dropping learner (bias).

**Docs.** "Learned rules" (argmax, ties, record fields), row 4, removal of roadmap (d) and
addition of (d2), `_support_rows.py`, the evidence page, `index.md` row 27 and the ledger.

## 6. Part (f): the value of the optimal rule (PR I)

**Built, estimand.** $\Psi_{d_0}(P_0)$, a fixed parameter, through a typed estimand
`OptimalRuleValue` with parameter name `ey_optimal_rule`, so that every report and the support
family differ by construction. The estimator is the shipped fold-evaluated CV-TMLE.

**Source and licence.** JCI Sec 7.2, last paragraph (SR (f)). With $d_1 = d_0$, the
non-exceptional law (5), known $g$, and $(1/J)\sum_j R_2 = o_P(n^{-1/2})$ (Lemma 1, moment
condition (6), Table 1 rates), the CV-TMLE is CAN for the optimal value, and efficient if
$Q_{d_0}=Q_{0d_0}$. Nothing is guaranteed at an exceptional law.

**Estimated $g$: admitted, experimental.** Write
$\hat\psi-\Psi_{d_0}=(\hat\psi-\tilde\psi_{0n})+(\tilde\psi_{0n}-\Psi_{d_0})$. The first term is
the shipped learned-rule claim, which covers estimated $g$ under C4 or Cor 3. The second is the
regret, at most 0. Under the margin and rate conditions of Lemma 1 it is $o_P(n^{-1/2})$, and
none of those conditions involves $g$. So estimated $g$ is a short package step, written in the
contract, and not missing theory. The contract states that the first term rests on the shipped
C4 or Cor 3 claim and the regret term on the Lemma 1 margin and rate conditions. Refusing it would refuse a well-posed composition whose argument
is in hand. It reads experimental because the source states known $g$ and no cell measures
estimated $g$. The gated cells use known $g$.

The AoS 2016 online estimator (valid at exceptional laws) is another estimator and is deferred to
(f2b). The contract ties the Sec 5.1 warning on swapped sample splits to the admission of
`repeats > 1`. That warning concerns $\Psi(P_0)$ at an exceptional law, where (f) makes no claim.

**Code.** `OptimalRuleValue` in the estimand registry, sharing the learned-rule fit. Its own
`TARGET_KIND`, summary line and key family. The record keeps the fold rules, and the regret is a
diagnostic.

**Refusals.** Admitted: rows, known or estimated $g$, clusters, `repeats > 1` (the mean of
estimators of one fixed parameter), the stacked report, rule learners and fold targeting. All
read experimental except the measured cells. Refused with (f3): `weights=` (the tilted-law
optimum is another parameter), strata, and contrasts with the optimal target.

**Witnesses.**
- W-f1 (identity): point and SE equal the learned-rule fit's on the same draw and seeds.
- W-f2 (target gap, nonzero): on the wrong-limit law, $\Psi_{d_0}-\Psi_{d_1}$ by quadrature
  exceeds a declared floor at least 3 SE at the declared n.
- W-f3: under known $g$, substituting the estimated $g$ moves the point (as W-a4).

**Study** (`learned-rule-optimal-value`).
- Truth: $\Psi_{d_0}$ by quadrature, one number per law. The regret column
  $\Psi_{d_0}-\tilde\psi_{0n}$ uses the refit truth.
- Gated cell: `non_exceptional` with known $g$ at n = 2,000. `outcome_learner()` is correct
  there, so $d_1 = d_0$. Its blip $0.1+W_1$ has bounded density at 0, so the margin exponent is
  $\alpha = 1$, and with a parametric $\bar Q$ the regret is $O_P(n^{-1})$.
- Must-fail target control: a dedicated wrong-limit law. The `misspecified_limit` gap is 0.0057,
  about 0.38 SE at n = 2,000, so it cannot be powered. Instead use the even blip
  $c(W_1^2-0.5)$ with $c = 3$ declared (gap 0.045, 3 SE at n of about 2,100; $c = 2$ needs about
  4,400). The main-terms limit treats nobody: its limit blip is a nonzero constant, so C3 holds
  at the limit while $d_1 \ne d_0$. W-f2 confirms the gap before declaring, and the margin is
  disclosed.
- Invalid inference control: SE × 0.8 (`noise_control`).
- Reporting cell: a partially exceptional law, with the blip zero on a set of positive mass
  (for example $c\,(W_1-0.2)_+$). The all-zero `exceptional` law repeats the boundary study and
  is dropped.

**Docs.** "Learned rules" gains "The value of the optimal rule". Also: removal of roadmap (f) and
addition of (f2b) and (f3), F27's exceptional-law row citing (f2b), `_support_rows.py`, the evidence page,
`index.md` row 27 and the ledger.

## 7. Part (j): learned rule at $A$ with $Z = z$ (PR J)

**Built, estimand.** `learned_rule=` with `intermediate=`. The CDE reports one result per level
$z$ of $Z$ (`TMLEResultSet`), so each level $z$ gets its own fold rules: the plug-in of
$\bar Q_{nv}(1,z,w)-\bar Q_{nv}(0,z,w)$, the V-optimal $A$ rule given $Z=z$, not the jointly
optimal pair. The target per level is $V^{-1}\sum_v E_0\bar Q_0(d^{z}_{nv}(W),z,W)$ under the
shipped CDE identification. The clever covariate is
$1\{A=d^z_i\}1\{Z=z\}/(g(A\mid W)q(z\mid A,W))$.

**Source and licence.** JCI Sec 2: class D holds constant components, and Thms 5 and 6 hold for
any rule estimator into D with a fixed limit. IJB Sec 4 learns the first-node rule under a fixed
later rule. Positivity is needed at $z$. The contract names the estimand, since no source does.
(j) does not depend on (e), because the fold-evaluated CDE path runs.

**Code.**
- `_data_refusal` row 6 goes, for the plug-in rule only.
- `fit_nuisances(fold_plug_in_rules=True)` reads the outcome predictions at $(a,z)$ for each level
  and returns one $n\times V$ matrix per level. `_fit_outcome_by_arm`'s companion refusal is
  lifted for this case only.
- `nuisance.at_level` (`tmle.py:2084`) carries each level's fold rules.
- One `LearnedRuleRecord` per level in each level's result. Rule L4 runs per level.

**Refusals.**
- Rule learners with `intermediate=` refuse with (j2). The shipped pseudo-outcome does not read
  $Z$, and the CDE one would need $1\{Z=z\}/q$ and its own exact witness.
- `delta=` keeps row 5.
- Strata under `cv_evaluation=True` meet the X28 intermediate refusal (`cv-tmle.md` refusal
  row), which is tested.
- The omitted-variable bound refuses a CDE learned rule by name ((n2)).
- Weights and clusters read experimental.

**Witnesses.**
- W-j1 (reduction): the `sign(W1)` stub equals the CDE fit with `Rule(1{W1>0}, known)` at each
  level.
- W-j2 (nonzero): the rules at $z=0$ and $z=1$ differ on a declared share, so a fit that ignores
  $z$ fails.
- W-j3 (mutation): dropping $1\{Z=z\}/q$ from $H$ leaves a declared nonzero score.

**Study** (`learned-rule-intermediate`).
- Law: the RM30 law plus a binary $Z$ after $A$ whose effect on $Y$ interacts with $A$. Truth by
  refit and quadrature, per level.
- Cells at n = 2,000: the learned rule at $z=0$ and at $z=1$; a known-rule fold-evaluated CDE cell,
  the first evidence for that path, which makes W-j1 a reduction to a measured path.
- Invalid inference control that must fail: the curve without the $1\{Z=z\}/q$ factor.
- Bias control: the untargeted plug-in.

**Docs.** "Learned rules" subsection, row 6, removal of roadmap (j) and addition of (j2),
`_support_rows.py`, the evidence page, `index.md` row 27 and the ledger.

## 8. Part (b): learned two-node regimen (PRs K0, K)

**K0 (result-neutral).** The fold recursions (`untargeted_fold_recursions`) return each fold's
node predictions at both arms and accept per-row arm assignments, so `plan.masks(data)` can be
built from each row's fold rule rather than once per regimen. Existing study hashes stay valid. A
moved module hash is declared in `provenance-revisions.md`.

**Built, estimand (K).** `LTMLE` with a new `LearnedRegimen` declaration: two decision nodes, a
binary treatment at each, an end-of-study outcome.
- Training fold: backward plug-in Q-learning (JCI Thm 1), run inside the fold's own untargeted
  recursion on its training rows. Fit $\bar Q_2$, set $d_{A(1)}=1\{\text{blip}_2>0\}$, regress
  $\bar Q_2(d_{A(1)})$ on the node-0 history, then set $d_{A(0)}$.
- Target $\sum_v (n_v/n)\Psi_{d_{nv}}(P_0)$, the stacked weighting of (e), because `LTMLE`
  reports the pooled mean.
- Targeting: one pooled logistic fluctuation per node, node 1 then node 0, with $H_1$ and $H_2$
  as in SR (b).
- Variance: the stacked curve centred at the pooled estimate, as in (e). It is not JCI App B's
  fold-centred form.

**Source and licence.** JCI Thm 6 (no Donsker condition; bounded $D^*$; a fixed limit), Cor 3 for
estimated $g$, App B Eqs 21 to 24, and Thm 1 ($V(0)\subset V(1)$ holds through the history).
IJB 2.2 and 3.2: $d_{A(1)}$ is learned inside each training fold. They would also nest it inside
each inner fold of a cross-validated selector of the node-0 regression, which K does not build,
so such a selector is refused (refusal table). More than two nodes is blocked, because
AoS Supp B was not obtained (b2). Censoring as part of $A(j)$ is in the source and is admitted
experimental.

**Code.** `longitudinal/estimator.py`, `longitudinal/sequential.py` and per-row masks from K0. A
record per node, like `LearnedRuleRecord`. `_ESTIMATED_RULE` (`interventions/base.py:675`) keeps
refusing `DynamicRegimen(rule_kind="estimated")` and names `LearnedRegimen`.

**Refusals.**

| request | decision | reason |
| --- | --- | --- |
| `repeats > 1` | refuse (b2), remedy `repeats=1` | LTMLE takes the median, which estimates no defined parameter |
| more than two nodes; survival, competing or repeated outcomes; stochastic nodes; `msm=`; SDR; IPSI | refuse (b2) | not built; no source read beyond two nodes |
| `n_folds=1` | refuse (b2) | not built (JCI Thm 5 covers it at two nodes) |
| `weights=`, `id=` | refuse (b2) | no construction checked on the longitudinal path |
| simultaneous band; the one-step targeting option | refuse (b2) | the band reads the median machinery; App B states the logistic fluctuation |
| `SuperLearner` or a `*CV` selector as the node-0 regression | refuse (b2) | its internal risk would read a $d_{A(1)}$ trained on its validation rows |
| declared node bounds; `ratio_trim` | admit, experimental | the target is unchanged, but a trimmed ratio changes the estimator and no cell measures either |
| truncation and refit surfaces; bootstrap | refuse | a refit relearns the rules (F27) |

**Witnesses.**
- W-b1 (reduction): stubs that learn fixed rules equal `DynamicRegimen(known)`.
- W-b2 (locality, mutation): perturbing a validation $Y$ changes no fold's rules. The full-data
  $d_{A(1)}$ mutation does change them.
- W-b3 (scores): each node's pooled score is solved.
- W-b4 (nonzero): the node-0 rule under the learned $d_{A(1)}$ differs from the node-0 rule under
  treat-all at node 1 on a declared share.
- W-b5 (variance identity): the variance equals $n^{-2}\sum_i(Z_i-\hat\psi)^2$, rebuilt from the
  node curves.

**Study** (`learned-regimen-ltmle`).
- Law: two nodes, $L(1)$ affected by $A(0)$, a margin at each boundary, weak-margin diagnostic
  disclosed.
- Truth: refit each fold's rule pair, then g-computation by quadrature over $L(1)$.
- Cells at n = 2,000: correct learners; a misspecified node-1 learner with $g$ correct.
- Controls: rules learned on validation rows (the `ValidationRowRule` pattern; must fail);
  SE × 0.8 (invalid inference); the untargeted plug-in (bias).

**Docs.** `longitudinal-tmle.md` gains "Learned regimens". Also: `scope-and-refusals.md` (Wrong
by construction), removal of roadmap (b) and addition of (b2), `_support_rows.py`, the evidence
page, `index.md` row 27 and the ledger.

## 9. PR order and dependencies

The PRs are serial, because each one edits the `learned.py` table, "Learned rules", the X11
roadmap entry, `_support_rows.py`, `index.md` row 27 and the ledger.

1. **F1 (e).** It moves the shared remedy texts and builds the per-scheme record.
2. **F2 (a).** It depends on F1's record. If the declaration routes both studies together and an
   (a) cell needs a fresh declaration, F1 lands alone and F2 follows.
3. **G (c).** It uses F1's stacked record for stacked contrasts.
4. **H (d).** It changes the `fold_rules` dtype that (n) and G read, and generalises G's path to
   $K$ arms.
5. **I (f).** Independent in code. It comes after H so that the estimand sits on the final record
   shape.
6. **J (j).** It is independent of (e) and can move ahead of G to I if a runner is free.
7. **K0, then K (b).** K takes (e)'s target convention. Its tie to J is wording only.

## 10. Decisions for Eric

**E1. (b) in X11 wave 2, or a row of its own.** K0 and K together are larger than all other
wave-2 parts combined, and K refuses most longitudinal compositions (§8). I recommend keeping it
in X11 as K0 then K, last: the source covers two nodes, and the per-row mask work in K0 is
result-neutral.

**E2. (f) estimated $g$ admitted as experimental.** The coordinator delegated this choice. I
chose to admit it on the regret decomposition rather than open residual (f2a). Confirm, or say
"refuse until reviewed".

## 11. Review findings and fixes

| finding | fix in rev 2 | position |
| --- | --- | --- |
| 1 MAJOR (e) variance | §2: the identity with the cross term; "conservative" dropped; W-e1 rebuilds both terms, with a drop-the-cross-term mutation | agree; checked: the pooled $\varepsilon$ solves only the pooled score |
| 2 MAJOR record and truth | §0, §2 Code: record for every scheme, `fold_weights` $=W_v/W$, weighted W-e2, `learned_rule_truth` generalised and tested, `_combine_repeats` stated as already the mean | agree; checked `tmle.py:2153`, `datasets/treatment_rules.py` |
| 3 MAJOR (e) cluster cell | §2 Study: size increasing in $b_j$, ratio bias rebuilt before the run, key rule declared, fold-evaluated reporting row; stacked fold targeting decided | agree |
| 4 MAJOR (a) | §3: C4a with Donsker $g_n$; remedies name the target change; W-a3 and W-a4 replaced; clipped interpolating control with error count; bound limits published under C5a | agree |
| 5 MAJOR (c) | §4: projection argument with a PR-time $D_g$ check; $\lvert se_L-se_K\rvert$ control; `known_regimes` qualifier; band refused (c2); `reference=` the learned rule; mean versus median stated | agree; I refuse the band instead of admitting it, to keep G small |
| 6 MAJOR (f) control | §6: dedicated wrong-limit law sized from W-f2 at n <= 5,000; `noise_control`; regret uses the refit truth; margin exponent stated; partially exceptional reporting cell; Sec 5.1 tied to repeats | agree |
| 7 MAJOR (j) | §7: rule learners refused (j2); per-level fold rules, record and L4; `_nuisance.py:2088` and companion work; independent of (e); known-rule fold-evaluated cell; $q$-dropping inference control; X28 and bound refusals | agree; checked `_nuisance.py:2088` |
| 8 MAJOR (b) | §8: refusal table including `repeats > 1`; variance centred at the pooled estimate with W-b5; `n_folds=1` reason reworded; selector refusal at node 0; masks in K0 | agree; checked `median_estimates` |
| 9 MAJOR (d) margin | §5: shares and gap from each cell's learner limit; diagnostics for both; W-d4 path confirmed in the PR; correct multinomial $g$; also `_nuisance.py:2088` | agree |
| 10 MINOR stacked strata | §2 Refusals and W-e4 | agree |
| 11 MINOR F routing | F split into F1 (e) and F2 (a), with separate studies | agree, stronger than the fix: two studies remove the coupling |
| 12 MINOR K size | K0 result-neutral PR | agree |
| 13 NIT (f) declaration | `OptimalRuleValue`, `ey_optimal_rule` | agree |
| 14 NIT docs lists | every Docs paragraph names the full list | agree |
| Q4 label | option C, plus: `learner_family` reads a `Pipeline` as adaptive, so the study's learner is a marked parametric class | agree, with that addition |
| Q2 estimated $g$ | admitted experimental (§6) | agree with the reviewer's step; I chose admission over (f2a) |
| R1 MINOR clipped tree uses `q_bounds` | §3: clipping wrapper learner declared; pilot counts errors | agree; a binary outcome refuses `q_bounds` |
| R2 MINOR family key scope | §3: family options under `in_sample` only; unit test keeps a wave-1 row | agree |
| R3 MINOR (f) refusals cite (f2b) | §1 and §6: new residual (f3) for weights, strata and contrasts | agree (coordinator: separate residual) |
| R4 NIT wording | §6 $c = 3$, limit treats nobody, C3 at the limit; §8 selector sentence and "admit, experimental"; §2 weighted variance; §6 E2 contract sentence | agree |
