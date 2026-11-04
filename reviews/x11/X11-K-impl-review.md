# X11 PR K implementation review: the learned two-node regimen for `LTMLE` (part (b))

Reviewed: `git -C /home/user/x11-pr-k diff e6e2c8e6 e06b6e25` (commits `1576e633`, code and
tests, and `e06b6e25`, docs, on branch `x11-pr-k`, stacked on K0 `e6e2c8e6`), against
`X11-wave2-plan.md` rev 2.1 section 8 and row 8 of the section 11 review table,
`X11-source-reads.md` (b), `X11-K0-impl-notes.md`, `X11-K0-impl-review.md`, `CLAUDE.md` and
`X11-K-impl-notes.md`. Format follows `X11-J-impl-review.md` and `X11-K0-impl-review.md`.
Reviewer: Opus, 2026-11-02.

## Verdict

APPROVE WITH CHANGES. There is no blocker. The code estimates
$\sum_v (n_v/n)\Psi_{d_{nv}}(P_0)$. The backward Q-learning inside each training fold follows
the K0 review's fully stratified route, and the longhand L4 test pins it column by column. The
mechanism is fitted after the rules, at each row's own pair. The clever covariates, the pooled
fluctuation order and the pooled-centred variance are the shipped ones, run under the stitched
plan. I ran an end-to-end probe with an independent Monte Carlo truth for each fold's own rule
pair: 100 replicates at $n = 2{,}000$, on the test law. Bias was $-0.0038 \pm 0.0022$, the
empirical SD 0.0221 against a mean SE of 0.0211, coverage 0.92 (Monte Carlo SE about 0.027), and
the untargeted plug-in bias $+0.0114$. The support key cannot match a shipped row. The
provenance rows are correct, and I reproduced the witness for the study that records
`_support.py`.

There are no MAJOR findings. Seven MINOR findings need changes before merge. Four concern the
docs and messages: a wrong reason for the variance choice, mixed node indexing, the
estimated-$g$ condition, and an inaccurate remedy sentence. Two are gaps in witnesses: record
fields and the node-bound path have no test. One is a hole in the selector refusal.

## Statistics

- **Target.** `_pooled_targeting` reports the mean of the targeted node-1 values over all rows.
  Each row's value comes from the fold that held it out, so the estimate is the fold-size-weighted
  mean of fold values. `test_the_record_reports_weights_shares_and_gaps` checks this identity to
  1e-12. The target is (e)'s stacked $\sum_v (n_v/n)\Psi_{d_{nv}}$, as the plan says. It differs
  from JCI App B's $(1/J)\sum_j$ only when the folds are unequal.
- **Node 2, per $a_0$, on training rows.** `_learn_in_fold` calls `_single_arm_predictions` at the
  horizon. That is the only node K0's guard now admits. It uses the observed node-1 plan and
  `fit_rows = train & (A_1 = a_0)`. Column $a_1$ is therefore the regression of $Y$ on the
  history among training rows with $(A_1, A_2) = (a_0, a_1)$ that are uncensored through node 2.
  Every row is predicted. This is $\bar Q_{v,2}(H_2, a_0, a_1)$. The outcome design holds no arm
  block, so the stratification carries the arm, which is right under K0's finding 1. The
  blip is masked to rows at risk at node 2, and the rule is $1\{\text{blip} > 0\}$, with ties and
  `nan` going to arm 0.
- **Node 1 pseudo-outcome at the learned $d_{A(1)}$.** The carried value is
  `arms[rows, rule]`: row $i$'s own stratum-$a_0$ prediction at its own $d^{a_0}_2(H_{2,i})$, on
  rows at risk. `_fit_node_regression` then fits on the branch plan $[a_0, d^{a_0}_2]$ with
  `fit_rows=train`. The branch masks limit the fit to training rows with $A_1 = a_0$ that are
  uncensored after node 1. Each fit row is therefore a row of its own $a_0$ branch, and the
  carried value it regresses is that branch's. My mutation N4 carries the other arm of the
  stratum, and L4 fails. N3 fits node 1 under the observed plan, pooling both $a_0$, and L4 and
  W-b4 fail. $d_{A(0)}$ is the argmax of the two branch regressions, predicted from $L_1$ on every
  row, with ties to 0. $d_{A(1)}$ is `second_rules[rows, chosen]`, the second rule of the arm
  that $d_{A(0)}$ picks. My N8 takes the other arm's second rule, and L4 fails. Both rules are
  functions of the covariate history, as K0's finding 3 premise requires: $d_0$ reads $L_1$, and
  $d_1$ reads $(L_1, L_2)$ through $d_0(L_1)$.
- **Locality.** Every regression in `_learn_in_fold` fits on `train` only, with
  `Folds.single`. My N13 trains on the validation rows instead, and W-b2 and L4 fail.
- **Mechanism at each row's pair.** `_fit_draw` learns the rules first and sets
  `plans = (plan.with_assignment(rules.stitched()),)`. Only then does it call `_fit_mechanism`,
  so the out-of-fold $g$ is evaluated at the stitched plan. That is K0 finding 2's requirement.
  The out-of-fold $g$ of row $i$ is trained on the other folds, which is the CV-TMLE $g_{nj}$.
  M5 (placeholder plan) fails W-b1 and W-b3.
- **$H_1$, $H_2$ and the fluctuation order.** The clever covariate is the shipped
  `following(t) / cumulative[t-1]`, with $A(j)$ = (treatment, uncensored). That is SR (b)'s
  $H_1 = I(A(0)=d_{A(0)})/g_{A(0)}$ and $H_2 = I(\bar A(1)=d)/\prod g$. W-b3 rebuilds it from an
  independent `fit_mechanism` call at the stitched plan, to 1e-12. One pooled logistic $\varepsilon$
  is fitted per node, node 2 and then node 1, which is App B Eqs 21 to 24.
- **Variance.** It is $\frac{1}{n(n-1)}\sum_i (Z_i - \hat\psi)^2$, centred at the pooled
  estimate, as plan row 8 asks. W-b5 rebuilds $Z$ from the steps and checks both the mean-zero
  identity and the factor. Is it valid under Thm 6? Write $\hat\psi_v$ for fold $v$'s mean of
  $Z$. The stacked sum equals the fold-centred sum plus
  $\sum_v n_v(\hat\psi_v - \hat\psi)^2$. The added term is $O_P(1)$ in the sum, so it is $O_P(1/n)$
  in the mean square, when the fold rules share the fixed limit $d_1$ that Thm 6 assumes. So
  the stacked form is never smaller than the fold-centred form. Both are consistent for
  $P_0 D^*(d_1, Q_{d_1}, g_0)^2$ under Thm 6's
  $\max_j P_0\{D^*_{nj} - D^*(d_1, \ldots)\}^2 \to 0$. With an estimated $g$, the curve omits
  Corollary 3's $D_g$. It is then the influence curve when $\bar Q$ is consistent, and
  conservative when $g$ is a maximum-likelihood fit in a correct model. The docs do not state
  that condition (finding 3).
- **End-to-end probe** (run for this review; scratch only). For each replicate, I re-ran
  `_learn_in_fold` on the panel augmented with 200,000 Monte Carlo units at each first-node arm.
  The training rows were the fit's own, and the rules on the observed rows matched
  `fold_rules` exactly. I then computed $\Psi_{d_{nv}}$ from the law's closed-form outcome mean
  at $A_1 = d_0(W)$, $L_2^{d_0}$ and $A_2 = d_1$, and weighted by $n_v/n$. The results are the
  numbers in the verdict. They are consistent with a valid interval for the stated target. The
  targeting removes about two thirds of the plug-in bias.
- **Censoring, `node_bounds`, `ratio_trim`.**
  - Censoring enters as part of each $A(j)$. It enters the fit rows, the at-risk masks and the
    clever covariate, and L4 uses the longhand `complete` and `observed` sets.
  - `node_bounds` reaches the Q-learning regressions (`bounds.get(2)`, `bounds.get(1)`) and the
    recursion. Nothing tests the first path (finding 6).
  - `ratio_trim` is applied once over the pooled out-of-fold ratios at the stitched plan. It
    reads $d_1$ on rows that did not follow $d_0$, which the code evaluates, as the docs say.
  - All three read experimental. None of them changes the estimand. That is honest.

## Witnesses

- **W-b1** has power for the reduction. The stub returns the known fit's assignment, and the
  fit's estimate, curve, every step array and $\varepsilon$ are then equal bit for bit. The stub
  hands every fold the same rule pair. So W-b1 does not exercise the path where folds disagree.
  W-b1b covers that path for the initial values, and W-b3 covers it for the clever covariate and
  the scores. No test reproduces the targeted values with a fold-varying rule against an
  independent longhand (finding 5).
- **No Gateaux module: acceptable.** With fixed fold rules, the per-fold functional is the
  known-rule $\Psi_d$, whose curve the dynamic-rule oracle covers. The stacked object with
  fold-specific rules is not the pathwise derivative of a fixed functional. It equals the
  oracle's curve only in the fixed-limit asymptotics, so an exact-law Gateaux check has no exact
  target here. The skip is fine, provided finding 5 closes the fold-varying targeting gap.
- **W-b2** has power. My N13 (training on validation rows) fails it. Its in-test mutation, a
  second-node rule fitted on every row of its stratum, moves fold 0's rules by 0.10.
- **W-b3** has power. The mutation reads fold 0's rule in every row's clever covariate, and the
  score rises above 1e-3. The premise is that folds disagree on more than 5% of rows. W-b1b
  checks it.
- **W-b4** is the nonzero witness for the injected carried value. The node-1 rule under the
  learned $d_{A(1)}$ differs from the one under treat-all on 0.28 to 0.49 of the rows. M1 and my
  N3 fail it.
- **W-b5** pins the factor and the centring. Its "fold-centred differs" assertion is a premise
  check, which is fine.
- **Terms that vanish at the truth.**
  - The $a_0$ stratification of node 2 has its premise: the two branches' blips differ in sign
    on more than 5% of rows.
  - The learned-versus-fixed second rule has W-b4.
  - Each row's own rule in $H$ has W-b3.
  - Censoring is nonzero in the law, about 10% at each node, with covariate-dependent factors.
  - The tie rule has no witness. With continuous learners it is measure-zero, apart from a
    clipped node-1 prediction at 0 or 1 under both arms. That is a NOTE (finding 10).
- **Mutations run for this review** (scratch copy of `e06b6e25`, restored and deleted afterwards;
  40 tests in the new file):

  | mutation | result |
  | --- | --- |
  | N1 node-2 `rule_disagreement` over all rows instead of rows uncensored after node 1 | **0 failed** (finding 6) |
  | N2 node bounds dropped from both Q-learning regressions | **0 failed** (finding 6) |
  | N3 node-1 regression under the observed plan (both $a_0$ pooled) | 2 failed (L4, W-b4) |
  | N4 carried value at the other arm of the stratum | 1 failed (L4) |
  | N8 second rule taken from the arm $d_0$ did not choose | 1 failed (L4) |
  | N13 rules learned on each fold's validation rows | 2 failed (L4, W-b2) |
  | N14 recorded node-2 blip taken from the $a_0 = 0$ branch on every row | **0 failed** (finding 6) |

  The implementer's M1 to M9 cover the carried value, the strata, the fit rows, the fold
  assignments, the mechanism plan and the node-2 treated share. Mine add the node-1 branch
  masks, the chosen arm, and the training and validation swap, and they find three unpinned
  record paths.

## Refusals

| request | plan | code | judgement |
| --- | --- | --- | --- |
| `repeats > 1` | refuse (b2), `repeats=1` | refused before any learner, remedy `Set repeats=1` | correct, tested |
| more than two nodes; survival, competing, repeated | refuse (b2) | data refusals 1 to 3 | correct, tested |
| stochastic nodes | refuse (b2) | a regimen beside it is refused; `LearnedRegimen` builds none | correct reading, tested |
| `msm=` | refuse (b2) | refused, `Omit msm=` | correct, tested |
| SDR, IPSI, baselines | refuse (b2) | any `_estimator != "tmle"` | correct. SDR and `SequentialGComputation` tested; I confirmed IPSI refuses with the same message; add it to the test (finding 9) |
| `n_folds=1` | refuse (b2), Thm 5 | refused, names Thm 5 | correct, tested |
| `weights=`, `id=` | refuse (b2) | refused | correct, tested |
| Markov order | (K0 finding 3) | refused | correct, tested |
| band; one-step targeting | refuse (b2) | lone regimen (no band); hazard and one-step refused | correct, tested |
| selector as node-0 regression | refuse (b2) | `SuperLearner`, `*CV`, Pipeline step, `.estimator`, default library | right intent. `TransformedTargetRegressor(regressor=LassoCV())` is admitted (I ran it), as is a `SequentialFeatureSelector` step (finding 7) |
| node bounds, `ratio_trim` | admit, experimental | admitted, experimental | correct, tested only to run (finding 6) |
| truncation, refit, bootstrap | refuse (F27) | `refit()`, `_refit_bound`, `longitudinal_truncation_curve`, `n_bootstrap` | correct. Every refit consumer I found (`refute`, both simulated-confounding paths, `omitted_variable`, `structural.py`) goes through `estimator.refit` and is refused |
| `rule_kind="estimated"` | keep refusing, name `LearnedRegimen` | text updated | correct, tested |

Deviations:

- **The default library is refused.** It is a `SuperLearner` at node 1, so this follows from the
  plan's reason. Agree. The remedy text is wrong when `outcome_learner` is set (finding 4).
- **Known mechanisms and stopping rules are admitted.** Neither changes the estimand, both read
  experimental, and `treatment_probabilities=` is checked against the mechanism factor at the
  stitched arm. Agree.
- **A regimen beside it is refused.** Agree. This is how the plan's band refusal is built, and it
  avoids an unwitnessed joint curve.
- **The outcome learner at node 2 is not checked for a selector.** Agree for the Q-learning
  regression, because its outcome holds no rule. The estimator's node-2 regression under the
  fold pair selects its rows by $d_v$, which was learned on the same training rows. That moves
  only the follower set, not the outcome, so the IJB nesting concern does not apply.
- **A continuous outcome is admitted** under the shipped `q_bounds` rule. I ran one, and it fits
  and reads experimental. The rule is invariant to the outcome scaling. Neither the docs table
  nor the tests mention it (finding 9).

## Support key

`regimen_kinds` returns `{"learned"}` for a plan whose regimen has `learned is True`, and skips
the static, stochastic, MTP and tilt branches. Only `LearnedRegimen` defines `learned` (a
`ClassVar`). The family axis matches by subset (`differing_axes`), so a key whose family holds
`learned` is covered only by a row whose family lists it. No row does: `_support_rows.py` never
names it, and the row helper takes `regimens` explicitly, so it never expands `REGIMEN_KINDS`.
The test asserts this. A static plan cannot pick up `learned`, and a learned plan cannot pick up
`static`. No accidental match is possible.

## Allow-list entries

1. **`_LEVEL_READERS[("longitudinal/learned.py", "refuse_learned_regimen_data")]`: justified.**
   The read is `len(data.treatment_levels[time - 1])` in
   `node_kind(time) != "categorical" or len(...) != 2`. A non-categorical node short-circuits
   before the read. A mixed node's entry raises `CapabilityError` on read in any case, so the
   reader fails closed. The reason text is accurate.
2. **`_LEVEL_READERS[("longitudinal/learned.py", "learned_regimen_record")]`: justified.**
   Inside `fit`, it runs only after `refuse_learned_regimen_data`, so both nodes are categorical
   and binary. It is a module-level public function in `learned.__all__` and is callable on any
   data. A mixed node would raise on the read, so it still fails closed. Keep it.
3. **`RESULT_SURFACE["learned_regimen"]` → `test_repeats_are_refused_for_a_learned_regimen`:
   justified.** `repeats > 1` is refused before any learner, so `LongitudinalResult.learned_regimen`
   reads `repeats[0]` and no combination rule exists to witness. The witness fails if the
   refusal is removed. This matches how `bootstrap` points at its refusal test.

## Provenance

- `interventions/base.py`: the diff changes only string literals in `_ESTIMATED_RULE`. The base
  hash `3b9db319…` appears in exactly the three manifests that the rows name
  (`learned_rule_arms`, `learned_rule_contrast`, `learned_rule_optimal_value`). The branch hash
  `9655e2bf…` matches the file. No study declares `rule_kind="estimated"`.
- `_support.py`: the base hash `36aa77ee…` appears only in `learned_rule_optimal_value`. The other
  recorded `_support.py` hashes (`07a969fb…`, `9ac8cc28…`) were already stale on the base, as the
  notes say. The branch hash `a4cb8582…` matches. The new branch fires only on a longitudinal plan
  with `learned is True`, and a point study never calls `regimen_kinds`.
- **The witness is a base-versus-branch refit**, as K0's finding 7 asked. I reproduced it for
  `learned-rule-optimal-value`: `draw_and_fit(replicates=2, n=500, n_jobs=1)` under
  `git archive e6e2c8e6` and under the branch. Both give one SHA-256 (`9d9a3521…`) over the
  2 × 20 replicate table at 17 significant digits. My serialisation differs from the
  implementer's, so the digest differs from `8c3c925c…`, but the equality holds.
- **Nothing else moved.** `estimator.py`, `study.py`, `_support_rows.py`, `_summary.py`,
  `vocabulary.py` and `longitudinal/__init__.py` have no manifest that records their base hash.
  The recorded `estimator.py`, `study.py` and older `base.py` hashes were already stale.
  `learned.py` is new and in no block. `test_study_provenance.py`, `test_support_rows.py` and
  `test_longitudinal_repeats.py` pass on the branch (665 passed).

## Persistence, record and summary

- `LearnedRegimenRecord` is a frozen dataclass (`eq=False`) with numpy fields. It sits on
  `LongitudinalRepeat` and survives `save`/`load` and `dumps`/`loads`, which are tested.
  `fold_rules` is `int8 (V, n, 2)` and `fold_blips` is `(V, n, 2)`. Both match `LearnedRules`.
- The node-1 treated shares and gap quantiles, the node-2 treated share (the rows at risk under
  each fold's own $d_0$), the fold weights and `rule_disagreement` at node 1 are checked against
  longhand. Node 2's gap quantiles, `fold_blips[..., 1]` and node 2's `rule_disagreement` are not
  (finding 6).
- At node 2, `rule_disagreement` counts a row whenever the folds' second-column codes differ.
  That includes rows where the folds chose different first-node arms. So it mixes node-1 and
  node-2 disagreement (finding 10).
- The summary prints `describe()` and `RULE_FOLLOWERS`. `plan_words` gives "a rule learned in each
  training fold at every time point". Both are accurate.
- Docstrings follow CLAUDE.md. Fields are under `Parameters`, and property attributes are listed
  by name and type only. `LearnedRegimen`'s example runs.

## Findings

### 1. MINOR: the docs give a wrong reason for preferring the pooled-centred variance

`longitudinal-tmle.md`, "Learned regimens", says the fold-centred form of Appendix B "applies
when each fold value carries its own target". Each fold value here does carry its own target,
$\Psi_{d_{nv}}$. So the sentence argues for the form the PR rejects. The real relation is the
decomposition above: the stacked form adds $\sum_v (n_v/n)(\hat\psi_v - \hat\psi)^2$. That term
is never negative and is $O_P(1/n)$ under Thm 6's fixed limit. So both forms are consistent, and
the stacked one is the larger.

Required change: replace the sentence. Suggested text: "It is the fold-centred form of
Appendix B plus the spread of the fold means around $\hat\psi$, so it is never smaller. Under
Theorem 6's fixed limit the spread is $O_P(1/n)$, and both forms estimate the same variance. The
fit uses the pooled-centred form for its stacked target, as the point-treatment report does."
The W-b5 comment and the module docstring do not repeat the claim and need no change.

### 2. MINOR: the docs section mixes node 0/1 and node 1/2 indexing

The formula paragraphs use $d_{nv,0}, d_{nv,1}$ and say "node 1 and then node 0". The record
paragraph says "At node 2". `LearnedRegimenNode.node` is 1 or 2, `describe()` prints "Node 1"
and "Node 2", and the module docstring says "node 2 then node 1". "node 0" appears nowhere else
on the page.

Required change: number the nodes 1 and 2 throughout the section, with $d_{nv,1}, d_{nv,2}$ and
"node 2 and then node 1". Name $A(0), A(1)$ only where the text cites JCI's notation, and say
there that node $t$ is JCI's $A(t-1)$.

### 3. MINOR: the estimated-$g$ condition is missing from the coverage claim

"The interval covers it under the conditions of that paper's Theorem 6 ..., with Corollary 3 for
an estimated mechanism." With an estimated $g$, Corollary 3's curve adds $D_g$, which the fit's
curve omits. The point-treatment page states the condition (C4: a conservative interval from a
maximum-likelihood mechanism fit in a correct model).

Required change: add one sentence. With an estimated mechanism, the reported curve omits
Corollary 3's $D_g$ term. It is the influence curve when the outcome regressions are
consistent, and conservative when each fold's mechanism is a maximum-likelihood fit in a correct
model.

### 4. MINOR: the selector refusal says the default is a Super Learner when it is not

`refuse_learned_regimen_settings` ends with "A pseudo_learner of None takes the default Super
Learner." `_pseudo_learner` falls back to `outcome_learner` before the library. I fitted with
`pseudo_learner=None, outcome_learner=LassoCV()`. The message names `LassoCV`, then states the
false default.

Required change: say "A pseudo_learner of None takes outcome_learner, or the default Super
Learner when that is None too." Alternatively, print that sentence only when both are `None`.
Assert the corrected text in `test_the_default_first_node_learner_is_a_selector`, and add a case
with `outcome_learner=LassoCV()`.

### 5. MINOR: no witness reproduces the targeted values when folds hold different rules

W-b1 stubs one common pair, so the bit-for-bit reduction never sees fold-varying assignments in
`_pooled_targeting`. W-b1b checks only the initial values, and W-b3 the clever covariate and
scores. The path the estimator runs, different pairs per fold through one pooled fluctuation,
has no end-to-end longhand.

Required change: add a W-b1c. Stub `learn_fold_rules` with fold-specific known pairs, for
example $(1\{W_1 > c_v\}, 1\{L_2 > -0.1\})$ with $c_v = 0, 0.2, 0.4$. Rebuild the pooled
targeting by hand: take each held-out row's initial value from W-b1b's per-fold
`untargeted_recursion`, and $H_t$ from `fit_mechanism` at the stitched plan. Fit node 2's
$\varepsilon$ with a logistic GLM with offset, carry, then fit node 1. Compare `targeted`, `psi`
and the curve to 1e-8. A mutation that targets each fold with its own $\varepsilon$, or that
reads fold 0's initial values, must fail it. Reusing the longhand in
`tests/unit/test_pooled_longitudinal_targeting.py` is fine.

### 6. MINOR: three record fields and the node-bound path of the Q-learning have no test

My mutations N1 (node-2 `rule_disagreement` over all rows), N14 (node-2 `fold_blips` from the
wrong branch) and N2 (node bounds dropped from both Q-learning regressions) pass all 40 tests.
The node-bound admission test checks only that the fit runs and reads experimental. Yet the docs
say that bounds "change the estimator", which includes the rules.

Required change:
- In `test_the_record_reports_weights_shares_and_gaps`, check `fold_blips[fold, :, 1]` against
  `second_node_blips[fold][rows, fold_rules[fold, :, 0]]`. Check node 2's `gap_quantiles` on the
  node-2 at-risk rows, and node 2's `rule_disagreement` over rows uncensored after node 1.
- For node bounds, use a bound that binds on the node-2 Q-learning predictions. Assert that
  `_learn_in_fold` with the bound gives the blips of a longhand with the bound applied, or at
  least that they differ from the unbounded blips. N2 must then fail.

### 7. MINOR: the selector check misses wrappers that are not a Pipeline or `.estimator`

`_is_selector` recurses into `steps` and `estimator` only. I fitted
`TransformedTargetRegressor(regressor=LassoCV())` as `pseudo_learner`, and it ran and read
experimental. A `SequentialFeatureSelector` step, which has internal `cv` and no `CV` suffix,
also passes. `StackingRegressor` happens to be rejected earlier, by `_validate_learner`.

Required change: decide from `get_params(deep=True)`. Treat a learner as a selector if it, or any
estimator-valued parameter, is a `SuperLearner`, has a class name ending in `CV`, or has a
non-`None` `cv` parameter. Add `TransformedTargetRegressor(regressor=LassoCV())` and a
`SequentialFeatureSelector` pipeline to the parametrized refusal test.

### 8. NOTE: the study is not declared, as for J

The plan's `learned-regimen-ltmle` study (with its truth, cells and controls) is not in this PR.
The docs, `_support_rows.py` and the roadmap say that every fit reads experimental until the
study registers. That is accurate, and it follows J's precedent. The end-to-end probe above
suggests the study's correct-learner cell will pass at $n = 2{,}000$ on a law like the test's. The
truth construction I used (re-learn each fold's pair on the panel augmented with Monte Carlo
units at each first-node arm, then check that the observed-row rules equal `fold_rules`) is a
workable template for the plan's "refit each fold's rule pair, then g-computation" truth.

### 9. NOTE: two admitted or refused cases lack a test

- IPSI is refused through the `_estimator` check. I confirmed the message, but
  `test_another_estimator` covers only `SDR` and `SequentialGComputation`. Add `IPSI`.
- A continuous outcome with `q_bounds` is admitted and runs. Add a smoke test, and add
  "a continuous outcome with `q_bounds=`" to the experimental row of the docs table.

### 10. NOTE: smaller points

- Node 2's `rule_disagreement` counts rows where the folds' first-node arms differ, because the
  second column is the second rule of the chosen arm. Say so in the `LearnedRegimenNode`
  docstring and the docs, or compute it per branch.
- The tie rule (`> 0`, `nan` to 0) has no witness. A stub node-1 learner that returns equal
  predictions under both arms would pin "a tie assigns arm 0" at both nodes. This is optional.
- The Q-learning clips node-2 predictions to `(0, 1)`, while the estimator's recursion uses its own
  clip. For a binary outcome these agree. Under a `q_bounds` scale the scaled outcome lies in
  [0, 1], so they agree there too. No change needed. Name it in a comment.
- The docs and the evidence row quote observed values (0.21 and 0.15, 0.10, 0.28 to 0.49, 0.4%),
  while the tests assert thresholds (> 0.02, > 0.15, > 1e-4). Quote the thresholds as the
  guarantee, or keep the values and label them as the values observed at seed 1.
- The notes do not report a run of `nox -s docs`. Run it before handoff, as CLAUDE.md asks.

## Tests

The tests are not tautological where it matters.
- L4 is a pure scikit-learn longhand of the whole Q-learning on each fold's training rows, built
  without the fitting code.
- W-b1 compares against an independent `DynamicRegimen` fit.
- W-b2 perturbs the data, not the code.
- W-b3 refits the mechanism through a separate call and rebuilds $H$.

`test_the_record_holds_the_rules_the_fit_learned` compares the record with a second production
run of `learn_fold_rules`. That is a wiring and determinism check, and L4 carries the
correctness. W-b5's fold-centred comparison is a premise. The refusal tests patch
`learn_fold_rules` and `fit_mechanism` to fail, so each refusal is shown to come before any
learner.

I ran the new file with the touched shared files (`test_longitudinal_mixed_node.py`,
`test_regimen_rule_declarations.py`, `test_rule_and_intervention_declarations.py`): 376 passed in
13 s at `-n 4`. `test_longitudinal_repeats.py`, `test_support_rows.py` and
`test_study_provenance.py` gave 665 passed. `python -m tests.prose` reports no unjudged finding
in the changed text. Every mutation and probe ran on scratch copies, which I deleted afterwards.
The repository is unchanged.
