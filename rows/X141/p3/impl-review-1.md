# X141 part 3: implementation review 1 (stacked fluctuation)

Reviewed: `x141-p3.diff` on the snapshot `scratchpad/p3review/`. Probes: `scratchpad/p3review-probes/`.

## Verdict

`solve_stacked` matches the kron `solve_fluctuation` route. A differential fuzz of 9,000 random
problems compared every `Fluctuation` field and found **no decision difference**: same `n_iter`,
`converged`, `failure`, names and method. Every number agreed within 4e-12 relative. The problems
covered r in {1,2,3,7}, n down to 1, all-but-one unobserved rows, zero, subnormal and 1e150
weights, starts at 1e-300 or 1±1e-12, alpha up to 1-1e-12, max_iter 0 to 20, and tol 1e-4 to
1e-14. The only text differences were in the warning's 3-digit "relative score = ..." when that
score was at rounding level (2 of 9,000). Censored blip fits gave identical estimates whether the
prefix ran stacked or patched to kron: the six exact laws (law_mk4 and law_r did not fit under
this harness) agreed to 0.0, and the e2e fixture agreed to 1e-17. No reader of the prefix
fluctuations uses the dropped `absolute_score_weights`. No r·n×r array remains; the only
r²-sized array is the r×r diagonal Hessian. The solver's peak memory is about 11 to 13 (r, n)
doubles, linear in r. Ruff, ruff format and mypy are clean. The blip unit tests (124) and the
new module (24) pass.

**No blockers.** The weakness is in the tests. The fixed fixtures never backtrack the line search,
and every converging fixture stops after one outer iteration. So five deliberate source mutations
survive the whole new test module, although the fuzz catches each of them. One test also compares
a rounding-noise number as text. Fix the two Majors before part 2 of the plan's order closes.

## Findings

### Major 1: the equivalence fixtures miss the line search and the stopping rule; 5 of 17 own mutations survive

`tests/unit/test_prefix_stacked.py:72-107` (fixtures), `:231-311` (mutation table)

Evidence: `p3review-probes/mutate.sh` applies one edit to a copy of `src/`, then runs the module.
`p3review-probes/mutfuzz.sh` runs the fuzz against the mutant. Five mutants pass all 24 tests:

| mutation (`src/cleverly/fluctuation/_stacked.py`) | suite | fuzz, seed 3, 1,500 cases |
| --- | --- | --- |
| `:135` line search 30 halvings → 3 | 24 passed | 144 discrepancies (eps off by 9, targeted by 0.999) |
| `:142` `scale *= 0.5` → `0.25` | 24 passed | 67 discrepancies |
| `:133` relative slack → absolute (`_LINE_SEARCH_SLACK` alone) | 24 passed | 11 (e.g. `converged` False vs True) |
| `:242` drop the `step_converged and max|step|<=tol` break | 24 passed | 5 (n_iter 20 vs 2) |
| `:253` `np.tile(mask, r)` → `np.repeat(mask, r)` in `_classify` | 24 passed | 4 (`max_iter_reached` vs `bounds_pinned`) |
| `:146` inner step test without `scale` | 24 passed | 1 (`line_search_exhausted` vs `bounds_pinned`) |

The suite caught 11 of the 17 mutants: score divisor, inner tol, epsilon not accumulated, gradient
divisor, no shrink before or after the step, inner max_iter, loglik bookkeeping in two places,
pairwise sums, and dropping the relative-score break. The one survivor not in the table, the
zero-weight return flag, is equivalent: the score is then identically 0.

Why: each fixture's trace shows it (probe output under "fixtures" below). Every `converged-*`
fixture converges after one outer iteration with a full Newton step. `max-iter` stops at
`max_iter=1`. `line-search-exhausted` uses a negative slack that rejects every trial, however many
halvings or whatever factor. Only `separation` runs several iterations, and its trace is flat. The
module docstring says the joint line search "shows only in decisions that need a fixture where a
component's backtracking cuts another's step short". That fixture is not hard to find: about 10%
of random cases backtrack.

Suggested fix: add a seeded random differential over about 200 to 300 problems (fast; 1,500 take
a few seconds) to `test_the_stacked_fit_equals_the_kron_fit`. Draw extreme starts (1e-12, 1e-300),
tol 1e-14, max_iter 2 to 5 and alpha 1-1e-12, as `p3review-probes/fuzz.py`'s `gen` does. Assert
the decisions exactly and the numbers to `RTOL`. Exclude only cases whose final relative score is
within a rounding band of `tol`, the plan's near-tie rule. Or pin the four witnesses the fuzz finds
(seed 3: cases 147, 266, 293 and 1257) as named fixtures. Then add the five rows above to
`MUTATIONS`.

### Major 2: the warning-text test compares a rounding-noise number as a string; fragile across BLAS builds

`tests/unit/test_prefix_stacked.py:166-174`

Evidence: on the `max-iter` fixture (tol 1e-30, max_iter 1), both traces end at `1.0650753097162437e-17`.
The scores differ, though: stacked `[1.94e-18, -4.09e-18]`, kron `[-1.11e-18, -4.09e-18]`. The
`{relative:.3g}` in the message agrees only because the larger component happens to match. In the
fuzz, 2 of 9,000 messages differed in exactly that number, e.g. `1.44e-14` vs `1.43e-14` (seed 2,
cases 264 and 1378). The kron side's gradient comes from BLAS `x' v`, whose rounding depends on
the OpenBLAS kernel and the CPU. A different runner or a new NumPy wheel can change the third
digit and turn `main` red. CLAUDE.md: "A test must tolerate rounding changes from library versions
and fail only on a real change."

Suggested fix: use a fixture whose final relative score is far from rounding. `bounds-pinned` ends
at 5e-4, and `separation` also works. Or compare the messages with the number masked, and compare
the number to `RTOL`.

### Minor 1: the bit-identity test asserts NumPy's reduction order, contrary to its own docstring

`tests/unit/test_prefix_stacked.py:177-188`

The docstring says "a NumPy that reorders a reduction does not fail it". It does fail. Swapping
`_sequential_sums` for `np.sum(axis=1)` (pairwise) fails 3 of the 4 parameters (r = 2, 3, 6)
with a 4-ulp bound (`K=identical ./mutate.sh ...`). So the test pins that NumPy reduces a
C-contiguous `(N, r)` array over axis 0 row by row. That is an implementation detail and could
change in a release. The equivalence test already catches a wrong divisor or a dropped row at
`RTOL`. What this test adds is the order check.

Suggested fix: keep the test but correct the docstring to say what it pins. Add a pointer saying a
NumPy that changes the axis-0 order must update `_sequential_sums`, not the tolerance. Or relax it
to about `n * eps` and keep the divisor and dropped-row controls. Either way, CLAUDE.md's
floating-version rule means a reader must know this test can go red on a NumPy release with no
real change.

### Minor 2: `solve_stacked` does not check `len(names) == r`; the kron path refuses

`src/cleverly/fluctuation/_stacked.py:213-223, 273`

Probe (inline): `solve_stacked(..., ["only-one"])` with r = 2 returns `names=('only-one',)`. The
kron path raises `ValueError: 2 covariate column(s) but 1 name(s)`. A mismatch would then surface
late, in `Fluctuation.coefficients()` (`zip(strict=True)`) or in `score_report`'s strict zip.
`target_prefix` always passes r names, so nothing is wrong today.

Suggested fix: add `len(names) != r` to the shape check and give it a case in
`test_the_preconditions_are_refused`.

### Minor 3 (for the guards part): the plan's `P_stack = q_t` undercounts the solver's peak by about 10×

Plan §3, table `P_run`, row `P_stack`. Evidence: `p3review-probes/peak_solve_only.py`. At
n = 20,000, the traced peak above the inputs is 13.0 × (8 r n) with every row observed and 11.15 ×
with 85% observed, for r = 10 and r = 40 alike. The solver retains 1.0 ×. Most of the transients
come from the kron path too: `quasi_loglik` makes about 6 flat temporaries per trial, plus `p`,
`y - p`, `variance`, the masked `y` and offset, and `_sequential_sums`' full `cumsum`. This does
not hurt the change. It does mean the guard's `P_stack` term should be about `13 r_t / q_t`
(times `q_t`), not `1`. Otherwise the calibrated constant absorbs the error.

Suggested fix: change `P_stack` to about `13 r_t` before the guard code is written. If memory
matters more, `_sequential_sums` could sum in blocks rather than materialize the full `cumsum`, but
that is optional.

### Nit 1: `test_a_blip_fit_keeps_no_component_squared_array` does not measure retained bytes

`tests/unit/test_prefix_stacked.py:330-342`

The plan (§4) asks that "a PrefixFit's retained bytes have no r^2 term". The test checks
`absolute_score_weights is None`, the shape of `targeted`, and the identity of the solver. That
would catch a revert to the kron route, since the weights would be non-None again. It is
non-vacuous: law_q has three prefix fluctuations, r = 9, 5, 5. Either rename the test to what it
checks, or measure `pickle.dumps(stage)` length at two widths.

### Nit 2: docstring and argument checks of `solve_stacked`

`src/cleverly/fluctuation/_stacked.py:204-223`

- `Raises` omits the `r < 1` refusal.
- A 1-D `outcome` fails at `r, n = y.shape` with "not enough values to unpack". Check `y.ndim != 2`
  first.

### Nit 3: the memory test's kron side peaks at about 150 MB per xdist worker

`tests/unit/test_prefix_stacked.py:320-327`

Evidence: `p3review-probes/peaks.py` shows `solve_kron` at r = 40, n = 4000 peaking at 151.6 MB
(stacked: 14.3 MB). With n = 1000 the bounds still separate by a wide margin, at about 38 MB. The
stacked bound has 1.4× headroom: the measured delta is 10.7 MB against a 15.4 MB bound.

### Nit 4: follow-ups the plan schedules for later (not defects here)

- Release notes, which should say that `prefix_fits` no longer hold `absolute_score_weights`, and
  the doc pages are plan §7, step 4. Neither is in this diff. Keep them on the checklist.
- `tests/unit/test_docs_map.py` could not run on the snapshot: it shells out to git, and the
  snapshot is not a git checkout. `fluctuation/*` is covered by the existing glob at
  `tests/docs_map.py:368`, so the new module should be mapped. Run it, and
  `python -m tests.docs_impact`, in the real worktree.

## Checks done with no finding

- **Equivalence, by reading.** Same `_solve_step` and `NewtonDetail.observe` on the r×r diagonal.
  Same slack expression, read live from `_iterative._LINE_SEARCH_SLACK`, so monkeypatching it
  reaches both routes. Same 30-step halving, inner `max_iter` 50 and `tol=min(tol,1e-12)`, outer
  break, `_classify` with the tiled mask, `_FAILURE_TEXT`, and warning format and stacklevel.
  `total_weight` and `quasi_loglik` see the same flat masked vectors. Every stacked row moves,
  observed or not, as `apply_logistic` does. The score divides by r·n. `carried=()` and
  `n_solver_calls=1` match the defaults.
- **Bit-identity at scale.** `p3review-probes/bits_large.py`: 0 ulp on `score_initial` and
  `score_scale` for r in {1,2,3,8} and n up to 100,000, with an F-ordered outcome as
  `target_prefix`'s `np.where(...).T` gives it.
- **Downstream readers.** `prefix.nodes` is read only in `blip.py:2616-2626`, for `score` and
  `converged`, and by tests (`tests/studies/blip_projection.py:700` reads `prefix.initial`).
  `assessment.py:4232` and `positivity.py:1177` read point-fit fluctuations through `getattr`
  with a `None` default. `targeted.arms[0.0]` is now the same object as `targeted.observed`. No
  code writes either in place, and `target_prefix`'s `np.split` copies through `np.where`.
- **Memory.** The design, `kron`, `absolute_score_weights` and r·n×r temporaries are gone from
  `_prefix.py` and `_stacked.py`. `np.tile(mask, r)` and `np.tile(w[mask], r)` are O(r n).
- **Compatibility rules.** No shim, alias or migration. The `iterative.py` docstrings at
  `:446-449` and `:520-525` are updated. Private module naming is consistent.
- **Runtime.** `test_prefix_stacked.py` runs in 1.9 s; its slowest test is 0.64 s. The blip
  prefix, curve, stack and exact tests: 124 passed in 51 s with `-n 4`.

## Probe index

- `p3review-probes/fuzz.py <seed> <N>`: random differential, every field, plus warnings.
  Seeds 0, 1 and 2 (3,000 cases each): 0, 0 and 2 discrepancies; the 2 are rounding-level warning
  numbers.
- `p3review-probes/mutate.sh old new`: one-edit mutant, then the new test module (`K=` for `-k`).
- `p3review-probes/mutfuzz.sh old new`: one-edit mutant, then the fuzz (seed 3, 1,500 cases;
  baseline 0 discrepancies).
- `p3review-probes/bits_large.py`: bit-identity at n up to 100k.
- `p3review-probes/e2e.py`: discrete-law blip fits, stacked against `_prefix.solve_stacked`
  patched to `solve_kron`.
- `p3review-probes/e2e_censored.py`: the e2e censored fixture, stacked against kron.
- `p3review-probes/peaks.py` and `p3review-probes/peak_solve_only.py`: tracemalloc peaks.
- Fixture traces (inline probe): each `converged-*` fixture has n_iter 1. `separation` has
  n_iter 20 with a flat trace at 5e-4. `max-iter` ends at a relative score of 1.07e-17, and
  `bounds-pinned` at 5e-4.
