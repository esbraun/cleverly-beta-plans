# X14 implementation review: hazard-based and monotone survival curves

Reviewer: opus, 2026-10-12. Scope: `git diff origin/main...HEAD -- src tests` on
`claude/project-thread-njvfas` (commits 63ac53fb..baaa2d36). Docs and the uncommitted docs edits
are out of scope. Read: `X14-plan.md` sections 1-3 (rev 2), `X14-plan-review.md`, `X14-progress.md`,
CLAUDE.md, every file in the diff, the tmle3 sources at `_x13_tmle3_*.R`.

Probes are in `/tmp/claude-0/-home-claude/ff620cd2-63ac-53fb-a8be-6ca1783d88bc/scratchpad/review/`.
All X14 test modules pass locally (144 tests: `test_hazard_*`, `test_isotonic_projection`,
`test_survival_monotone`, `test_hazard_empty_cells`, `test_point_survival_*`,
`e2e/test_hazard_survival`).

## What was verified (no finding)

| item | evidence |
| --- | --- |
| EIF and clever covariate | `_score_terms` (hazard.py:622-659) is $q_r(A)\sum_{k\le t}\frac{R_k}{gG_k}[\mathrm{res}_j-\frac{F_j(t)-F_j(k)}{S(k)}\sum_l\mathrm{res}_l]$, which is plan 1.3 and Rytgaard 3.1. At $J=1$ the bracket is $S(t)/S(k)$ (Moore (11)-(12)). `direction` (hazard.py:717-761) is the same sum over targets through reversed running sums; I re-derived it. E2 checks the IC against the Gateaux derivative on both laws |
| censoring index | $G_k=\prod_{s\le k}c_s$ with censoring before the node-$k$ event, Moore's $\bar G(k_-)$. M1 lags it and E3 breaks |
| multinomial submodel and clip | softmax logits, clip after each update, $\lambda_0>0$ always (M15 positive check). I found no input for which `from_hazards` maps a near-one hazard to the floor through a NaN (200,000 random $\rho_1$ with $\rho_2=1$) |
| one-step walk | fixed $\Sigma=\operatorname{diag}(P_nD_m^2)$ at the initial fit, direction $\Sigma^{-1}s/\lVert s\rVert_\Sigma$, halving on a norm rise, last accepted iterate reported |
| weights, policies, rules, third arm | E7, E8, M7, M8, M11. A probe with treatment codes relabelled to {15, 25, 35} gives a known rule $d\equiv25$ bit-identical to the static arm 25 on both algorithms (`probe_rule.py`) |
| design columns | the per-node hazard design is `[W1, W2, A]` (`probe_design.py`), as studies H and C state |
| convergence at study scale | S1 and S2 at n = 2,000, study learners: per horizon 2-3 iterations, one step 152-223 steps, all converged at 1e-10, 0.2-2.2 CPU-s per fit (`probe_conv.py`). Saturated `CellMeans` cells: 15/15 converged on S1 and S2, both algorithms (`probe_cells.py`) |
| refusals H1-H11 | each pinned before any learner (`test_hazard_refusals.py`); H10 lives in `TMLEMethod.estimator_kwargs` |
| compatibility code | none. `_LongitudinalReplayRecipe.__setstate__` is the existing plan re-freeze, extended to `hazard.levels` |
| linear-remainder pattern | not exposed: the hazards, `g` and `G` regress on `(W, A)`, not on an estimated index, so the remainder is the product $(\hat G-G_0)(\hat\lambda-\lambda_0)$. See F12 for the missing record |

## Findings

### F1. should-fix. A "full" hazard cell stalls both algorithms; it is the mirror of the empty-cell stall and has no witness

`hazard.py:576-594` (`hazard_inputs`), `hazard.py:222-231` (`constant_nodes`), `hazard.py:264-285`.

A cell is *full* when every follower at risk at node $k$ with observed level $a$ has an event. Its
maximum-likelihood all-cause hazard is 1. The softmax clip holds $\lambda_0\ge$ about $5\times10^{-4}$,
so the residual $1-\lambda$ on every follower in the cell can never reach zero. No other node can
absorb it: for target $t=k$ the earlier nodes' bracket is $1-\lambda_k\approx5\times10^{-4}$. The
implementation flags the cell for `constant_node_plugin` but does not hold it, unlike an empty cell.

Probe `probe_full.py` (n = 400, arm 1 all fail at node 2, `horizons=[1, 2]`, logistic learners):

```
iterative converged [True, False] rel ['2.87e-12', '3.11e-07'] steps [2, 20] failure [None, 'max_iter_reached']
  a1 t 1 0.197553 influence_curve
one_step  converged [False] rel ['5.00e-04'] steps [20000] failure ['max_iter_reached']
  a1 t 1 0.197608 influence_curve
```

The one-step walk spends the whole 20,000-step cap. Every other target of that walk (here
`risk_regimen[a1 @ t=1]` and the whole `a0` curve) then reports an interval from a walk that did not
converge. That is the stall the progress file found for empty cells on seed 36, so the
implementation's own rationale applies here too. `test_hazard_empty_cells.py:71` asserts
`not inputs.full.any()`. No test has a full cell, so deleting `| self.full` from `constant_nodes`
fails nothing. CLAUDE.md requires a nonzero witness for each such mask.

Fix: hold a full cell the way an empty cell is held. Set $\lambda_0=0$ there, and guard the
$1/S(k)$ divisions at that level for later nodes, which have no followers. Alternatively, drop the
pinned cell's residual from the stopping score, because its status already withholds the
parameters that read it. Then add a witness like `probe_full.py` that pins convergence, the status
of each parameter, and a mutation in which the cell is clipped instead of held and the walk stalls.

### F2. should-fix. The `tmle3` runner passes a `data.table` to `transform_data`, which indexes it as a data frame

`tests/canonical/tmle3_survival/run_study.R:171` (data construction) and `:120` (call).

`tmle3_Spec_survival$transform_data` (`_x13_tmle3_tmle3_Spec_survival.R`) does
`T_tilde_data <- data[T_tilde_name]` and `Delta_data <- data[Delta_name]`. Those are data-frame
column subsets. tmle3 imports data.table, so its namespace is data.table-aware, and `DT["T_tilde"]` on
an unkeyed `data.table` is a character join. Recent data.table versions raise an error for it
("When i is a data.table (or character vector), the columns to join by must be specified using
'on=' ..."). tmle3's own survival vignette and tests pass a `data.frame` (`read.csv`, or
`survival::veteran`), and `survival_tx_task` converts with `setDT` afterwards. I could not run R
here, so this is a source reading, not a run. If it holds, every study C replicate fails on its
first call.

Fix: build `data` with `data.frame(...)`, or pass `as.data.frame(data)` to `transform_data`. Fix it
before the A2 smoke, because the runner hash is gated and each fix is a new declared hash.

### F3. should-fix. The `tmle3` runner probably reads a field that `tmle3_Update` does not have, and then loses its log line without an error

`run_study.R:158-159`.

The runner logs `updater$steps` and `updater$steps >= maxit`. From my reading of `tmle3_Update`, the
step counter is the active binding `step_number`, and `steps` is only a loop variable inside
`update()`. I could not check this here because the `tmle3_Update.R` base source is not in the
plans folder. Progress deviation 5 lists `updater$steps` as an item for the smoke to confirm. An
absent R6 field reads as `NULL`, and `sprintf` with a `NULL` argument returns `character(0)`. The
per-replicate record that plan 3.4 requires (steps, `maxit` bound, travel, SE gap) would then
disappear and nothing would stop the run.

Fix: use `updater$step_number`, or `length(updater$epsilons)`, after confirming the name. Add
`stopifnot(length(line) == 1)` on the formatted message, so that a missing field stops the run
instead of dropping the record.

### F4. should-fix. The isotonic study cell never binds, so it is not evidence for the projection

`tests/studies/point_survival_curve_properties.py:230-262` (`isotonic_t2`), progress deviation 7.

The M-node cell fits `"iterated_mean"` with saturated `CellMeans` for every nuisance on a two-node
law. With saturated regressions, the horizon-2 pseudo-outcome $Y_1+(1-Y_1)\hat Q_2\ge Y_1$ cell by
cell. The horizon-2 risk therefore exceeds the horizon-1 risk in every sample, by about 0.14.
Probe `probe_mnode.py`, 20 draws at n = 2,000:

```
moved 0 of 20; min increment over regimens per sample (min, median): 0.136, 0.152
```

The cell measures the unprojected iterated-mean estimator. Its diagnostic `isotonic_t2__moved` will
read a binding share of 0 by construction. S-mono is dropped (deviation 1) and S-sdr waits for X4.
As a result, no declared cell exercises a projection that moves a level. Under strict increase that
is what Theorem 2 predicts asymptotically, so the cell is not wrong. Labelled as the isotonic
calibration evidence, though, it overstates what it measures.

Fix: before the declaration, publish the expected binding share as 0 with the argument above, and
state in the module docstring and the evidence page that the cell checks only the identity case of
the projection. Optionally, add a cell that binds at a declared, non-trivial rate, such as a
misspecified, non-saturated learner on a law with a small node-2 increment. Its prediction must be
declared from the limit ICs (plan F1 step 5) before the run.

### F5. should-fix. W1 shows one-step monotonicity only on a degenerate witness

`tests/unit/test_survival_monotone.py:1-11, 66-76`, progress deviation 2.

On the witness (`n=300, seed=3, hazard_scale={3: 0.1}`), arm 1's node-3 cell is empty, so it is held
at exactly 0 and every unit's $F(3)=F(2)$ exactly. The one-step curve is flat at the one place
where the iterated-mean curve decreases, so the empty-cell rule makes `np.diff >= 0` true there
regardless of the walk. The per-horizon curve decreases only by a rounding error. A search over
30 seeds (`probe_w1.py`, n = 600, `hazard_scale={3: 0.1}`, ridge learner `C=0.02`, no constant node)
found no sample where the per-horizon or the iterated-mean curve decreases by more than 1e-6. A
non-degenerate witness is therefore hard to find, and that is a finding about the roadmap line
"monotone on a law where per-horizon targeting is not". Today the line is met only through the
iterated-mean estimator at an empty node.

Fix: state this plainly in the W1 docstring and in the evidence row. Also add an engineered witness
where the walk itself does the work: an initial hazard learner that is non-monotone across nodes
by construction, or a fixed initial `InitialHazards` injected through `walk_curve` and
`solve_per_horizon` directly, where the per-horizon states give $F_{t+1}<F_t$ by more than 1e-6 at
a node with events and the one-step state does not.

### F6. should-fix. Part (a) solves the score equations by a finite-difference Newton step, an undeclared deviation, and the plan's MLE step is an untested fallback

`hazard.py:808-935` (`solve_per_horizon`, `_secant_step`), `:938-985` (`_newton`).

Plan 2.4 specifies "Newton on the weighted multinomial log-likelihood ... with the current logits as
the offset" (Moore (13) iterated). The implementation instead solves the scores with a
forward-difference Jacobian in $\epsilon$. That Jacobian carries $\partial h/\partial\epsilon$, and the
MLE fit runs only when the secant step fails. This is a valid TMLE: the endpoint solves
$P_nD^*=0$ inside the fluctuation path. However, the progress file does not list it as a deviation,
and the module docstring and E-tests do not mention it. In every probe run the fallback was never
reached: S1/S2 at n = 2,000 and the exact laws gave `newton: 0, secant_none: 0` (`probe_conv.py`).
`_newton` is therefore untested. Forced alone (`probe_fallback.py`, `_secant_step` returns `None`),
it does work:

```
one cause  fallback-only: max |psi-truth| 5.4e-11 converged True [1, 10, 16]
two causes fallback-only: max |psi-truth| 5.7e-11 converged True [1, 11]
survival / competing (n=2000): converged True, 1-4 iterations
```

M4's positive control ("a Newton step absorbs the sign") holds only for the secant path. With a
flipped `direction`, `_newton` fits $\epsilon$ against `_clever_observed` (unflipped) and then moves
along the flipped basis, so the two paths disagree in sign.

Fix: declare the deviation in the progress file and the docs. Add a test that forces the fallback
(monkeypatch `_secant_step` to return `None`) and asserts E3 and E4 on both laws. Also remove the
docstring's unverified "converges quadratically" claim, or pin it with an iteration-count test.

### F7. nit. On an isotonic fit a contrast's estimate is projected, but its simultaneous band is still centred on the unprojected contrast

`estimator.py:2519-2563` (`_project_bands`), `:3529-3541`.

The level curves get projected limits, and the contrast bands are "kept as built" from the
unprojected estimates. The contrast's reported `psi` is re-derived from the projected levels, so
the band midpoint and the estimate differ. Probe `probe_iso3.py` (n = 200, seed 17,
`hazard_scale={3: 0.3}`):

```
ate_regimen[a0 vs a1 @ t=2]  psi=+0.095753  band_mid=+0.095536
```

The coverage claim (Theorem 1 (iv) per curve, contrasts unchanged) still holds. The estimate can
leave its own band only when a PAVA move exceeds $c\cdot\mathrm{SE}$ of the contrast, which is rare.
Plan 2.6 says "the contrasts do not change", but the contrasts do change. Fix: document that a
contrast band is the unprojected band, and add a test that pins the stated relation. Otherwise
re-centre it, which gives up the finite-sample Theorem 1 argument for contrasts.

### F8. nit. A level with no interval enters the level projection but not the band projection

`estimator.py:2549-2556`.

`_project_bands` projects each curve's limits over the horizons present in the band. A parameter
with `constant_node_plugin` status is left out of the band, but `_project_fits` still pools its
level with its neighbours. In `probe_iso3.py`, `risk_regimen[a1 @ t=3]` (constant node) and
`t=2` were pooled to 0.124335, while the `t=2` band limits were left unprojected (band midpoint
0.124552). The projected estimate still lies inside the band, so this is a consistency nit. Fix:
document it, or project the levels over the same horizon set that the band uses.

### F9. nit. Mutation controls M14 and M15, and the E11 norm check, are tautological

`test_hazard_survival_mutations.py:378-411` (M14), `:439-463` (M15); `test_hazard_survival_law.py:400`.

- M14 replaces `walk_curve` and then checks that the *recorded* `sigma` differs from the initial
  one. A walk that steps with a moving $\Sigma$ but records the initial one passes E11. Fix: capture
  the `coefficients` passed to `direction` with a monkeypatch spy, and assert
  `coefficients * norm * sigma_initial == score` at every step.
- M15's "mutation" replaces `from_hazards` with a function written in the test and asserts that
  this test-written function fails. No production code runs. Fix: drop it, or mutate the clip
  inside `HazardState.moved` or `from_hazards`.
- E11's `np.diff(norms) <= 0` is the walk's own acceptance rule, so it cannot fail unless that
  rule changes. That is acceptable as a regression pin, but it is not evidence.

### F10. nit. The claim that the vectorised reduction is necessary for floating-point monotonicity is unsupported

`hazard.py:56-61`, `:296-306`; plan invariant 2.11.2.

Any summation order that is fixed and independent of the values preserves elementwise order,
because round-to-nearest is monotone. A per-horizon loop of `np.average` uses the same order for
each column of the same length. Probe `probe_mono.py` (3,000 random cases, increments down to
1e-15, random weights) found 0 violations for both the vectorised form and the per-horizon loop.
CLAUDE.md asks for evidence behind each material claim. Fix: state the sufficient condition as
"one value-independent reduction order shared by every horizon", and delete "a per-horizon loop of
`np.average` would not keep that guarantee". Otherwise add a counterexample test.

### F11. nit. The empty-cell hold overrides the user's learner, and a zero W-subcell is treated differently

`hazard.py:576-594`, `:276-285`.

The hold is keyed on the observed level only, through `(node, level, cause)`. It replaces the
learner's prediction for every $W$ at that cell, which is a data-adaptive switch to the stratum
NPMLE. An unpenalized GLM predicts about 0 there anyway, but a penalized or smooth learner does
not. A cell that is empty only within a $W$-stratum (a `CellMeans` zero) is instead clipped to the
$5\times10^{-4}$ floor and then fluctuated. On S2 with `CellMeans` this happens in 15 of 15
replicates (`probe_cells.py`), and those fits still converge. The same floor biases fine-grid fits
whose true per-node hazards lie below $(1-\alpha)/\alpha\approx5\times10^{-4}$. Fix: document both
rules and the floor in the technical reference. The docs are out of scope here.

### F12. nit (process). Items the plan required are not recorded

- The orchestrator note (plan, 2026-10-08) requires the linear-remainder result in the progress
  file. It is absent (grep). The result is "not exposed", as in the verified table.
- Plan 2.3's "inference-status kinds for hazard fits" are not added. Only the bootstrap kind is set
  to `None` for hazard and isotonic fits (`estimator.py:3574`). IC intervals of a longitudinal fit
  carry no runtime licence, so nothing is wrong, but the progress file should record the reading
  that replaced the plan row.
- Part (c) on `SDR` and the S-sdr cell wait for X4. Implementation started before X4 merged, against
  plan section 0 ("Implementation starts after X4 merges"). The progress header says so, but the
  deviation table does not list it.
- Hazard intervals, including the cross-fitted ones (Q6, "no source read" for the pooled one-step
  step), ship in code while studies H, C and X are unregistered. That is acceptable before the runs,
  but registration must land before merge.

### F13. nit. Code quality

- `sequential.py:620`: `hazard: Any = None`. Type it `HazardFit | None` under `TYPE_CHECKING`.
- `HazardInputs` properties (`n`, `n_times`, `n_levels`, ...) and `scores`/`influence` recompute
  `_observed` and `event_indicators` repeatedly. A one-step walk calls `scores` once per step, which
  is fine at the measured 0.9-2.2 s.
- The fast-tier cost is high: `test_e5_one_step...[one cause]` 70 s, `test_e11...[one cause]` 42 s,
  and the `misspecified1` setup 44 s. `functools.cache` on `_wrong` does not cross xdist workers.
  Consider running E5, E6 and E11 on the two-node `SMALL` law. They do not need the 32,768-row law.
- `test_point_survival_hazard_study.py:38` and `test_point_survival_curve_study.py:37`
  (`CONTROL_LIMITS`) pin numbers from an offline script. That is the repo pattern, and the log
  sits beside the plan.

### Deviations declared in `X14-progress.md`: judgement

| # | deviation | sound? |
| --- | --- | --- |
| 1 | S-mono cells not declared (no feasible $\kappa$) | yes. Plan step 4 says to report and never redesign the law. Consequence: no cell measures a binding projection (F4) and no cell measures one-step monotonicity where per-horizon targeting fails (F5) |
| 2 | W1 per-horizon decrease is rounding-level | honest, but it makes W1 degenerate (F5) |
| 3 | study X has a primary | yes, it mirrors `point-treatment-survival-crossfit` |
| 4 | glmnet 5.0 sha256 from the conda-forge recipe | acceptable; the Dockerfile verifies the hash. The image is unbuilt |
| 5 | study C runner unexercised | acceptable only with F2 and F3 fixed before the smoke |
| 6 | S3 regimens and exact bounds | yes; `test_the_rule_and_the_policy_are_different_parameters` |
| 7 | M-node isotonic cell | its binding share is 0 by construction (F4) |
| (undeclared) | part (a) solves scores by a secant Newton step | valid, but must be declared and the fallback tested (F6) |
| (undeclared) | the full-cell analogue of the empty-cell rule | missing (F1) |

## Verdict

The core science is right. The EIF, the clever covariates and the `direction` algebra match Moore,
Rytgaard and Cai. Both algorithms solve every target's score on the exact laws. The double-robust
witness, the Gateaux-derivative check and most mutation controls (M1-M9, M11, M12) fail under their
mutations as they should. The isotonic projection of levels and band limits is PAVA with ICs, SEs
and the critical value untouched (E9, E9b, M10, M13). I found no blocker. Before the declaration,
the empty-cell rule needs its mirror for full cells (F1), which today burns the 20,000-step cap and
leaves the other targets of the walk unsolved. Fix the `tmle3` runner's likely `data.table` and
`steps` misuse (F2, F3) before the smoke. Re-describe or replace the isotonic cell (F4) and the W1
witness (F5), because each measures only the degenerate case. Declare part (a)'s secant solver and
test its MLE fallback (F6). F7-F13 are documentation, test-strength and process nits.
