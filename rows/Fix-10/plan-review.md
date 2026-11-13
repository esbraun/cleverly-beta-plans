# Fix-10 plan review (plan rev 1)

**Verdict: amend then implement.** Counts: blocker 1, major 3, minor 6, nit 4.

Reviewed 2026-11-13 against cleverly-tmle `0ffb28e5` (HEAD of `claude/project-thread-sln0rg`, equal to
`origin/main`) and X70 part (c) at `953fe59`. The numerics hold: I reproduced the shipped search's
floor mechanism, the slope at both sites, and the walks. The defects are in the study record, in
tests the plan does not list, in the literal `walk_loss` split, and in the row's acceptance.

Scratch evidence is in
`/tmp/claude-0/-home-user/cd0bf858-c3a3-5adb-a132-7f8a81660c9a/scratchpad/review1/`:
`fix10_patch.py` is a pytest plugin that patches the plan's `_line_step`, the point slope, the
hazard slope with the descent check, and the exit rewrite of section 3.1 into `main`.
`walkloss_patch.py` patches the section 3.2 `walk_loss` split and asserts that it equals the
shipped value on every call. `x22probe.py`, `q1probe.py` and `inf_mask.py` are the probes behind
findings 2, 4 and 6.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `iterative.py:925-996`: `_STEP_SEARCH_XATOL`, `_bounded_step`, the docstring at 943-950, `minimize_scalar` at 988-995 | verified |
| `iterative.py:1076-1084` discards the length (`step, _ =`), and `:1105` exits on `max|step| <= tol` | verified |
| `hazard.py:1690-1727` `_bounded_hazard_step`, `total = sum(weights)`, closure at 1719-1720, None on a zero score or length | verified |
| `hazard.py:1705-1706` claims the slope at 0 is `-n ||s||` without regard to held coordinates | verified, and the plan's correction is right: a coordinate held at a bound by the clip drops out of `g(0+)` but not out of `s` |
| `clip_logits` (`hazard.py:457-494`): ratio-keeping shift only where `top > high` strictly, never at a bounded node, `high` written exactly | verified, so the right-sided rule `top == high and m_top > 0` is needed and correct |
| `HazardState` full-cell denominator (`hazard.py:566-570`), `-inf` kept by `moved` (`:625-642`) | verified |
| `G_j = dN_j - h_j` at ordinary and full cells; `G_j = (dN_j - lambda_j)/s_j` at a bounded node (`_quasi_terms`, `:1278-1288`) | verified by derivation. The move at a bounded node is already scaled by `s_j` (`direction`, `:1281-1283`), so `G tau` is `(dN - lambda) x` the raw increment, as the plan says |
| SciPy 1.18.1 bounded method: `tol1 = sqrt_eps*|xf| + xatol/3`; brentq refuses `rtol < 4 eps` and `xtol <= 0` | verified (`inspect.getsource`, output in finding table below) |
| sqrt(eps) floor argument (2.1) and slope-root floor (2.2) | verified. The prototype reproduces it: small law, horizons 1 and 2 converge in 6 and 12 iterations, `g(0) = -0.2161452058223823` against `-||s|| = -0.2161452058223825` |
| point slope convex since weights are non-negative (`data/validate.py:567-568`) and the weighted form multiplies by `|h|` | verified |
| `tmle3_updater.json` constrained-search steps are `0.009999991303221028` (updaters 4, 5, 8) | verified; updater 9 is a fourth such updater (nit 1) |
| parity tolerance on epsilon 1e-6 (`parity.py:74`) | verified. `tests/unit/test_option_fixtures.py` and `test_longitudinal_option_fixtures.py` pass with the patched step (run 2 below) |
| X70 `_bounded_hazard_step` body is identical at `953fe59` | verified (`diff` of the function body: identical) |
| X70's `walk_loss` weighted branch is `inputs.node_weights()` with `counted = at_risk & (weight != 0)` | verified at `953fe59` |
| OSP step-bound cell: binary only, `stopping="sample_size"`, `step_bound=0.05`, property phase only, 16,400 rows, `rule_met` all 1, primary uses `sv_one_step` | verified (`canonical_option_stopping_point.py:89,112-113,231-235,304`; parquet read below) |
| no `_support_rows.py` row and no other registered study runs `step_bound="search"` | verified (grep of `tests/studies`, `tests/canonical`, `src/cleverly/_support_rows.py`) |
| `walk_loss` callers: `walk_curve` (`hazard.py:1795,1824`), collaborative selector | verified. The call is `collaborative.py:553` (nit 3). `separable.py` has its own `walk_loss` and is untouched |
| `walk_loss` split is bit identical | value: verified on 165 tests. Behaviour: **wrong**, raises `RuntimeWarning` (finding 3) |
| `step_search=False` path unchanged | **not quite**: the exit rewrite reaches it (minor 1) |
| list of existing tests whose expectation changes is complete | **wrong**: two `test_x22_derivative_strategy.py` tests (finding 2) |
| "If the check passes, no study runs", recorded in `provenance-revisions.md` | **unsupported** (finding 1) |
| docs page list | complete. Grep of `docs/`, `README.md`, `src/` for `xatol`, `sqrt(eps)`, `line search`, `step_search`, `1.49` found nothing outside the plan's table except keyword-only hits and `docs/examples/randomized-pilot.ipynb:1002` ("chosen by a line search"), which stays true |

## Findings

### 1. blocker: the OSP step-bound cell is result-determining, and the plan records it as a result-neutral edit

Evidence. `tests/canonical/provenance-revisions.md:161-166`: the "Study module edits after a run"
table is for "a result-neutral edit to such a module". `docs/development/method-benchmarking.md:590-598`
asks one question of any change to a hashed source: "Does it change what the study computes?". A
yes makes it result-determining, and "makes the affected evidence stale. Regenerate that evidence".
CLAUDE.md: "Regenerate only the studies whose results a result-determining change can move". The
plan's own prototype (5.2) moves the cell's `estimate` by up to 1.3e-8 and its SE by 1.1e-11, and it
says "the bytes of a regeneration would differ in the eighth digit of that cell".
`property-replicates.parquet` stores those estimates at full precision and is sha256-gated. So the
judgement the plan wants to write would be falsified by the next regeneration, by design. That is
the failure `method-benchmarking.md:607-608` names. The plan's wording ("numbers that move below the
published verdicts, not result-neutral") admits the change is not result-neutral, and it still files
it in the result-neutral table.

Remediation. Make the refit of 5.2 the replacement fits of a targeted regeneration of the
`binary_ss_newton_step_bound__widened` cell, under `method-benchmarking.md` "Targeted regeneration
record" (`:625-641`). Keep the planned checks as the acceptance of that record: every other cell
equal, flags equal, verdicts equal. Follow guide/studies.md for the design review and the
"PRIORITY: fix study" runner brief. The compute is the 1.5 CPU-hours already planned. The
alternative is a written decision from Eric that a sub-verdict movement of a `diagnostic` cell may
be declared. Without that decision the provenance-revisions row is not an option.

### 2. major: two existing tests pin the false nonconvergence and are missing from the change list

Evidence. `tests/unit/test_x22_derivative_strategy.py:85-99`
(`test_a_declared_rule_judges_the_derivative_score_and_stops_the_bounded_walk`) needs
`derivative_fit(step_bound=1.0, max_iter=100)` under `relative` to raise "did not converge in 100
iterations". Its mutation control `test_substituting_the_relative_rule_fails_the_bounded_walk_witness`
(`:118-138`) needs the same raise. On `main` that walk ends at the floor. With the exact step it
converges:

```text
PYTHONPATH=. .venv/bin/python <scratch>/x22probe.py old|new
old 100 ... did not converge in 100 iter [(False, 100, '4.07e-09')]
new 100 no raise [(True, 98, '8.77e-11'), (True, 98, '8.77e-11'), (True, 0, '3.01e-11')]
old 20  ... did not converge in 20 itera [(False, 20, '4.90e-04')]
new 20  ... did not converge in 20 itera [(False, 20, '4.90e-04')]
```

Run 2 (patched step, `pytest -n 2 -p fix10_patch` over x22, hazard rules, best iterate, node bounds,
mtp caps, both option-fixture suites and the stopping-rule engines) gives 4 failed and 501 passed.
The two x22 tests are real failures. The two `test_best_iterate.py` mutation-control failures are
artefacts of my `exec` patch: they pass with `FIX10_NOEXIT=1`, and the x22 pair still fails.
`test_a_step_bound_that_stops_short_of_the_derivative_equation_is_refused` (`max_iter=20`) still
holds. The relative walk converges at 98 of 100 iterations, so any fix that only moves `max_iter`
would sit at a knife edge.

Remediation. Add both tests to the 4.2 table. Rewrite the witness so that it tests what it claims,
a declared rule stopping well before `relative` would. For example, assert that the declared walk's
`n_iter` is at most a small number, and that the relative walk at the same `max_iter` is
unconverged with a relative score at least 100 times `tol` (measure the margin). Keep the
mutation control on that contrast. `docs/technical-reference/collaborative-tmle.md:291` stays true.

### 3. major: the literal `walk_loss` split raises `RuntimeWarning`, an error in this repository's tests

Evidence. Section 3.2 computes `np.where(weight != 0.0, weight * _walk_terms(...), 0.0)`. In that
expression `weight` is zeroed outside `counted`. The shipped code multiplies by `inputs.weights`, which
is non-zero on not-at-risk entries. Where a term is `-inf` or `nan` outside `counted`, the shipped
product is `-inf` with no warning. The split computes `0 * -inf`, which is `nan` with `invalid value
encountered in multiply`. One such case is a not-at-risk unit at a full cell, where `none = 1 - sum h`
is about 0. `pyproject.toml:122-124` sets `error::RuntimeWarning`.

```text
PYTHONPATH=.:<scratch> pytest -q -n 2 -p walkloss_patch tests/unit/test_hazard_full_cells.py \
  tests/unit/test_survival_ctmle.py tests/unit/test_hazard_empty_cells.py \
  tests/unit/test_hazard_node_bounds.py tests/unit/test_hazard_survival_law.py
E  RuntimeWarning: invalid value encountered in multiply   (walkloss_patch.py:25)
FAILED tests/unit/test_hazard_full_cells.py::test_the_walk_converges_with_the_cell_held_at_one
1 failed, 164 passed
```

The values were equal on every other call (the plugin asserts `new == old`). `_WalkLine.mass()` as
sketched (`W * _walk_terms` under `where(W != 0)`) has the same defect.

Remediation. Have the helper return the mask and the unzeroed weight, `(counted, base)`, and compute
`np.where(counted, base * terms, 0.0)`. That is the shipped product and mask, exactly. X70 then swaps
`base` for `inputs.node_weights()`. Use the same form in `mass()`. Add a full-cell state with a
not-at-risk unit to test 4.3 check 6, so that the bit-identity test meets a non-finite term outside
the mask.

### 4. major: the row's acceptance cannot be met as written, and the plan amends it itself (Q1, Q3)

Evidence. TRACKER row 1c: "fits on the X70 static arms converge at `tol=1e-10`". On the X70 tree at
`953fe59` with the patched exact step, the two-cause static-arm fits all converge, but none does
within the default `max_iter=20`. Horizon 1 needs 24 to 33 iterations and horizon 2 needs 72 to 101:

```text
(git archive 953fe59 src tests into <scratch>/x70)
PATCHDIR=<scratch> PYTHONPATH=<scratch>/x70/src:<scratch>/x70 .venv/bin/python <scratch>/q1probe.py new 1000
GridLaw(causes=2), "categorical", targeting="iterative", step_bound=0.5, max_iter=1000, tol=1e-10
{"one": 1}:      t=1 conv True n_iter 24  final 7.52e-11  median 2-step ratio 0.195
                 t=2 conv True n_iter 72  final 9.95e-11  median 2-step ratio 0.613
{"zero","one","two"}: t=1 conv True n_iter 33 final 5.53e-11 ratio 0.311
                 t=2 conv True n_iter 101 final 9.85e-11 ratio 0.719   (every arm, both causes)
failure None on every fit
```

That is reading (a) of Q1: linear convergence with no floor. It is also proof that row 1c's literal
acceptance fails for every two-cause fit at the default budget. Q3 proposes a new definition of done,
and section 2.6 says the row thread edits the tracker row. A row that rewrites its own acceptance
grades itself, and per README authority the acceptance is Eric's call.

Remediation. Before implementation, put the amended definition of done to Eric through the
coordinator, with these numbers. The amended text: one-cause fits converge within the default
`max_iter`; several-cause fits converge with a stated `max_iter`; no walk stalls above the round-off
floor. Name the consequence for X70: its `step_bound=` two-cause cases need `max_iter` of at least
about 150, or a declared rule. Add a test that pins the "no stall" clause on a two-cause law, which
4.4's `test_a_two_cause_walk_converges_linearly` almost does. Give it a per-iteration contraction
envelope, not only `converged`.

### 5. minor: the exit rewrite changes `step_search=False` walks, against 3.3's "stays as it is"

Evidence. The `:1105` rewrite applies to both modes. Under `step_search=False` the old exit fires when
`delta * max|d| <= tol`, and the new one never does. The new "no observed prediction changed" exit
can fire there instead, when the shrink holds predictions, and change `n_iter`, `trace` and `failure`
where the old walk ran to `max_iter`.

Remediation. Apply the new exit under `step_search` only and keep the old test for the fixed step.
Otherwise state the change in 3.3 and add a fixed-step bit-identity test.

### 6. minor: the "-inf mask dropped" mutation of 4.3 is an equivalent mutant

Evidence. At an empty cell `z = -inf` gives `shifted = -inf`, so `tau = 0` without the mask. `G = dN - h
= 0` on counted units too, so the term vanishes identically.
`<scratch>/inf_mask.py`: "rows with -inf 3222 max |masked - unmasked| 0.0 nan in unmasked False".

Remediation. Drop that control and say in the test why the empty cell needs no witness: its term is
identically zero. Alternatively, mutate something with effect at an empty cell, such as `moved`
forgetting the `-inf` hold, which changes the other causes' hazards in the slope.

### 7. minor: the 4.1 mutation "`rtol=1e-6` fails the 1e-20 root" does not fail

Evidence. brentq lands on the 1e-20 root to 1.5e-16 relative even at `rtol=1e-6` or `1e-4`. A
superlinear last step beats the tolerance:

```text
1e-20 rtol1e-6 relerr 1.50e-16 pass8eps True   | 0.3 rtol1e-6 relerr 1.15e-10 pass8eps False
1e-09 rtol1e-6 relerr 1.67e-09 pass8eps False  | 1e-09 xtol1.49e-8 relerr 1.00e+00 pass8eps False
```

Remediation. Point the `rtol` control at the 0.3 and 1e-9 roots. The `xtol` control does fail the 1e-9
and 1e-20 roots, as planned.

### 8. minor: the hazard site's use of the descent check is not under test

Evidence. 4.1 tests `_line_step(..., loss=)` on synthetic lines. No test fails if `_bounded_hazard_step`
drops `loss=` or passes `mass=0`. The prototypes never reach the fallback, and 4.4's walks are
unimodal.

Remediation. Add a spy test that the hazard call passes a `loss` and a positive `mass`, or a crafted
`HazardState` whose line loss the clip makes non-unimodal. Add a mutation control with `mass=0.0`
against the 4.4 walk (the +1.1e-16 accepted rises should trip it).

### 9. minor: the OSP refit compares head against committed rows at `rtol=0`

Evidence. guide/studies.md, "Design rules": refits after source changes "can shift floats by about
1e-15; use a tolerance". Libraries float (CLAUDE.md). A stack drift unrelated to Fix-10 would read as
"forces a regeneration".

Remediation. Refit base `0ffb28e5` and head in the same environment and compare the two at `rtol=0`.
Compare base against committed separately, as a stack check. This also serves the targeted record of
finding 1.

### 10. minor: the 4.4 contraction gate has 1.6 times margin, against the plan's 10 times rule

Evidence. On the small law the cuts after the first iterate below 1e-6 are 12.3, 4.05, 10.9, 5.2 and
3.25 (horizon 2), against a gate of 2 (prototype trace above).

Remediation. Gate on the geometric mean of the cuts, or on the iterations from 1e-6 to `tol`, at 10
times margin. The mutation control's rises still fail it.

### Nits

1. 0.1 lists updaters 4, 5 and 8. Updater 9 is also `optim_delta_epsilon=TRUE` with a step of
   `0.009999991303221028`.
2. 0.3: the slope and the central difference agree to 3e-11 *absolute*. On the small law at `t=0.21`
   that is 5e-10 relative (`6.0153191737e-02` against `6.0153191705e-02`). Gate 4.3 at `rtol=1e-8`
   with Richardson is still fine.
3. 3.2: `collaborative.py:92` is the import. The call is `:553`.
4. 3.1: compare `current.observed[mask]` in the no-change exit. Only those rows enter the score.

## Checks that pass (no finding)

- Numerics: the floor arguments, both slope formulas (softmax, full cell, empty cell, bounded node
  with `s`, the clip tangent with the shift and the one-sided rule), brentq tolerances, the
  `maxiter=200` cap, and the use of an unconverged brentq result. The halving fallback ends with a
  descent step because `g(0+) < 0`. No path moves the wrong way: `g(0) >= 0` returns 0, and the point
  loss is convex. No path loops: the walk is capped by `max_iter`, and a zero length or an unchanged
  prediction breaks.
- Semantics: the step is still a (local) minimiser over `[0, delta]`, as tmle3's `optim` is.
  `iterate="best"` and the declared-rule paths change only by the length. The `_solve_fluctuation_bounded`
  mutation anchors of `test_best_iterate.py:563-581` lie outside the lines the rewrite touches.
- Scope: `step_bound=None` never reaches the changed code. `separable.py` has its own `walk_loss`.
- Docs: the page list is complete (see table).
- tmle3 parity, the hazard targeting-rule tests, node bounds, mtp caps and the stopping-rule engines
  all pass with the patched step (run 2).

## Open questions

- **Q1.** Reading (a), confirmed on the exact step at `953fe59`. The numbers are in finding 4. No
  fit stops by `g(0+) >= 0` and none plateaus. The rate is 0.2 to 0.72 per two iterations.
- **Q2.** Halving. Agreed.
- **Q3.** The amended text is numerically right, but it needs Eric's decision (finding 4).
- **Q4.** Unclipped. Agreed: it is the convex loss the reference already uses.
- **Q5.** A full refit. Agreed. Run it as a paired base and head refit (minor 9), and use it as the
  replacement fits of finding 1.
- **Q6.** Rewrite the exit in this row. Agreed, under `step_search` only (minor 5).
