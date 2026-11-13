# X70 part (a): implementation review

Reviewer: independent implementation review of `x70-part-a`, commits `b68143d..3267be8`
(worktree `/home/user/x70-a`), against plan sections 1.2, 2.4, 3.0, 3.3, 4.3 and Rev 3.0.

## Verdict

**Fix then re-review.**

The engine is right when the fit estimates the mechanism. The slot construction, the prefix-summed
direction, the observed-match score, held cells by (node, prefix, cause), the refusals of the plan
and every mutation of 4.3 are in place and pass (`test_hazard_multinode.py` and
`test_hazard_refusals.py`: 90 passed). One composition is not refused and comes back silently
biased: a declared treatment mechanism at a later node, or declared censoring probabilities at any
node (finding 1). The H17 cap also fires on fits with static arms only, and its message then says
something false (finding 2).

## Findings

### 1. Blocking: declared mechanisms bias the multi-node hazard fit with no refusal

`src/cleverly/longitudinal/sequential.py:1412-1418` (treatment) and `:1497-1499` (censoring),
reached through `src/cleverly/longitudinal/estimator.py:5769-5776` and `hazard.py:2397-2457`.

**Problem.** `fit_mechanism` files a declared node's factor under every plan label as
`declared[rows, plan.arm(time)]`, the declared probability *at the observed history*. A declared
retention probability is filed under every plan unchanged. The shipped engines read these only
where the plan's history equals the observed one, so this was correct there. Part (a) also reads
`inverse` at every slot in `direction`: at a slot whose prefix differs from the unit's observed
prefix, the weight is then $g_k(u_k \mid \bar A_{k-1}, W)$ and $c_k(\bar A_k, W)$, not
$g_k(u_k \mid \bar u_{k-1}, W)$ and $c_k(\bar u_k, W)$. The score is still the right one, because
it reads only matching slots, so the walk converges. But two units with the same $W$ get different
moves on the copy of the same hazard $\lambda(k \mid \bar a_k, W)$. After the walk the state is no
longer one law across units, and the plug-in is no longer a substitution estimator. This is the
cross-unit form of the one-law argument that the prefix sum enforces within a unit. H26 refuses a
tilt for exactly this reason ("the declared mechanism gives it only at the observed history"), but
the same gap in the weights is not refused.

**Verification.** I ran the base exact law of `test_hazard_multinode.py` (wrong hazard learner)
with the true mechanism declared, using scripts in
`/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/rev/known*.py`:

| declared | regimens | max miss vs enumerated truth |
| --- | --- | --- |
| nothing (estimated `CellProbabilities`, as in the tests) | always, never | 8.4e-12 |
| true $g_1, g_2, g_3$ via `treatment_probabilities=` | always, never | **0.047** |
| the same | always, never, rule, policy | **0.046** |
| true retention via `censoring_probabilities=` only | always, never | **0.0060** |
| true $g_1$ only (no history) | always, never | 8.4e-12 |
| iterated-mean fit, true $g$ declared | always, never | 1.1e-16 |

The hazard fit reports `converged=True` with scores near 1e-11, so nothing warns. After the walk,
the hazard of one (slot, node, $W$) differs across units by up to 0.24, and every one of those
spreads is exactly zero on the estimated-mechanism fit. A sequentially randomized trial with
declared probabilities is the main use of a declared mechanism, so this is a likely input, not a
corner case.

**Fix.** Either (a) refuse before any learner, with an `api_redirection` refusal and a test, on a
multi-node hazard fit that declares a treatment factor at any node after the first or a retention
factor at any node. H26's reasoning carries over, so extend H26 or add a new id, plus a row in
`scope-and-refusals.md`. Or (b) build the weight at counterfactual prefixes from a source that
gives it, which a declared $(n, K)$ matrix cannot. Declared $g_1$ alone is safe, because node 1 has
no treatment history and the same holds for every unit. Either way, add the declared-mechanism
exact witness above as a test. It is also the missing control for the "mechanism read at the
slot's own codes" property (review item 1). No 4.3 mutation exercises that property, because at
matching slots the slot codes and the observed codes coincide. Correct the "mechanism" row of
`docs/technical-reference/longitudinal-tmle.md:1446` ("the cumulative ... along it is the
iterated-mean cumulative of that plan"), which is false for a declared factor.

### 2. Should-fix: H17 fires on fits with static arms only, with a false message, and the docs say it cannot

`src/cleverly/longitudinal/hazard.py:2070-2084`, `:1875`; `docs/technical-reference/longitudinal-tmle.md:1447`.

**Problem.** The cap is checked for every regimen, including static arms and rules, and the message
always reads "draws its treatment from a known policy at {m} nodes". The prediction scales with
$n \cdot T \cdot U$, so a large static fit crosses 2 GiB with no policy at all. The held engine fits
the same $n$, $T$ and number of slots with no cap, so these designs fit when the treatment is held
and are refused when it is decided at every node.

**Verification.** I ran `LTMLE` with four static regimens, $n = 100{,}000$ and $T = 20$, using
learners that raise if fitted (`.../scratchpad/rev/cap.py`). The fit raised: "regimen 'late' draws
its treatment from a known policy at 0 nodes, which gives 1 treatment paths with positive
probability. ... 100000 units, 20 nodes, 4 paths ... predicted peak of 2.2 GB, above the limit of 2
GB." The technical reference says "Static arms and rules stay far below it", and plan 2.4.3 says
the same, but that holds only at small $n \cdot T$.

**Fix.** Word the refusal from what pushed the fit over the cap. When no regimen draws, name the
size ($n$, $T$, $U$, $J$) and not a policy, and test that branch. Alternatively, apply the cap only
when some regimen draws from a policy, and let deterministic fits run as the held engine does. Fix
the doc sentence either way.

### 3. Minor: units and "traced" wording of H17

`PATH_PEAK_LIMIT = 2.0 * 1024.0**3` (`hazard.py:1803`) is 2 GiB, and the message prints
`peak / 1024**3` labelled "GB". `scope-and-refusals.md` and `survival.md` say 2 GB, while
`longitudinal-tmle.md:1447` says 2 GiB. Pick one unit. The message says "predicted peak". Plan
2.4.3 asks for honesty that the figure is a `tracemalloc` (traced, not resident) peak, which the
reference states but the message does not; "predicted traced peak" would close it.

### 4. Minor: H17 constants have little margin and the model form is off in $J$

From `PEAKS` (`tests/unit/test_hazard_multinode.py`), the traced bytes per state value are 287,
273, 204, 283 and 278. Least squares on $nTUJ$ alone gives 259 (the comment says 254, and the
two-column fit gives 252 and 3.9). The value rises from 278 to 287 between $(T, U) = (4, 16)$ and
$(5, 32)$, so 290 leaves about 1% margin at the largest fixture. It may under-predict at the
$(T, U)$ where H17 actually binds, for example $T = 10$ and $U = 512$ in the H17 test. The $J = 2$
fixture (204 per value) shows a large part that does not scale with $J$, so $a \cdot nTU + b \cdot
nTUJ$ would fit better. This only guards memory, so it is minor. The record test
`test_h17_the_predicted_peak_covers_each_measured_fit` can fail only if the constants are edited.
That is acceptable for a record, but a fixture near the binding size would justify the constant
better.

### 5. Minor: the gate's head tree was dirty

`x70a-gate-head/meta.json` records head `b00ae45` with a non-empty `diff_sha256` (`5f84f0d9…`), so
the head side ran with uncommitted edits. `b00ae45..3267be8` touches only `docs/references.md` and
`tests/unit/test_longitudinal_mixed_node.py`, and the base side ran from a clean tree at `b68143d`
(empty diff). All 11 studies compare equal at `--rtol 0` (458 rows), and the study list matches
plan 3.0. I find the evidence credible. Rerun the head side from clean `HEAD` when finding 1 is
fixed, since that fix will touch `src/`.

## Checked and found correct

- **Direction and score along slots.** `direction` multiplies `inverse` (per slot) by $q_r$ and by
  $\kappa$ on the slot's own curve, then `prefix_sum` gathers the class sum onto every copy.
  `_path_score_parts` and `_path_clever_observed` read the observed residual only at slots with
  `observed_match`, with $F$ and $S$ per slot. With an estimated mechanism the cumulative is
  `fit_mechanism` at `history_design(time, treatment=plan.values)` with the slot's codes, so it is
  read at the slot's own history, and the censoring factor likewise. The exact witnesses cover
  always, never, $d(W)$, a policy that depends on the previous arm, and "stay". They pass at 1e-8
  on both algorithms and with competing causes, and the initial plug-in misses.
- **IC test (`test_the_influence_curve_is_the_iterated_mean_curve`).** It is meaningful. It
  compares against the curve of the independent iterated-mean engine, not against a quantity
  computed by the same code. The curves have nonzero spread, and the comparison includes
  contrasts. It cannot see the direction at non-matching slots, which is finding 1.
- **Slots.** `_enumerate_paths` never reads `Plan.values`. Rules are evaluated on `[W]` for every
  row, and policies go through `counterfactual_policy_density`: every row, earlier codes replaced,
  simplex checked on every row, no zero overwrite, no collapse. Each regimen owns its slots, and
  `q` is zero elsewhere.
- **Held cells.** Cells are keyed by global (node, prefix value). Followers are at risk with
  positive weight, holds apply through `cells[:, k, :]` to every copy, and `constant_nodes` reads
  each regimen's owned slots. The rule/static shared-cell test and the held-reduction test (1e-10)
  pass.
- **Refusals.** H23, H22 (both orders), H21, H15, H26, H18 (separable, pooled, CTMLE, DRTMLE) and
  H17 are tested with learners that raise. Probes: continuous node 1 under a static plan meets the
  shipped static-dose refusal, a `Shift` at node 1 gets H21, an estimated-mechanism tilt at node 1
  or 2 gets `LTMLE_TILT_REFUSAL`, and a learned rule meets the learned-rule hazard refusal.
- **Mutations of 4.3.** Each one exists and patches the real seam: slots from `Plan.values`,
  copies apart (divergence plus a reported-vs-recomputed gap), double-counted mass, node-1 weight
  with its copy-law control, deviated residual, plug-in-term drop, and the MSM cell target with its
  no-modifier control.
- **Docs.** Rytgaard locators (Thm 1, display (19), display (13), Remark 1, Thm 2, §5.2) match
  `sources.md`. The roadmap (a) row is rewritten as Rev 3.0 requires, and the estimates are
  labelled `experimental`, which is tested. Exceptions: findings 1 to 3.
