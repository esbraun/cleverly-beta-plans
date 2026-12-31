# X373 — Restore native thread counts and pick up late torch imports
Rev 1, 2026-12-30

## 0. Sources read

Library anchors below refer to 810f4aebbc2b856677c9b838e4770b27380f66d1.
Paths starting with learners/, estimators/, utils/, longitudinal/, sensitivity/ or survival/
are relative to src/cleverly/. Probe paths are relative to plans/rows/X373/.

- scope.md and row.md give the earlier symptom and three questions. The old torch figures
  are historical only. See probes/repro.py for the reproduction on this revision.
- CLAUDE.md:25–43,60–86, docs/roadmap.md:228–244,367–383 and
  docs/architecture-invariants.md:10–58,1116–1138 give the independent evidence,
  nuisance, worker and compatibility rules. There is no X373 entry in this roadmap.
- docs/development/contributing.md:152–162, testing-strategy.md:7–22,75–83,140–169
  and method-benchmarking.md:680–698 in that directory give the checks and rerun criteria.
  Apply plans/guide/early-challenge.md, science.md, studies.md:243–378 and step-prompts.md:75–141.
- learners/_threads.py:1–122,145–215,246–417 and learners/torch/_core.py:17–23,85–110,190–229
  give the contracts and present state machines. tests/unit/test_threads_per_fit.py:61–68,102–190
  supplies the real estimator and the count-sensitive regression.
- Installed threadpoolctl 3.8.0, threadpoolctl.py:133–198,260–290,465–485,521–555,581–600,
  888–896,932–951,1092–1132,1181–1191 and distribution METADATA:626–664 explain
  getters, setters, ownership and scope. Only this release was inspected. The minimum
  is 3.1 (pyproject.toml:44). No inference here depends on an unread paper or prior review.
  Torch is absent. Claims about a particular torch build require section 4's check.

## 1. Scope and user impact

Keep S3. The cached controller silently misses a newly loaded pool even in a user's
learner. The first OpenMP pool can look correct throughout. Fix the library, including
restoration on the calling thread, and strengthen the tests. Keep the value, inference,
support policy, warnings and public options. No new statistical refusal.

probes/share.py compares stale and refreshed five-fold TMLE on the same ten frames
(seeds 0–9, n=300, serial), always with a late pool initially at 4.

| setting | normalized prediction shift per thread | changed count | changed output |
| --- | ---: | ---: | ---: |
| ordinary unset default | .04 | 0/10 | 0/10 |
| inherited 1 | .04 | 10/10 | 10/10 |
| explicit 2 | 0 | 10/10 | 0/10 |
| explicit 2 | .04 | 10/10 | 10/10 |

There is no deployment denominator. A warm cache followed by a completed torch load,
a resolved limit different from the late count and a learner using that pool expose
the miss. No new pool means no discovery change. The restoration bug can also affect
a reused worker without torch. A parallel task can receive a limit even with no explicit
estimator setting (utils/parallel.py:179–193,222–261). tests/__init__.py:13–17 sets 1,
so remove that default for the first row. A larger requested count can raise a pool's
count as today. This is a requested setting, subject to the native runtime's own cap.

Seed 0 at 2 today gives ATE .40833727, 95% CI [−1.26897720, 2.08965562].
The correction gives .42256157 [−.50765486, 1.32378756]. Both are supported,
with zero emitted warnings and zero fit warnings. Users choose and validate their
learners. This example deliberately amplifies sensitivity and estimates no typical bias.

## 2. Theory and exact rule

The change acts before prediction. The same design, nuisance arrays, seeds and settings
enter exactly the same estimator. No change to any target, identification assumption,
influence curve, remainder or interval rule, including any existing withholding.
No new regression on an estimated index and no new linear remainder. The witness targets
E[Y(1)−Y(0)] = .5 by subtraction in tests/unit/test_threads_per_fit.py:170–175.
The execution oracle fixes the count, not the sample estimate. Evaluation against .5
would miss a leak. No learner identity enters support.

### Controller lifetime

1. Preserve validation, ContextVar tokens, default inheritance, omitted argument and
   explicit None. A resolved None or missing controller class yields without discovery,
   native writes or a stack entry. Existing outer native limits stay in force.
2. Use the existing nonrecursive locks. _acquire(resolved), refresh_thread_pools()
   and the private _controller() accessor take _CONTROLLER_LOCK then _STATE_LOCK,
   releasing in reverse. They call a lock-assuming helper, never each other.
   _release(entry) needs only _STATE_LOCK. No lock spans user code or yield.
   Remove the unlocked controller handoff altogether.
3. When any limited entry exists, return its pinned controller unconditionally.
   An explicit refresh then only sets a dirty bit. When idle, refresh drops the cache
   and marks dirty. An idle lookup reads sys.modules.get("torch") once, treating None
   or a true getattr(getattr(module, "__spec__", None), "_initializing", False)
   as absent. Never import torch or call a torch method here. Compare by identity,
   retaining the completed object, not its integer id. Rebuild once on missing cache,
   dirty bit or changed identity, including removal. Store the **pre-walk** stamp,
   pool tuple and controller together only after successful construction. An import
   completing during discovery therefore gets another walk next idle entry.
   Keep invalidation on failure. Never walk on exit. A refresh and import coalesce.
4. A pool arriving mid-block stays untouched by the native controller through nested
   or overlapping entries. It joins on the next idle limited entry after completed
   torch import or explicit refresh. Other late loads, including direct dlopen, still
   require refresh. The explicit built-in torch adapter below remains usable immediately.
   No module-table scan, loader hooks, per-fold rescan or test-specific refresh.

### Ownership and writes

5. Cache individual lib_controllers in discovery order, keyed by position, never by
   prefix. Use num_threads and set_num_threads directly. Capture **all** counts before
   any setter, including when two handles alias the same runtime. Use _claimed() around
   every native transaction, including rollback and release. Preserve the pre-3.8 fallback.
   Thread-local means one root per calling thread. Shared means one process root.
6. For threadpoolctl 3.8.0 use local for libgomp/libomp/libiomp OpenMP, MKL's local
   setter and OpenBLAS with OpenMP on Linux/macOS. Use shared for vcomp on this Windows
   runtime and pthreads OpenBLAS. For other versions, ambiguous providers, Windows
   OpenBLAS with OpenMP and the explicit torch setter use the following scope check.
   Cache scope per handle for the controller generation, or per torch object for the
   explicit adapter. Never use info(debugging_info=True) in production. It writes a
   trial value and may return unknown.
7. For unresolved scope keep both roots. If current equals requested, skip this setter
   and leave scope unresolved. On the first actual differing write, use one temporary
   read-only observer thread for two reads of this same handle, before and after the
   caller's real write, with the transition lock held. Use the same worker and join it
   on every path (probes/scope_check.py). It calls only the getter. Re-read on the
   caller. If the caller changed and the observer stayed fixed, mark local. If both
   moved from the same old value to the same new value, mark shared. If both stayed
   fixed, leave unresolved and do not restore a value this handle never changed.
   Other observations mean interference. Roll back and raise RuntimeError("Native
   thread limit scope changed during application"). Never manufacture an extra count.
   Check the live value immediately before observing an ambiguous alias. Skip unchanged
   unresolved handles on exit. On a later successful classification use the saved roots.
8. Each entry has identity equality, requested integer and owner thread identity.
   Under both locks choose the generation, prepare the entry and snapshots, save
   first-process and first-on-this-thread roots independently, and apply every known
   handle on every entry, even at equal counts. Publish the entry before unlocking.
   Keep the snapshots independent of the lifetime of the first entry.
9. On same-thread exit remove exactly that identity. For each local handle write the
   newest remaining limit for this owner, else that owner's original count. For shared
   handles write the newest remaining limit anywhere, else the process original.
   Drop local roots at that owner's last exit and process roots at global empty.
   Work even for non-LIFO exits in separate contexts on the same thread. Shared pools
   cannot hold different simultaneous settings. Latest active wins there only.
10. For learners/torch/_core.py:199–229 retain the direct torch API exclusively for
    the built-in wrapper. Replace its one saved integer and counter with the same
    ownership algorithm on a separate stack for that object under _STATE_LOCK.
    No reentry into the native controller. For a resolved integer, nest this adapter
    inside an omitted-argument thread_limit() block so even a standalone wrapper pins native
    membership. Exit the adapter first. Track a changed bit per resolved scope until its last exit. Skip torch sets when already at
    target, including restoration. If no torch setter changed the count in this
    group, do no torch restoration. The enclosing native transaction owns any
    already-limited aliases. Never let the observer enter the wrapper. None bypasses
    both. Clear adapter state on child reset. No change to seeds or training.
11. Use finally for release and outer token reset, including failed entry. Never write
    a handle without a readable original integer. Leave unreadable handles untouched
    and continue with controllable ones. Getter exceptions abort before writes.
    For any BaseException during apply or publication, restore the entire pre-entry
    vector of writable handles, including the throwing setter, undo provisional state,
    and rethrow. Precompute exit targets before removing entries. Attempt every
    restoration even after failure, retry failed writes once after the pass, clean
    bookkeeping in finally and propagate the first error with context. Preserve a
    body exception by chaining. Never silently report success on a broken restore.
    No algorithm can force a permanently failing native setter to restore. The proof
    assumes reversible functioning setters, stable scope, no external competing
    writes and enter/exit on the same OS thread.
12. Keep fork lock order and reverse unlock. In child clear both stacks, roots,
    scopes, stamp, cache and dirty state while locked. An inherited entry absent
    from its stack exits without writing. As today, inherited applied counts are the
    child's baseline. Parent untouched. Spawn starts empty.

Proof by induction on serialized transitions. Before a first write the appropriate
root equals the pre-block value. Later entries cannot replace it. Unresolved equal
writes change nothing. A changed setter identifies its scope by whether a different
thread observed that same change. Entry sets the newest limit. Deletion selects the
last surviving request in exactly that scope, or the untouched root, regardless of
deletion order. Rollback restores the state before entry. No writer can target a
newly discovered handle with an older root. Thus every departing thread gets its
own local counts and the last exit restores the shared counts.

## 2a. Early challenge

**1. Can it work?** Yes. Before planning the implementation, probes/oracle.py ran
the seeded fit four ways. Stale saw (2,4) during fit and predict. For the independent
oracle force only the regression's count input to 2 while keeping that stale controller,
five folds, targeting, bounds and inference. Required ATE gain +.01422430 and variance
change .65301972 → .19312791. Automatic and explicitly refreshed paths saw (2,2)
and matched the oracle bit for bit on ATE, variance, both limits and the full influence
curve. Both pools returned to (6,4). Equality with refresh alone would miss the
user-visible change. Keep full inference, the first preference.

**2. Routes.** Search src/cleverly for thread_limit calls, carried_threads, both
carries decorators, refresh_thread_pools and fit_threads(torch). The following groups
cover the call sites. Re-run the search when building. Tests named below include
new cases specified in section 4.

| route and source | disposition and test |
| --- | --- |
| learners/_fitting.py:826,860–883,939 and pooled_hazard.py:764 | covered, fit and every prediction spy |
| estimators/tmle.py:3051,3253,4463,4544,4607,6338,6427,8786 | covered, folds, repeats, planned fits, jackknife and refits via decorator sweep plus seeded tests |
| estimators/dose_response.py:1744, mediation.py:1221,1614–1667, ep.py:1841, atmle.py:665, atmle_result.py:1180,1333 | covered, ordered modules, EP, mediation, trial and fixed inner 1 tests |
| longitudinal/estimator.py:8400,8526,9289,11779,12331,12371,12392,14499, blip.py:1237,1950,2123, structural.py:2238,2946,3133, policy_variance.py:394 | covered, decorator sweep and direct no-argument entry tests |
| survival/engine.py:1036,1140,1192–1244,1419,2049, longitudinal.py:868,1035,1061, _chunked.py:136 | covered, continuous jobs, bootstrap, chunk share |
| utils/parallel.py:179,261 and learners/torch/transformer.py:972,1391,1513 | covered, loky, shared memory, direct torch stub and optional torch tier |
| sensitivity/marginal.py:990, omitted_variable.py:1313,4974, _outcome_moments.py:42 | covered, direct inherited and carries_result_threads tests |
| estimators/serialize.py:322,347 and base.py:1256–1278 | storage and pure contrasts untouched, loaded refit covered |

probes/attack.py got zero ATE difference from the count oracle with 60 zero weights
(.56443944), 100 clusters of three (.21248120), two repeats (.31902336), constant
Y=2 (−.14014564) and tenfold Y and bounds (4.22561571, leave shift in normalized
units). The artificial learner need not predict a constant correctly. Round trip
.42256157, doubled contrast .84512314, seed-1 refit .63867895. A single three-fold
split is refused at learners/crossfit.py:1680 outside the test exemption
(tests/few-fold-modules.txt:309). Invalid 0, −1, True and 1.2 refused unchanged.
Empty cells, all-zero mass, failed convergence and one-class training keep existing
decisions. Test early return and exceptions inside and before a block for these paths.
No change to units, masks or statistical handling.

**3. Three hardest inputs.**

- Old controller A lacks pool 4. Capture A, refresh to B, enter A at 2 then B at 3,
  exit B then A. Main leaves 2. probes/race.py forces a competing refresh between
  selection and publication. It cannot replace A. Both workers return to (6,4).
  Mid-fit import and refresh in probes/attack.py give late counts 4 → 4 nested →
  1 next idle → 4 after. A partial import becoming ready also passes.
- Two workers start at 7 and 9, shared 12, request 2 and 3. First exits throwing.
  Main leaves locals (3,7). Candidate gives (7,9), shared stays 3 then returns to 12.
  Opposite order leaves shared 2 then 12. A nested setter throwing after writing
  3 restores 2, then (6,12,4) after outer exit.
  probes/fit_overlap.py also ran two actual TMLE fits. The first nested a fit at 1
  inside 2 or raised in its learner. The other held 3 and returned .41059107 both
  times. Their two local pools returned to (7,9) and (8,10) in both runs.
- probes/scope_check.py, built-in adapter with two threads starting at 8 and
  requests 2,3. A local stub leaves (2,8) on main and (8,8) with separate roots.
  Shared stub gives (3,8) in exit order on both. probes/native.py confirmed Windows
  vcomp and two OpenBLAS pools are shared here, all three back at 1 after overlap.
  Assuming every OpenMP setter is local would leak on this machine.

**4. Stop.** No ship if any controllable count leaks, the oracle differs, a warmed
fit regresses reproducibly, or the real build misses a pool that explicit refresh
reaches. If refresh itself cannot control that backend, record it separately and
return for scope review before claiming coverage. Stop for owner decision after
two failed rules or any ordinary loss of value, interval or support.

## 3. Code

- learners/_threads.py:185–215,246–316,319–417. Add sys, generation metadata,
  per-owner roots and shared transition helpers. Change private acquire and release
  signatures as above. Keep _controller() for locked inspection and _ROOT empty
  sentinel None. Preserve _claimed, check_threads_per_fit and decorators at 420–515.
- learners/torch/_core.py:57,190–229. Delegate to the explicit adapter in _threads,
  passing the already imported module. Remove the separate lock and counter.
  Use thread_limit() with omitted argument for the native envelope to avoid a new
  ContextVar token. No change to public interfaces or dependencies.
- probes/prototype.py exercises the controller algorithm on the measured backends.
  probes/scope_check.py isolates scope discovery and adapter ownership. They are
  experiments, not production code. Integrate the two, including rollback, fork,
  unreadable handles and alias rules in section 2. These combined paths still need tests.

## 4. Tests and timing

Work from the workspace root with the named interpreter. No installation.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
foreach ($name in 'OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS') { Set-Item env:$name 1 }
$python=Resolve-Path env/Scripts/python.exe
foreach ($name in 'repro','share','oracle','attack','fit_overlap','race','scope_check','native','timing','studies','replay') {
    & $python "plans/rows/X373/probes/$name.py"
    if ($LASTEXITCODE) { throw $name }
}
~~~

These are base-revision experiments. Port their assertions to library tests before
changing signatures. The old probes/n373b.py needs torch and the three-fold exemption.

- tests/unit/test_thread_limit.py:54–103,152–221,223–409. Put stand-ins here, outside
  the OpenMP skip in test_threads_per_fit.py:93–96. Fake controllers expose
  lib_controllers, including an empty tuple for construction spies. Replace the
  limiter call recorder at 280–309 with observed local/shared writes and root values.
  Preserve one build under contention. Check identical prefixes, distinct counts,
  aliases, partial initialization, same-size sys.modules replacement, no torch import,
  repeated refresh, missing dependency, child reset and parent unlock. Isolate the
  simulated fork test at 370–383 with fake pools so it cannot leak into pytest.
- Force both overlap orders with events, timeouts and propagated failures. Inspect
  each worker before reuse. Include two simultaneous seeded fits and nested refit,
  same-limit nesting, differing limits, interleaved contexts, validation and learner
  exceptions, failed construction, partial apply, one-shot restore failure, and
  restoration of tokens and OpenBLAS ownership. Assert retained controller identity
  while active and one subsequent rebuild. Mutate away locking, local roots and
  readiness separately. Each must fail its witness. Test the explicit adapter with
  shared, local and native-alias stubs, including mid-fit import and failed entry.
- tests/unit/test_threads_per_fit.py:61–68,102–138,249–351,373–472,589–739.
  At every limited spy reading assert each OpenMP handle by filepath against the
  resolved count before returning a scalar. With no limit compare each against its
  own baseline where restoration is tested. Never require unrelated defaults equal.
  Include every controllable BLAS handle in snapshot tests. Retain the stale negative
  control by freezing membership only in that arm. Use five folds outside pytest.
  Assert the seed-0 change exceeds .01 and compare oracle arrays at rtol 1e−10,
  atol 1e−12. Check support, interval, warnings, saved copy, contrast and refit.
  Add a direct carries_result_threads test with a saved estimator's count.

Reviewer with CPU torch, in fresh processes on base and build after the setup above,
using a full checkout for any missing fixtures. Run the two modules in the given
order in one worker. A green ordered run alone cannot prove the late pool changed.

~~~powershell
& $python plans/rows/X373/probes/real.py
Push-Location tmle
& $python -m pytest -q -n 0 tests/unit/test_dose_response_study.py tests/unit/test_threads_per_fit.py
& $python -m pytest -q -n 0 tests/unit/test_thread_limit.py tests/unit/test_recorded_before.py
$env:CLEVERLY_REQUIRE_TORCH='1'
& $python -m pytest -q -n 0 -m torch tests/unit/test_torch_core.py tests/unit/test_torch_joint_learner.py
Pop-Location
~~~

Only a real build establishes discovery of its DLLs, actual intra-op response,
aliasing and cross-thread restoration. real.py sets an initial 4, fits at 1 and
checks all pools, then refreshes explicitly. The base assertion can fail by design.
Add the same two-worker exit test to the optional tier, reading torch and all native
counts on each worker after exit. Do not require two OpenMP libraries everywhere.

**Cost.** probes/timing.py, one numerical thread, installed native pools, 7 batches
of 100,000 warm selections, .111 µs idle. probes/native.py measured .173 µs idle
and .045 µs nested, hence about **1.53 µs of checks per five-fold fit** (1+30).
A new walk cost 2.40 ms once. Full warm block 22.01 → 20.87 µs. Alternating ABBA,
10 batches of three fits per version, median 48.69 → 47.58 ms. No detectable
slowdown here. probes/replay.py measured an isolated ambiguous adapter's first
change at .603 ms and subsequent blocks at 2.23 → 4.33 µs excluding the native
envelope. Measure integrated costs again on build, including torch and repeated
tiny predictions. Require zero warm walks or new observer threads for resolved
scopes. Repeat ABBA in three fresh processes sequentially. Investigate any median
increase and block a repeatable slowdown (paired 95% bootstrap lower bound above
zero across batches, seed 373, 10,000 resamples). Keep timing out of CI assertions.

## 5. Studies

probes/studies.py used tests/studies/evidence/registry.py:121–134,594–615,
loaded both runner modules per record, checked tracked manifests and study sources
and scanned 4,258 summary, 421,070 property, 999 equivalence and 4,258 performance
rows. probes/inventory.tsv is the per-study classification key. For each directory
the unfitted cells are **all** records 1 through the indicated count in each named
CSV, header excluded, including all gates and floors. No study cells were refitted.
No absent large file was needed. Additional raw draw records were not examined.

- Unaffected in the declared count replay, 250. All 249 clear rows plus cde-tmle
  whose sole match is the registry import itself (tests/canonical/tmle_cde/manifest.json:92–102,
  tests/studies/evidence/registry.py:832). No declared count-sensitive user adapter.
- Stands, deep-ltmle-stack. Six summary and 66 property records, reporting,
  tests/canonical/deep_ltmle_stack/manifest.json:182–222, tests/studies/deep_ltmle_stack.py:312–325,401–441.
  probes/replay.py weights the two dependency profiles by committed rows. With
  harness limit 1, **one** study can move outside the adapter (4 → 1 on the late
  pool), **zero** change the simulated learner count (1 → 1 inside). Its positive
  control omits the wrapper and moves 4 → 1. This is a count screen, not evidence
  of numerical equality across historical runs. No trace records their import order.
  Keep the earlier red readings at tests/studies/evidence/red_cells.py:1180–1198.
  No changed target, learner setting or demonstrated reason to invalidate a verdict.
  Extend the existing ledger row at tests/canonical/recorded-before.md:224 and its
  linked note, retaining X337 and the verified manifest digest. Record potential
  runtime and rounding changes and the count screen's limits.
- No fix or invalidation reruns, no new claim, label, comparator, calibration,
  power or study design. No replication sizing or shards. The timed screen cost
  50.45 CPU seconds (.0140 CPU-h), one process. Regeneration budget 0 CPU-h.
  If a check turns red, diagnose paired causes first. Never relax a gate, change a
  law or add draws to pass. Reopen classification on actual invalidation.

## 6. Plots and assessment

No added result class, fitted method, engine, estimand, target family, support key,
option, KINDS entry, matrix entry or exemption. All public plots, refutations,
validations and sensitivity operations retain their contracts. Stored arrays and
schema contain no native state. A fresh fit inside an operation follows section 2
and can change its input predictions. No existing result is recomputed on read.

## 7. Docs

Update learners/_threads.py:37–122,218–227,246–274,377–399, learners/torch/_core.py:17–23,199–212,
docs/user-guide/run-time-and-memory.md:190–213,257–263 and docs/architecture-invariants.md:1116–1128.
Describe idle discovery, manual refresh, overlap by scope, the mid-fit boundary,
learner-owned threads and reproducibility limits. Point to learner validation.
Extend docs/technical-reference/method-evidence/deep-ltmle-stack.md:3–8 as in section 5.
No roadmap deletion. Run docs impact and check links and prose.

## 8. Order and dependencies

Independent challenge before implementation. No sibling dependency. Start with failing
tests, then atomic discovery, restoration and adapter, then route and timing checks,
real torch, ledger and docs. Use the targeted checks in this lean checkout, full suite
in CI, plus static tier, Ruff, mypy and docs gates per section 0. Independent finished
review before handoff. Return a changed rule for another challenge.

## 9. Open questions

- Auto-discover every late backend? No. Only completed torch imports have an automatic
  trigger here. Preserve explicit refresh for the rest.
- Rebuild inside a fit? No. A consistent snapshot takes precedence until idle.
- Ship without the real-wheel check? No. Use section 4 to verify the platform claim.
  Torch was absent. Nothing was installed.
