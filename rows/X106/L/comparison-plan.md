# X106 part L comparison plan: assessment cache budget

Rev 4.1, 2026-11-18 (cloud thread "Budget the assessment cache"). Rev 4.1 makes the text fixes of
round 4 (READY; findings 30 to 33, no further round). Rev 4 adopts every finding of
round 3 of the design review (REVISE: 22 to 29); rev 3 adopted every finding of
round 2 of the [design review](design-review.md) (REVISE: findings 15 to 21, and the open parts of 2
and 4); rev 2 adopted every finding of round 1 (REVISE: 5 majors, 7 minors, 2 nits). Finding numbers
are cited where each change lands. Earlier revisions are in git history. Plan: `rows/X106/plan.md` rev 3,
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
| `diagnostics.nuisance_models` on isotonic LTMLE | yes: one n-length array (`ltmle_isotonic`, 62 KB at n = 600 in the rev 3 rerun) | about 8n to 16n |
| `diagnostics.truncation_curve` on continuous-time survival | grows with the event-time grid (184 KB at n = 300, largest element count 0.42n) | a refit row, so pinned (3.3); at scale its frame can grow with distinct event times, which part C owns; recorded, not budgeted |
| `*.run_all`, `validate` | only through the reports above, shared by reference | small otherwise |
| every other entry (support, score equations, corrections, truncation curves, refutations, bounds, contours, E-values, robustness values, marginal bounds, every longitudinal, structural and continuous-survival entry) | no | 0.4 to 40 KB, independent of n |

The per-entry bytes behind the last row come from one n per kind; independence of n for the
longitudinal, structural and survival entries is measured again at two sizes on W1's subset in
stage 0 at scale (8). The design does not depend on it, since every evictable entry is budgeted.
Stage 0 was rerun for rev 3 with the committed, runnable script (`sweep_inventory.json`, all 116 kinds, no errors) (relative paths, the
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
| `max_bytes` (settable attribute, default `None`) | `None`: no budget, today's behavior. A positive integer: the budget in bytes. The integer check is the shared `utils.memory.check_max_memory_bytes`, which gains a `name=` argument so its `DataError` names `max_bytes`, and whose docstring then says the caller decides what `None` means (21). Setting it evicts at once until the cache fits. Not named `max_memory_bytes` (12): the budget is not a guard, `None` here means no budget (an available-memory default would make which entries survive depend on machine load), and it is outside plan 2.1's facade-level `max_memory_bytes` override, which `architecture-invariants.md` states |
| `nbytes` (property) | the accounted bytes of the retained entries (section 3.4) |
| `pinned_nbytes` (property) | the part of `nbytes` in entries that are never evicted |
| `evict()` | removes every evictable entry, whatever the budget; returns the accounted bytes it freed |
| `info()` | a tuple of `CacheEntry(key, operation, nbytes, evictable)` records, one per entry in dictionary order (a tuple, not a frame, because the cache does not know the result's backend (5)) |
| `clear()`, `del`, `pop`, `popitem` (inherited) | remove what they name, pinned entries included. As at the baseline, a repeated unseeded refit after its entry is removed draws a new seed (14) |
| `copy()`, `__copy__`, `__deepcopy__` | return an `AssessmentCache` with the same entries, evictable set and budget and independent side maps (4) |

Persistence (4, 18, 24): the side state is a map from each **evictable** key to the value itself
(a reference, not its `id`, so a reused address cannot pass for it) it was filed with, a recency map and a size map. An entry is evictable only while the stored value
is still the object recorded for it, so any other write (`update`, `setdefault`, `|=`, a direct
`cache[key] = value` from outside the package, or re-filing a removed key) leaves it pinned by
construction; no `__setitem__` override is used. The side maps tolerate stale keys (pruned on read),
and `__delitem__`, `pop`, `popitem` and `clear` are overridden to drop the key's records (24). `__reduce__` returns `(cls, (), state, None, items)` with an explicit `__setstate__`
taking `(max_bytes, evictable keys)`. Pickle applies the items before the state, so
`__setstate__` binds each evictable key to its restored value at once; `__copy__` and
`__deepcopy__` never reach `__setstate__` and copy the records directly with independent side
maps (30). A value overwritten from outside the package stays referenced by the stale record,
uncounted, until the next read prunes it; that is bounded by one value per overwritten key.
Sizes and recency are not persisted (recency starts at insertion order). Filing goes through one
module function, `_file(cache, key, value, evictable)`. W7 checks pickle, cloudpickle, joblib and both copies, and a pickled cache whose key is
overwritten before any read is pinned there (30).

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
recomputing it is bitwise the same answer from the result's stored artifacts. An entry is
evictable when both rules allow it.

1. **The request's resolved row is a deterministic summary or retarget (1, 15, 23).** Every
   `_cached` call site, `_invoke` and the direct ones (`support`, `nuisance_models`,
   `score_equations`, `corrections`, `influence`, `truncation_curve`, `validate`, both `run_all`s),
   is classified the same way: the rule re-resolves the row with
   `facade._capability_for_arguments(name, kwargs)` from the call's own keyword arguments. The row is the
   one the request resolves to, `facade._capability_for_arguments(operation, effective)` followed by
   the facade's request gate, not the bare row: `evalue` is rebuilt per estimand and its
   `response_sd` branch is a refit (`assessment.py:5409-5433`). Evictable requests:
   - rows with `execution` in {`summarize`, `retarget`} and `deterministic_from_saved`, except the
     requests the cache treats as refits (22): `omitted_confounding`, `robustness_value` and
     `contour` with `assume_consistent_mechanism=True`, which on a selecting C-TMLE fit refit the
     treatment learner (`omitted_variable.py:1132-1170, 1286-1291`). The classification lives in
     the cache's rule only. Their capability rows stay as they are, so no combined report
     changes (an argument-carrying `assess` request would otherwise move behind the
     `include_refits` cost gate). Rule 2 also pins these requests, because `_full_mechanism`
     reaches `fit_learner`. The row's under-declared cost is a roadmap note for the row's owner,
     not part of L;
   - `validate` and `diagnostics.influence` (stored estimates and reports only);
   - `sensitivity.derived_risk_ratio`, except on a guarded DR-TMLE fit
     (`refits_reduced_regressions`, the retarget refits the reduced regressions,
     `drtmle.py:1058-1100, 1219`) and on AdaptiveIPTW (`iptw.py:1507-1510`), where it is pinned;
   - `diagnostics.run_all` and `sensitivity.run_all`, whose rows are filed as their own entries and
     read back by a recomputed report (a pinned row is never evicted, so it is served as is).

   **Every request that resolves to `execution == "refit"` is pinned, whatever its seed**:
   `refute`, `benchmark`, `simulated_confounding`, `marginal_bounds`, the refitting `evalue`, the
   longitudinal and continuous-survival `truncation_curve`, the guarded DR-TMLE point curve (declared `refit` at the baseline,
   `assessment.py:1146-1169`), and any future refit row. A seed fixes only the
   randomness the package routes through it: a nested splitter that `seed_unset` cannot reach
   (`LassoCV(cv=KFold(shuffle=True))` keeps `cv.random_state=None`), a user learner calling
   `np.random` directly, or thread nondeterminism with `n_jobs > 1` can make a seeded refit
   recompute differently. Stage 0 shows every refit entry is small and independent of n while
   costing a full refit to recompute, so pinning loses nothing. It matches
   `architecture-invariants.md:510-512`. Any operation not named above is pinned.
2. **Nothing nondeterministic ran in the entry's own compute (guard) (2, 16).** Three markers note
   work whose recomputation the package cannot promise to repeat: `note_fresh_entropy()` at each
   site that draws operating-system entropy, `note_learner_fit()` in `learners/_fitting.fit_learner`
   (the package's choke point for nuisance-learner fits), and `map_parallel` on entry, serial
   (`n_jobs=1`) calls included (work in a worker process cannot mark the parent). Marks are
   credited to the **innermost** enclosing `_cached` compute: `_cached` pushes a frame on a
   context-variable stack, a marker increments the top frame, and a nested `_cached` call has its own
   frame. So a refit row inside `assess(include_refits=True)` pins itself and not the enclosing
   `run_all`, whose recomputation reads the pinned row back; a pinned `run_all` would hold the
   `elements` reports by reference forever. A marker reached in a thread that did not inherit the
   context marks nothing; the `map_parallel` entry mark covers the threads it starts. Rule 1 is the
   guarantee for learners fitted outside `fit_learner` (survival engine, Cox library, the
   simulated-confounding models, user learners' own randomness), all of which sit in refit rows.
   Once rule 1 holds, no evictable request is expected to mark; the guard turns a future row that
   starts fitting or drawing into a pinned entry, and the dynamic witness W9b makes that loud.
   Production markers sit at the sites that can draw entropy from an argument of `None`:
   `utils/random.py:23`, `survival/engine.py:615`, `learners/crossfit.py:1411`,
   `longitudinal/estimator.py:9877`, `validation/simulation.py:968`, `inference/bootstrap.py:719`,
   `targeting_curves.py:719` and `inference/multiplier.py:592` (when their argument is `None`).
   `learners/crossfit.py:1348` (seed validated as an integer), `estimators/ep.py:1382` (list seed)
   and `estimators/atmle.py:1905` (seed resolved by its only caller, `atmle_result.py:844-845`) can
   never draw entropy and are classified safe (25). Every other match of
   `SeedSequence(`, `default_rng(`, `RandomState(` and `check_random_state(` under `src/` is
   classified in a committed table in the test module with a reason: argument provably never `None`
   there, state overwritten before use (`survival/engine.py:933`), dataset generators that no
   assessment calls, or docstring examples.
3. **Aliases (7, 23).** Each `_cached` call classifies its own filing (an explicit `evictable=`
   from callers that know, such as the derived ratio, otherwise the rule). `_invoke` files the
   resolved-argument key pinned only when the primary entry is retained and pinned; when the
   budget did not retain the primary answer, the alias is filed evictable and the budget drops
   it too, so an alias never keeps a report the budget refused. Every seed-carrying alias belongs to a refit
   row and is pinned.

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
W1's `ordinary` kind (W4). A stop object owned only by an evictable report would be under-counted;
a test-only check (W4c, `test_every_stop_object_of_an_answer_belongs_to_the_fit`) asserts that every stop object met while sizing W1's evictable entries is
also reachable from the result (19). Exclusion of result-owned arrays by identity was considered and not taken:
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

- **W1 recompute is bitwise (nonzero, every family) (9, 28, 33).** Every `tracemalloc` read drops
  the returned reports first. For a declared subset of `KINDS` covering
  each family and each row-scaling entry type (`ordinary`, `multi_arm`, `known_score`, `drtmle`,
  `ctmle_ordered`, `ltmle`, `ltmle_hazard`, a structural kind, `continuous_survival`,
  `incremental`) plus an adaptive TMLE fit: fill with the sweep's `assess` call, snapshot every
  entry (pickle bytes of the packed value, with a NaN- and signed-zero-exact array compare),
  `evict()`, rerun the same calls, and compare each recomputed entry bitwise. Counts `compute`
  invocations and asserts every evicted key was recomputed, the evicted set is not empty, and it
  holds every row-scaling entry present that rule 1 allows (the derived ratio is pinned on the guarded `drtmle` kind; W9g names the fixtures for both
outcomes) (20). Both `run_all` entries are evicted after the refitting fill and the
`elements` bytes are released (`tracemalloc`), which fails if marks were credited to the enclosing
compute (mutation control: credit marks to every open frame) (16). **Mutation control:** an evictable `summarize` operation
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
- **W3 refit rows are pinned (1, 15, 17).** On a seeded and an unseeded fit of each family with a
  refit row (point, longitudinal, continuous survival), every refit entry survives `evict()` and a
  1-byte budget; so do the consistent-mechanism bound on a selecting C-TMLE fit, the refitting
  `evalue` and the derived ratio on guarded DR-TMLE and AdaptiveIPTW. **Mutation control** that also
  shows the hazard: with both rule 1 and the rule-2 markers disabled, classify `refute` as evictable
  on a seeded point fit whose outcome learner is `LassoCV(cv=KFold(3, shuffle=True))`, advance the
  global generator between the passes, and the bitwise recompute fails.
- **W4 accounting (5, 10).** `tracemalloc` started before the compute, on an isolated result with no
  `run_all`, every returned report dropped before measuring: for `SensitivityElements`, the derived
  risk ratio and ordered C-TMLE's `nuisance_models` at n = 20,000, the accounted bytes are at least
  the bytes released when the entry is deleted (after `gc.collect()`) and, for the first two (new
  arrays only), at most 1.25 times them; ordered C-TMLE's ratio is recorded and must be at least 1.
  Mutation control: arrays dropped from the walk fail the lower bound. **W4b:** an entry holding a
  view of a result-owned array counts the array (over-count direction, documented), and an entry
  holding the result itself counts only the header (the stop rule); mutation control: the stop rule
  removed makes the second case count the result's arrays and fail. Sharing over-count: `nbytes` at
  most twice the true retained bytes on W1's `ordinary` kind. **W4c (27, 33):** every stop object met
  while sizing W1's evictable entries is reachable from the result; mutation control: an answer
  given a freshly fitted learner of its own fails it.
- **W5 budget (23, 33).** A budget that drops a primary answer drops its resolved-seed alias too
  (or files it evictable when the primary was not retained). After each filing `nbytes - pinned_nbytes <= max_bytes`; eviction is least recently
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
  maps; `update`/`setdefault` writes, and a removed evictable key written again, are pinned; after `pop` and `del`, `nbytes` equals the sum over
  survivors; `dataclasses.replace` gives an empty cache with no budget.
- **W8 keys.** The existing `test_assessment_cache_keys.py` plus: two requests differing only in an
  argument, a setting object or a seed key apart; an evicted entry is refiled under the same key.
- **W9 coverage (2, 7, 26, 28).** (d) Every direct `.fit(` call under `src/` outside
  `fit_learner` is classified per file with a count (reached at fit time or from a refit row), so a
  new bypassing fit changes a count and must be classified (26). (e) The marks frame is pushed and restored in a
  `try`/`finally` (`recording_marks`), so it is exception-safe (28): a `run_all` member that raises leaves no frame behind and later filings are
  classified correctly. (f) W9b also runs inside the existing `test_capability_row_sweep.py`
  parametrization, so it covers every `KINDS` kind at no extra fit cost (29). (c) also lists each
  direct `_cached` call site and fails on an unclassified one (23, 33). (g) Derived-ratio
  fixtures: the `known_score`, `or`, `drtmle` and `drtmle_companion` kinds, which between them
  give both outcomes (evictable where the retarget fits nothing, pinned on the guarded DR-TMLE
  reduction), asserted to cover both (29). (h) An argument-carrying `assess` request (consistent-mechanism
  bound on a selecting C-TMLE fit, no `include_refits`) still runs the bound rather than deferring
  it, as at the baseline, and its report is byte-identical to the same request against a plain `dict`
  cache (the baseline's filing) (22, 31). (i) A scan for `threading.Thread`,
  `ThreadPoolExecutor` and `ProcessPoolExecutor` under `src/` finds none outside `map_parallel`
  (29). Parts (a) to (c): (a) The site table: a scan of `src/` for the four call patterns fails on a
  site the table does not classify, and on a "marks" site whose function does not call the marker
  (removing one marker fails it). (b) Dynamic: on W1's seeded subset, no request that rule 1 allows
  marks in its own frame (no entropy, no `fit_learner`, no `map_parallel`), and the requests rule 1
  pins for fitting (finding 15's list) do mark, so the markers are seen to work (20). (c) Operations are enumerated from the facades (`SENSITIVITY_ROUTES`, the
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
