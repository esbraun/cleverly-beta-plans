# X106 part J1 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/J1/comparison-plan.md` rev 1 and the prototype it describes. Binding context:
`rows/X106/plan.md` rev 3 sections 2 and 3.10 (not reopened here),
`external-review/scaling-assessment-2026-11-14/review-procedure.md` and its `longitudinal/`
evidence. Code: baseline cleverly-tmle `b2cc2573`, candidate prototype `c8bdbce6` (branch
`claude/project-thread-csqt70`; the only changed file is `src/cleverly/longitudinal/collaborative.py`).
Reviewer: independent design review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdict

| component | verdict | gating findings |
| --- | --- | --- |
| J1 SurvivalCTMLE candidate retention (E, bitwise) | REVISE | 1, 2, 3 |

The change itself checks out. Every run below was bitwise at both arms, and a randomized check of
the retention against `greedy_rule` found no mismatch. The prototype may continue to the
fast-suite witnesses. No pilot or acceptance run starts until a rev 2 fixes findings 1 to 3,
because two of the declared witnesses cannot do what the plan says and the "No guard" reasoning
is wrong for the covariate and node dimensions.

Counts: **blocker 0, major 3, minor 10, nit 4.**

## How the checks were made

Small diagnostic runs on this container (not the assessment's machine class, so they count toward
no pilot), with `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` at 1. The baseline
was selected with `PYTHONPATH=/home/user/wt-base/src`, and each record printed `cleverly.__file__`.
The digest hashed `estimates`, `selection`, `fits` and `fit_warnings` recursively, refused unknown
types, and skipped only the two new count fields. Live `_Position` objects were counted exactly
with weakref callbacks on every object `position()` returns. The scratch directory
`/tmp/claude-0/j1-dr` was deleted afterwards.

| case (both arms) | digests | peak live positions, baseline / candidate | solves |
| --- | --- | --- | --- |
| timing law, n = 3,000 (probe call) | equal | 50 / 11 (also 11 with `gc.disable()`) | 388 / 388 |
| instrument law of the unit tests (`Pick((4,), 5)`, 5 selection folds), restarts to `n_steps` 7 | equal | 115 / 15 | 1,529 / 1,529 |
| the same law with `{'a': 1, 'b': 1, 'c': 0}` | equal | 115 / 15 | 1,529 / 1,529 |
| `_heavy_censoring` law, 3 nodes, 3 horizons | equal | 141 / 17 | 2,362 / 2,362 |
| observation weights and a declared `selection_split`, n = 2,000 | equal | n/a | n/a |
| separation law (a covariate that separates `A`), two arms / three regimens | equal; aggregate warning "4 ..." / "6 ..." at both arms | n/a | n/a |
| candidate with path's pass-best `<` mutated to `<=` | still equal to baseline | 11 (timing), 15 (instrument) | `rebuilt` 16 and 48 |
| candidate with the full path run before `cross_validate` | still equal | 17 (timing) | 388 |

Retention logic in isolation: `_HazardSelector.path` was driven with a stub `position()` that
returns scripted risks keyed on `(terms, move, n_steps, start)`. The risks were drawn from {0.5, 1,
2, 2, 3, NaN, +inf, -inf} plus small integers, over pools of 0 to 3 moves each, for 20,000 random
tables. The returned positions (identity of key and start state) equalled the baseline caching
`path()` under `greedy_rule` on every table, with `rebuilt == 0` throughout. The tables covered
ties, non-finite risks, restarts and forced additions.

## Findings

### 1. Major. W3's duplicated column cannot produce a tie: the data layer drops it

`LongitudinalData.from_time_to_event` drops an exact duplicate baseline column with
`UserWarning: dropped 1 constant or duplicated covariate(s)` (`data/validate.py:649`). Checked:
with `W3 = W1`, `baseline_names` is `('W1', 'W2')`, and the fit's digests, solve count (388) and
`covariates` field equal the timing law's. A shifted or scaled copy survives but gives different
logistic arithmetic, so its tie is not exact. As written, W3 is W1 again, and mutation control (a)
"on W3" has no fixture.

Exact ties already occur on the declared laws. At horizon 1 every g2 move scores bitwise the same
risk: `('always', 1)` repeats 1050.4866693898234 at positions 2 to 5 on the timing law, and
`('a1', 1)` repeats 506.76802982818583 six times on the instrument law. Each such pass is a tied
best that is forced in after a restart. Mutation (a) fires on these ties (`rebuilt` 16 and 48,
digests still equal), so the control works once it names the right fixture.

Fix: replace W3 with these natural ties. The witness asserts that the tied risks are bitwise equal
and that the first tied move in try order is the accepted one. Point mutation (a) at W1 and W2.

### 2. Major. W7's double-count witness is vacuous on the instrument law

W7 is meant to show that `by_arm` reuse keeps the double count of non-converged candidate fits in
the aggregate `ConvergenceWarning`. On the instrument law with three regimens, `fit_warnings` is
empty at both arms, so the count is zero and the witness cannot fail. The prototype moved this
count (`unfitted`, computed once per key and added once per plan, `collaborative.py:2037-2052`),
so CLAUDE.md requires a nonzero witness. On a separation law the warning reads "4 candidate
mechanism fit(s)" with two regimens and "6" with `{'a': 1, 'b': 1, 'c': 0}`, equal at both arms.

Fix: run W7 on W9's separation law, or merge the two. Assert that the count is nonzero and that it
differs between the two-regimen and three-regimen fits. Compare the warning text at both arms.

### 3. Major. "No guard" is consistent with plan 3.10, but its reasoning ignores covariates and nodes

Plan 3.10 assigns the part-J guards to J2, so J1 without a guard does not contradict the plan. The
stated reason does not hold, though: "the fit's peak is linear in n with no row-sized object
outside the hazard solver's own working set and the cached mechanism predictions". The kept `_g2`
cache holds one `(n, T, L)` array per branch and reached g2 term set (`collaborative.py:809-859`).
There are `1 + selection_folds` branches, and the reached term sets grow roughly as
`(p + 1)(p + 2) / 2` per branch. At p = 2 that is 32 entries and 98 MiB at 100k (the plan's own
`sizes.py`). An upper-bound calculation for p = 30, T = 4, n = 100k and the default 5 selection
folds gives about 496 sets × 6 branches × 6.4 MB, roughly 19 GB. That is an unrefused OOM on a
16 GiB machine. The 1m cell (p = 2, T = 2) and S1 (10k) cannot detect it.

Fix:
- Restate what remains as O((1 + selection_folds) × reached term sets × n·T·L).
- Have S1 record the `_g1`/`_g2` entry counts and bytes. Add one wide-shape candidate cell at 50k
  or 100k under the 12 GiB guard, with the baseline attempt censored if it is guarded.
- Either add the 2.1 guard now, or record the wide-p limit as a follow-up with an owner and a
  trigger (the coefficient-cache option already named). Tie the REVISE trigger to that cell as
  well as to the 1m cell.

### 4. Minor. W4's law holds no all-censored node

`_heavy_censoring`'s `fold_held_nodes` contains only `no_censoring` entries, at both arms (run
above). The `ALL_CENSORED` branch (`collaborative.py:827-828`) is never reached, so the claim
"a selection fold that holds an all-censored node" is false. Fix: build a law where one selection
fold's node has every eligible row censored, while the full data is not, which the design refuses
(`test_a_node_every_row_leaves_at_is_refused`). Assert that `ALL_CENSORED` appears in
`fold_held_nodes`. Otherwise drop the claim.

### 5. Minor. Derive the retention-guard bound, and close the loop-variable leak it absorbs

The bound `(2p + 2) + 3 + k` holds with one position to spare: 11 ≤ 12 (timing, p = 2, k ≤ 3),
15 ≤ 16 (instrument, p = 4), 17 ≤ 18 (heavy, p = 4, k ≤ 5). The baseline reads 50, 115 and 141,
and the full-path-first mutant reads 17 against 12, so the guard and control (c) both work, and
the counts are deterministic. The "+3" is an unexplained constant, though. It covers the pass best,
the position being built, and one position that `cross_validate` leaks: the loop variable
`position` (`collaborative.py:1265`) still holds `path[-1]` after `del path` (`:1272`). The comment
"Released before the next fold's search" is therefore only partly true.

Fix: `del path, position`, or move the scoring loop into a helper. Write the bound as origin + at
most 2p + 1 accepted + pass best + in flight + k, where k is the finished `(arm, horizon)` keys. The
test then states the derivation rather than a slack constant.

### 6. Minor. No mutation control drives the rebuild path against the reference

Control (b), the no-forced-addition mutant, only ever asks for accepted positions, so it never
rebuilds. Control (a) mutates the retention, not the rule. Rebuilding is the safety net for any
other rule, but it is never compared byte for byte with the reference at `n_steps > 0`. Fix: add a
`greedy_rule` mutant that sends ties to the last minimum. Run the shipped and reference paths under
it on W1 or W2, assert `rebuilt > 0` including one rebuilt key with `n_steps > 0`, and require
equal bytes for every returned position.

### 7. Minor. The harness digest omits statuses, and the profile probe's digest must not be reused

The procedure asks for statuses and replay behaviour as well as estimates. Add `inference_status`,
`identified_effect`, `fitted_method` and the `summary()` text of the result and of each record, with
the new "Target solves" row removed (finding 8). The profile `probe.py` digest stops at depth 6 and
hashes only the type name of anything it does not recognise, which can hide a difference. The
harness digest must have no depth cutoff and must refuse unknown types.

### 8. Minor. The summary output change is not declared

`SurvivalSelection.summary()` gains a "Target solves" header row (`collaborative.py:1457-1463`). The
plan says only that the existing fields compare bitwise. Declare the row in the option table and in
the semantics section, and test it.

### 9. Minor. Campaign runtime and runner routing are missing

Rough cost: 100k with at least 12 pairs × 164 s is about 33 min; 300k is about 25 min; 1m (two
candidates of about 850 s plus a baseline that runs until guarded) is about 40 min. S1 to S3 with
their `tracemalloc` runs add about 25 min, plus the 10k cells, witnesses and replay. That totals
about 2 h. Plan 2.2 sends anything over 90 min to a runner thread. Fix: state the estimate and the
routing. Also state that the 100k RSS cell and the 100k time cell share their pilot and pairs.

### 10. Minor. Add a kernel high-water reading beside the polled RSS

The prototype numbers are `ru_maxrss`, but acceptance uses 20 ms polling, which can miss a short
spike. Fix: record the child's `getrusage(RUSAGE_SELF).ru_maxrss` at the fit end marker beside the
polled peak, and report both. The primary metric stays as declared.

### 11. Minor. Counts travel through a lenient side channel

`_counts` drops a missing branch silently (`found = [run for run in runs if run is not None]`,
`collaborative.py:2111`). That turns a mis-keyed count into a short tuple. The counts also live in
`selector.counts`, keyed by plan label, while `by_arm` is keyed by arm. Fix: have `path()` return
its `PathCounts` with the positions, or raise on a missing key. Assert
`len(target_solves) == 1 + selection.n_folds`.

### 12. Minor. The spot replay misses the boundary scenarios

`or15_qcorrect` r = 0 to 2 and `or10_qcorrect_crossfit` cover the ordinary path. Add one replicate
each of `or15_qcorrect_glower` (`g_lower=1e-8`, the bound and separation path), `or15_binarized`
(binary covariates, more exact ties) and one `s2_` scenario (the second source law). All are in
`tests/studies/survival_ctmle.py:148-161`, and each costs a few seconds.

### 13. Minor. Stress dimensions not covered should be stated as such

Against the procedure table for longitudinal and survival routes, add one line each. Causes are
refused (`CAUSES_REFUSAL`, `collaborative.py:398`). Only static arms of a binary treatment exist.
Regimens beyond the two arms reuse `by_arm` paths, so work scales with arms × horizons and not
with regimens (W7 shows the reuse). Nodes and horizons are covered by S1 (T = 4), widened by
finding 3. Also state that no cache spans fits, so cold and warm runs coincide.

### 14. Nit. `retained()` silently builds a key that was never scored

The baseline raised `KeyError` when a rule returned a position it never scored. The prototype
builds and returns it (`collaborative.py:1199-1203`). Add `assert key in risks`.

### 15. Nit. Planning ids in source

"(X106 J1)" appears in a docstring and a comment (`collaborative.py:729, 2034`). The planning
repository is not part of the package. Put the reference in the PR body.

### 16. Nit. Naming and typing

`PathCounts` is a module-level public name outside `__all__`; `_PathCounts` matches `_Position`.
`fields: dict[str, Any]` splatted into `SurvivalSelection(**fields)` hides the constructor's types
from mypy, so a small private frozen dataclass or a `TypedDict` would keep them.

### 17. Nit. The tie line in the change description should name the rule's tie source

Change item 2 says retention follows `greedy_rule`'s first minimum. State that this rests on
`np.argmin` returning the first index of the `_finite`-mapped risks, so a future change to that
call is caught by finding 6's mutant.

## Checks with no finding

- **Pass-best retention versus `greedy_rule`.** Both map risks through `_finite`, so NaN and ±inf
  become `+inf`. The rule's `np.argmin` takes the first minimum, and the retention replaces its
  incumbent only on strict `<`, so the two agree on ties and on all-infinite passes. The origin is
  protected from the start. An accepted key is kept (`keep`) before the finished pass's best is
  released, because both happen in the first `score` call of the next pass and `keep` runs first.
  A restart start comes from `accepted_at` or the origin, both protected. The last accepted
  position is still held when the rule returns. This was confirmed by the 20,000-table check and
  by `rebuilt == 0` in every real fit.
- **Purity of the rebuild.** `HazardState` computes `hazards`, `survival` and `incidence` eagerly in
  `__post_init__` (`hazard.py:993-1018`), with no cached properties. `solve_per_horizon`
  (`hazard.py:2907-3067`) rebinds `state` and never writes into `initial`, `inputs` or the shared
  weights. `Candidate.inverse` is rebuilt on each access. `_Mechanisms.candidate` builds new
  arrays from the cached `_g1`/`_g2` outputs, which nothing writes into after they are cached. No
  RNG is drawn in the search.
- **Dropping the pair cache.** No caller tests candidate identity or writes into candidate arrays
  (searched `src/` and `tests/`). The test calls of `mechanisms.candidate` (`test_survival_ctmle.py`
  :531, :555, :654, :691) use values only.
- **Folds before the full path.** The `_g1`/`_g2` keys separate `full` from `cv{fold}`, and each
  branch's training mask is rebuilt identically. No package `warn` call and no exception sits
  inside the search: `_logistic` runs under `errstate`, solves run with `warn=False`, and no
  NumPy warning appeared under `simplefilter('always')` in any run. The two aggregate warnings
  follow the loop with the same counts. The non-finite-risk `LongitudinalError` is raised after
  both searches in either order.
- **Plan fields.** Entry point, configurations (`n_jobs` feeds only the outcome learner; bootstrap,
  bands, rules and causes are refused at `collaborative.py:1711-1800`), the diagnosed bottleneck
  with locators and a measured call, the change, what remains (except finding 3), mode, library
  decision, isolation with a sentinel, stages, budgets, termination reasons, labelled
  whole-process and incremental RSS, `tracemalloc` in separate runs, a per-pair seeded order (part
  A's finding 19), a pilot of 5 pairs, the 2.2 n formula with the 30-pair REVISE rule, thresholds
  fixed before runs, the 10k control with its floors, the 1m censoring rule, study impact,
  rollback and owners are all present.
- **Study impact.** A bitwise E component moves no study (plan 2.4). Rows G50 are the only
  registered rows on this path (`docs/technical-reference/index.md:50`).
