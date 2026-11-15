# X106 part L comparison plan: assessment cache budget

Rev 2, 2026-11-15 (cloud thread "Budget the assessment cache"). Rev 2 adopts every finding of
[design review 1](design-review.md) (REVISE: 5 majors, 7 minors, 2 nits); finding numbers are cited
where each change lands. Rev 1 is in git history. Plan: `rows/X106/plan.md` rev 3,
sections 2 and 3.12. Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Worked example: `rows/X106/A/`. Owner (implementation): this thread. Design review and
implementation review: Opus medium subagents of this thread, independent of the implementer's
context. Baseline: cleverly-tmle main `b2cc2573` (re-pinned to the branch point when the PR opens).
Candidate: branch `claude/project-thread-bqc5rh`. Evidence: `rows/X106/L/evidence/<date>/`.
Machine: the assessment's cloud class (4-core quota, 16 GiB, thread variables at 1), recorded in
`environment.json`.

## 1. Diagnosed cost (stage 0, done before this plan)

Source (re-located at the baseline): `src/cleverly/_assessment_cache.py:117-131` (`_cached`) files
every distinct operation and normalized-argument answer in `result.assessment_cache` for the life of
the result and persists it with `save()`; `assessment.py:2862-2867` (`_invoke`) files a second key
under the resolved arguments; `assessment.py:2736` and `:4802` file the combined reports. Nothing
removes an entry. The cross-cutting audit asked for an inventory before assigning a row-scaling cost.

Inventory, `evidence/2026-11-15/stage0/` (scripts `sweep_inventory.py` and `deepsize.py`, log `sweep_inventory.log`): every kind of
`tests/unit/_capability_sweep_support.KINDS` (all 116 kinds: point, C-TMLE, DR-TMLE, IPTW, MSM, regimes,
learned and optimal rules, longitudinal LTMLE/SDR/hazard/IPSI/MTP, structural, continuous-time
survival), each filled by `assess(include_refits=True, include_retargets=True, random_state=0)`,
then every entry's retained bytes counted exclusive of the result's own fields (numpy `nbytes`, Python
object sizes, shared objects counted once) and the largest array length compared with n. A separate
point fit at n = 5,000 and 20,000 (`point_inventory.py`) gives the scaling.

| entry | holds rows? | bytes |
| --- | --- | --- |
| `sensitivity.elements` (`SensitivityElements`) | yes: `psi_sigma2`, `psi_nu2`, `psi_max_bias`, `riesz_representer` | 32n + ~0.7 KB per (estimand, `nu2_estimator`, `repeat`) request; 640,743 at 20k, so 32 MB at 1m |
| `sensitivity.derived_risk_ratio` (`ParameterEstimate`) | yes: the influence curve | about 8n per source contrast (known-score, DR-TMLE, OR kinds) |
| `diagnostics.nuisance_models` on ordered C-TMLE | yes: selection-state arrays | n-length arrays (`ctmle_ordered`); may reference fitted state, so W4 measures it |
| `*.run_all`, `validate` | only through the reports above, shared by reference | small otherwise |
| every other entry (support, score equations, corrections, truncation curves, refutations, bounds, contours, E-values, robustness values, marginal bounds, every longitudinal, structural and continuous-survival entry) | no | 0.4 to 40 KB, independent of n |

The per-entry bytes behind the last row come from one n per kind; independence of n for the
longitudinal, structural and survival entries is measured again at two sizes on W1's subset in
stage 0 at scale (8). The design does not depend on it, since every evictable entry is budgeted.
Stage 0 is rerun before implementation with the committed, runnable script (relative paths, the
`deepsize` walker for detection, tuples and `__slots__` included, JSON committed) (8).

So the cache is not an n-row table per diagnostic. Its row-scaling content is three report types,
each a few vectors of n floats per request. It grows without bound only with the number of distinct
requests (estimands, `nu2_estimator`, `repeat`, contrasts), each costing 8n to 32n bytes. Packed
frames (`_CachedFrame`, Python scalars) are all small (largest 39 KB, a sensitivity contour), so the
audit's "typed arrays for large numeric tables" is **assessed, not pursued**: no packed frame scales
with n. Stage 0 at 100k and 1m (section 6) confirms the per-request bytes on the acceptance fixture
and adds an adaptive TMLE result, which `KINDS` does not build. An `EffectCurveResult` never fills its
cache at the baseline (`CurveDiagnostics` does not call `_cached`), so it gets the type for
uniformity only and is recorded as empty (6).

## 2. Mode and claim

**E, equivalent implementation, bitwise.** The default (no budget) files, returns and persists
exactly what the baseline does; nothing is evicted unless the caller sets a budget or asks for an
eviction, and nothing is sized (W6). Every answer served after an eviction is bitwise the answer
served before it. Claims:

- **Primary (retained memory, deterministic):** under a budget, the bytes the cache retains stay at
  or below the budget plus the pinned entries (section 3.3), where the baseline grows by about 32n
  bytes per distinct sensitivity request. The claim covers retained bytes only. Peak RSS is not
  claimed: the transient allocations of computing `elements` dominate it and are unchanged (10).
- **No speed claim.** Bookkeeping overhead is bounded by nonregression limits (section 5).

No fitted analysis changes, so no registered study moves or is regenerated (plan 2.4). Study modules
that import `_assessment_cache.py` change only Python module hashes, which nothing gates.

## 3. Proposed change

### 3.1 Public surface

`result.assessment_cache` becomes `cleverly.assessment.AssessmentCache`, a `dict` subclass, on
every result that has one (`TMLEResult`, `LongitudinalResult`, the structural result,
`ContinuousSurvivalResult`, `ATMLEResult`, `EffectCurveResult`), still `field(default_factory=...,
init=False)`, so `dataclasses.replace` still starts an empty cache with no budget (existing
contract). Readers that iterate, take `set(...)`, compare with `{}`, call `.clear()` or type it as
`Mapping` (`study.py:266`) keep working.

| member | behavior |
| --- | --- |
| `max_bytes` (settable attribute, default `None`) | `None`: no budget, today's behavior. A positive integer: the budget in bytes. The integer check is the shared `utils.memory.check_max_memory_bytes`, which gains a `name=` argument so its `DataError` names `max_bytes`. Setting it evicts at once until the cache fits. Not named `max_memory_bytes` (12): the budget is not a guard, `None` here means no budget (an available-memory default would make which entries survive depend on machine load), and it is outside plan 2.1's facade-level `max_memory_bytes` override, which `architecture-invariants.md` states |
| `nbytes` (property) | the accounted bytes of the retained entries (section 3.4) |
| `pinned_nbytes` (property) | the part of `nbytes` in entries that are never evicted |
| `evict()` | removes every evictable entry, whatever the budget; returns the accounted bytes it freed |
| `info()` | a tuple of `CacheEntry(key, operation, nbytes, evictable)` records, one per entry in dictionary order (a tuple, not a frame, because the cache does not know the result's backend (5)) |
| `clear()`, `del`, `pop`, `popitem` (inherited) | remove what they name, pinned entries included. As at the baseline, a repeated unseeded refit after its entry is removed draws a new seed (14) |
| `copy()`, `__copy__`, `__deepcopy__` | return an `AssessmentCache` with the same entries, evictable set and budget and independent side maps (4) |

Persistence (4): the side state is a set of **evictable** keys, a recency map and a size map. Any
key without an evictable record is pinned by construction, which covers `update`, `setdefault`,
`|=`, direct `cache[key] = value` writes from outside the package, and any unpickling order. The
side maps tolerate stale keys (pruned on read: a size or recency for a key no longer in the dict is
ignored and dropped), so the deleting methods need no override. `__reduce__` returns the class, the
items and a state tuple `(max_bytes, evictable keys)`;
sizes and recency are not persisted (recomputed lazily; recency starts at insertion order). No
`__setitem__` override is needed: filing goes through one module function, `_file(cache, key,
value, evictable)`.

Docs: the "assessment cache" paragraph of `docs/user-guide/results-assessment.md` gains the policy:
what is kept, why there is no default budget and when to set one (many distinct sensitivity
requests on a large fit), what a budget evicts, which entries never are, that `save()` writes only
what survives, and how to clear (13). The assessment-caching invariant in
`docs/architecture-invariants.md` gains the eviction rule and the statement that `max_bytes` is not
a guard. The roadmap's X106 (l) row is updated when the PR lands. Prose check and ledger per
CLAUDE.md.

### 3.2 Budget policy

When the budget is set, and after every evictable filing while one is set, the cache evicts
evictable entries, least recently used first (a hit counts as a use), until `nbytes <= max_bytes`
or no evictable entry is left. An evictable answer larger than the whole budget is returned to the
caller and not retained. Pinned entries are never evicted, so a cache of pinned entries can exceed
the budget; `pinned_nbytes` and `info()` show them, and the docstring says so.

Eviction changes no answer: an evicted entry is recomputed on the next request, which costs its
compute time again. Recency lives in a side map, so dictionary order (which readers iterate) is the
insertion order of the survivors, as today.

### 3.3 Which entries may be evicted

The roadmap contract is that replayed results stay reproducible. An entry may be evicted only if
recomputing it is bitwise the same answer from the result's stored artifacts. Rule, per entry:

1. **Declared determinism decides (1).** Evictable operations are exactly:
   - capability rows (diagnostics and sensitivity, resolved for this result's family) with
     `execution` in {`summarize`, `retarget`} and `deterministic_from_saved`;
   - `validate`, `diagnostics.influence` (no capability row of that name; reads stored estimates)
     and `sensitivity.derived_risk_ratio` (retargets stored nuisances);
   - `diagnostics.run_all` and `sensitivity.run_all`, whose rows are filed as their own entries
     and read back by a recomputed report (a pinned row is never evicted, so it is served as is).

   **Every `execution == "refit"` row is pinned, whatever its seed**: `refute`, `benchmark`,
   `simulated_confounding`, `marginal_bounds`, the longitudinal and continuous-survival
   `truncation_curve`, and any future refit row. A seed fixes only the randomness the package
   routes through it: a nested splitter that `seed_unset` cannot reach (`LassoCV(cv=KFold(shuffle=
   True))` keeps `cv.random_state=None`), a user learner calling `np.random` directly, or thread
   nondeterminism with `n_jobs > 1` can make a seeded refit recompute differently. Stage 0 shows
   every refit entry is small and independent of n while costing a full refit to recompute, so
   pinning loses nothing. It matches `architecture-invariants.md:510-512` (an operation that is not
   deterministic from a saved result says so). Any operation not named above is pinned.
2. **Fresh entropy pins (guard) (2).** A process-wide counter, `utils.random.note_fresh_entropy()`,
   is incremented by every site that can draw operating-system entropy or read the global
   generator, and by `utils.parallel.map_parallel` on entry (work in a worker process cannot mark
   the parent, so entering a parallel section pins). `_cached` snapshots the counter before and
   after `compute`; a change pins the entry (an enclosing `run_all` too). A concurrent thread can
   only over-pin, the safe direction. Once rule 1 pins refits, no evictable row is expected to
   mark; the guard turns a future row that starts drawing into a pinned entry, and the dynamic
   witness W9b makes that loud. Sites, in a committed table in the test module with a reason each:
   every `SeedSequence(<arg>)`, `default_rng(<arg>)`, `RandomState(<arg>)` and
   `check_random_state(<arg>)` under `src/` is classified as "marks when its argument is `None`",
   "argument provably never `None` here", or "state overwritten before use"
   (`survival/engine.py:933`). Known marking sites at the baseline: `utils/random.py:23`,
   `survival/engine.py:615`, `learners/crossfit.py:1411` and `:1348`,
   `longitudinal/estimator.py:9877`, `validation/simulation.py:968`, `inference/bootstrap.py:719`,
   `targeting_curves.py:719`, `inference/multiplier.py:592`. sklearn's own `check_random_state(None)`
   inside learners is outside the package's reach; rule 1's refit pinning is what covers it.
3. **Aliases (7).** `_invoke` files the resolved-argument key evictable only when the primary
   entry for the request is evictable; otherwise pinned. After rule 1, every seed-carrying alias
   belongs to a refit row and is pinned.

### 3.4 Accounting (5)

No back reference to the result: sizes are computed by the cache itself, lazily, the first time
`max_bytes` is set, `nbytes`, `pinned_nbytes`, `info()` or `evict()` is read, and then at each
filing while a budget is set. With no budget and none of those read, nothing is sized (W6). The walk
counts everything reachable from the entry's value: numpy arrays by `nbytes` (a view's base chain
once), `sys.getsizeof` of Python containers and scalars recursively through dataclass fields,
`__dict__` and `__slots__`, pandas by `memory_usage(deep=True)`, Polars by `estimated_size()`. It
stops (counting only the object header) at fitted learners (`sklearn.base.BaseEstimator`), the
package's estimators and data containers (`CausalData`), and any object that has an
`assessment_cache` (a result). An array that a report shares with the fitted result is therefore
counted although eviction does not free it: the accounting over-counts, so a budget evicts early and
never retains more than it says. Shared objects within one entry count once; a report shared by two
entries (a `run_all` item and its own entry) counts in each, a declared over-count of at most 2x on
W1's `ordinary` kind (W4). Exclusion of result-owned arrays by identity was considered and not taken:
it needs the result graph (O(n) for object columns at 1m) and a back reference that pickling a cache
alone would drag along.

### 3.5 What remains expensive

Recomputing an evicted entry repeats its work; the evictable entries are summaries and retargets of
stored artifacts. The walk is linear in the Python objects of an entry (stage 0: at most about 40 KB
of objects per entry); arrays count in constant time. M4 measures the first sizing at 100k and 1m.

### 3.6 Library and native decision

Standard library and NumPy only. `functools.lru_cache` and `cachetools` do not fit: neither
persists, neither sizes values by bytes, and neither can exempt entries. No new dependency.

## 4. Witnesses (fast suite, `tests/unit/test_assessment_cache_budget.py`)

- **W1 recompute is bitwise (nonzero, every family) (9).** For a declared subset of `KINDS` covering
  each family and each row-scaling entry type (`ordinary`, `multi_arm`, `known_score`, `drtmle`,
  `ctmle_ordered`, `ltmle`, `ltmle_hazard`, a structural kind, `continuous_survival`,
  `incremental`) plus an adaptive TMLE fit: fill with the sweep's `assess` call, snapshot every
  entry (pickle bytes of the packed value, with a NaN- and signed-zero-exact array compare),
  `evict()`, rerun the same calls, and compare each recomputed entry bitwise. Counts `compute`
  invocations and asserts every evicted key was recomputed, the evicted set is not empty, and it
  holds every row-scaling entry present. **Mutation control:** an evictable `summarize` operation
  monkeypatched to perturb its answer on the second call makes the comparison fail. The effect-curve
  result's cache stays empty after its diagnostics run (6). Expected cost about 10 to 20 s (stage-0
  build times).
- **W2 unseeded entries survive (3).** An unseeded point fit (`random_state=None`) with a stochastic
  learner: `diagnostics.refute(n_replicates=1)` and `sensitivity.simulated_confounding(...)` with no
  seed; `evict()` and a 1-byte budget leave both entries and their resolved-seed aliases in place,
  and repeated calls return the same objects. Rule 2 alone: a `summarize` operation monkeypatched to
  call `resolve_assessment_seed(result, None)` inside its compute is pinned (and evictable without
  that call). Mutation control: the counter snapshot disabled makes that case evictable and the test
  fail.
- **W3 refit rows are pinned (1).** On a seeded and an unseeded fit of each family with a refit row
  (point, longitudinal, continuous survival), every refit entry survives `evict()` and a 1-byte
  budget. **Mutation control** that also shows the hazard: classify `refute` as evictable on a seeded
  point fit whose outcome learner is `LassoCV(cv=KFold(3, shuffle=True))`, advance the global
  generator between the passes, and the bitwise recompute fails.
- **W4 accounting (5, 10).** `tracemalloc` started before the compute, on an isolated result with no
  `run_all`, every returned report dropped before measuring: for `SensitivityElements`, the derived
  risk ratio and ordered C-TMLE's `nuisance_models` at n = 20,000, the accounted bytes are at least
  the bytes released when the entry is deleted (after `gc.collect()`) and, for the first two (new
  arrays only), at most 1.25 times them; ordered C-TMLE's ratio is recorded and must be at least 1.
  Mutation control: arrays dropped from the walk fail the lower bound. **W4b:** an entry holding a
  view of a result-owned array counts the array (over-count direction, documented), and an entry
  holding the result itself counts only the header (the stop rule); mutation control: the stop rule
  removed makes the second case count the result's arrays and fail. Sharing over-count: `nbytes` at
  most twice the true retained bytes on W1's `ordinary` kind.
- **W5 budget.** After each filing `nbytes - pinned_nbytes <= max_bytes`; eviction is least recently
  used (a hit reorders); an evictable answer above the budget is returned and not retained; setting
  the budget evicts at once; one byte below an entry's size evicts it and its size keeps it; pinned
  entries remain above the budget; iteration order is the survivors' insertion order; `max_bytes`
  rejects `0`, negatives, floats and `True` with a `DataError` naming `max_bytes`.
- **W6 default never sizes or evicts (9).** With no budget, the sizing function is called 0 times
  and no key is removed, asserted inside the existing `test_capability_row_sweep.py`
  parametrization (no second sweep). Baseline-versus-candidate equality of keys and values is M7's
  job.
- **W7 persistence and copies (4).** Plain `pickle`, `cloudpickle`, `save()`/`load()` (joblib),
  `copy.copy`, `copy.deepcopy` and `.copy()` keep entries, the evictable set and the budget, asserted
  explicitly (the graph walker of `test_serialization.py` cannot see them); copies do not share side
  maps; `update`/`setdefault` writes are pinned; after `pop` and `del`, `nbytes` equals the sum over
  survivors; `dataclasses.replace` gives an empty cache with no budget.
- **W8 keys.** The existing `test_assessment_cache_keys.py` plus: two requests differing only in an
  argument, a setting object or a seed key apart; an evicted entry is refiled under the same key.
- **W9 coverage (2, 7).** (a) The site table: a scan of `src/` for the four call patterns fails on a
  site the table does not classify, and on a "marks" site whose function does not call the marker
  (removing one marker fails it). (b) Dynamic: on W1's seeded subset, no evictable row moves the
  counter. (c) Operations are enumerated from the facades (`SENSITIVITY_ROUTES`, the
  `DiagnosticsFacade` public operations, `validate`, `diagnostics.influence`,
  `sensitivity.derived_risk_ratio`, both `run_all`s); every operation is classified, and a scan of
  literal strings passed directly to `_cached` finds none outside that list.

## 5. Measurements and acceptance (harness as part A's)

Harness `evidence/<date>/run.py`, part A's rules: one case per fresh subprocess,
`PYTHONPATH=<arm worktree>/src`, `cleverly.__file__` and HEAD recorded, sentinel (the hash of
`_cached`'s code object, recorded for both arms before any run, must differ and match its arm),
flushed stage markers, parent RSS polling every 20 ms over the process tree, recorded per-pair order
seeds, every attempt kept. Budgets: 600 s per subprocess at 1m, 300 s at 100k; 12 GiB RSS guard.
`tracemalloc` runs are separate from timed runs, start before the fit's assessment calls, and drop
every returned report before reading (10).

Fixture (both arms): a three-level treatment (two contrasts against level 0), four standard-normal
covariates, seed 20261115; `CausalStudy(...).identify(ATE(reference=0))` with the multi-arm route,
`outcome_learner=LinearRegression()`, `treatment_learner=LogisticRegression(max_iter=1000)`,
`cross_fit=False`, `random_state=1`. Workload `W`: `sensitivity.elements(estimand=e,
nu2_estimator=v)` for both contrasts `e` and `v` in {`auto`, `doubly_robust`, `plugin`} (6
row-scaling entries), then `result.assess()` (default battery, no refits, so nothing is pinned),
then the same 6 calls again (hits).

Ladder: 10k, 100k and 1m. 300k is skipped: retained bytes are linear in n by construction and M1
is deterministic, and the overhead cells sit at 100k where 2.2 puts them (11).

| cell | measure | limit, fixed now |
| --- | --- | --- |
| M1 primary, 1m | `tracemalloc` bytes retained by the cache after `W` (released when the cache is deleted, after `gc.collect()`), candidate with `max_bytes = 64 MiB` versus baseline; absolute RSS after `W` and `gc.collect()` reported beside it, labelled absolute | candidate at most 64 MiB (pinned bytes 0 on this battery); baseline expected about 6 x 32 MB = 192 MB; reduction at least 100 MiB. 3 runs per arm to confirm determinism (A4's rule) |
| M2 eviction frees memory, 1m | candidate, no budget: cache `tracemalloc` bytes after `W`, then after `evict()` | the drop is at least 90% of the pre-eviction bytes |
| M3 overhead, no budget, 100k | wall time of `W` (stage `workload`), candidate over baseline | upper 95% bound at most 1.05, 0.05 s floor; 5-pair pilot, n by the 2.2 formula against 1.05 (a pilot ratio near 1 can push n above 30, which is REVISE) |
| M4 overhead, budget that evicts nothing (1 GiB), 100k and 1m | as M3, including the first sizing | as M3 at 100k; at 1m descriptive (3 pairs), with the sizing time reported separately |
| M5 small data, 10k | `W` wall time and incremental stage RSS, no budget | plan 2.2: wall upper bound at most 1.10 (0.05 s floor); RSS ratio at most 1.05 (20 MiB floor) |
| M6 recompute cost, 1m | descriptive: wall time of the second pass of the 6 calls under the 64 MiB budget (misses) versus no budget (hits) | none; reported so users see the price of a budget |
| M7 outputs | every returned report of `W` at every cell, candidate (each budget) versus baseline, by pickle bytes; the cache's keys and their order with no budget | bitwise |

Stage 0 at scale (descriptive, before the pilots): the inventory script on the fixture at 100k and
1m and on an adaptive TMLE fit at 100k, plus W1's subset at two sizes where the builders allow it
(8).

If M1's baseline is far smaller than expected (stage 0 contradicts the 32n per request finding), the
primary claim is REVISE, not re-targeted after the fact.

## 6. Order of work

1. Plans PR with this file and the design review; re-review if needed.
2. Stage 0 rerun with the runnable script; implementation on the candidate branch; witnesses W1 to
   W9 and the targeted existing tests (`test_assessment_cache_keys.py`, `test_serialization.py`,
   `test_post_fit_assessment_battery.py`, `test_capability_row_sweep.py`,
   `test_assessment_contract.py`, the docs tests the docs change touches); `nox -s docs`.
3. Implementation review (Opus medium, independent), remediation.
4. Stage 0 at scale, pilots, acceptance runs (all under 90 minutes, so in this thread), packet
   `rows/X106/L/acceptance.md`.
5. cleverly-tmle PR (roadmap row (l) updated), CI green, admin merge, post-merge rerun of M1 on main.

## 7. Rollback

The change is one module, the filing calls and the marker calls. A regression found after merge
reverts the cache to a plain `dict`; the markers are inert without it.
