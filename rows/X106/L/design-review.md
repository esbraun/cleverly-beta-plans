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

## Round 2 (rev 2)

Reviewed: `rows/X106/L/comparison-plan.md` rev 2 (commit `c50a9a8`). Code: cleverly-tmle main
`b2cc2573`. Reviewer: Opus design review (medium), 2026-11-15, independent of the implementer's
context. Method: source reading plus small snippets with the repository venv (pickle,
`cloudpickle`, `joblib` and `copy` round trips of `dict` subclasses shaped like section 3.1). No
test suite was run.

### Verdict

| component | verdict | gating findings |
| --- | --- | --- |
| L budgeted assessment cache | REVISE | 15, 16 |

Rev 2 takes every round-1 finding, and twelve of the fourteen are fully resolved. Two new majors
remain. Some rows that rule 1 makes evictable fit learners on a request: the derived risk ratio on
guarded DR-TMLE and AdaptiveIPTW, and the omitted-variable bound under
`assume_consistent_mechanism=True` on a selecting C-TMLE fit. Rule 2's markers only partly catch
them. Rule 2 also makes every composite that contains a refit pinned, and a pinned composite holds
the row-scaling reports, so the budget cannot free them on the sweep's own `assess` call. Both can
be fixed in the plan text. Counts: **blocker 0, major 2, minor 3, nit 2.**

### Resolution of round-1 findings

1. **Resolved.** Every `refit` row is pinned. The "estimator declares a seed" test is gone. W3 is
   rewritten with the `LassoCV(cv=KFold(shuffle=True))` control, and M1 states that this battery
   pins 0 bytes. Two gaps remain: the same hazard on rows that are not declared refit (finding 15),
   and a W3 control that rule 2 makes vacuous (finding 17).
2. **Partly.** The four call patterns, the classified site table, the process-wide counter, the
   `map_parallel` marker and the W9b dynamic witness all landed. Three gaps remain. The plan does not
   say that a serial `map_parallel` call (`n_jobs=1`) marks. A fit with `cross_fit=False` fits its
   learner without `map_parallel` (`estimators/_nuisance.py:1233-1245`). The sentence "sklearn's
   `check_random_state(None)` … rule 1's refit pinning is what covers it" is false for the retarget
   and summarize rows of finding 15.
3. **Resolved.** The continuous-survival curve is pinned as a refit and has left W2. Rule 2 alone is
   now shown by a monkeypatched `summarize` operation, with a mutation control.
4. **Partly.** The design now stores the evictable set, defines `__reduce__`, overrides
   `copy`/`__copy__`/`__deepcopy__`, and extends W7. Finding 18 has two gaps: a tuple state needs an
   explicit `__setstate__`, and a stale evictable record can come back when a key is written again.
5. **Resolved.** The plan chose over-counting with no back reference and no identity exclusion. That
   is sound and simpler. W4b and its mutation control test the stop rule. The stop rule can still
   under-count in one case (finding 19).
6. **Resolved.** The plan records the curve cache as empty, and W1 asserts that it stays empty.
7. **Resolved.** Operations are enumerated from the facades, a literal scan covers direct
   `_cached` calls, and the alias flag is defined. Finding 15 adds that the classification must use
   the row resolved for the request, not the family's default row.
8. **Resolved in the plan, evidence not yet committed.** The working tree has
   `stage0/sweep_inventory.json` untracked, `sweep_inventory.py` and `.log` modified, and an
   untracked `__pycache__/`. Commit the JSON, the script and the log, and leave out `__pycache__`,
   before implementation starts. This gates only the diagnosis text.
9. **Resolved.** W1 counts recomputes and has a mutation control, W6 is folded into the existing
   sweep, and the plan states the CI cost. W1's claim that "the evicted set holds every row-scaling
   entry present" has to change after findings 15 and 16.
10. **Resolved.** The plan states the `tracemalloc` start and drop rules, puts absolute RSS beside
    M1, and claims retained bytes only, not peak RSS.
11. **Resolved.** M5 now has its RSS limit, the plan gives a reason for skipping 300k, and the
    REVISE rule for the M3 pilot is stated.
12. **Resolved.** The attribute is now `max_bytes`, outside the facade-level guard, and the shared
    validator gains `name=`. Nit 21 concerns that validator's docstring.
13. **Resolved.** The user-guide policy paragraph is planned.
14. **Resolved.** The plan now phrases the `clear()` caveat as behavior that exists today.

### 15. Major. Rule 1 makes evictable some rows that fit learners on a request

Rule 1 makes a row evictable when it is `summarize` or `retarget` and `deterministic_from_saved`, and
it names `sensitivity.derived_risk_ratio` explicitly. Finding 1's hazard does not depend on the
declared `execution` value. It applies to any compute that fits a learner: a nested splitter that
`seed_unset` cannot reach, a learner that reads `np.random` directly, or thread nondeterminism. The
following computes fit learners although their rows are not declared `refit`:

- **Derived risk ratio on guarded DR-TMLE.** `_derived_risk_ratio` calls `estimator.retarget`
  (`sensitivity/_derived.py:46-60`). On a fit that solved its corrections, the targeting alternation
  refits the reduced regressions through the `_reduction` closure (`estimators/drtmle.py:1058-1100`,
  then `_fit_reduced` at `:1219-1290`). Those learners are seeded only by `estimator.random_state`
  (`estimators/tmle.py:4549-4555`), so on an unseeded fit they are not seeded at all. The package
  already prices this same step as a refit for the truncation curve (`assessment.py:1146-1169`,
  `refits_reduced_regressions`), but nothing does so for the derived ratio. Stage 0 lists DR-TMLE's
  derived ratio as a row-scaling entry, so the plan intends to evict exactly this entry.
- **Derived risk ratio on AdaptiveIPTW**, which is in `DERIVED_METHODS` (`_derived.py:21-23`). Its
  retarget fits the reduced regressions: "unlike a TMLE retarget this runs learners"
  (`estimators/iptw.py:1507-1510`).
- **`omitted_confounding`, `robustness_value` and `contour` with `assume_consistent_mechanism=True`
  on a selecting C-TMLE fit.** `_consistent_draws` refits the treatment learner on every draw
  through `_full_mechanism` and `cross_fit_predictions` (`sensitivity/omitted_variable.py:1132-1170`
  and `:1286-1291`). `_consistent_mechanism_gated` lifts the row to available but leaves `execution`
  as `"summarize"` (`assessment.py:5502-5525`).
- **`evalue`.** Its row is rebuilt for each estimand (`assessment.py:5422-5433`), and the
  `response_sd` feature turns it into a refit that fits a regression of Y² (`:5409-5412`,
  `sensitivity/_outcome_moments.py:48-70`). A rule that reads the family's capability table, which
  holds the default estimand's row, can make an explicit-estimand request evictable even though it
  refits. The derived-ratio branch of `evalue` reads the derived entry
  (`sensitivity/evalue.py:984`). It becomes safe once that entry is pinned and finding 16 lands.

Rule 2 catches these only where the fit passes through a `map_parallel` that marks. The plan does
not say that a serial call marks, and a fit with `cross_fit=False` fits without `map_parallel`
(`_nuisance.py:1233-1245`). This also contradicts W1 and W9b. The `drtmle` sweep kind cross-fits
(`tests/conftest.py:319-335`, `n_folds=3`), so its derived ratio enters `map_parallel`. If serial
entry marks, that entry is pinned, and W1's "evicted set holds every row-scaling entry" fails. If it
does not mark, the entry is evictable while it fits learners.

Remediation:
- Classify each request from the row resolved for that request, as `_invoke` sees it:
  `_capability_for_arguments(operation, effective)` followed by `_request_gated`. Do not use the
  family's default table. State this in 3.3.
- Pin `sensitivity.derived_risk_ratio` when `refits_reduced_regressions(result)` holds or the
  method is `adaptive_iptw`. Prefer a declaration in the code: have `_consistent_mechanism_gated`
  set `execution="refit"` on a selecting C-TMLE request. That is a correction to the capability
  row, following the precedent of `assessment.py:1146-1169`, and it needs no compatibility shim.
- Make rule 2 a guard on learner fitting as well. Add `note_fresh_entropy()` (or a sibling
  `note_learner_fit()`) to `learners/_fitting.fit_learner`, which is the choke point for the
  cross-fit fit closure (`_nuisance.py:1381`), the Super Learner, density and reduced fits. State
  that `map_parallel` marks on every entry, the serial path included. Rewrite "no evictable row is
  expected to mark" and the sklearn sentence to match.
- W1: on `drtmle` (and on AdaptiveIPTW if a kind builds one), the derived ratio is pinned and is
  reported in `pinned_nbytes`. The claim becomes "every row-scaling entry present is evicted,
  except those listed as pinned". W9b: run the dynamic check over all `KINDS` inside the existing
  `test_capability_row_sweep.py` parametrization, as W6 does, instead of only W1's subset. Add
  explicit cases for a consistent-mechanism C-TMLE request and an `evalue` request with
  `response_sd`. In the docs and in claim 2, note that DR-TMLE's derived ratio (about 8n per
  contrast) is pinned.

### 16. Major. Marks propagate to composites, so a composite that holds the row-scaling reports gets pinned

Rule 2 says that a change in the counter during `compute` pins the entry, "an enclosing `run_all`
too". The counter is process-wide and is snapshotted around the whole compute, so every mark made
inside a nested `_cached` compute also pins every enclosing entry. On a seeded fit,
`assess(include_refits=True)`, which is W1's own fill call, runs `refute`, `benchmark` and similar
rows inside `run_all`. Each enters `map_parallel` or fits a learner, so each marks (more so after
finding 15). The `run_all` entries are then pinned. Each `AssessmentItem` keeps `_report` by
reference (`assessment.py:2717-2723`, and `validate` at `:4794-4799`), so a pinned `run_all` keeps
every member report alive, `sensitivity.elements` at about 32n included. Evicting the `elements` key
then frees nothing, and the bytes move into `pinned_nbytes`. `evalue` on DR-TMLE, which encloses
the derived ratio, is pinned the same way. The marks do not justify this. A pinned member is served
as is on recompute, as 3.3 already says, so a recomputed composite is bitwise.

Remediation: credit each mark to the innermost `_cached` compute that is running. Keep a
per-context stack of nested computes and subtract the marks counted inside nested `_cached` calls
from the enclosing call's delta. An enclosing entry is then pinned only by marks made in its own
code, outside any nested `_cached`. A concurrent thread still over-pins, which is safe. Witness: on
a seeded fit, after `assess(include_refits=True)` and `evict()`, both `run_all` entries are evicted,
and the `tracemalloc` bytes of the `elements` entry are released (the W4 mechanics). Mutation
control: let nested marks propagate again, and the test fails.

### 17. Minor. The W3 mutation control is vacuous while rule 2 is active

The control marks `refute` evictable on a seeded `LassoCV(cv=KFold(3, shuffle=True))` fit and
expects the bitwise recompute to fail. `refute` refits through `map_parallel`, or through
`fit_learner` after finding 15, so rule 2 pins it. Nothing is evicted, and the failing comparison
is never reached. Change: the control disables both rule 1's refit pin and the counter snapshot
(for example by monkeypatching the classification function), and it asserts that the entry was
recomputed before it asserts the mismatch.

### 18. Minor. Two persistence gaps remain in the `__reduce__` design

Snippets with the venv, Python 3.13:

- A `dict` subclass whose `__reduce__` returns a **tuple** state with no `__setstate__` fails to
  load. `pickle.loads(pickle.dumps(c))` and the `cloudpickle` round trip both raise
  `UnpicklingError: state is not a dictionary`, and `copy.copy` raises `TypeError`. The default
  `BUILD` reads a 2-tuple as `(dict_state, slot_state)`. With `__reduce__` returning
  `(cls, (), (max_bytes, evictable), None, iter(items))` and an explicit `__setstate__`, `pickle`,
  `cloudpickle`, `joblib.dump`/`load`, `copy.copy` and `copy.deepcopy` all keep the entries, the
  budget and the evictable set, and they give independent side maps (`cls()` runs `__init__`).
  `dataclasses.replace` gives an empty cache with no budget.
- `pickle` applies the dict items **before** `BUILD`. `copy._reconstruct` applies the state
  **before** the items. A `__setstate__` that reads the items, for example to record value
  identities, raises `KeyError` under `copy.copy`. A `__setitem__` override that clears a flag
  empties the evictable set of every copy (both checked). The plan's explicit
  `__copy__`/`__deepcopy__` avoid the problem. State that `__setstate__` must not read the items.
- The plan prunes only the size and recency maps on read. An evictable key that is removed (`pop`,
  `del`, `clear`) and then written again by `update`, `setdefault` or a direct assignment from
  outside `_file` keeps its old evictable record. That breaks "any key without an evictable record
  is pinned". The same happens when an evictable key is overwritten in place.

Change: name `__setstate__(self, state)` and say it reads no items. Persist only the evictable keys
that are present (`evictable & self.keys()`). Record the value's `id` at filing in `_file`
(`evictable: dict[key, int]`), treat an entry as evictable only while
`id(dict.__getitem__(self, key))` equals that record, and drop stale records in each eviction pass
and in `info()`. Rebuild the ids lazily after load, not in `__setstate__`. State that a cache loaded
with a budget is not evicted until the next filing, `evict()` or assignment to `max_bytes`. Add to
W7: re-inserting an evicted key after `pop` makes it pinned, a copy keeps the evictable set, and a
tuple state round-trips under `pickle`, `cloudpickle` and `joblib`.

### 19. Minor. The stop rule can under-count an entry that owns a fitted object

Section 3.4 stops the walk at `BaseEstimator`, at "the package's estimators and data containers",
and at results. It then argues that the accounting only over-counts. That holds only if every stop
object is shared with the result. An evictable report that owns a freshly fitted learner or
estimator would count only that object's header, and the budget would retain more than it reports.
After finding 15, no evictable row is expected to fit, but nothing checks it. Change: list the stop
types concretely. In W1, record every stop object that the walk of an evictable entry meets, and
assert that each one is identical to an object reachable from the result's fields. This is a check
in the test only, so production pays nothing for it. In 3.4, condition the over-count sentence on
that check.

### 20. Nit. W9b and W1 statements need restating after 15 and 16

As written, W9b ("no evictable row moves the counter") includes the `run_all` entries. Those mark
whenever they include refits. Restrict W9b to rows, or count only the marks credited to a compute's
own code (finding 16). Update W1's evicted-set assertion as finding 15 says.

### 21. Nit. The shared validator's docstring

`check_max_memory_bytes` documents `None` as "the memory available now" (`utils/memory.py:202-203`).
When it gains `name=`, say that the caller decides what `None` means, and that `max_bytes` treats it
as "no budget". Otherwise the docstring contradicts the attribute it now serves.

### Answers to the specific checks

- **Eviction rule (3.3).** Pinning refits is right. The evictable list is right for `validate`,
  `diagnostics.influence` (built from stored estimates by `influence_report`), the `summarize` rows
  and the two `missingness` rows. `missingness` and `tipping_gamma` use their own tilt solver over
  stored nuisances and fit nothing. The derived ratio, the consistent-mechanism bounds and the
  per-request `evalue` row are not right (finding 15). `run_all` and `evalue` are right only once
  marks are credited to the innermost compute (finding 16).
- **Every `summarize`/`retarget`, `deterministic_from_saved` row.** The rows that fit no learner:
  `elements`, `omitted_confounding`, `robustness_value` and `contour` without the consistent
  mechanism (`_elements_for`, `omitted_variable.py:1662` onward, fits nothing), `evalue` on its
  `summarize` branches, `missingness`, `tipping_gamma`, the point `truncation_curve` on TMLE and
  C-TMLE (`ctmle.py:3590-3621` continues targeting from stored state), and the stored-artifact
  summaries of every family. On a guarded DR-TMLE fit, the point `truncation_curve` is declared
  `refit` (`assessment.py:1146-1169`) and is therefore pinned, so it is fine. On AdaptiveIPTW it is
  unavailable (`:1011-1026`). The rows that do fit learners are the four cases of finding 15. The
  effect-modification refit rows are declared `deterministic=True` but are `refit`, so they stay
  pinned, and their cache is empty in any case.
- **Process-wide counter and `map_parallel` marker.** Making the marker process-wide is right.
  Marking on entry to `map_parallel` is right only if the serial path also marks, and it misses the
  in-sample fits. Finding 15 adds the `fit_learner` marker. Snapshotting around the whole compute
  over-pins composites (finding 16).
- **Persistence.** The design works with `pickle`, `cloudpickle`, `joblib` and `copy`, with the
  changes in finding 18.
- **Accounting stop rule (3.4).** Over-counting is sound, and the 2x bound for `run_all` sharing is
  fine. Finding 19 covers the one way it can under-count.
- **`max_bytes`.** Resolved (nit 21).
- **Witnesses and measurements.** W2, W4, W5, W6, W7 and W8 and M1 to M7 are adequate as revised,
  with the W7 additions of finding 18 and the W1 and W9 changes of findings 15, 16 and 20. W3's
  control needs finding 17. M1's "pinned bytes 0" holds for the default battery without refits on a
  multi-arm fit, because the sensitivity rows are deferred there and `marginal_bounds` is `refit`.

## Round 3 (rev 3)

Reviewed: `rows/X106/L/comparison-plan.md` rev 3 (commit `e07aa7f`). Code: cleverly-tmle main
`b2cc2573`. Reviewer: Opus design review (medium), 2026-11-15, independent of the implementer's
context. Method: source reading at `b2cc2573` (`git show HEAD:`), a persistence snippet of the
section 3.1 design under `pickle`, `cloudpickle`, `joblib`, `copy.copy`, `copy.deepcopy` and
`.copy()`, and one dynamic snippet. The snippet wraps `_cached` in the uncommitted working tree's
`recording_marks()` (the markers are already in place there) and logs each compute's own marks for
`assess(include_refits=True, include_retargets=True, random_state=0)` on the kinds `ordinary`,
`drtmle`, `ctmle_ordered`, `multi_arm`, `known_score`, `ltmle` and `continuous_survival`. No test
suite was run.

### Verdict

| component | verdict | gating findings |
| --- | --- | --- |
| L budgeted assessment cache | REVISE | 22 |

Rev 3 resolves findings 16, 17, 19 (with a nit), 20 and 21, and closes the open part of 2. Only
one new major remains. Re-declaring the consistent-mechanism C-TMLE bound as `refit` in its
resolved row changes what `assess`/`run_all` returns for a request that names
`assume_consistent_mechanism=True`, even with no budget set. That breaks the plan's mode-E claim.
The cache-only alternative is smaller, and rule 2 already covers it. The innermost-frame design
works as claimed. In the dynamic snippet no `run_all`, `validate`, `evalue` or other rule-1 entry
marks in its own frame. Every refit row and the guarded DR-TMLE derived ratio do mark. The
remaining findings are minor or nits and can be fixed in the plan text. Counts: **blocker 0, major
1, minor 4, nit 3.**

### Resolution of round-2 findings and of the open parts of 2 and 4

- **2 (open part). Resolved.** `map_parallel` marks on every entry, serial included. A
  `cross_fit=False` fit reaches `fit_learner` through the single-fold branch of
  `cross_fit_companion`, which calls the fit closure (`estimators/_nuisance.py:1361-1381`). The
  sklearn sentence is gone. Finding 25 corrects three entries of the site list.
- **4 (open part). Partly.** Finding 18's design works under every copy and pickle path (snippet
  below). Finding 24 records two holes left by the `id` records.
- **15. Partly.** Resolved: per-request classification from the resolved row, the derived ratio
  pinned on guarded DR-TMLE and on AdaptiveIPTW, the `fit_learner` marker, serial
  `map_parallel` marks, and the W1 and W3 updates. Two gaps remain. The consistent-mechanism case
  is handled by a row change that alters reports (finding 22). W9b still runs on W1's subset only,
  although round 2 asked for all `KINDS` inside the existing sweep parametrization at almost no
  cost (nit 29).
- **16. Resolved.** Credit goes to the innermost frame on a context-variable stack. `_cached`
  nesting, `run_all` (members reach `_cached` through `_invoke`, `assessment.py:2685-2689` and
  `:2862`), `validate` (members are direct `_cached` sites, `:3193-3463`) and `evalue` enclosing
  the derived ratio (`sensitivity/evalue.py:984`, `_derived.py:73`) each get their own frame. The
  dynamic snippet shows empty own-frame marks for both `run_all`s, `validate` and `evalue`, and
  `learner_fit`/`parallel` marks for `refute`, `benchmark`, `marginal_bounds`, the guarded DR-TMLE
  derived ratio and the DR-TMLE and LTMLE truncation curves. `assess()` files `validate` and the two
  `run_all`s side by side, not nested (`assessment.py:4858-4870`). Freeing `elements` works. In the
  stage-0 JSON, only `sensitivity.elements` and `sensitivity.run_all` reach n-length arrays on
  `ordinary` and `multi_arm`. Pinned entries reach at most 3 elements (`refute`, `benchmark`,
  `marginal_bounds`). Nit 28 covers frame balance when a member raises.
- **17. Resolved.** The control disables both rule 1's refit pin and the markers.
- **18. Partly.** `__setstate__` is named, only present evictable keys persist, and stale records
  fail the `id` check. Finding 24 covers `id` reuse and the window before the lazy rebind.
- **19. Resolved, with a nit.** 3.4 names the stop types and conditions the over-count sentence on
  W4c, but section 4 never defines W4c (nit 27).
- **20. Resolved.** W9b counts own-frame marks only. W1's evicted-set claim is restated.
- **21. Resolved.**

### 22. Major. Re-declaring the consistent-mechanism bound as `refit` changes reports with no budget set

Rule 1 says "the change re-declares those requests `refit` in their resolved row", meaning
`_consistent_mechanism_gated` (`assessment.py:5502-5525`). That row is the one `run_all` passes to
its cost gate: `_capability_for_arguments` (`:2666`), then `_skipped` and `_cost_refusal`
(`:2985-3019`), where `refit` runs only under `include_refits`. The baseline returns the row as
`summarize`, so `allowed["summarize"]` is `True`. Today, on a selecting C-TMLE fit,
`result.assess(arguments={"omitted_confounding": {"estimand": "ate", "cf_y": ..., "cf_d": ...,
"assume_consistent_mechanism": True, "mechanism_learner": ...}})` runs the bound and files it.
After the change, with no budget, the same call returns a `DEFERRED` item ("not run by default
because it refits the models; pass include_refits=True") and files a different `run_all`. The same
holds for `robustness_value` and `contour`. The bare `assess()` is unchanged: the bare row is
unavailable fit-wide, `_skipped` refuses it before the cost gate, and the request gate lifts it only
when the argument is supplied (`:5496-5499`). Direct calls are unchanged, because `_require`
(`:2435-2465`) applies no cost gate. `facade_summary` reads the bare rows, so it is unchanged too.

So no *default* report moves. But section 2 claims more: with no budget the candidate "files,
returns and persists exactly what the baseline does". An argument-carrying `assess` breaks that
claim. M7 cannot see it, because workload `W` names no such argument. No existing test runs
`run_all` with the keyword. `git grep '"assume_consistent_mechanism"' tests` finds only the
direct-call test `test_omitted_variable_consistent_mechanism.py:473`. The change would therefore
go in silently. If it follows the `assessment.py:1146-1169` precedent, it also sets
`cost="expensive"` and `requires_replay`, and `_replay_gated` (`:2078-2104`) could then refuse the
lifted row on a result without that slot. Left as `cheap`, `capability_cost`
(`_assessment_summary.py:544`) would call a refit "cheap". Either way the cost declaration is a
scientific-surface change that needs its own review. This part does not.

Change: classify in the cache only and leave the row alone. In 3.3 rule 1, list "`omitted_confounding`,
`robustness_value` and `contour` whose effective arguments carry a truthy
`assume_consistent_mechanism` on a `collaborative_tmle` fit" among the requests the cache pins,
read from the request's own arguments and `result.fitted_method`. Drop "re-declares those requests
`refit` in their resolved row so the row and the call agree". The guard already holds without
this. `_full_mechanism` fits through `cross_fit_predictions` → `cross_fit_companion` → the fit
closure → `fit_learner` (`omitted_variable.py:1132-1170`), so rule 2 pins the entry by its own
marks. The rule-1 entry is a second line of defence. Record the under-declared cost of that row as
a separate roadmap item, outside part L. Keep W3's case and W9b's "does mark" case. Add to M7, or
to a fast witness, one argument-carrying `assess` on a selecting C-TMLE fit compared with the
baseline (or with an unbudgeted candidate run whose classification is disabled): same items, same
statuses.

### 23. Minor. How each `_cached` call receives its classification is not specified, and the alias rule can pin a report the budget refused

3.3 classifies "as `_invoke` sees it", but most filings never pass through `_invoke`:
`diagnostics.support`, `score_equations`, `corrections`, `nuisance_models`, `influence` and
`truncation_curve` call `_cached` directly (`assessment.py:3193-3201, 3275, 3302, 3367, 3423,
3458-3463, 3557, 3603`). So do `validate` (`:4802`), the `run_all`s (`:2736`) and the derived
ratio (`_derived.py:73`). `_cached`'s signature (`_assessment_cache.py:117-123`) carries no row.
The truncation curve's class depends on the fit (retarget on TMLE and C-TMLE; refit on guarded
DR-TMLE, longitudinal and continuous survival). Its call site already resolves that class through
`_require("truncation_curve", {"mechanism": mechanism})` (`:3548`), and `_cached` has to get it
from there.

Rule 3 files the alias "evictable only when the primary entry for the request is evictable". If
that is read from the cache's evictable record, it is wrong in two cases. First, under 3.2 an
evictable answer larger than the budget is returned and not retained. Second, a filing's own
eviction pass can remove the primary before `_invoke` writes the alias (`assessment.py:2864-2867`).
In both cases the record is missing, so the alias is filed as pinned and keeps the very report the
budget refused. Change: give `_cached` an explicit argument, the request's rule-1 verdict (or the
resolved row), and have each call site pass the row it resolved. `None` means pinned. Have
`_cached` return or expose its final decision (rule 1 and its own-frame marks), and have `_invoke`
file the alias with that decision and the same above-budget rule. Extend W9c so that every
`_cached` call site passes a verdict. Add to W5: with a budget below one entry, a request whose
resolved arguments differ from its effective ones (an `omitted_confounding` call with `cf_y=None`)
retains neither key.

### 24. Minor. `id` records admit `id` reuse, and the lazy rebind captures a foreign write

The section 3.1 design was checked with a snippet in the venv (Python 3.13): no `__setitem__`
override, `evictable: dict[key, id]`, `__reduce__` returning `(cls, (), (max_bytes, present
evictable keys), None, iter(dict.items(self)))`, an explicit `__setstate__` that reads no items,
and `__copy__`/`__deepcopy__`/`copy()` that re-record ids against the new values. Under `pickle`,
`cloudpickle`, `joblib.dump`/`load`, `copy.copy`, `copy.deepcopy`, `.copy()`, and inside a holder
object (`cloudpickle` and `deepcopy` of the holder), the type, entries, evictable set and budget all
survive, and the side maps are independent. The design is sound on those paths. Two holes remain:

- **`id` reuse.** `c._file("k", V(), True); c.pop("k"); c.update(k=V())` leaves `"k"` evictable.
  CPython gave the new `V` the freed object's address, so the stale record matched. The snippet
  showed this on its first try. "Any other write leaves it pinned by construction" is therefore
  false for a removed key that is written again by anything except `_file`.
- **Lazy rebind window.** After `pickle.loads`, `r["a"] = other` before the first read is
  recorded as evictable, because the rebind records whatever value is present at that point
  (snippet: `load+write` shows `"a"` evictable).

Change: hold a reference to the filed value instead of its `id` (`evictable: dict[key, object]`,
checked with `is`). A live reference cannot be reused. Override only `__delitem__`, `pop`, `popitem`
and `clear` to drop the record, so a removed entry's memory is not held. Those overrides are safe,
because `cls()` runs `__init__` before pickle applies the items. An in-place overwrite leaves the
old value held by the record until the next pruning pass in `_file`, `evict()` or `info()`. Say so,
or prune in `__setitem__` too, which is also safe now. Bind records eagerly in `__setstate__` from
the items already present (`dict.get(self, key, MISSING)`, dropping absent keys). Pickle,
`cloudpickle` and `joblib` apply items before `BUILD`. The copy paths never reach `__setstate__`,
because `__copy__` and `__deepcopy__` are defined, so the round-2 warning about reading items no
longer applies. Add both cases to W7.

### 25. Minor. Three of the listed production marker sites can never draw entropy

Each was checked at `b2cc2573`:

- `estimators/atmle.py:1905` `np.random.default_rng(random_state)`: `fit_adaptive_tmle` declares
  `random_state: int = 0` (`:1773`), and its only caller resolves the seed first,
  `seed = _fresh_seed() if seed is None else int(seed)` (`atmle_result.py:844-845`), where
  `_fresh_seed` is `crossfit.py:1411` and already marks. The guard the working tree adds
  (`if random_state is None: note_fresh_entropy()`) is dead code.
- `estimators/ep.py:1382` `SeedSequence([0 if base is None else int(base), 1_000_003, fold])`: the
  argument is a list and is never `None`, so the draw is deterministic.
- `learners/crossfit.py:1348` `RandomState(seed)`: `random_partition` raises on a non-integer
  seed before this line (`:1340-1345`).

The other eight sites are right: `utils/random.py:23`, `survival/engine.py:615`,
`crossfit.py:1411`, `longitudinal/estimator.py:9877`, `validation/simulation.py:968`,
`inference/bootstrap.py:719`, `targeting_curves.py:719` and `inference/multiplier.py:592`. Change:
move the three to the table as "argument provably never `None`", each with the reason above. The
working tree's unconditional mark in `crossfit.py` goes in `_fresh_seed`, which is correct. Check
that it was not also put in `random_partition`.

### 26. Minor. `fit_learner` is the choke point for cross-fit nuisance fits, not for every learner fit, and the dynamic witness cannot see the ones that bypass it

`fit_learner` covers the cross-fit closure (`_nuisance.py:1381`), the Super Learner
(`super_learner.py:399, 508`), density and density-ratio learners, rule learners, IPTW,
`marginal.py:696`, the g-formula's non-GLM fits and EP. Direct `.fit(` calls outside it include
`survival/engine.py:254-268`, `survival/cox.py:473-503`,
`sensitivity/simulated_confounding.py:1558-1560`, `_simulated_confounding_survival.py:298`,
`longitudinal/gformula.py:924, 933, 952` (package GLM), `longitudinal/policy_variance.py:395` (HGB,
seed `result.config.random_state`), `estimators/_working_basis.py:429`, `interventions/tuning.py:470`
and the validation plasmode and refute models. Every one I traced is reached only at fit time or
from a refit row. For example, `policy_variance` is reached from `_finish`
(`longitudinal/estimator.py:9896`, `:10105`). The snippet agrees: the continuous-survival `refute`
fits learners and records no mark. Rule 1 is therefore what protects these fits. A bypassing fit
also never marks, so W9b cannot catch a summarize or retarget row that starts reaching one. 3.3
names only three of these groups. Change: in the W9a site table, also classify every `.fit(` call
under `src/` outside `learners/_fitting.py` and docstrings, with the reason (fit time only, refit
rows only, or a deterministic package solver). The scan then fails on a new site, the same way it
does for the entropy patterns. List the groups in 3.3's sentence, or point to the table.

### 27. Nit. W4c is referenced but not defined

3.4 conditions the over-count claim on "a test-only check (W4c)", and section 4 has no W4c. Add
it under W4: on W1's subset, every stop object the walk meets while sizing an evictable entry is
identical to an object reachable from the result's fields other than `assessment_cache`. Add a
mutation control: an evictable report that owns a fresh `LinearRegression` fails the check.

### 28. Nit. State that the frame stack is exception-safe, and drop returned reports in W1

`run_all` routinely catches a member's `CapabilityError` (`assessment.py:2693-2716`). If `_cached`
pushed a frame without restoring it in `finally`, later marks from `run_all`'s own code would go to
the dead member frame. Then `run_all` would pop the wrong frame. The working tree's
`recording_marks` resets through its token in `finally`, which is right. Write that into 3.3 and add
a W9b case: a member that raises inside `run_all` leaves `run_all`'s own frame empty and the stack
depth unchanged. In W1's `tracemalloc` check of `elements`, drop the returned `AssessmentReport`
first, because its items hold the same report (`_report`). That is the W4 rule, and W1 should
say so.

### 29. Nit. Smaller wording and coverage points

- W9b runs on W1's subset. Running it inside the existing `test_capability_row_sweep.py`
  parametrization, as W6 does, covers all `KINDS` for almost nothing, because the sweep already
  fills every cache (round-2 finding 15).
- W1's `drtmle` sentence is conditional. The `drtmle` kind is guarded: its derived ratio marks
  `learner_fit` and `parallel` in the snippet. State that, and name a fixture for "evicted on
  unguarded DR-TMLE" (a DR-TMLE fit with `solved_corrections` false), or drop the clause. W3's
  AdaptiveIPTW case also needs a named fixture.
- "the guarded DR-TMLE point curve (re-declared `refit`, `assessment.py:1146-1169`)" describes
  code that exists at the baseline. Write "declared `refit` at the baseline", so a reader does
  not take it for part of this change.
- A thread that did not inherit the context marks nothing, which is the under-pin direction.
  That is acceptable only because no package code starts threads outside `map_parallel`.
  `git grep` finds `threading` only in `learners/_threads.py` and `utils/phases.py`. Add that
  statement and a scan line to W9a.

### Answers to the specific checks

- **Innermost crediting.** It behaves as claimed for `_cached` nesting, `run_all`, `validate`,
  `evalue` → derived ratio, and `assess()` across both facades (each `run_all` is a separate
  top-level entry). `_invoke`'s alias is filed after the primary frame is popped, so the alias
  decision has to come from `_cached` (finding 23). The `elements` reports can be freed after a
  refitting battery, because no pinned entry references them (stage-0 JSON) and neither `run_all`
  marks (snippet).
- **`fit_learner` marker.** It is the choke point for cross-fit, Super Learner, density and
  reduced fits. Every rule-1 request fits nothing on the kinds checked. The consistent-mechanism
  and `response_sd` refits reach `fit_learner` and mark. Fits that bypass it sit behind fit time or
  refit rows (finding 26).
- **Persistence.** It works on every copy and pickle path. `id` reuse and the lazy rebind need
  finding 24.
- **Marker sites.** `atmle.py:1905` and `ep.py:1382` are not entropy sites, and neither is
  `crossfit.py:1348` (finding 25).
- **The `refit` re-declaration.** No default `assess()` report moves, but argument-carrying
  reports do, which breaks the mode-E claim. Classify in the cache only (finding 22).

## Round 4 (rev 4)

Reviewed: `rows/X106/L/comparison-plan.md` rev 4 (commit `0019e8c`), against round 3's findings
22 to 29. Reviewer: Opus design review (medium), 2026-11-18, independent of the implementer's
context. Method: the rev-4 diff and full text, plus source reading of the candidate working tree
on `claude/project-thread-bqc5rh` (`_assessment_cache.py`, the eviction rule at the end of
`assessment.py`, `learners/crossfit.py`) only to check that plan statements can be realized, and a
`grep` of `src/` for thread and executor constructors. No test suite or snippet was run.

### Verdict

| component | verdict | gating findings |
| --- | --- | --- |
| L budgeted assessment cache | READY | none; fold 30 to 33 into the text before the implementation review, no re-review needed |

The round-3 major (22) is resolved: the classification lives in the cache rule, the rows stay
unchanged, and section 2's mode-E claim holds again. The candidate rule confirms this can be built
(`_cache_eviction_rule` returns `False` on a truthy `assume_consistent_mechanism` before it
resolves the row, and it changes no row). What remains is wording: two places where rev 4
contradicts itself, one witness that cites a measurement that cannot see it, and several partial
carries of round-3 nits. Counts: **blocker 0, major 0, minor 2, nit 2.**

### Resolution of round-3 findings

- **22. Resolved.** The row re-declaration is gone, and 3.3 classifies in the cache and records the
  cost under-declaration as a roadmap note outside L. W9h asserts the argument-carrying `assess`
  still runs the bound. Its "M7 compares the bytes" clause is wrong (finding 31).
- **23. Partly.** The alias rule is fixed. The alias is pinned only when the primary is retained
  and pinned, and the budget drops it otherwise. The candidate `_invoke` does exactly this
  (`evictable=primary not in cache or _is_evictable(cache, primary)`). The `evictable=` override is
  named. "Otherwise the rule" is still loose about how a direct `_cached` site such as
  `truncation_curve` gets its fit-dependent class. The candidate rule re-resolves the row with
  `_capability_for_arguments(name, kwargs)`, so the plan should say that. The W5 case (an
  `omitted_confounding` call with `cf_y=None` under a sub-entry budget retains neither key) and the
  W9c check that every `_cached` site is classified were not added (finding 33).
- **24. Partly.** The design now holds references with `is` checks, overrides the four deleting
  methods, binds eagerly in `__setstate__`, and adds "a removed evictable key written again" to W7.
  That closes `id` reuse. The persistence paragraph now contradicts itself, W7 lacks the
  load-then-overwrite case, and the retention of an overwritten value is unstated (finding 30).
- **25. Partly.** The three sites are classified safe, with reasons. But
  `learners/crossfit.py:1348` is still in the production-marker list one sentence earlier
  (finding 32). The candidate marks only in `_fresh_seed` (`crossfit.py:1412`), not in
  `random_partition`, which is right.
- **26. Resolved.** W9d classifies every direct `.fit(` outside `fit_learner` per file with a
  count, so a new bypassing site fails the scan. 3.3 still names only the groups, not the table. A
  pointer to W9d would finish it.
- **27. Partly.** 3.4 names the test (`test_every_stop_object_of_an_answer_belongs_to_the_fit`),
  but section 4 still has no W4c entry. Its mutation control (an evictable report that owns a fresh
  `LinearRegression` fails) is absent (finding 33).
- **28. Partly.** W9e covers the raising member. 3.3 does not say that the frame is restored in
  `finally`. W1's `tracemalloc` sentence still does not drop the returned `AssessmentReport` before
  it measures `elements` (finding 33).
- **29. Partly.** W9f (all `KINDS` in the sweep), W9i (thread scan) and the "declared `refit` at the
  baseline" wording landed. W9i is realizable: `grep` finds no `threading.Thread`,
  `ThreadPoolExecutor`, `ProcessPoolExecutor` or `Thread(` under `src/`. W9g names the two
  derived-ratio cases, but not how the unguarded DR-TMLE fixture is built. W1's `drtmle` sentence is
  still conditional ("guarded only if `refits_reduced_regressions` holds"), although the kind is
  guarded (finding 33).

### 30. Minor. The persistence paragraph contradicts itself, and W7 misses two of finding 24's cases

Rev 4 keeps "an explicit `__setstate__` ... that never reads the items (copy applies state before
items, pickle after)" and appends "on restore, each evictable key binds to its value at once, which
is safe because pickle applies the items before the state and the copies build the items first".
Binding at once reads the items, so "never reads the items" is now false. The copy clause is moot:
`__copy__` and `__deepcopy__` are defined, so no copy path reaches `__reduce__` or `__setstate__`.
The candidate `__setstate__` reads items (`dict.__getitem__(self, key) for key in evictable if key
in self`), which matches the second sentence, not the first. Two parts of finding 24 also did not
land. W7 has no "`pickle.loads`, then overwrite an evictable key before any read → pinned" case.
The plan does not say that an outside overwrite (`update`, `|=`, `cache[k] = v`) leaves the old
value held by the record, uncounted in `nbytes`, until the next prune. Change: replace the
`__setstate__` sentence with "an explicit `__setstate__` taking `(max_bytes, evictable keys)` binds
each key to the value already present (pickle, cloudpickle and joblib apply items before `BUILD`)
and drops absent keys; the copy methods build their own records and never reach it". State the
overwrite retention, or prune the stale record at every filing and read. Add the load-then-overwrite
case to W7.

### 31. Minor. W9h says M7 compares the bytes, but M7's workload never makes that request

M7 compares "every returned report of `W`", and `W` is `sensitivity.elements` plus a bare
`assess()` on a multi-arm fit. It has no C-TMLE fit and no `assume_consistent_mechanism` argument.
So nothing compares the argument-carrying report bitwise, which round 3 asked for. Change: in
W9h, compare the candidate's items, statuses and report pickle bytes with an unbudgeted candidate
run whose rule is replaced by "pin everything" (that run is the baseline's filing path), and drop
"M7 compares the bytes". Do not add a C-TMLE fit to the M cells.

### 32. Nit. `learners/crossfit.py:1348` is listed both as a marker site and as safe

3.3 rule 2 lists "`learners/crossfit.py:1348` and `:1411`" among the production markers, then
classifies `:1348` as never drawing entropy. Change: the marker list should read
"`learners/crossfit.py:1411` (`_fresh_seed`)".

### 33. Nit. Carry the remaining parts of 23, 27, 28 and 29 into section 4

- Add a W4c bullet under W4 with the stop-object reachability check and its `LinearRegression`
  mutation control (27).
- In W1, drop the returned `AssessmentReport` before the `elements` `tracemalloc` read. Replace the
  conditional `drtmle` sentence with "the `drtmle` kind is guarded, so its derived ratio is pinned;
  the evicted case is W9g's unguarded fixture". Say how W9g builds that fixture (28, 29).
- Add to W5 the above-budget alias case (`omitted_confounding` with `cf_y=None` under a budget below
  one entry retains neither key). Add to W9c: every literal `_cached` call site is either covered
  by the rule's operation list or passes `evictable=` (23). In rule 3, say the rule re-resolves the
  row with `_capability_for_arguments` from the request's own arguments.
- In 3.3 rule 2, state that `_cached` restores the frame in `finally`, and point the
  bypassing-fit sentence to W9d (26, 28).
- Fix the W9 citations: the header should cite 22 to 29, (f) is finding 29's point and not 28, and
  (e) is 28.
