# X106 part L design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/L/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.12 (not reopened here), `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
and the stage-0 evidence `rows/X106/L/evidence/2026-11-15/stage0/`. Code: cleverly-tmle main
`b2cc2573`. Reviewer: Opus design review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdict

| component | verdict | gating findings |
| --- | --- | --- |
| L budgeted assessment cache (`AssessmentCache`, eviction rule, accounting) | REVISE | 1, 2, 3, 4, 5 |

The diagnosis is sound. The cache's row-scaling content is a few report types of 8n to 32n bytes
per distinct request, and "typed arrays for large tables" is correctly assessed and not pursued. The
mode (E, bitwise, nothing changes without a budget) and the no-default-budget choice are right
(finding 13). The eviction rule is not yet sound for refit rows. The marker coverage test would
miss real entropy sites. Two witnesses rest on false premises. The `dict`-subclass persistence and
the "not held by the result" accounting do not have a workable mechanism yet. All five gating
findings can be fixed in the plan text. Finding 1 also makes the design smaller.

Counts: **blocker 0, major 5, minor 7, nit 2.**

## How the checks were made

Source reading at `b2cc2573` plus small snippets with the repository venv. No test suite was run.

- `_cached` (`_assessment_cache.py:117-131`) and the alias write in `_invoke`
  (`assessment.py:2862-2867`) are as the plan describes. The alias is written on every call,
  hits included. `run_all` (`assessment.py:2736`) and `validate` (`:4802`) are the only other
  composite writers. `sensitivity/_derived.py:73` is the only writer outside `assessment.py`.
- Capability rows, read from `ASSESSMENT_CAPABILITIES` and a point fit's
  `sensitivity.capabilities`. The refit rows are `refute` (accepts a seed) on point,
  longitudinal, structural and continuous-survival fits. `truncation_curve` is a refit with no
  seed on longitudinal and continuous-survival fits. `benchmark` and `simulated_confounding` are
  refits with a seed. `marginal_bounds` is a refit with no seed that is declared deterministic.
  The five effect-modification refit rows all accept a seed.
- `seed_unset(LassoCV(cv=KFold(3, shuffle=True)), 3)` sets `LassoCV.random_state = 3` and leaves
  `cv.random_state` as `None`. `get_params(deep=True)` does not descend into a splitter, so a
  seeded fit's refits still read numpy's global generator through such a learner.
- A `dict` subclass that overrides `__setitem__` and keeps side state in `__dict__` fails both
  `pickle.loads(pickle.dumps(c))` and the `cloudpickle` round trip with `AttributeError`.
  `SETITEMS` calls the override before `BUILD` restores `__dict__`. `d.update(...)` bypasses the
  override. `c.copy()` returns a plain `dict`. `copy.copy(c)` shares the side maps with the
  original.
- Stage-0 log: 116 kinds, about 80 s in total for build plus `assess(include_refits=True)`.

## Findings

### 1. Major. Refit entries can be evicted even when their recomputation is not bitwise

Rule 2 makes a refit row evictable when it `accepts_random_state` or the fitted estimator declares a
seed. The argument is that its seed then comes from `resolve_assessment_seed`, so an unseeded draw
has already pinned it. A seed fixes only the randomness that the package routes through the seed.
Three counterexamples, each on a **seeded** fit, recompute to a different answer while drawing no
operating-system entropy, so rule 1 never fires:

- A learner whose nested randomness `seed_unset` cannot reach. `learners/_fitting.py:86-140`
  walks `get_params(deep=True)` for `random_state`. A `KFold(shuffle=True)` inside `LassoCV(cv=...)`,
  `GridSearchCV(cv=...)` or a `Pipeline` step's splitter keeps `random_state=None` (checked above)
  and reads `np.random.mtrand._rand`, the global state. That state differs between the first
  computation and a recomputation after eviction.
- A user learner or callback that calls `np.random.*` directly. Nothing in the package can see it.
- Thread-level nondeterminism in a third-party learner run with `n_jobs > 1`. Rows run with
  thread variables at 1 in the harness, but not on a user's machine.

Stage 0 also shows that eviction gains nothing on these rows. Every refit entry, whether a
refutation, benchmark, simulated-confounding grid, longitudinal or continuous-survival truncation
curve, or marginal bound, is independent of n at 0.4 to 40 KB. Each costs a full refit to
recompute. The row-scaling entries are `sensitivity.elements`, `sensitivity.derived_risk_ratio` and
ordered C-TMLE's `diagnostics.nuisance_models`, which are all `summarize` rows over stored
artifacts. Pinning refits also matches the invariant in `docs/architecture-invariants.md:510-512`:
an operation that is not deterministic from a saved result declares itself so. `refute`,
`benchmark` and `simulated_confounding` already declare `deterministic_from_saved=False`.

Remediation:
- Replace rule 2's refit branch with: **every `execution == "refit"` row is pinned**, whatever its
  seed. Evictable entries are `summarize` and `retarget` rows with `deterministic_from_saved`,
  `validate`, `sensitivity.derived_risk_ratio` and the `run_all` composites (rule 1 still applies).
  The resolved-seed alias of a refit is then pinned too. Drop the "fitted estimator declares a
  seed" test, which `result.estimator` also does not express uniformly across families.
- Rewrite W3 as: on a seeded and on an unseeded fit of each family with a refit row, every refit
  entry is pinned after `evict()` and under a 1-byte budget. Mutation control: classify `refute`
  as evictable on a seeded point fit whose outcome learner is
  `LassoCV(cv=KFold(3, shuffle=True))`, advance the global generator between the passes, and the
  bitwise recompute must fail. That control also demonstrates the hazard this finding names.
- State the primary claim's pinned bytes on the acceptance fixture: a battery with no refits
  pins nothing. M1 is unchanged.

### 2. Major. The rule-1 marker coverage test misses real entropy sites and does not see workers

The static test lists `SeedSequence()`, `SeedSequence(None)`, `default_rng()` and `.entropy` reads.
That catches the literal sites the plan names. It does not catch an entropy draw made through a
variable that can be `None`:

- `inference/bootstrap.py:719` `np.random.SeedSequence(random_state).spawn(...)`;
- `targeting_curves.py:719` `np.random.default_rng(random_state)`;
- `inference/multiplier.py:592` `np.random.default_rng(random_state)`;
- `learners/crossfit.py:1348` `np.random.RandomState(seed)`;
- `longitudinal/estimator.py:9877` `SeedSequence(self.random_state).entropy`, which the plan names
  but the pattern would only catch through `.entropy`;
- sklearn's `check_random_state(None)` inside any learner, which reads the global generator.

It also flags a false positive: `survival/engine.py:933` calls `default_rng()` and immediately
overwrites the state from the stored `initial.rng_state`. A blanket "must mark" would pin every
entry that reaches it.

The marks are counted in a context that `_cached` opens, and nothing propagates that context to
workers. The longitudinal truncation curve replays its refits under `replay_recipe.n_jobs`
(`utils/parallel.py:56`, joblib `Parallel`; bit-identity tested in
`tests/unit/test_longitudinal_truncation_refit.py:1013`). A `_fresh_seed()` drawn in a loky worker
process never reaches the parent's counter. A pool thread does not inherit the caller's context
unless the pool copies it.

Remediation:
- Match `SeedSequence(<any>)`, `default_rng(<any>)`, `RandomState(<any>)` and
  `check_random_state(<any>)` under `src/`. Classify each site in a committed table, with a reason:
  marks when its argument is `None`, provably never `None` there, or its state is overwritten before
  use (`survival/engine.py:933`).
- Make the marker a process-wide counter that `_cached` snapshots before and after `compute`, not
  a context variable. A thread then over-pins, which is the safe direction. For processes, either
  state that no evictable row reaches a parallel section (true once finding 1 pins refits) and
  assert it, or refuse to evict an entry whose compute entered `utils.parallel`.
- Add a dynamic witness on W1's subset: no `summarize` or `retarget` row and no `validate` marks
  entropy on a seeded fit. A row that starts drawing would then fail loudly instead of quietly
  becoming pinned.

### 3. Major. W2 rests on a false premise for the continuous-survival truncation curve

W2 says an unseeded continuous-survival fit's truncation curve is "pinned through rule 1". At the
baseline it draws no entropy. The fit stores its estimator at the resolved seed
(`survival/engine.py:646`, `stored = self._copy(seed)`). `continuous_truncation_curve` refits
"from the stored estimator, at its stored seed" and refuses unless it reproduces the fit exactly
(`survival/diagnostics.py:406-409`). `_resolved_seed` (`engine.py:612-615`) therefore returns the
stored integer, and no mark occurs. As written, W2 fails, or it pushes the implementer to add a
spurious marker. The second W2 case, "an unseeded LTMLE with repeated cross-fitting", names no
entry, so it cannot show that rule 1 rather than rule 2 pinned it.

Remediation: once finding 1 lands, the curve is pinned as a refit row and W2 drops it. Name the
entry for the LTMLE case: the operation, the call and the line that draws. Show that it is pinned
by its mark alone, for example a `summarize` row that would otherwise be evictable, or a `run_all`
whose only unseeded member drew. If no such entry exists after finding 1, say so and keep rule 1
as a guard proved by the static test and the dynamic witness of finding 2.

### 4. Major. The `dict` subclass's persistence and mutation paths are not specified, and the obvious design fails

The plan relies on "the subclass pickles its instance state" and on direct `cache[key] = value`
writes being pinned by default. The checks above show what that means for an implementation that
overrides `__setitem__`. `pickle` and `cloudpickle` both raise on load: `serialize.py` writes with
`cloudpickle`, and `joblib.load` reads it with pickle. `update`, `setdefault` and `|=` insert keys
with no flag. `pop`, `popitem`, `clear` and `del` leave stale sizes and recency in the side maps
unless each is overridden. `copy.copy` shares the side maps between two caches. `.copy()` silently
drops the budget. The W7 round trip uses `save()`, `dataclasses.replace` and `cloudpickle` only.
`_assert_same_graph` (`tests/unit/test_serialization.py:103-107`) compares a mapping's items and
never sees a lost flag or budget.

Remediation:
- Store the **evictable** keys, not the pinned ones, so that any key without a record is pinned
  by construction. That covers `update`, `setdefault`, unpickling order and any other write. Have
  the side maps tolerate stale keys (prune on read) rather than override every deleting method.
  Alternatively, define `__reduce__` so that state is restored before items.
- Define `__copy__` and `__deepcopy__` with independent side maps, and declare `.copy()` as
  returning a plain `dict` (documented) or override it.
- Extend W7: plain `pickle`, `cloudpickle`, `joblib` via `save()`/`load()`, `copy.copy` and
  `copy.deepcopy` keep entries, the evictable set and the budget; `update`/`setdefault` writes are
  pinned; after `pop` and `del`, `nbytes` equals the sum over survivors. Assert flags and budget
  explicitly, because the graph walker cannot see them.

### 5. Major. The accounting has no owner, and its exclusion rule has no witness

Section 3.4 counts an entry's bytes "only once a budget is set or `nbytes`, `info()` or `evict()`
is first read". It also excludes "objects already held by the result's fields", stopping the walk
"at the result itself". At exactly those moments the call is on the cache, which holds no reference
to its result. `max_memory_bytes`, `nbytes`, `info()` and `evict()` are cache members, so there is
nothing to exclude against. `info()` "in the result's backend" has the same gap. A strong back
reference makes a cycle, and pickling a cache alone (W7's `cloudpickle` case) would then pickle
the whole result. Building the excluded set means walking the result graph, which at 1m includes
frames whose `memory_usage(deep=True)` is O(n) for object columns. Nothing bounds or measures that
cost. W4 tests only `SensitivityElements` and the derived risk ratio, whose arrays are all new
(stage-0 exclusive bytes equal the inclusive ones, about 32n). The exclusion branch is never
exercised with a nonzero witness. Ordered C-TMLE's `nuisance_models` is the one row-scaling entry
that may hold references into fitted state.

Remediation:
- Pick a mechanism and write it down. One workable option: size each entry at insertion inside
  `_cached`, which has the result, whenever a budget is set. When no budget is set, record nothing.
  When a budget is set later, size the existing entries on the next `_cached` call, or against a
  `weakref` to the owner that `_cached` binds, is dropped on pickle, and is rebound on the next
  call. With no owner bound, count everything (the over-count direction). State which option.
- Define the exclusion narrowly: a numpy array is excluded when it, or its base chain, is
  identical to an array reachable from the result's fields other than `assessment_cache`, without
  descending into fitted learners. Compute the set once per result, memoized, and say what
  invalidates it.
- Add W4b: an entry that holds a view of a result-owned array counts only its own overhead.
  Mutation control: disable the exclusion, and the W4 upper bound (at most 1.25 times released)
  must fail. Check ordered C-TMLE's `nuisance_models` against `tracemalloc` released bytes in W4.
- Measure the first-sizing cost (including the result walk) at 100k and 1m in M4, or add a cell.

### 6. Minor. The effect-curve result never fills its cache, so its witness case is vacuous

`EffectCurveResult.diagnostics` returns `CurveDiagnostics` (`effect_curves.py:527-535`), which
never calls `_cached` (`_curve_assessment.py`, no cache reference). The five effect-modification
refit rows are therefore never filed. Their seed comes from `_seed(None) == 0`
(`_curve_assessment.py:445-446`), not from `resolve_assessment_seed`, so rule 2's rationale does
not describe them anyway. W1's effect-curve case cannot satisfy "the evicted set is not empty",
and stage 0's planned projection effect-curve inventory will find an empty cache.

Remediation: state that the curve cache is empty at the baseline and gets the type only for
uniformity. In W1, assert it stays empty after the curve diagnostics run, in place of a bitwise
recompute. Drop it from stage 0 at scale, or record the empty result.

### 7. Minor. The operation-coverage test cannot be static, and the alias flag is ambiguous

Operation names reach `_cached` as f-strings: `f"{self._attribute}.{operation}"` at
`assessment.py:2862` and `f"{self._attribute}.run_all"` at `:2737`. A grep of string literals
passed to `_cached` cannot list them. `diagnostics.influence` (`:3367`) has no capability row
of that name, so the table must name it. The alias is filed on every call, hits included. "The
flag of the request that produced it" is undefined on a hit whose stored entry was pinned by an
earlier unseeded call.

Remediation: enumerate operations from the facades: `SENSITIVITY_ROUTES`, the
`DiagnosticsFacade` public methods, plus `validate`, `diagnostics.influence`,
`sensitivity.derived_risk_ratio` and both `run_all`s. Add a literal-string scan for direct
`_cached` calls. Define the alias flag from the alias's own arguments. After finding 1, the only
seeded aliases are of refit rows, which are pinned. Say that the alias then needs no flag logic
beyond "pinned unless the primary entry is evictable".

### 8. Minor. The stage-0 evidence does not support all of the inventory table

`sweep_inventory.log` records per kind only n, time, entry count and the n-scaling list. The
per-entry bytes behind "0.4 to 40 KB, independent of n" were written to `sweep_inv.json`, which is
not in the evidence directory. `sweep_inventory.py` keeps a `<evidence dir>` placeholder, so it
does not rerun as committed. The n-scaling test is "largest ndarray size >= n". It misses Python
tuples (a `_CachedFrame` of n rows), objects with `__slots__` (the walker reads only `__dict__`),
and per-arm arrays shorter than n. Each kind is measured at one n, so independence of n for the
longitudinal, structural and survival entries is asserted, not measured.

Remediation: commit the JSON, make the script runnable, and use `deepsize.deep` for detection.
Measure W1's subset of kinds at two sizes where the builder allows it, and classify by the bytes
ratio. The design does not depend on this (it budgets every evictable entry), so it gates the
diagnosis text only.

### 9. Minor. W1 and W6 need mutation controls and a CI cost statement

W1 compares recomputed entries bitwise but could pass vacuously. An alias or a `run_all` that was
not evicted serves the second pass without any recompute. W6's fast form compares the candidate
with itself, with the machinery bypassed, so it cannot detect a key or value change relative to
the baseline (that is M7's job).

Remediation:
- In W1, count `compute` invocations and assert that every evicted key was recomputed. Mutation
  control: monkeypatch one evictable `summarize` operation to perturb its result on the second
  call, and the comparator must fail.
- Restate W6 as the deterministic guard it can be: with no budget, the sizing function is called
  0 times and no key is ever removed. Fold it into the existing
  `test_capability_row_sweep.py` parametrization instead of a second full sweep (about 80 s per
  sweep from the stage-0 log). Declare W1's expected time (about 10 to 20 s for the subset from
  the same log) against the 1.5 h CI limit.

### 10. Minor. The release-based memory measurements need stated mechanics

W4 measures "the `tracemalloc` bytes released when the entry is deleted", and M1 and M2 measure
the drop after deleting the cache or `evict()`. A deletion releases nothing while another reference
lives: a `run_all` item's `_report`, an alias, or the report the harness got back from the call.
`tracemalloc` sees only blocks allocated after it started.

Remediation: start `tracemalloc` before the compute, drop every returned report before measuring,
and use an isolated result (no `run_all`) for W4's single-entry bound. For M1, also report absolute
RSS after `W` and `gc.collect()`, labelled as the procedure requires. State that the claim covers
retained bytes and not peak RSS, which the transient allocations of `elements` dominate (plan
2.2 asks a memory component to state its peak-RSS position).

### 11. Minor. Cells are missing from the plan 2.2 defaults

M5 judges only 10k wall time. Plan 2.2's small-data nonregression also bounds 10k incremental
stage RSS (ratio at most 1.05, 20 MiB floor). The 300k rung is omitted without a reason. A reason is
easy to give: memory is linear by construction and M1 is deterministic.

Remediation: add the RSS limit to M5 and one sentence on the ladder. Fix M3 and M4 pilot sizing
to the 2.2 formula against 1.05 and record that a pilot ratio near 1 can drive n above 30 (REVISE
rule).

### 12. Minor. `max_memory_bytes` with `None` meaning "no budget" collides with the guard convention

Plan 2.1 G defines `max_memory_bytes=None` as the available-memory default and plans one
facade-level `max_memory_bytes` that "every guarded path honours and every other path refuses".
The plan's argument against an available-memory default is right. Reusing the keyword with the
opposite meaning invites a facade override that silently budgets the cache, or a user who reads
`None` as "available memory". `check_max_memory_bytes`'s docstring (`utils/memory.py:202-203`) says
`None` is "the memory available now".

Remediation: name the attribute differently (for example `max_bytes`), or state in
`architecture-invariants.md` that the cache budget is not a guard and is outside the facade-level
override. Use the shared validator only for the integer check, with an error message that names
the attribute.

### 13. Nit. The no-budget default is right on the merits; say why in the docs

A default budget would make repeated calls silently recompute, would make the saved artifact's
contents depend on access order, and would break the identity-on-hit behaviour that tests rely on
(`tests/unit/test_serialization.py:626`, `restored.validate() is cached_validation`). The bytes are
modest next to a 1m result's own arrays: about 32 MB per distinct `elements` request. An
available-memory default would make the surviving entries depend on machine load. Keep `None`. In
the user guide, add one sentence on when to set a budget (many distinct sensitivity requests on a
large fit) and note that `save()` writes only what survives.

### 14. Nit. The `clear()` caveat describes today's behaviour

"After a `clear()`, a repeated unseeded refit draws a new seed" is already true at the baseline.
Phrase it as existing behaviour, so a reader does not take it for a new effect of the budget.

## Answers to the review questions

1. **Eviction rule.** Sound for `summarize` and `retarget` rows, `validate`, the derived risk
   ratio and `run_all` (whose rows are filed as their own entries). Not sound for refit rows:
   see finding 1 for nested unseeded splitters, the global generator and threads. Entropy sites
   missed by the static test: finding 2. The continuous-survival curve: finding 3. Effect
   modification: finding 6. Aliases: finding 7. Sensitivity rows: `missingness` and
   `tipping_gamma` are deterministic retargets, so evictable is fine. `marginal_bounds` seeds from
   the draw (`sensitivity/marginal.py:1025`, `0` when none) but runs user quantile learners, so
   pin it with the other refits. `benchmark` and `simulated_confounding` are pinned under finding
   1. "Pinned unless declared" is the right default.
2. **Accounting.** The walk is implementable. The exclusion and the lazy sizing need an owner
   (finding 5). W4's 1.25 factor is reasonable for these array-dominated entries. The 2x
   over-count bound for `run_all` sharing is sensible.
3. **API.** A `dict` subclass is a good fit: readers iterate, take `set(...)`, compare `== {}`,
   call `.clear()` and type it as `Mapping` (`study.py:266`), and all of that keeps working.
   `dataclasses.replace` still starts empty, because the field is `init=False` with a default
   factory. Persistence and mutation paths need finding 4.
4. **Witnesses.** W1 needs a recompute count and a mutation control (finding 9). W2 and W3 change
   with findings 1 and 3. W4 lacks the exclusion witness (finding 5). W5 and W8 are adequate. W6
   is restated (finding 9). W7 is extended (finding 4). CI cost is small if W6 folds into the
   existing sweep.
5. **Measurements.** The fixture and M1 are adequate. The primary claim is deterministic, almost
   true by construction, and still worth recording. M2 and M6 carry the information users need.
   Add RSS and the mechanics (findings 10 and 11). The procedure's required fields are all present:
   entry point, baseline, diagnosis, change, library alternatives, fixtures, limits, witnesses,
   studies (none move), owner and rollback.
6. **Default.** No budget (finding 13).
