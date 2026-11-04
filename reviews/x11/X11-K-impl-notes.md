# X11 PR K (part (b)): implementation notes

Branch `x11-pr-k` in `/home/user/x11-pr-k`, stacked on K0 (`e6e2c8e6`, unmerged). Not pushed.

| commit | content |
| --- | --- |
| `1576e633` | `LearnedRegimen`, `longitudinal/learned.py`, estimator wiring, support kind `learned`, refusals, tests, allow-list rows, provenance rows |
| `e06b6e25` | docs: longitudinal-tmle.md "Learned regimens", scope-and-refusals, roadmap (b) → (b2), evidence.md, index.md row 27, API pages |

Spec: plan rev 2.1 §8 and §11 row 8, with the K0 review's fully stratified route.

## Construction (`src/cleverly/longitudinal/learned.py`)

- `LearnedRegimen(label="learned regimen")`: frozen declaration, `learned = True`. Must be the
  only regimen of the fit (instance, one-entry mapping, or one-entry sequence).
- Per training fold (`_learn_in_fold`), inside the fold's untargeted recursion on its training rows:
  1. Node 2, per first-node arm $a_0 \in \{0,1\}$: `_single_arm_predictions` at the horizon under
     the observed-node-1 plan, fit rows = training ∩ $A_1 = a_0$ (∩ at risk). Blip → rule
     $1\{\text{blip}>0\}$, tie to arm 0.
  2. Carried value per row = that arm's node-2 prediction at the per-arm rule
     `arms[rows, rule]`, on the at-risk rows.
  3. Node 1 under the static branch $a_0$: `_fit_node_regression` on every training row with the
     branch plan `[a0, rule_a0]`; `first[:, a0] = node.initial`.
  4. $d_0$ = argmax over the two columns (tie to 0); $d_1$ = the per-arm rule at the chosen arm,
     evaluated on every uncensored row (so `ratio_trim` sees node-2 codes on non-followers).
- `fit_learned_regimen`: `untargeted_fold_recursions` with
  `FoldRecursionCell(..., fold_assignments=rules.assignments)` (K0 hook), `_pooled_targeting`
  (one pooled logistic fluctuation per node, node 1 then node 0), `_finish_regimen_fit`.
- The mechanism is fitted **after** the rules, at `plan.with_assignment(rules.stitched())`, so
  $H_t$ reads each row's own rule (mutation M5 catches the placeholder plan).
- Variance: $\frac{1}{n(n-1)}\sum_i (Z_i-\hat\psi)^2$, i.e. the plan's $n^{-2}\sum(Z-\hat\psi)^2$
  times $n/(n-1)$, the centred rule F1 ships for the stacked point-treatment report.
- Record: `LearnedRegimenRecord(label, seed, fold_sizes, nodes, fold_rules (V,n,2) int8,
  fold_blips)`, properties `n_folds`, `fold_weights` ($n_v/n$), `target`, `quantile_levels`,
  `describe()`. `LearnedRegimenNode(node, treatment, arms, treated_shares, gap_quantiles,
  rule_disagreement)`. Node-2 at-risk set = uncensored after node 1 and $A_1 = d_0$. Exposed as
  `result.learned_regimen` / `LongitudinalRepeat.learned_regimen`; the summary prints `describe()`.
- Support: `REGIMEN_KINDS` gains `"learned"`; `regimen_kinds` returns it for a learned plan. No
  row holds it, so every fit reads experimental. Comment added in `_support_rows.py`.
- `_ESTIMATED_RULE` (`interventions/base.py`) still refuses `rule_kind="estimated"`; its last
  sentence names `DynamicRegimen(rule_kind='estimated')` and its alternative names
  `LTMLE(regimens=LearnedRegimen())`. `study.py`'s longitudinal LEARNED_RULE_ESTIMANDS refusal
  now says the learned two-node regimen has no study estimand (X11 (b2)) and names `LearnedRegimen`.

## Refusals (all `IMPLEMENTATION_GAP`, each with a remedy and a test in `TestSettingRefusals`, `TestDataRefusals`, `TestRefitSurfaces`)

| request | roadmap | remedy |
| --- | --- | --- |
| `SDR`, `SequentialGComputation` (any non-`tmle` engine; covers IPSI) | X11 (b2) | `LTMLE` |
| `msm=` | X11 (b2) | omit `msm=` |
| `survival_model=` / `targeting="one_step"` | X11 (b2) | `targeting='iterative'` |
| `repeats > 1` | X11 (b2) | `repeats=1` |
| `n_folds=1` (Thm 5 named) | X11 (b2) | `n_folds >= 2` |
| `n_bootstrap > 0` | F27 | `n_bootstrap=0` |
| `SuperLearner`, `*CV` class, Pipeline step / `.estimator` that is one, and the default library, as `pseudo_learner` | X11 (b2) | pass one learner |
| another regimen beside it (static, stochastic, rule, sequence) | X11 (b2) | fit it alone |
| survival / competing / repeated outcome; held treatment; ≠ 2 nodes; non-binary or non-categorical node | X11 (b2) | per message |
| `weights=`, `id=`, Markov order | X11 (b2) | omit |
| `refit()`, `longitudinal_truncation_curve`, `_refit_bound`, `refute(..., tests=("subset",))` | F27 | — |

Admitted, experimental (tested): censoring after each node, `node_bounds=`, `ratio_trim=`,
`stopping="sample_size"`, `treatment_probabilities=` (checked against the mechanism factor).

## Witnesses (law: n = 1000, V = 3, logistic learners, `LinearRegression` pseudo learner)

| id | check | observed |
| --- | --- | --- |
| L4 | each fold's stored pair = longhand sklearn backward Q-learning on its training rows, column by column | exact |
| W-b1 | stub `learn_fold_rules` returning $(1\{W_1>0.2\}, 1\{L_2>-0.1\})$ = known `DynamicRegimen` fit | bit for bit |
| W-b1b | each held-out row's stitched initial = `untargeted_recursion` under its own fold's pair | allclose |
| W-b2 | fold-0 validation-$Y$ perturbation: fold 0's rules and blips unchanged; other folds move | 0.206, 0.1535 (> 0.02) |
| W-b2 mutation | node-2 fitted on every row of its stratum (full-data $d_{A(1)}$) | fold 0 moves 0.1035 (> 0.02) |
| W-b3 | clever covariate rebuilt; independent `fit_mechanism` at the stitched plan equals the stored cumulative; pooled scores | −3.7e-12, 2.3e-15 (< 1e-8) |
| W-b3 mutation | clever covariate at fold 0's rule for every row | max score > 1e-3 |
| W-b4 | node-1 rule under learned $d_{A(1)}$ vs under treat-all at node 2, per fold | 0.28, 0.49, 0.40 (> 0.15) |
| W-b5 | $Z$ rebuilt; mean(Z−ψ) = −3.7e-12; se² = Σ(Z−ψ)²/n² · n/(n−1) (rel 1e-10); fold-centred form differs | rel 0.0044 (> 1e-4) |

Other tests: record shares/gaps/disagreement against longhand, describe() in the summary,
experimental label and `learned` kind with no `LONGITUDINAL_ROWS` row, one estimate,
`simultaneous` is None, label handling, `learned_regimen_in`, save/load and dumps/loads.
40 tests in `tests/unit/test_longitudinal_learned_regimen.py`, about 4 s at `-n 4`.

Production mutations (scratch, restored and `cmp`-verified), each caught:

| mutation | failing tests |
| --- | --- |
| M1 carried value at treat-all | W-b4, L4 |
| M2 node-2 strata pooled | W-b4, L4, W-b3, W-b1b |
| M3 node-2 fitted on every row | W-b2, L4, W-b1b |
| M4 no fold assignments | W-b1b |
| M5 mechanism at the placeholder plan | W-b1, W-b3, known mechanism |
| M7 every row reads fold 0 | record, W-b3 |
| M8 node-2 share over all held rows | record |
| M9 second rule of the fixed arm 1 | L4 |

No Gateaux test: with fold rules held fixed W-b1 reduces bit for bit to the known
`DynamicRegimen` path, which `test_influence_gateaux_longitudinal.py` and
`test_influence_gateaux_longitudinal_policy.py` (`_rule_regimen`) already cover.

## Shared allow-list entries (for review)

1. `tests/unit/test_longitudinal_mixed_node.py::_LEVEL_READERS`:
   - `("longitudinal/learned.py", "refuse_learned_regimen_data")`: checks `node_kind(t) ==
     "categorical"` before `len(treatment_levels[t-1])` (short-circuit).
   - `("longitudinal/learned.py", "learned_regimen_record")`: runs only after
     `refuse_learned_regimen_data`, so both nodes are categorical binary.
2. `tests/unit/test_longitudinal_repeats.py::RESULT_SURFACE`: `"learned_regimen"` →
   `test_repeats_are_refused_for_a_learned_regimen` (the refusal of `repeats > 1`).

## Provenance

`tests/canonical/provenance-revisions.md`, "Study module edits after a run", four result-neutral rows:
`interventions/base.py` for `learned-rule-arms`, `learned-rule-contrast`,
`learned-rule-optimal-value` (recorded `3b9db319…`, current `9655e2bf…`), and `_support.py` for
`learned-rule-optimal-value` (recorded `36aa77ee…`, current `a4cb8582…`). Witness:
`draw_and_fit(replicates=2, n=500, n_jobs=1)` of the three studies under `git archive e6e2c8e6`
and under the branch hash to one SHA-256, `8c3c925c…332c5f`, over every replicate row at 17
significant digits. The `_support.py` hashes recorded by `learned-rule-arms`,
`learned-rule-contrast` and `learned-rule-in-sample` were already stale on the base with no row;
this PR does not add rows for that pre-existing drift.

## Tests run (`-n 4`)

- All `tests/unit` files matching ltmle / longitudinal / sequential / `test_support_` /
  capability / provenance / rule declarations / learned-rule refusals: 5627 passed, 1 skipped,
  2 failed before the allow-list rows; both fixed and rerun green.
- `test_documentation_*.py`, `test_study_provenance.py`, `test_support_rows.py` and the new file:
  4534 passed after the API pages were added.
- `ruff format .`, `ruff check .`, `mypy`: clean. `python -m tests.prose`: no unjudged finding;
  `--update` leaves the ledger unchanged (no new `accepted:` rows needed).
- `sphinx-build -W --keep-going`: the only warnings are intersphinx `ref.term` / `ref.ref`
  lookups (no network inventories in this container), the same on every page. No numpydoc or
  link warning from this change. `nox -s docs` itself was not run (it reinstalls the env).

## Deviations and decisions

- **Lone regimen.** Any regimen beside `LearnedRegimen` is refused (X11 (b2)), so the
  simultaneous band is never formed; `result[...].simultaneous` is None. That is how "refuse the
  simultaneous band" is implemented.
- **"Stochastic nodes"** read from the plan's refusal table as a regimen composition: a
  stochastic regimen beside it is refused, and `LearnedRegimen` itself never builds a stochastic
  node. A non-binary or continuous node is refused by the data check.
- **Selector check** reads the resolved `pseudo_learner` (the node-0 regression), so the default
  learner library (a SuperLearner) is refused too; the remedy says to pass one learner. The
  outcome learner at node 2 is not checked: its rule is not nested in an inner fold.
- **Variance factor** $n/(n-1)$ on top of the plan's $n^{-2}\sum(Z-\hat\psi)^2$, matching F1's
  stacked report; W-b5 asserts both forms.
- **Known mechanisms** (`treatment_probabilities=`) and stopping rules are admitted experimental;
  the plan did not list them.
- **No Gateaux module** (see above).
- **study.py text** changed so the longitudinal learned-rule estimand refusal names
  `LearnedRegimen`; it still contains "X11 (b)", which `test_learned_rule_refusals.py` matches.
- **API exports**: `LearnedRegimen`, `LearnedRegimenRecord`, `LearnedRegimenNode` from
  `cleverly.longitudinal`, listed in `docs/api/interventions.md` and `object-index.rst`.
- The study `learned-regimen-ltmle` is not declared.

## Review fixes (`31f67225`)

Against `X11-K-impl-review.md` (APPROVE WITH CHANGES). MINOR 1 to 7 fixed as specified, with the
cheap parts of notes 9 and 10. Note 8 (the study) is left for the study step.

| finding | change |
| --- | --- |
| 1 variance reason | "Learned regimens" now says the stacked form is the fold-centred form of App B plus the spread of the fold means around ψ̂, so never smaller, O_P(1/n) under Thm 6's fixed limit, both estimate the same variance, and the pooled-centred form is used for the stacked target as in the point-treatment report (the reviewer's text) |
| 2 node indexing | nodes 1 and 2 throughout: $d_{nv,1}, d_{nv,2}$, arm $a_1$, "node 2 and then node 1", $\bar Q^*_3 = Y$; one sentence says node $t$ is JCI's $A(t-1)$ |
| 3 estimated g | sentence added: with an estimated mechanism the curve omits Cor 3's $D_g$; it is the IC when the outcome regressions are consistent, and conservative when each fold's mechanism is an ML fit in a correct model |
| 4 remedy text | message now reads "A pseudo_learner of None takes outcome_learner, or the default Super Learner when that is None too." `test_the_default_first_node_learner_is_a_selector` asserts it and is parametrized over `outcome_learner=None` (names SuperLearner) and `LassoCV()` (names LassoCV) |
| 5 fold-varying targeting | new `test_wb1c_fold_specific_rules_target_through_one_pooled_fluctuation`: stub pairs $(1\{W_1 > c_v\}, 1\{L_2 > -0.1\})$, $c_v = 0, 0.2, 0.4$ (premise: pairs disagree on > 10%). Initial values from per-fold `untargeted_recursion` (equal to the steps'), $H_t$ from an independent `fit_mechanism` at the stitched plan, a longhand Newton intercept per node (node 2, then node 1) under the α = 0.9995 bound. Targeted values, ψ and the curve match to 1e-8. Controls: a per-fold intercept moves the targeted node-1 values > 1e-4, and fold 0's initial values on every row move them > 1e-3. Production mutation F0 (every fold reads fold 0's assignments) fails W-b1b and W-b1c |
| 6 record and bounds | record test checks `fold_blips[v, :, 1] == second_node_blips[v][rows, fold_rules[v, :, 0]]` (the other branch differs > 0.05), node 2's gap quantiles on the node-2 at-risk rows (the all-uncensored quantiles differ), and node 2's `rule_disagreement` over rows uncensored after node 1 (over all rows differs > 1e-3). New `test_declared_node_bounds_reach_both_q_learning_regressions`: bounds {1: (0.45, 0.55), 2: (0.35, 0.65)} narrow the node-1 blips to 0.1 and the node-2 blips to 0.3; unbounded blips exceed each width by > 0.05 (observed 0.27 and 0.75). Reviewer mutations rerun: N1 fails the record test, N2 (node-2 bound dropped) and N2b (node-1 bound dropped) fail the bounds test, N14 fails the record test |
| 7 selector wrappers | `_is_selector` walks `get_params(deep=True)` (Pipeline steps and every estimator-valued parameter, classes skipped, cycle-safe), and also refuses any learner with a non-`None` `cv` parameter. `TransformedTargetRegressor(regressor=LassoCV())` and a `SequentialFeatureSelector(LinearRegression(), cv=3)` pipeline step now refuse (parametrized test); `test_a_fixed_wrapped_learner_is_not_a_selector` checks that `TransformedTargetRegressor(LinearRegression())`, a scaler pipeline and `LinearRegression()` pass |
| 9 | `IPSI` added to `test_another_estimator`. New `test_a_continuous_outcome_with_q_bounds_runs_and_reads_experimental`: Y = 2 + 3Y + N(0,1), `LinearRegression` outcome learner, `q_bounds` (−4, 10) and (−8, 14): finite ψ and SE, experimental, record present, identical `fold_rules` under both supports (premise: node-1 treated share in (0.1, 0.9)). Docs table's experimental row adds "a continuous outcome with `q_bounds=`" and why the rule does not move under an affine-equivariant learner |
| 10 | `LearnedRegimenNode.rule_disagreement` docstring and the docs say node 2's share also counts rows whose folds chose different node-1 arms. New `test_a_tie_assigns_the_lower_arm_at_both_nodes` (constant `DummyRegressor` at both nodes gives zero blips and arm 0 everywhere, plus `_rule` on 0, nan, ±1e-12); the `>= 0` mutation fails it and L4. A comment at the Q-learning `clip=(0, 1)` names why it agrees with the recursion's clip. Docs and the evidence row now state the asserted thresholds and label the observed values as values at the test's seed |

Not done: note 8 (study), and `nox -s docs` itself. `sphinx-build -W --keep-going` shows only the
304 intersphinx `ref.term`/`ref.ref` warnings of this offline container, the same count as before
the fixes. So `-W` cannot be confirmed green here, and `nox -s docs` should run where the
inventories download.

Checks: the new file has 48 tests (8 new). The targeted run (new file, `test_longitudinal_mixed_node`,
`test_longitudinal_repeats`, both rule-declaration files, `test_learned_rule_refusals`,
`test_support_rows`, `test_study_provenance`, `test_documentation_*`, `test_longitudinal_summary`,
`test_longitudinal_node_bounds`) gave 5303 passed at `-n 4`. `ruff format`, `ruff check` and
`mypy` are clean. `python -m tests.prose` reports no unjudged finding, and `--update` leaves the
ledger unchanged. No study module hash moved: `learned.py` is in no manifest.
