# X13 implementation review

Reviewer: opus (high effort), 2026-10-06. Scope: `git diff agent/beta-x12...HEAD` on
`agent/beta-x13` (head 60a978bd; merge base c89e6e4c = local `agent/beta-x12`). I read the code,
the tests, the study modules and the R runners, and I ran probes `_x13_impl_review_probe1.py` to
`_x13_impl_review_probe7.py` in this folder. Worktree venv; `cleverly.__file__` was under the
worktree. Nothing was edited or committed.

The 108 tests in the ten X13 modules pass (`-n 4`, 30 s).

## Verdict

The engine work is correct where I could check it. The no-censoring guard, the held identity
nodes, one-node regimen resolution, the binning rule, D7, R11, grid RMST, D5 and the lmtp
copied-column pairing hold up under reading and probes. No finding moves a number in a declared
study. One finding (1) must be fixed before the runs, because it writes a false comparator
description into the published artifacts. Findings 2 and 3 are Medium. The rest are Low or Info.

| # | severity | title |
| --- | --- | --- |
| 1 | High (pre-run) | Study C metadata and two docstrings still say "lmtp with trt of length one" |
| 2 | Medium | Continuous dose at a held node: evidence row cites a test that does not exist; `TimeToEvent` cannot declare a continuous dose |
| 3 | Medium | A grid node with no event among an arm's followers refuses the whole fit; on the default `TimeToEvent` grid this is common and undocumented |
| 4 | Low | R9 tests cover the static case only |
| 5 | Low | A repeated static plan of the wrong length is accepted on a held design |
| 6 | Low | `TimeToEvent._check_prepared` ignores `grid=None` and `causes=` |
| 7 | Low | Doc sentence "every time is at least g_1" is wrong for event times |
| 8 | Low | Censoring column names `time>g_k` state the wrong inequality |
| 9 | Low | `getattr(mechanism, "no_censoring_nodes", ())` fallbacks are compat code |
| 10 | Low | `CausalStudy` docstring still lists two design types |
| 11 | Low | Study A does not state what its `initial_estimate` column means |
| 12 | Info | Cross-fit fold rule: the held-out fold always holds the censoring; keep the rule |
| 13 | Info | A training fold with every unit censored becomes `_ConstantFit(0.0)` |
| 14 | Info | Items confirmed correct |

---

## 1. High (pre-run): study C still describes the comparator as `trt` of length one

**Evidence.** The implementer found that `lmtp` 1.5.4 with `trt` of length one re-applies the
shift at every node. I confirmed it in the source: `R/utils.R:101` `current_trt` returns
`trt[[1]]` for every `time` when `length(trt) == 1`, and `R/tmle.R` sets
`under_shift[, A_t] <- shifted[, A_t]` at every node. A non-idempotent policy is therefore
composed once per node. The adapter `lmtp_held_survival_adapter.R` correctly uses K copied
columns. Three places still state the old construction:

- `tests/studies/canonical_point_survival_policies.py:6`: "and it is ``lmtp`` with ``trt`` of
  length one."
- `tests/studies/canonical_point_survival_policies.py:177`, `REFERENCE_METADATA["reference_construction"]`:
  `"lmtp cf_tmle and theta_dr with trt of length one, K event and censoring nodes, ..."`. This
  string is written into the study's committed artifacts by the run.
- `tests/unit/test_point_policy_mtp.py:6`: "This is ``lmtp`` with ``trt`` of length one."

The module docstring of study C (lines 26-31) and the docs say the opposite, so the record
contradicts itself.

**Required fix.** Before the push for the run: reword the metadata to "K copied treatment columns
with the shifted value at the first and the observed value after it (identity policy at
t >= 2), trt of length K, ...", and fix both docstrings. Grep `length one` / `length 1` over the
diff afterwards.

## 2. Medium: the continuous held dose has no test, and the evidence row says it has one

**Evidence.**

- `docs/technical-reference/evidence.md` (new row "a known stochastic policy or a modified
  treatment policy at a held node 1") says: "a continuous dose at a held node has fast-tier
  evidence only (`tests/e2e/test_point_survival.py`)". That module has no continuous dose, no
  `continuous_treatment`, no `Shift` and no `ModifiedPolicy`. No X13 test uses
  `continuous_treatment`.
- `longitudinal-tmle.md` lists "a modified treatment policy (categorical or continuous)" among
  the plans at node 1.
- Probe 3: `LTMLE({"up": Shift(0.5, cap=None)}).fit(frame, treatment="D",
  continuous_treatment=["D"], ...)` on a three-node survival panel fits, summary prints
  "one baseline decision 'D', held over 3 node(s)". So the path works, untested.
- `TimeToEvent` and `from_time_to_event` have no `continuous_treatment` argument, and pass
  `continuous_nodes=()`. On the long path an MTP on a continuous baseline dose is impossible.
  The plan's parity table row "MTP on a baseline dose: yes (X12 at node 1)" holds on the wide
  path only. `lmtp` `shift` on a continuous baseline dose is the parity target.

**Required fix.**

- Add a fast test of the continuous held dose: the held fit with `Shift(...)` equals the
  copied-column fit with `DynamicRegimen((Shift, Shift(0), Shift(0)))` on
  `continuous_treatment=[D1, D2, D3]` (the categorical analogue
  `test_an_mtp_at_node_one_equals_identity_policies_on_copied_columns` exists). Also assert the
  held nodes fit no density (`mechanism.densities` has node 1 only). If the identity Shift(0)
  ratio is not exactly one under the binned density, compare to a tolerance and say why.
- Either add `continuous_treatment: bool` (or a column list) to `from_time_to_event` and
  `TimeToEvent`, which is a natural extension under the generous rule, or state in the
  `TimeToEvent` docstring, the user guide and the evidence row that the long path takes a
  categorical dose only.
- Correct the evidence-row text to name the test that exists.

## 3. Medium: one event-free grid node refuses the whole gridded fit

**Evidence.** `sequential._check_outcome_varies` (shipped) refuses the horizon regression when
every follower has the same `Y_m`. Probe 2: a `TimeToEvent`-style frame where arm 0 has no event
in `(0, 1]` raises `LongitudinalError: every unit following regimen 'c' through time 1 has the
same outcome ([0.0]) ... The risk at horizon 1 is not estimable from this sample`, with a
logistic and with a linear outcome learner. The fit reports every node by default. The default
grid is `g_k = k` up to the largest event time, and the docs warn that a day-level grid has
thousands of nodes. On such a grid a node with no event in one arm, or for one cause, is the
normal case, so the default `TimeToEvent` fit refuses on most real data. `survtmle` reports
such a `t0`. The parameter is well defined: the hazard MLE at that node is zero and the risk
equals the risk at node `m - 1`. Nothing in the X13 docs or docstrings mentions the rule.

**Required fix.** At minimum: document the rule beside the default grid in the `TimeToEvent`
and `from_time_to_event` docstrings, the user-guide rule table and `longitudinal-tmle.md`
(remedy: `horizons=` at grid times where each arm has events, or a coarser declared grid), and
pin it with one test on a long-path fit. Then ask the orchestrator whether the engine should
treat an all-zero horizon target the way the censoring guard treats an all-retained node (fixed
hazard zero, an omission row). That change touches the targeting at a degenerate `Q`, so it
needs its own witness. Do not make it silently.

## 4. Low: the R9 test covers the static case only

**Evidence.** `test_a_multi_node_plan_on_a_held_design_is_refused_before_any_learner` uses
`{"switch": (0, 1, 1)}` only. Plan 2.7 R9 also names a multi-node `DynamicRegimen`, policy and
MTP. Probe 6 shows each is refused with the R9 message (rules x3, policies x3, MTP + two
`Shift(0)`, `DynamicRegimen` of static labels), so the behaviour is right and unpinned.

**Required fix.** Parametrize the R9 test over those four plans, with the raising learner.

## 5. Low: a repeated static plan of the wrong length passes

**Evidence.** Probe 6: `{"x": (1, 1)}` on a K = 3 held design fits as arm 1. On a non-held
design the same plan raises "a plan assigns 2 arm(s) but the data has 3 treatment node(s)".
`_held_plan` collapses any all-equal static plan regardless of its length.

**Required fix.** Accept length 1 or `data.n_times`; refuse other lengths with the shipped
length message. This needs `n_times` passed to `_held_plan`.

## 6. Low: `TimeToEvent._check_prepared` does not reconcile the grid or the causes

**Evidence.** Probe 7: a container built with `grid=[1, 2, 3, 4]` (default would be 1..3) is
accepted by a `TimeToEvent` with `grid=None`. A container built with `causes=None` (labels
`'1'`, `'2'`) is accepted by a design declaring `causes={1: "relapse", 2: "death"}`; the design's
labels are silently dropped.

**Required fix.** With `grid=None`, require the container grid to equal the default grid of its
own times (or record the default flag on the container). Compare `causes` with
`data.cause_labels`/`event_codes`. Add both cases to `test_r10_a_container_from_the_other_path`.

## 7. Low: one doc sentence is wrong for event times

**Evidence.** `longitudinal-tmle.md`, "A censoring node with no censoring": "On the long layout
node 1 always has this shape, because every time is at least $g_1$." An event time can be below
`g_1` (grid `[30, 60]`, event at day 10). The true reason is that every censoring time is a grid
value or later than `g_K`, so a censored unit is observed through node 1.

**Required fix.** "because every censoring time is at least $g_1$". Same check for the
`fit_mechanism` comment "This is the first node of every default integer grid", which is right.

## 8. Low: the censoring column names state the wrong inequality

**Evidence.** `from_time_to_event` names node k's censoring column `f"{time}>{g_k}"`. Node k's
indicator is $C_k = 1\{C \ge g_k\}$, equivalently $1\{C > g_{k-1}\}$. A unit censored at `g_j`
has `C_j = 1` although `time > g_j` is false. The name shows in the nuisance report and
`summary()` only, so nothing numeric moves.

**Required fix.** Name it `f"{time}>={g_k}"`, or `f"{time}>{g_(k-1)}"` with `g_0 = 0`.

## 9. Low: `getattr` fallbacks on the new `Mechanism` fields

**Evidence.** `validation/longitudinal.py` reads `getattr(mechanism, "no_censoring_nodes", ())`
and `getattr(mechanism, "no_censoring_folds", {})`. Both fields have defaults on the dataclass,
so the fallback only serves an object pickled before X13, which `CLAUDE.md` rules out.

**Required fix.** Read the attributes directly.

## 10. Low: `CausalStudy` docstring

**Evidence.** `study.py` `CausalStudy` Parameters and Attributes still say
`design : PointTreatment or LongitudinalTreatment`; the annotations now include `TimeToEvent`.

**Required fix.** Add `TimeToEvent` in both places and to See Also.

## 11. Low: study A does not state its `initial_estimate`

**Evidence.** `tests/studies/evidence/claims.py:92` says what `initial_estimate` means "is the
study's to state". In study A the `cleverly` value is `mean(steps[0].initial)`, the node-1
regression of already targeted pseudo-outcomes, while the `survtmle` value is a `Gcomp=TRUE`
call, the fully untargeted recursion. The progress file records that the two agree at t = 1 and
differ by about 1e-3 later. The module docstring does not say it, so a reader of the paired
table could read the two initial columns as one quantity.

**Required fix.** One paragraph in the study A module docstring (and so in the evidence page),
and the same note for study C, whose `lmtp` initial is the first regression at the shifted value.

## 12. Info: the cross-fit fold rule is right, and should stay a rule, not a refusal

A training fold with no censored unit at node t while the sample has some means every censored
unit at that node sits in that fold's held-out part. So the held-out fold always contradicts the
prediction 1. That prediction is still the training-fold maximum-likelihood value; it enters
only the clever covariate of held-out uncensored units ($1/c = 1$ in place of about
$1 - O(1/n)$), and the case needs O(1) censored units at the node, where any learner returns
about 1. Probe 1 (one censored unit, `n_folds` 2 and 5) fits, records
`no_censoring_folds = {2: (k,)}` and the `LONGITUDINAL_NO_CENSORING_IN_FOLD` omission; the
node's model row stays and its log loss is dominated by the one clipped held-out unit (0.088).
A refusal would make the fit depend on the fold draw, which the shipped messages forbid tuning.
A warning adds nothing the omission row does not say.

Optional: add one sentence to the omission constant's comment and to `validation-methods.md`
that the held-out fold of such a training fold holds every censored unit at the node.

## 13. Info: a training fold with every eligible unit censored

`one_value` returns 0.0 for such a fold, so `_ConstantFit(0.0)` predicts retention 0 and the
fold is appended to `no_censoring_folds`, which would mislabel it. Probe 1 shows it never
reaches a result: the outer outcome regression of that fold has no follower and raises
`LongitudinalError` ("no unit followed regimen 't' through time 2 in outer training fold 1"),
and an all-censored node in sample raises the same way. No fix is required. A one-line comment
in `cross_fit_companion`, or restricting the constant fit to the value 1 with an assertion,
would make the invariant explicit.

## 14. Info: confirmed correct

- **No-censoring guard.** `_retains_every_eligible_unit` reads exactly the rows the censoring
  learner is fitted on (`at_risk`, positive weight) and the same target (`C_t`). It fires before
  any learner, gives factor 1.0 at every plan, ones for `censoring_observed`, and an empty
  diagnostics tuple. The step-3 claim that no study moves holds: I checked
  `make_longitudinal*` (node-1 retention `expit(2.2 + ...)`) and `survival_grid_law`; every
  registered censoring node has censoring with hundreds at risk. The guard also protects
  bootstrap replicates.
- **Held identity nodes.** `fit_mechanism` checks `is_held_node` before `is_continuous_node`, so
  a held continuous dose fits node 1's density only. `history_design` skips held nodes (one
  block per decision); `outcome_design` adds a block only for policy nodes, and `_resolve_plan`
  never makes a held node a policy or MTP node. `encode_assignment` writes the observed node-1
  code at held nodes on reachable rows, so the follower mask is unchanged. The F1 and MTP
  Gateaux tests with censoring and the mutation to `q^K` are real witnesses.
- **R9.** Behaviour correct for every multi-node form I tried (finding 4 is test coverage).
- **Binning.** `_event_node` (`searchsorted left + 1`) puts `T in (g_{k-1}, g_k]` at node k;
  `_censor_node` (`+2`) observes a unit censored at `g_j` through node j, event first. R11
  refuses censoring strictly inside `(0, g_K)` off the grid, including below `g_1`; a censoring
  at `g_K` or later is the administrative end, as is an event after `g_K` (D7). The floor-binning
  and censor-first mutations fail the exact identity.
- **Grid RMST.** $g_m - \sum_{k=2}^m (g_k - g_{k-1}) F(g_{k-1})$ is what `rmst` computes; the
  unit-grid branch keeps the wide `tau = K + 1`.
- **D5.** The held end-of-study fit equals point TMLE with `delta=` at `rel=1e-12` plus a
  `1e-12` floor in estimate and curve, and the copied-column identity is bit-exact locally and
  `rtol=1e-12` in CI.
- **lmtp pairing.** K copied columns with the shift at column 1 is the right parity target. In
  `lmtp` each node's prediction replaces only the current `A_t` and keeps the natural history,
  so with copies the later nodes are evaluated at the natural values: Díaz et al. (2023),
  Definition 1, with the identity policy at `t >= 2`. The duplicated columns are collinear in the
  later `glm` fits, which only aliases coefficients. The supplied ratios are `q/g` (policy) or
  the induced dose density over `g` (MTP) at node 1, and `1{C_t = 1}/(1 - dropout)` after it,
  which matches the law (dropout depends on `A, W` only, node 1 has none).
- **survtmle pairing.** The per-visit `glm.ctime` with no shared term factorises by visit and is
  the per-node fit; `G_dC = 1` at `t = 1` matches the node-1 guard; the IC variance is
  `sum(ic^2)/n^2` as in `tmle_mean.R`; `check_estimation_rows` stops the run on a missing visit,
  consistent with the no-redraw rule.
- **Studies.** Primary vs property split, new seeds, exact efficiency bounds, power cell sized on
  the exact law (0.99999...), both-wrong control limits, failure probes, the 25 x 80 clustered
  cell (exact IID/cluster SE ratio 0.733 < 0.80 ceiling; 25 clusters is above the measured
  20-cluster minimum), the red-cell routes in each module docstring, and the budget (about 25
  CPU-h against 42) are all declared before any run. The 25-cluster cell sits near the low end
  of the measured few-cluster range; its route to the cluster owner is already declared.
- **Linux pins.** Cross-path bit identities are guarded by `EXACT = os.environ.get("CI") is None`
  with `rtol=1e-12` in CI. The unguarded `==` checks compare two results of one code path on one
  platform (point-mass policy against its rule, a `CellMeans` constant against the guard, a
  product of the same factors in the same order), or booleans, so they are platform-safe.
- **Docs.** The STE prose checker reports no new undecided finding. The method-evidence pages and
  the roadmap edits are post-run steps in the progress file, as planned.
