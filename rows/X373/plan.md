# X373 — Native thread limits and late torch imports
Rev 2, 2027-01-01, with the second reading's change to rule 6 · S3 · library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b

## 1. Decision and evidence

Keep the API, validation, environment, task budgets, seeds, warnings and full inference.
Read scope.md, evidence.md, independent-plan-review.md and independent-plan-review-check.md.
Library module paths below start at src/cleverly. Real torch observations are the
review's Linux CPU 2.16.0 measurements. Recheck on the target wheel before shipping.

A cached controller misses late pools. In probes/share.py the ordinary unset serial
case moved 0/10 times, inherited 1 moved 10/10, explicit 2 changed counts 10/10
but outputs only with the sensitive learner. No prevalence estimate. A job may
supply a budget even without an explicit limit. Overlap can leak counts without torch.
The review also found that one serial built-in fit left MKL and future threads at 1
after an explicit 4. Refresh alone missed all five threaded oracle fits.

Only execution changes. Keep target, identification, nuisance interfaces, folds,
influence curve, remainder, intervals, withholding and stored schema. Predictions
and downstream numbers can move. Under guide/cautions.md this creates no caution
or reason code. Existing fit-specific checks still apply. Leave today's labels,
floors and warnings alone through X413. No label work or new study trigger.

## 2. Transitions in learners/_threads.py

1. Retain ContextVar handling including explicit None and omitted inheritance.
   Resolve before discovery. None or absent threadpoolctl yields without a transaction.
   Reset tokens in outer finally. Use identity entries with current_thread() object,
   integer, participating torch object or None. Enter and leave on the same thread
   and in the originating context. No lock spans yield.
2. Take _CONTROLLER_LOCK then _STATE_LOCK on acquire, release, _controller(),
   refresh and before fork. Unlock in reverse. Use lock-assuming internals.
   Replace controller handoff by _acquire(resolved) and _release(entry).
   Select, snapshot, apply and publish within one critical section. Never call
   the locking accessor from it. Keep _ROOT None at idle.
3. Pin controller and ordered lib_controllers tuple until global empty. Refresh
   marks dirty and drops idle cache. At idle lookup rebuild once if dirty, absent
   or completed torch object identity changed including removal. Publish tuple,
   controller and pre-walk strong reference together on success. Stay dirty on
   failure. Never walk on exit. Other late loads need explicit refresh.
4. Key native roots by tuple index, plus owner for local handles. Use local for
   OpenMP libgomp/libomp/libiomp. On threadpoolctl 3.8.0 also use local for MKL
   and Linux/macOS OpenBLAS with threading_layer openmp. Everything else shared,
   including vcomp, pthreads OpenBLAS and unknown providers. See 3.8.0 setters
   and distribution scope notes. No observer, trial write or scope exception.
   Shared is a fallback assumption. Different concurrent shared requests cannot
   both hold. Use separate processes if that matters.
5. Sample sys.modules.get("torch") once per limited entry including nested,
   before selection. None or true __spec__._initializing (missing means false)
   means absent. Never import it. Use the same sample for idle discovery.
   Admit completed torch immediately even with pinned native membership.
   Reject replacement/removal during active torch participation before writes
   with RuntimeError. Exit uses the retained object.
6. Derive targets separately per scope. Take newest surviving entry globally
   for shared, per owner for local, per owner among participating entries for
   torch. With none, restore the corresponding first root. Remove by identity,
   even out of order. Retire each root only at its own last exit. Stage the
   successor state before writing. Every entry counts.
   A learner can set a count itself, so a covered request at the same count is
   checked, not skipped. At every entry and every nonfinal exit read torch first
   on the owner. If it differs from the target, or the request changes, or torch
   is newly ready, make a full torch transition. Otherwise make no torch write
   and start no helper. Read before the native writes, which would hide the
   difference while MKL keeps it. Write native targets every time, as main does.
7. Torch's first call can overwrite OpenMP. On first participation per owner
   read get_num_threads() before native snapshots. Keep this initialized count
   as torch root. At changed nesting use previous participating request for
   rollback. For each torch transition start a fresh one-worker executor and
   await its getter before writes to sample the process default. Use that same
   worker for all default repairs in this transition. It calls only torch.
   Drain futures and shut down synchronously on every path. No helper on skips.
8. Under _claimed() snapshot every native num_threads before any write, aliases
   included. Ignore nonpositive or noninteger originals for the root lifetime.
   Getter errors abort entry. Apply selected native set_num_threads in discovery
   order. Then call torch.set_num_threads(target) even at visible equality,
   since hidden MKL can stay explicit. In finally have the worker set its saved
   default and await completion before unlock. Publish on success only.
   Exit restores torch then default the same way, then native targets under
   _claimed(). Keep pre-3.8 ownership fallback. No native getter needed on exit.
9. On entry BaseException after writes, undo attempted torch via previous count
   and helper, then all saved writable native counts including throwing setters.
   Discard staged state. On exit try every restore, retry failures once after
   each layer, including worker startup. Retry torch as a pair before native.
   If exit helper startup/read fails twice, skip torch writes, restore native
   and fail loudly. Always retire departing state. Raise first error even after
   recovery, chain body errors and attach secondary failures with add_note.
   Permanent failures can leak counts. Require process restart after failed recovery.
10. Child clears cache, stamp, dirty flag, entries and all roots while locked.
    Inherited releases absent from stack do nothing. Applied counts become child
    baseline. Parent only unlocks. Spawn starts clean. This protects bookkeeping,
    without guaranteeing fork safety in native runtimes. Close suspended generators
    in their original context. A retained open generator retains its block.

Serialized transitions preserve first roots because only empty scopes acquire
them. Deleting any entry selects exactly the surviving winner or its root.
The helper changes its own counts and restores the sampled default before any
other managed transition. This assumes stable scopes, reversible writes, aligned
initial torch and MKL counts and no competing external changes. The setter makes
MKL explicit and can turn an implicit default into an explicit count. We restore
numbers only. A pre-existing hidden mismatch cannot be inferred from the getter.
An unmanaged first call between setter and helper can permanently take the
temporary limit. Neither call order makes two separate writes atomic.

## 2a. Import boundary

In docs/user-guide/run-time-and-memory.md say that importing torch inside fit
can leave that block unlimited. Import before the first fit, or after import
open thread_limit() around the remaining torch work. The next limited block,
even nested, joins immediately. Newly discovered native handles wait for idle.
The review measured folds 4,1,1,1,1 then all 1 with this boundary. Test preimport
for all 1 on both calls. A partial import participates only after completion.

## 3. Integration

Keep learners/torch/_core.py fit_threads(torch) signature. Delegate solely to
thread_limit() with omitted argument. Remove torch lock, saved integer, counter
and unused imports. Keep training and generator logic unchanged.

Recheck calls to thread_limit, carried_threads, both carries decorators and
fit_threads(torch). Exercise learners/_fitting and pooled_hazard fit/predict,
torch/transformer, estimators/{tmle,dose_response,mediation,ep,atmle,atmle_result},
longitudinal/{estimator,blip,structural,policy_variance}, survival/{engine,longitudinal,_chunked},
sensitivity/{marginal,omitted_variable,_outcome_moments} and utils/parallel.
Cover folds, repeats, bootstrap, jackknife, result tools, fixed inner 1, shared
memory and loky. Provenance records settings. Serialization and contrasts stay
pure. Exercise a loaded refit. No change to learner-owned CatBoost or LightGBM limits.

## 4. Required checks

Start with failing tests. Run probes/amend.py alone. It patches in memory
and exercises transitions on stubs only. Port assertions to tests/unit/test_thread_limit.py
outside any native skip, replacing limiter spies with handle spies. Replace
test_threads_per_fit.py's single process torch fake. Register the stub in
sys.modules, alias its visible count to a native handle, let MKL follow until
explicit and consume the process default only on first use. Mutate separately.

| test at limit 1 after explicit 4 | remove only | pass → failure |
| --- | --- | --- |
| hidden inside with visible already 1 | unconditional outer setter | 1 → 4 |
| fresh native 6 before first use, inspect after exit | getter before snapshot | 4 → 6 |
| new thread during settled block | default repair | 4 → 1 |
| learner sets torch to 4 in fit, next block at 1, both counts | torch check at equal nesting | 1 → 4 |

Also require serial built-in after and fresh (4,4), 2→3→2 in both counts,
no torch write and no helper for covered equal nesting at an unchanged count, and two simultaneous entrants with both
exit orders. Assert roots, tokens, cache and owner cleanup after body errors,
generator close, setter throwing before/after write, helper read/write/start
errors on entry and exit, permanent failures and fork reset. Use events,
timeouts, propagated errors and isolated fake fork tests. Check non-LIFO contexts,
unknown shared, duplicate prefixes, aliases, unreadable counts, None, missing
dependency, validation, no eager import, lazy remedy, partial and replaced imports,
refresh races, one construction under contention and one deferred rebuild.
Mutate away atomic selection, local roots and readiness separately. Each must fail.

In tests/unit/test_threads_per_fit.py check every controllable native handle by
filepath against the requested count in limited serial fit and predict, against
its own baseline after. Check local workers separately and shared at quiescence.
Port probes/{oracle,attack,race,fit_overlap}. Freeze membership only for the
negative control. Five folds, seed 0, forced input 2, shift .04, require ATE
change >.01 (.40833727 → .42256157) and match ATE, variance, CI and full
influence curve at rtol 1e-10, atol 1e-12. Keep warnings and interval checks.
Exercise weights, clusters, repeated splits, constant and scaled outcomes,
invalid arguments, early returns, nested refits, thrown learner and worker reuse.
The execution oracle fixes the count. Population ATE .5 cannot detect this bug.

Reviewer and torch job on a CPU wheel with MKL, one numerical thread initially,
PYTHONPATH containing library src then root. Run each script in a fresh process.
Run probes/real.py on base and build for idle discovery and refresh. Run
probes/wheel.py on build for hidden counts after explicit 4, different nesting,
both overlap orders, fresh threads after serial and overlap, five five-fold
n_jobs=2 threading fits versus forced 1 and bitwise training versus one thread.
Only hidden reads skip without MKL. Require a passing MKL run. Port to torch
tier. Run ordinary stub suite too. In library root run pytest -q -n 0 on
tests/unit modules in pairs in order, test_dose_response_study then
test_threads_per_fit, test_thread_limit then test_recorded_before, finally
test_torch_core then test_torch_joint_learner with -m torch and
CLEVERLY_REQUIRE_TORCH=1. Green ordered tests alone missed the regression.

Outside CI run python probes/wheel.py BASE_ROOT BUILD_ROOT with both checkout
roots as arguments. Three fresh process pairs per mode, five ABBA cycles each,
three warm five-fold fits per batch. Report both explicit and inherited 1,
outer and equal nested costs with and without torch. Require zero warm walks
and zero covered nested helpers. Block if the lower endpoint of a paired 95%
percentile bootstrap for median batch difference divided by median base exceeds
2% on explicit 1 without torch (10,000 resamples, seed 373). Report loaded
cost separately, including 31 outer blocks for inherited 1. Review measured
about .40 ms outer and .025 ms nested on its experimental rule.

## 5. Studies

Reran the inventory scan only. probes/inventory.tsv plus correlated-contrast-interval
(1 summary, 17 properties, 1 performance) and msm-cumulative-bound (1,42,1)
covers 253 registrations. Both additions clear. All rows in those tables and
inventory, including floors, are unfitted. Totals 4,260 summary, 421,129 properties,
999 equivalence, 4,260 performance. No missing file blocked these counts.
No raw draws or historical import order checked. 251 clear, cde-tmle registry
match only, deep-ltmle-stack stands. Harness 1, built-in already sets 1,
no other study setter. Count screen only. Preserve earlier red cells.
Extend tests/canonical/recorded-before.md deep_ltmle_stack row keeping X337
and manifest digest 5ffcd686cd0604088d22d0f4e250ca46f9c60fff57563b68b41d01053ec73f1a
and docs/technical-reference/method-evidence/deep-ltmle-stack.md. Record
that restoring MKL after fit removes the lingering limit and can change runtime.
Mention potential rounding from changed pool counts. No verdict invalidation,
study, screen draws or reruns. Reopen on demonstrated invalidation.

## 6. Plots and assessment

No new result, option, support key, diagnostic or exemption. Plots, checks,
refutations, sensitivity and exports retain contracts. Reading never refits.

## 7. Documentation

Correct both module docstrings and function docs in learners/_threads.py and
learners/torch/_core.py, the runtime guide and docs/architecture-invariants.md.
Explain per-thread OpenMP, hidden MKL following until explicitly set, process
default consumed at first use, the exposure window, numeric restoration limits,
late imports and remedy, refresh, shared conflicts and worker reuse. Keep the
same-machine, same-build reproducibility qualification. Users validate learners.

## 8. Order and stops

Second independent reading of this amendment before implementation. Then tests,
atomic discovery, native roots, integrated torch transitions, routes, wheel,
timing, ledger and docs. Run Ruff, mypy, static and docs gates and full CI.
Require finished review. Stop on any managed leak, oracle mismatch, missed
controllable pool or timing block. Return changed rules for challenge. Escalate
two failed repairs or ordinary loss of value or interval. No sibling dependency.

## 9. Scope decisions

Only completed torch gets automatic discovery. Keep other late backends manual.
No ship without real CPU torch evidence. No open implementation choice.
