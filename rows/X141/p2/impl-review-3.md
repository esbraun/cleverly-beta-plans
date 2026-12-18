# X141 part 2, implementation review 3: the Riesz memory guards (step 3 wiring, step 2b harness)

Snapshot: `scratchpad/p2review/` (diff `guard.diff`). Probes: `scratchpad/p2review-probes/`.
Tests run: `pytest -q tests/unit/test_riesz_memory_guard.py tests/unit/test_point_memory_guard.py`:
74 passed (109 s).

## Verdict

**Not ready. One blocker, four majors.** The wiring is mostly right. The point phase runs only inside
the host's `take_outer_check` sites. The LTMLE phase is deferred through the shipped
`_check_memory` / `preview and in_fit()` gate, so bootstrap replicates and the cost check's in-fit
preview skip it. R-D4 comes before any memory refusal on both routes, in fits and in
`planned_fits`; a mutant that stops the deferral fails both LTMLE tests. The cache threshold reaches
every direct fit: point draws, LTMLE nodes, nested refits through the stored instance threshold, and
workers, because the `with cache_limit` sits inside the code each worker runs.

The phase's *shape and fitting procedure* still let the prediction fall well below a real peak.
Nothing in the step 2b grid would expose this, and the 34-cell regeneration will not fix it:

- the term set has no per-member accumulator;
- the LP may push coefficients on exactly known allocations below 1 (pilot: `triangles` 0, `block`
  0.67);
- the grid never varies the member count beyond 3.

On an 8-level categorical treatment, the whole fit's `VmHWM` growth is 1,038 MiB against a guard
prediction of 854 MiB. That is with coordinate descent stubbed, so the true peak is higher.

There are also four majors:

- `planned_fits` on the point appendix route reports a different figure from the one the fit
  checks when a budget moves the cache.
- Two reference pages still say `RieszTMLE` refuses `max_memory_bytes`.
- The release notes are not updated.
- The new tests miss the wiring the plan's section 4 bullet asks for. A mutant that drops the point
  route's `cache_limit` passes the whole file.

## Findings

### Blocker

**B1. The phase can under-predict for more than three members: the shape lacks the per-member
accumulators, the LP lets exact terms drop below 1, and the grid cannot see either.**
`src/cleverly/riesz/_memory.py:94-125`, `:37-46`;
`tests/diagnostics/x141_riesz_memory/fit.py:79-125`; `cases.py:_grid`.

- What the code holds. `FoldMoments.accumulate_members` (`_moments.py:423-431`) holds:
  - one unpacked `p x p` accumulator per arm member (`works`, `8 p^2` each; 1 for policies);
  - `K` packed triangles per arm member (`4 p^2` each; policies share one list);
  - at each `close()`, another `m` packed copies (`_pack`).

  So the accumulation peak is about `m (8 + 4K + 4) p^2`, plus one block per member
  (`m x 64 MiB`), and it grows linearly in `m`.
- What the model predicts. Under `tuning="theorem"`, `terms()` carries no `works` term at all.
  `triangles` is `4 p^2 (K+1) m`, wrong for policies (shared) and off by one fold for arms. The LP
  set its coefficient to **0**, and set `block` to **0.67** although the block arrays are certainly
  allocated in full. With `m` only 2 or 3 in the pilot and in the 34-cell grid, the `m`-dependence
  is not identified, and the LP prefers the flat `transient` term (87.44 `p^2`).
- Evidence (`p2review-probes/mscale.py`; `UserBasis` with 1,500 columns, two outer folds, theorem,
  `"cv"`, `coordinate_descent` stubbed to zeros, which only lowers the true peak):

  | levels | `fit_point` `VmHWM` above entry | margined phase | ratio |
  | --- | --- | --- | --- |
  | 2 | 238.5 MiB | 490.9 MiB | 2.06 |
  | 4 | 441.3 MiB | 606.7 MiB | 1.38 |
  | 8 | 1,024.8 MiB | 838.2 MiB | **0.82** |

  At 8 levels the whole fit's `VmHWM` growth is 1,037.9 MiB, and the guard's own `predicted` (spied
  in the fit) is 854.0 MiB. A `max_memory_bytes` between those two admits a fit that exceeds it,
  while the refusal text says the prediction can only *over*-state the peak, by up to 1.5 times.
- The pilot cell `arm-30000-theorem-m3`, rerun here, already sits at a phase ratio of 1.41, just
  above the 1.35 margin.
- Suggested fix:
  - Add an accumulator term: `8 p^2 m_w + 4 p^2 m_w`, with `m_w = m` for arms and 1 for policies.
  - Make `triangles` `4 p^2 K m_t`, with `m_t = m` for arms and 1 for policies (StageCounts needs a
    `policy` flag).
  - In `fit.py`, give every term whose bytes are exact (`triangles`, `block`, `rows`, the
    accumulators) a lower bound of 1.0 in `bounds=`.
  - Add grid cells with 6 and 10 levels (and a two-policy cell).
  - Set MARGIN from a leave-one-cell-out check rather than the in-sample envelope (see m3).

### Major

**M1. `planned_fits` does not report the figure the fit checks on the appendix route under a budget.**
`src/cleverly/riesz/engine.py:359-417` (prediction reads `self._riesz_cache_threshold`);
`estimators/tmle.py:2882-2904` (`_plan_memory_note` calls the prediction without
`_check_point_memory`, so the threshold is the class default of 2 GiB, or a stale one from an
earlier fit).

- Evidence (`p2review-probes/preview.py`; ATE, n = 30,000, `DirectRiesz(tuning="appendix")`,
  `max_memory_bytes=900_000_000`): `planned_fits` notes **496,058,841** bytes (threshold
  2,147,483,648), while the fit checks **257,097,177** bytes (threshold 225,000,000).
- A budget between the two makes the preview read as a refusal while the fit is admitted. The
  plan's section 4 bullet ("`planned_fits` reports the same figure") and the docstrings claim
  equality.
- The LTMLE route is consistent, because its preview runs `_riesz_memory_check`, which sets the
  threshold.
- Fix: compute the threshold inside `_point_memory_prediction` (or in a helper that both
  `_check_point_memory` and the preview call) from `max_memory_bytes` or `available_memory()`,
  instead of reading instance state set elsewhere. Add an appendix test with a budget for which
  `budget/4 < 16 m n_train p` that compares `planned_fits` with `PointMemoryError.predicted`.

**M2. Stale reference docs: two pages still say `RieszTMLE` refuses the budget.**
- `docs/technical-reference/scope-and-refusals.md:840`: "`CTMLE`, `DRTMLE`, `RieszTMLE`,
  `AdaptiveIPTW` and the EP learner refuse the budget".
- `docs/technical-reference/point-treatment-tmle.md:3709`: the "What the check does not cover"
  table row "`CTMLE`, `DRTMLE`, `RieszTMLE`, ... does not run; an explicit `max_memory_bytes=` is
  refused".

The same scope sentence also omits the Riesz TMLE from the list of fits that "predict a fit's peak
memory". The plan's section 3 change list names the release notes. No release-notes entry is in the
diff. Fix: update both rows (link `riesz-tmle.md#memory`), add the release note, and run
`python -m tests.docs_impact --worktree` and `python -m tests.prose`.

**M3. The tests miss the wiring they claim to cover.** `tests/unit/test_riesz_memory_guard.py:271-287`
and the plan's section 4 "Guard" bullet.

- **Vacuous cache test.** `test_a_fit_applies_the_threshold_its_budget_sets` asserts the cache is
  *kept* under a budget of twice the prediction. The default threshold (2 GiB) keeps it too.
  Mutant: deleting `with cache_limit(...)` around `fit_point` (`engine.py:343-344`) → the test
  **passes** (`p2review-probes/runtests.py` against `scratchpad/mut1/src`). Fix: choose a budget
  that admits the fit but whose quarter is below `16 m n_train p`, and assert `not cached` (this is
  also the M1 fixture).
- **No host-rule test.** Nothing checks that the phase does not run in a nested refit or replicate.
  The plan asks for "runs where its host guard runs (point: outer fit only; LTMLE: as LTMLE)".
  Fix: spy `riesz_memory.phase_bytes` across a fit plus a refutation refit.
- **Untested plan bullet.** "A refit reuses the outer fit's cache decision" has no test.
- **No LTMLE cache test.** The cache threshold is untested on the LTMLE route (`longitudinal.py:1228`).
- What is caught: a mutant that stops the LTMLE deferral fails
  `test_an_oversized_node_dictionary_...` and `test_the_regimen_route_refuses_...`. Those tests are
  meaningful.

**M4. The phase does not count the stage history built just before `fit_point`.**
`engine.py:342` builds `point_history` (`direct.py:183`): `observed` is `n x (d+1)`, and with
policies each member's state is another `n x (d+1)` copy (`np.hstack`). Both are live through the
whole representer fit. `run.py` measures from `fit_point`'s entry, so calibration cannot see them,
and the base `vec` term counts `n`-vectors only. The plan's shape lists "the stage history and its
states (policies hstack one copy per policy)". With a declared basis over wide covariates this can
be large, for example `n = 10^6`, `d = 200` and three policies give 6.4 GB. Fix: add the exact term
`8 n (d+1)(1 + m_policies) + 8 n m` (cells) to `riesz` in `RieszTMLE._point_memory_prediction`,
uncalibrated, or move the harness wrapper to cover `point_history`. The LTMLE route has the same gap
for `planned[time]` node histories (`longitudinal.py:455-463`), all built before the first
`_fit_stage`.

### Minor

**m1. Several new things key off fragile value coincidences.**
- `estimators/_memory.py:700`: the remedy test `MARGIN * prediction.riesz >= prediction.predicted - 1`
  uses the *point* `MARGIN`. If the calibration sets `riesz_memory.MARGIN > 1.35` (fit.py allows
  it), the Riesz phase can set the prediction while the representer remedies are dropped.
- `:662`: `_riesz_floor` decides by `prediction.factor == FACTOR`. If the Riesz `FACTOR` comes out at
  2.0, the sentence vanishes.
- `_phase` compares unmargined phases although the Riesz margin can differ.

Fix: carry an explicit `riesz_sets: bool` on `PointPrediction`, as the LTMLE side does with
`factor != 0`.

**m2. `fit.py`'s LP is sound but loses identification, and its margin step is dead code.**
`fit.py:52-62, 79-125`.
- `program=True` on every reading makes `solver` and `fixed` identical columns (both `2^20`). On
  theorem rows `program` equals `problems` (`16 p^2`). The coefficients are not identified; the
  second LP picks `solver=60.72 MiB`, `fixed=0` arbitrarily. The ltmle rerun shows the effect: no
  `linprog` call ran (calls `linprog: 0`), yet 60.72 MiB x 1.35 sets most of the predicted ~97 MiB
  per node.
- `program=True` in the *guard* is the right conservative choice. For *fitting*, set `program`
  from the record (`phase["calls"]["linprog"] > 0`) so HiGHS's term is calibrated only where it
  ran.
- Because the first LP forces `r x >= 1` on every row and the rounding is upward,
  `max(b / unmargined) <= 1` always, so `margin = max(FLOOR, ...)` is always `FLOOR`. The docstring's
  "or more where a reading needs it" never happens, and no held-out error is measured.
- `factor` raises on an empty setting set (`np.max` of an empty array) if no reading reaches
  64 MiB.

**m3. `fit.py` assumes the cache was kept whenever it fits in 2 GiB.** `fit.py:60`. `run.py` fits
with `max_memory_bytes=None`, so the run's threshold is `available/4`. On a calibration host with
less than 8 GiB available, a cell may not cache while `counts()` adds `16 m n p` to `block`, which
biases the coefficient down. The record already stores `calls.cached`; use it (or record the
threshold).

**m4. The LTMLE phase base drops terms the shipped prediction carries.** `longitudinal.py:894`:
`riesz = repeats * draw + phase`, and `predicted = max(base.predicted, MARGIN * riesz)`. Learner
residents (`learner_bytes`, kept fitted regressions of earlier regimens and draws) are live during
later regimens' node fits but are not in `riesz`. Fix: `riesz = kept + base.learner + phase`.

**m5. Two plan deviations are not stated.**
- The plan says the analytic route runs "the point guard plus `RieszStageFit`'s per-member vectors".
  The code runs the point model alone (`engine.py:393-394`), and no calibration cell measures the
  analytic route.
- The analytic route now also refuses when its prediction exceeds the *available* memory with no
  budget set, where before it never checked. This is intended, but it is a behaviour change for
  `AnalyticRepresenter` users that the docs and release notes should state.

### Nit

**n1. `_deferred_memory` is instance state that an exception can leave set.** `longitudinal.py:844`
sets it, and R-X4, R-L1 or R-D4 (`:1078-1095`) can raise before `:1097-1102` clear it. In practice
the in-fit cost preview raises the same refusal first, and its preview skips `_memory_check`
(`p2review-probes/leak2.py`: not left set even with an injected R-D4 after deferral). Still, a
`try/finally`, or carrying the counts on the `_Preflight` state, removes the hazard.

**n2. Two readings of the available memory.** `RieszTMLE._check_point_memory`
(`engine.py:447-451`) reads `available_memory()` for the threshold, and the base then reads it again
for the budget. Read it once and pass it down.

**n3. Members are counted from the policy list, not the history.** `engine.py:408` uses
`len(self.policies)`, while the fit's members are the policy *components* (`policies.shifted`
columns; randomized policies and tilts expand into several). They agree today because the Riesz
catalog refuses randomized policies (probe `members.py`), but `history.levels` or `shifted.shape[1]`
would not depend on that.

**n4. Text.**
- The `RieszTMLEMethod` docstring says `runtime : Runtime`, "Seed, run identifier, and parallelism";
  it now also carries the memory budget.
- The refusal's remedy says "an argument of TMLE" on a `RieszTMLE` fit.
- `riesz-tmle.md` "keeps, per member and training set, the packed triangles" should read per member
  and inner fold, one set shared by policies.
- The user-guide row's "evaluated rows ... keeps between passes" is internal vocabulary for that
  page's reader.

**n5. The shared-test edit is needed and is not gaming.** `test_point_memory_guard.py:916-920`:
`RieszTMLE._point_memory_guard` is now `True`, so the unguarded-engine row (which asserts the flag is
`False`) had to go.

## Comparison of real fits with the prediction (run.py records rerun here, `p2review-probes/records`)

| cell | whole `VmHWM` growth | guard `predicted` | phase reading (max of RSS and traced) | margined phase |
| --- | --- | --- | --- | --- |
| arm-30000-theorem-m3 | 208.1 MiB | 281.3 MiB | 192.2 MiB | 271.1 MiB (1.41x) |
| arm-8000-appendix-m3 (cached) | 62.8 MiB | 166.7 MiB | 54.0 MiB | 163.9 MiB (3.0x) |
| ltmle-3-n8000 (6 node fits) | 58.1 MiB | 128.6 MiB | 6 to 12 MiB | about 97 MiB (8 to 16x) |

The harness measures what `fit.py` assumes. Each record gives:

- the peak above entry per stage fit, read from `clear_refs` and `VmHWM`;
- the traced peak above the traced entry where traced;
- the counts as the guard reads them.

One caveat: on the traced (LTMLE) cells, `tracemalloc` does not see `umath_linalg`'s LAPACK
workspace and RSS hides reused pages, so those readings under-read the `eigh` and `lstsq`
transients. The LTMLE ratios are large enough that this does not matter today.
