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
