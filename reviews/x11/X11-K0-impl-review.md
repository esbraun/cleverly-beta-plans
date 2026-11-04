# X11 PR K0 implementation review: per-row fold assignments and per-arm node predictions (part (b) groundwork)

Reviewed: `git -C /home/user/x11-pr-k0 diff 8e7c4076 7f5a012a` (commit 7f5a012a on branch
`x11-pr-k0`), against `X11-wave2-plan.md` rev 2.1 section 8 (the K0 paragraph and the K
paragraphs it serves) and rows 8 and 12 of the section 11 review table, `CLAUDE.md`, and
`X11-K0-impl-notes.md`. Format follows `X11-J-impl-review.md`. Reviewer: Opus, 2026-11-02.

## Verdict

APPROVE WITH CHANGES. The change is result-neutral. With the defaults every shipped path runs
the lines that ran, and I confirmed it across versions: seven fits (static cross-fitted and in
sample, survival, categorical rule, competing risks, stochastic policy cross-fitted and in
sample) hash to the same SHA-256 over every `psi_scaled`, influence curve, step `initial`,
`targeted` and `clever`, `psi` and `std_error` under the base tree (`git archive 8e7c4076`) and
under 7f5a012a. The provenance row is correct, and no other recorded study hash moved.
`Plan.with_assignment`, `stitch_fold_assignments`, `fold_assignments` and the horizon per-arm
block are sound and serve K.

One finding must be fixed before merge. Below the horizon the guard admits per-arm predictions
under the observed arm, and the error message recommends that assignment. The result is a
stratified regression of a later-node prediction that pools both arms of this node, because a
deterministic node's arm is not in the later outcome design. It is not $\bar Q_t(H, a)$. At
$n = 80{,}000$ it is off by +0.042 and -0.039 at the two arms, and the blip shrinks from 0.197 to
0.119 (finding 1). K0 should refuse every arm node below the horizon and leave the per-branch
carried value to K. The rest are minor.

## Result neutrality

- **Defaults.** `FoldRecursionCell` gains `fold_assignments=()` and `arm_nodes=frozenset()`
  after its existing fields, so the positional construction in `msm.py:854` and
  `sequential.py:4590` is unchanged. With both empty, `_untargeted_recursion_in_fold` passes
  `cell.plan` and `cell.masks` as before. `both_arms=False` skips `_single_arm_predictions`, and
  `_NodeRegression` gets `arm_predictions=None`. No floating-point operation, ordering or
  default moved. A fold entry gains a seventh element, `None` by default. The only producer is
  `_untargeted_recursion_in_fold`, and the only consumer unpacks `*rest`. `rest[0]` is still the
  probes, and the per-arm block is read only when it is not `None`. `StitchedInitial` gains two
  dicts that default to empty. Nothing constructs it except `untargeted_fold_recursions`, and
  nothing compares or serialises it.
- **Cross-version check** (run for this review): identical hash
  `e83f9b4d…6451400` under base and branch over the seven configurations above. The new tests,
  `test_study_provenance.py`, `test_longitudinal_mixed_node.py`,
  `test_pooled_longitudinal_targeting.py`, `test_pooled_longitudinal_policy_targeting.py` and
  `test_sequential_design.py` pass (271 tests). `test_method_evidence.py -k provenance` passes.
- **Provenance.** `sequential.py` is in one `study_module_sha256` block,
  `survival_node_bounds`, at `9572da1c…`, which is the base file's hash. The branch file hashes
  to `85f35c7a…`. The new row carries both, in the ungated "Study module edits after a run"
  table. The study is `n_folds=1` (`canonical_survival_node_bounds.py:206`), so it never reaches
  `untargeted_fold_recursions`. `regimen.py` and both test files are in no
  `study_module_sha256` block. The `multi_arm_drtmle` and `tmle3` composite `source_sha256`
  entries for `regimen.py` (`124d6db1…`) were stale before this change and are not gated. The
  row's witness sentence needs a correction (finding 7).

## Interface fit for K

- **`Plan.with_assignment`** replaces `values` with a copy and keeps every other field. Masks
  (`RegimenMasks` reads `values`), the plan's own regressions, and the reported `assignment`
  read the new arms. It refuses a wrong shape and any change at a policy, MTP or tilt column.
  Three readers do not follow `values`. (a) `Mechanism` stores the evaluated $g$ by label
  (`sequential.py:459`, `self.treatment[t-1][plan.label]`), so a mechanism fitted for the
  regimen's own plan reads that plan's arms under an assigned plan with the same label
  (finding 2). (b) The windowed outcome design reads the declaration (`_is_rule_node`), not the
  values (finding 3). (c) `fold_plans`, `point_mass_nodes` and `regimen` keep the old plan's
  metadata. That is harmless for K, which has no tuned or point-mass node, but nothing pins it.
- **`stitch_fold_assignments`** is right: row $i$ takes fold $v(i)$'s assignment, and the test
  reads `folds.assignment` back from a fold-constant input. With `with_assignment` it gives row
  8's per-row masks with no second mask path.
- **`fold_assignments`** runs fold $k$ under `plan.with_assignment(fold_assignments[k])` and
  that plan's masks on its training and held-out rows. That is what K needs to evaluate each
  fold's learned rule pair inside the fold.
- **`arm_nodes` at the horizon** is correct under any assignment. Column $a$ is the
  stratified fit on rows that follow the plan before the horizon and took $a$ there, predicted on
  every row. `fold_arm_predictions` gives each fold's block on its own training rows, which is
  what plug-in Q-learning inside the training fold reads (JCI Thm 1). The regression uses
  `Folds.single`, so the training-row predictions are the fold's fitted model, as intended.
- **Below the horizon** the admitted case is wrong (finding 1). The static-arm refusal is right.
- **The two routes.**
  - *Fully stratified* is the better fit for K. Node 2 is fitted under a static node-1 branch
    $a_0 \in \{0, 1\}$ with `arm_nodes={2}`, which K0 allows. That gives
    $\bar Q_2(H_1, a_0, a_1)$ on every row, and $d^{a_0}_{A(1)}$ per fold. Node 1 at $a_0$ is
    then the regression of $\bar Q_2(H_1, a_0, d^{a_0}_{A(1)})$ on the node-0 history among
    $A(0) = a_0$ rows. K0 cannot produce it yet. Under the observed node-1 arm the recursion
    carries the pooled node-2 fit (finding 1). Under a static node-1 branch with `arm_nodes={1}`
    the guard refuses the whole block, although the branch's own column is valid. And
    `untargeted_fold_recursions` returns node 1's `initial` on held-out rows only, while $d_{A(0)}$
    must be learned on each fold's training rows. K therefore needs three hooks: a per-row
    carried value from each row's own $a_0$ branch, at the per-arm column of the learned
    $d_{A(1)}$ (not the follower fit the recursion carries now, which the notes also flag); each
    fold's all-row `initial`; and a guard that admits a column whose rows are kept. Each is small,
    and none changes a shipped path. The probe in finding 1 is the witness K needs for the
    first hook: node 1's column $a_0$ must equal the single-arm recursion under static branch
    $a_0$.
  - *Policy-like* (arm blocks for learned nodes in `outcome_design`, a one-hot carry at the fold
    rule) would condition $\bar Q_2$ on $A(0)$ directly and reuse `initial_by_arm`. But it edits
    `outcome_design`, which every shipped regression reads, and it needs a mid-recursion carry
    hook, because $d_{A(0)}$ is learned after node 2. It is a larger and riskier result-neutrality
    surface. Prefer the stratified route unless the positivity of the per-branch node-2 fits
    fails in the K study's law.

## Findings

### 1. MAJOR: per-arm predictions below the horizon under the observed arm are not the per-arm regression

`_single_arm_predictions` admits a node below the horizon when every arm's fit rows are rows
that the plan keeps there. The only assignment that passes is the observed arm. Its error message
recommends it ("Assign the observed arm at this node so that both arms' rows are kept"), and so
do the docstrings of `FoldRecursionCell.arm_nodes` ("such as the observed arm") and
`_single_arm_predictions`. R2's longhand test pins this composition. In that plan the later
node's regression is fitted on every row that took the later node's assigned arm, pooled over
both arms of node $t$. Its design is `covariate_history`, with no block for $A_t$
(`outcome_design`, `sequential.py:2478`). The "function of the history" argument in
`history_design` does not hold, because the observed arm is not a function of the covariates.
So `carried` is $E[Y \mid \bar L, A_{t+1} = d]$ with $A_t$ marginalised, and column $a$ regresses
it among $A_t = a$ rows. That is not $\bar Q_t(H_{t-1}, a) = E[\bar Q_{t+1}(H_t, a, d) \mid
H_{t-1}, A_t = a]$, which is what Q-learning needs.

Probe (`make_longitudinal`, seed 3, plan "always" with node 1 set to the observed arm,
`arm_nodes={1}`, logistic node-2 learner and linear node-1 learner, `n_folds=3`). Mean over the
node-1 at-risk rows against the single-arm recursion under static node-1 arm $a$ (which conditions
the node-2 fit on $A(0) = a$), and the truth `ey_regimen[late]` = 0.5811, `ey_regimen[always]`
= 0.7804:

| n | arm 0: observed route | arm 0: static branch | arm 1: observed route | arm 1: static branch |
| --- | --- | --- | --- | --- |
| 20,000 | 0.6230 | 0.5873 | 0.7431 | 0.7737 |
| 80,000 | 0.6231 | 0.5811 | 0.7417 | 0.7778 |

The static branch converges to the truth. The observed route stays off by +0.042 and -0.039,
and the blip that sets $d_{A(0)}$ shrinks by 40 %. CLAUDE.md asks that an unsupported
composition be refused, not answered with an approximation to a different estimand. The routes in
the notes need a carried value that K0 does not provide, so this path has no correct use yet.

Required change: in `_single_arm_predictions` (better still, in the parent, finding 5), refuse
`both_arms` at every node below the horizon. Say that the later node's regression would not
condition on this node's arm, and that per-arm predictions below the horizon need each arm's own
later-node branch. Remove the observed-arm remedy from the message and from the docstrings of
`_fit_node_regression`, `_single_arm_predictions`, `FoldRecursionCell.arm_nodes` and
`untargeted_recursion`. Replace
`test_r2_below_the_horizon_the_observed_arm_gives_a_per_arm_longhand` with a refusal test for the
observed and the static assignment. Drop the `kept`/`trained_on` guard, which then has nothing
left to guard. In the implementer notes, rewrite route 1: node 1 is fitted per static branch
$a_0$ with a carried value K injects, and its witness is the static-branch equality above.

### 2. MINOR: `with_assignment` says the mechanism follows the assignment; a fitted `Mechanism` does not

The docstring says the "masks, ratio numerator and mechanism evaluation read
`plan.with_assignment(stitched).masks(data)` and the readers of `values`". Note 3 of the
implementer notes says "`Mechanism.cumulative*` … read its values". `cumulative` does not read
`values`. It reads `self.treatment[t-1][plan.label]` (`sequential.py:459`), evaluated once by
`fit_mechanism` at the plan it was given (`sequential.py:1369`, `1857`, `1882`). An assigned plan
keeps its label, so a mechanism fitted for the regimen's own plan returns that plan's $g$ without
complaint. R1's patch passes exactly such a mechanism to `fit_regimen`. That is correct only
because its assignment equals the plan's own, and K could copy the pattern.

Required change: state in `with_assignment` that the mechanism must be evaluated by
`fit_mechanism` at the assigned plan, and that a `Mechanism` fitted for another plan with the same
label reads that plan's arms. Correct note 3. Add an R3 check that `fit_mechanism` with the
stitched plan gives, on each fold's held-out rows, the `cumulative` of that fold's rule plan. Add
a mutation that passes the regimen's own mechanism and fails. Optionally record the evaluated
`values` on `Mechanism` and refuse a plan whose values differ. That check costs one
`array_equal` and moves no number.

### 3. MINOR: the regression premise of an assigned plan is unstated, and a Markov order breaks it

The outcome design adds no column at a label or rule node, because on followers the arm is a
function of the history. Under a Markov order `_window_outcome_design` adds a rule node's block,
and it decides "rule" from the declaration (`_is_rule_node`: `point_mass_nodes` or
`DynamicRegimen.is_rule`), not from `values`. An assignment that varies by row on a static
`Regimen` plan therefore loses the block that the windowed design needs. More generally, a plan
whose assignment is not a function of the covariate history, such as the observed arm (finding 1)
or a stitched fold-dependent rule, gives wrong regressions under that plan. The stitched plan is
safe for masks, the mechanism and the clever covariate only.

Required change: write that premise into `with_assignment` and `FoldRecursionCell.fold_assignments`.
Each fold's assignment must be a rule of the covariate history at every deterministic node whose
arm a later regression would need, and a stitched plan is never a plan to regress under. Refuse a
cell with `fold_assignments` when `data.markov_order is not None`. K's declaration can lift the
refusal when it marks its nodes as rules.

### 4. MINOR: no witness for per-arm predictions under a per-fold assignment at an earlier node

Every R3 rule changes node 2, the horizon. The arm-$a$ regression at the horizon fits on rows
that follow the plan before the horizon, so its rows do not depend on the horizon's own
assignment. As a result, no test reads an arm block whose fold assignment differs at an earlier
node. Mutation M6 (below) resets every earlier node to arm 1 inside `_single_arm_predictions`,
and all 17 tests pass. K needs this case: node-2 per-arm predictions on the followers of a fold's
learned $d_{A(0)}$. Every R2 and R3 arm check also uses `DummyRegressor` at the horizon, so each
arm column is one constant on its at-risk rows and has little row-level power.

Required change: add an R3 case with fold-specific node-1 rules (for example
$1\{W_1 > c_v\}$) and `arm_nodes={2}`. Compare each fold's `fold_arm_predictions[2]` with the
single-arm `untargeted_recursion` under that fold's plan, with node 2 set to $a$, on its training
rows. Show that M6 fails it. Use `LOGISTIC` as the outcome learner in the R2 horizon test.

### 5. MINOR: the cell's new fields are validated late or not at all

- `fold_assignments` of the wrong length raises `IndexError` in a worker, or extra entries are
  ignored without a word.
- An `arm_nodes` entry outside `1..horizon` is ignored without a word (`time in arm_nodes` never
  matches).
- A deterministic continuous node in `arm_nodes` refuses only after the node's own regression has
  been fitted in every fold. A policy, mixed or MTP node refuses before the fit (in
  `_fit_node_regression`), but still inside the workers.
- An assignment code outside `0..K_t - 1` at a categorical node is not checked. It surfaces as an
  empty follower set or an `IndexError` in the mechanism.

Required change: in `untargeted_fold_recursions`, before the jobs start, check
`len(cell.fold_assignments) in (0, folds.n_folds)`, that every shape is `(n, T)`, and that
`arm_nodes` lies within `1..cell.horizon`. Check also that each arm node is deterministic and
categorical and, after finding 1, that it is the horizon. Check that the assignment codes at
categorical nodes are level codes. Add one test per refusal.

### 6. MINOR: the drawn-column refusal is tested at a policy node only

`test_with_assignment_refuses_a_wrong_shape_and_a_drawn_node` uses the policy node of "mix". An
MTP node is also a policy node, so that branch is covered in effect. A tilt node is not a policy
node until `with_tilts` attaches its density, and in that window only `is_tilt_node` protects
it. Nothing tests it. Required change: add a tilt plan as resolved, before `with_tilts`, to the
refusal test, and assert the `draws its arm` message.

### 7. MINOR: the provenance row's witness cannot show neutrality

The row cites R1 as the witness. R1 fits the shipped route and the per-row route in one process
on the branch's code, so a change to a default would move both sides and R1 would still pass. It
pins that the new route reduces to the old one, not that the old one is unchanged. Required change:
make the witness the inspection argument (the defaults run the base lines; the seventh entry is
`None`) plus a base-versus-branch refit. Mine gives one SHA-256 over seven configurations,
including the in-sample survival path this study runs. Also reword "it reaches only
`_fit_node_regression` with `both_arms=False`" to "of the changed functions it reaches only …",
because the study reaches many other functions of the module.

### 8. MINOR: `StitchedInitial`'s new fields are documented outside `Parameters`

CLAUDE.md: "Document a frozen dataclass's fields under `Parameters`". `arm_predictions` and
`fold_arm_predictions` carry `#:` comments only (as the older `probes` does). Required change:
move all three into the `Parameters` section with `name : type` lines. Also re-wrap the
two-line `#:` comment on `arm_predictions`, which breaks after ``(K_t,)``.

### 9. NOTE: the `_LEVEL_READERS` edit is justified

`_single_arm_predictions` reads `data.treatment_levels[time - 1]` only after it raises on any
node whose `node_kind` is not `"categorical"`. A mixed node is always a policy node, so it is
refused even earlier, in `_fit_node_regression`. Its entry would raise `CapabilityError` on read
in any case, so the reader fails closed. The reason "categorical node guard" matches the
existing `_check_policy_arm_support` entry and is accurate. The edit adds one reviewed reader, as
the list's review (LOW-6) requires, and touches nothing else in the shared file. Keep it. After
finding 1 the function still reads the levels behind the same guard, so the entry stays.

### 10. NOTE: smaller quality points

- `with_assignment` imports `dataclasses.replace` inside the method, as `with_tilts` does. A
  top-level import of `replace` beside `dataclass` would be cleaner. Optional.
- `arm_predictions.setdefault(time, np.full(...))` builds the filler array on every fold.
  Building it once per node is optional.
- `test_r3_selecting_at_the_plans_arm_fails` mutates the test's own selection, not production
  code. It is a premise check (the plan's arm differs from the row's), which is fine, but it
  should be described as such in the module table.
- The notes do not report `nox -s docs`. `sequential` and `Plan` methods are not on the API pages,
  so the risk is low. Run it before handoff anyway, as CLAUDE.md asks.

## Witnesses

- **R1** has power for the route: the stitched plan, the per-fold assignments and the horizon arm
  block reproduce every array bit for bit. The patches are asserted to have run. Dropping
  `policy` in `with_assignment` (M8) fails both policy configurations. It is not a
  neutrality witness against the base (finding 7).
- **R2** at the horizon has power against a stitching error (M4) and against an arm-blind
  single-arm fit (M5), and its nonzero premise (arms differ by > 1e-3) holds. Below the horizon it
  pins a composition that finding 1 removes.
- **R3** has power for the per-fold assignment (M2 and M3 fail it) and for the masks. Its arm
  selection has no power for a per-fold assignment at an earlier node (finding 4, M6).
- **Production mutations run for this review** (scratch copies, deleted afterwards):

  | mutation | result |
  | --- | --- |
  | M1 below-horizon guard removed | 1 failed (the refusal test) |
  | M2 `_untargeted_recursion_in_fold` ignores `fold_assignments` | 1 failed (R3) |
  | M3 every fold runs fold 0's assignment | 1 failed (R3) |
  | M4 stitched arm block taken from fold 0 | 3 failed (R2 horizon, R2 longhand, R3) |
  | M5 single-arm call keeps the plan's arm | 4 failed |
  | M6 single-arm call resets earlier nodes to arm 1 | **0 failed** (finding 4) |
  | M7 drawn-column check removed | 1 failed |
  | M8 `with_assignment` drops `policy` | 2 failed (R1 policy) |
  | M9 `stitch_fold_assignments` reads the training rows | 1 failed (stitch test only; R3 builds both sides from the same stitch) |

## Guards and refusals

| request | judgement |
| --- | --- |
| wrong-shaped assignment | refused, tested |
| an assignment that changes a policy or MTP column | refused, tested |
| an assignment that changes a tilt column before `with_tilts` | refused, untested (finding 6) |
| `arm_nodes` at a policy node | refused with the pointer to `initial_by_arm`, tested |
| `arm_nodes` at a continuous or mixed node | refused (mixed earlier, as a policy node), untested; late (finding 5) |
| `arm_nodes` below the horizon under a static or rule arm | refused, tested |
| `arm_nodes` below the horizon under the observed arm | admitted; must be refused (finding 1) |
| `arm_nodes` outside `1..horizon` | ignored without a word (finding 5) |
| `fold_assignments` of the wrong length | `IndexError` or ignored (finding 5) |
| `fold_assignments` under a Markov order | admitted; must be refused (finding 3) |
| stitch with the wrong count or ragged shapes | refused; the count is tested, the shape is not |

## Tests

They are not tautological, apart from the premise mutation in finding 10 and M9's blind spot in
R3, which the stitch test covers. The references are built with `dataclasses.replace`, so the
`with_assignment` mutation cannot reach them. R2 checks the fold blocks against independent
single-arm recursions, and R2's longhand computes the mean without the fitting code. The 17 new
tests run in about 7 s at `-n 4`.
