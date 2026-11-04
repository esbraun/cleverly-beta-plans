# X11 PR K0: implementation notes

Branch `x11-pr-k0` (worktree `/home/user/x11-pr-k0`), on `8e7c4076`. Spec: wave-2 plan rev 2.1,
§8 "K0 (result-neutral)", and rows 8 and 12 of the §11 review table. K0 is groundwork only.
It adds no `LearnedRegimen`, no public API and no reader-facing docs.

## Interface

All of it is internal (`cleverly.longitudinal.regimen` and `.sequential`).

| piece | what it does |
| --- | --- |
| `Plan.with_assignment(values)` | the plan with `values` replaced by a per-row `(n, T)` assignment; every other field kept. Refuses a wrong shape, and any change to a policy, MTP or tilt column, because those columns hold the observed arm. The masks, ratio numerator, support and mechanism evaluation all read `values`, so `plan.with_assignment(a).masks(data)` is the per-row mask with no second code path. |
| `stitch_fold_assignments(assignments, folds)` | row `i` takes `assignments[k][i]` for the fold `k` that holds `i` out. With `with_assignment`, this builds the targeting plan whose rows follow their own fold's rule. This is what row 8's "`plan.masks(data)` is built once per regimen" note asks for. |
| `FoldRecursionCell.fold_assignments` | per fold, the `(n, T)` assignment that fold's recursion runs under, on its training and held-out rows alike: fold `k` runs `plan.with_assignment(fold_assignments[k])` with that plan's masks. Empty is the shipped behaviour. |
| `FoldRecursionCell.arm_nodes` | the deterministic nodes where each fold also predicts every arm. The output is `StitchedInitial.arm_predictions` (held-out, stitched, `(n, K_t)`) and `StitchedInitial.fold_arm_predictions` (each fold's `(n, K_t)` on **every** row, so K can read a fold's rule on its own training rows). |
| `untargeted_recursion(..., arm_nodes=)` and `_fit_node_regression(..., both_arms=)` | the same thing one level down. `_NodeRegression.arm_predictions`. |

### What "both arms" means at a deterministic node

The outcome design at a label or rule node has no arm column: on the plan's followers the arm is
a function of the history (`outcome_design`, `LongitudinalData.history_design`). So the shipped
regression has no "prediction at the other arm". `_single_arm_predictions` makes column `a` the
single-arm call: `_fit_node_regression` on the plan with node `t` set to `a` on every row, with
the same `carried`. That is a stratified fit on the rows that follow the plan before `t` and took
`a` at `t`, as a static arm is. A policy node refuses `both_arms`, because its per-arm
predictions are already `initial_by_arm` from the pooled, arm-in-design fit.

Below the horizon, the arm-`a` regression reads `carried` on the rows that took `a`. `carried`
holds the later node's prediction only on rows the assignment keeps at `t + 1`, and elsewhere it
holds the filler. So a column whose fit rows the assignment does not keep is refused with
`ValueError`. An assignment equal to the observed arm at `t` keeps both arms' rows. A static or
rule assignment at `t` does not. At the horizon `carried` is the seed, so any assignment works.

The recursion still **carries each node's own prediction** (the shipped single fit under the
assignment), never a selection from the per-arm block. That is what keeps every output
bit-identical, and it is the main open decision for K (below).

## What K must still decide (not decided here)

1. **Fit scheme for Q-learning at node 2.** Plug-in Q-learning needs $\bar Q_2(H_1, A(0), a_1)$
   with $A(0)$ conditioned on, but $d_{A(0)}$ is learned only after node 2. The shipped
   stratified design has no $A(0)$ column. K0 leaves two routes open:
   - fully stratified: run the node-2 per-arm fit under a static node-1 branch $a_0 \in \{0,1\}$
     (both allowed at the horizon), then node 1 under its observed arm (allowed by the guard),
     with each row's `carried` taken from its own $a_0$ branch at $d_{A(1)}$. K writes that
     per-row composition.
   - pooled with arm columns: treat learned nodes like policy nodes (arm blocks in
     `outcome_design`, fitted on all arms, carry a one-hot at the fold rule). This reuses
     `initial_by_arm` and `_carried`, but needs a carry hook, because the node-1 rule is
     learned inside the fold after node 2's fit.

   Either route needs the fold's carried value to be the prediction at the fold's learned arm.
   K0 does not provide that hook, so K adds it.
2. **Initial for targeting.** The stitched initial at a learned node should be fold $v(i)$'s
   prediction at $d_v(H_i)$. With the stratified route, that is `arm_predictions` selected at the
   stitched rule. R3 pins that this selection equals the matching single-arm recursion.
3. Mechanism and clever covariate: the targeting plan is
   `plan.with_assignment(stitch_fold_assignments(rules, folds))`. `Mechanism.cumulative*` and
   `Plan.masks` read its `values`, so they are per row already. R1 pins that the route is exact
   when the rules are the regimen's own.

## Witnesses (`tests/unit/test_longitudinal_fold_assignments.py`, 17 tests, about 8 s at `-n 4`)

- **R1 reduction** (7 configurations: static cross-fitted and in sample, survival cross-fitted,
  rule cross-fitted and in sample, stochastic policy cross-fitted and in sample). The test
  monkeypatches `estimator.fit_regimen` to fit `plan.with_assignment(stitch_fold_assignments(copies,
  folds))`, and `sequential.untargeted_fold_recursions` to give each cell one copied assignment
  per fold plus `arm_nodes={horizon}` where the horizon is deterministic. Every `psi_scaled`,
  influence curve, `assignment`, every step's `at_risk`, `trained_on`, `initial`, `targeted`,
  `clever` and `initial_by_arm`, and every reported `psi` and `std_error` is compared with
  `==` or `array_equal`. The test also asserts that the patches ran.
- **R2 both arms equal single-arm calls**:
  - At the horizon, the stitched block equals the two single-arm `untargeted_fold_recursions`
    bit for bit. Each fold's all-row block equals that fold's single-arm `untargeted_recursion`
    on its training rows. The two arms differ (nonzero witness). Asking for arms moves no
    `initial` or `regression_target`.
  - Below the horizon, under the observed node-1 arm, an independent longhand (a weighted mean
    of the fold's `carried` over the rows that took each arm, with a constant pseudo-learner and
    a logistic node-2 learner so that the arms differ) matches to 1e-12.
  - A static assignment below the horizon is refused, and a policy node is refused.
- **R3 per-row power**. Three fold rules on `L2` with different cuts. Nonzero premise: both arms
  are assigned on 20 to 80 % of rows, and the folds disagree on more than 20 % of rows.
  - Each fold's stitched `initial` equals the separate recursion under that fold's rule on its
    held-out rows.
  - The stitched masks equal a longhand $1\{A_2 = d_{v(i)}\}$.
  - `arm_predictions` selected at each row's own arm equals the matching single-arm recursion.
  - Mutations: `Plan.with_assignment` returning `self` (production mutation; the references
    are built with `dataclasses.replace` so they do not read it) fails `initial` and the masks.
    Selecting at the plan's arm instead of the row's fails the selection.
- The helpers' refusals (fold count, shape, drawn column) and the copy semantics.

## Results

- New tests: 17 passed.
- Longitudinal unit tests (the 74 `tests/unit/test_*` files matching ltmle, longitudinal or
  sequential, the new file among them) plus `test_study_provenance.py`: 2532 passed and 1
  failed in 7m56s at `-n 4`. The failure was
  `test_longitudinal_mixed_node.py::test_every_level_set_read_sits_in_a_reviewed_function`: the
  new `_single_arm_predictions` reads `treatment_levels`, and it does so only after its
  categorical-node guard. I added it to `_LEVEL_READERS` ("categorical node guard"), and the
  test passes.
- Commit `7f5a012a` on `x11-pr-k0`. Not pushed.
- `ruff format .` (it reformatted only the new test), `ruff check .` clean, and `mypy`
  (configured, 191 files) clean.

## Provenance

- `src/cleverly/longitudinal/sequential.py` appears in one `study_module_sha256` block,
  `survival-node-bounds` (recorded `9572da1c…`, which equals the base). The hash moves to
  `85f35c7a…`. I added a result-neutral row under "Study module edits after a run" in
  `tests/canonical/provenance-revisions.md`. The manifest is unchanged, and no study was
  regenerated.
- `src/cleverly/longitudinal/regimen.py` is in no `study_module_sha256` block. The
  `multi_arm_drtmle` and `tmle3` manifests list both files under `composite.*.source_sha256`, at
  hashes that were already stale before this change (`178a3e38…` against the base `9572da1c…`).
  No test gates that block, and I did not touch it.

## Docs

No reader-facing docs changed, so the prose ledger is untouched. K adds "Learned regimens".

## Review fixes

This section supersedes the sections above where they differ: there is no per-arm block below the horizon, and route 1 is rewritten.

`X11-K0-impl-review.md` gave APPROVE WITH CHANGES. Every finding is addressed below except 9,
which keeps the `_LEVEL_READERS` entry as the review asked. I edited no other shared
allow-list.

**1 (MAJOR): no per-arm block below the horizon.** The new `_check_arm_node` admits only the
horizon of a deterministic categorical node. Anywhere else it refuses a node outside
`1..horizon` and a node below the horizon. Its message: "The later node's regression would not
condition on this node's arm, so a per-arm prediction here needs each arm's own later-node
branch, which this recursion does not build". It also refuses a policy or MTP node (pointing to
`initial_by_arm`) and a tilt or non-categorical node. Two callers run it:
- `_check_cell`, in the parent, before any fold;
- `_fit_node_regression(both_arms=True)`, before the node's own fit.

The observed-arm remedy is gone from the message and from every docstring
(`_fit_node_regression`, `_single_arm_predictions`, `FoldRecursionCell.arm_nodes`,
`untargeted_recursion`). The `kept` / `trained_on` guard is gone too, along with the
`trained_on` argument. The longhand test is replaced by
`test_r2_every_node_below_the_horizon_is_refused[observed|static]`, which also asserts that no
fold ran. Mutation M1 (refusal removed) fails both cases.

**Route 1, rewritten.** The earlier text of route 1 composed node 1 under its observed arm.
That is the composition finding 1 removes, so it is withdrawn. The stratified route is as
follows:
- Fit node 2 under a static node-1 branch $a_0 \in \{0, 1\}$ with `arm_nodes={2}`, which K0
  admits. That gives $\bar Q_2(H_1, a_0, a_1)$ on every row of every fold
  (`fold_arm_predictions`), and so $d^{a_0}_{A(1)}$ per fold.
- Fit node 1 per static branch $a_0$, on the $A(0) = a_0$ rows. Its target is a carried value
  that K injects: $\bar Q_2(H_1, a_0, d^{a_0}_{A(1)})$, the branch's per-arm column at the
  learned arm, not the follower fit the recursion carries now.

K needs three hooks, and none changes a shipped path:
- the injected per-branch carried value;
- each fold's all-row node-1 `initial`, which $d_{A(0)}$ is learned from;
- an arm-node guard that admits a static branch's own column.

The witness for the first hook is the review's probe. Node 1's column $a_0$ must equal the
single-arm recursion under static branch $a_0$. In the review's run, that branch converges to
the truth (0.5811 and 0.7778 at n = 80,000), and the observed-arm route stays off by +0.042
and -0.039. The policy-like route needs `outcome_design` edits and a mid-recursion carry hook,
and the review advises against it unless the per-branch node-2 fits lack positivity in K's
law.

**2: the mechanism does not follow an assignment.** The `with_assignment` docstring now says
so. A fitted `Mechanism` files the factors that `fit_mechanism` evaluated at its plan, by
label, so it must be evaluated with `fit_mechanism` at the assigned plan. Note 3 above was
wrong: `Mechanism.cumulative` reads the stored factors, not `values`. It is right only for a
mechanism fitted at the stitched plan.
- New test, `test_r3c_the_mechanism_is_evaluated_at_each_rows_fold_rule`: `fit_mechanism` at
  the stitched plan matches, on each fold's held-out rows, the cumulative product of that
  fold's rule plan, to 1e-12.
- Its mutation, the regimen's own mechanism read at the stitched plan, differs by more than
  1e-3.
- I did not add the optional `Mechanism` values check: it adds a field to a shipped object.

**3: the regression premise is now stated, and a Markov order is refused.** `with_assignment`
and `FoldRecursionCell.fold_assignments` now state the condition: each fold's assignment must
be a rule of the covariate history at every deterministic node whose arm a later regression
needs, and a stitched plan serves the masks, the mechanism and the clever covariate only.
`_check_cell` refuses `fold_assignments` when `data.markov_order is not None`
(`test_r4_fold_assignments_under_a_markov_order_are_refused`).

**4: a witness at an earlier node.**
`test_r3b_an_earlier_fold_rule_reaches_the_horizon_arm_block` uses node-1 fold rules
$1\{W_1 > c_v\}$, with `arm_nodes={2}` and `LOGISTIC` at the horizon.
- Each fold's `fold_arm_predictions[2]` equals, bit for bit on its training rows, the
  single-arm `untargeted_recursion` under that fold's plan with node 2 set to $a$.
- Premise: the same recursion under the plan's own node-1 arm differs by more than 1e-3.
- Mutation M6 (the single-arm call resets the earlier nodes to arm 1), run on a scratch copy,
  fails this test and only this one.
- The R2 horizon test now uses `LOGISTIC`.

**5: cells are checked before the folds run.** `_check_cell` runs in `untargeted_fold_recursions`
before any job. It checks:
- that the number of fold assignments is 0 or `n_folds`;
- that each assignment has shape `(n, T)`;
- that the codes at deterministic categorical nodes are integers in `0..K_t - 1` (NaN allowed);
- that there is no Markov order;
- every arm node, through `_check_arm_node`.

Each refusal has a test (`test_r4_*`), and those tests patch `map_parallel` so that a fold run
fails them. The continuous-node branch shares its message with the tilt branch and is tested
through a tilt node. No small longitudinal panel with a continuous node was at hand.

**6: tilt.** `test_with_assignment_refuses_a_tilt_node_before_its_density` resolves
`(1, Incremental(2.0))` with `resolve_plans`, asserts `is_tilt_node(2)` and
`not is_policy_node(2)`, and checks the "draws its arm" refusal. A change at the static node 1
is still admitted.

**7: the provenance witness.** The row now cites the inspection argument and a refit across
versions. Eight configurations ran under `git archive 8e7c4076` and under the branch file:
- static, survival and stochastic policy, each cross-fitted and in sample;
- a cross-fitted categorical rule;
- cross-fitted competing risks.

Both trees give one SHA-256, `cc4c5c5e087cac12dae3389f0c370aebc044c600c26949eb53245781b22f4d56`,
over every `psi_scaled`, influence curve, step `initial`, `targeted` and `clever`, and every
reported `psi` and `std_error`. The sentence now reads "of the changed functions it reaches only
`_fit_node_regression` with `both_arms=False`". The current hash is `dbb98a43…`.

**8: `StitchedInitial`'s fields.** `probes`, `arm_predictions` and `fold_arm_predictions` are now
documented under `Parameters` with `name : type` lines, and their `#:` comments are removed.

**10 (optional), cheap parts taken.**
- `replace` is now imported at module level in `regimen.py`. The older local imports stay.
- The stitched filler array is built once per node.
- The plan's-arm selection test is described as a premise check in the docstring and in the
  module table.
- `nox -s docs`: see the report.

### Tests after the fixes

`tests/unit/test_longitudinal_fold_assignments.py` now holds 25 tests and passes. `ruff format .`
and `ruff check .` are clean, `mypy` is clean on 191 files plus the new test, and mutations M1
and M6 fail the intended tests. The longitudinal set plus `test_study_provenance.py` gave 2540 passed and 1 failed. The failure
was the `_LEVEL_READERS` test: the new `_check_cell` reads `data.treatment_levels[time - 1]`, and
only behind its categorical, non-drawn guard. The coordinator chose option (a). Commit `238a3912`
holds the fixes and removes the earlier `_single_arm_predictions` entry. Commit `e6e2c8e6` adds
both entries (`_check_cell` and `_single_arm_predictions`, "categorical node guard"), so the
entries can be dropped on their own. After it, `test_longitudinal_mixed_node.py` and the new file
pass (92 tests).

`nox -s docs` built the site and failed on 300 warnings under `-W`. Each warning I inspected is
an unresolved cross-reference to an external inventory, such as `python:bltin-boolean-values`,
`python:sequence` and sklearn's `meta-estimator`. These appear wherever intersphinx cannot fetch
an inventory offline. A filter found no other kind of warning in our sources, and none from text
this PR adds. CI with network access is the real gate.
