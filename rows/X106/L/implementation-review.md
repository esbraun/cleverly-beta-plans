# X106 part L implementation review: assessment cache budget

Reviewer: independent Opus subagent (medium effort), 2026-11-18. Change: cleverly-tmle
`claude/project-thread-bqc5rh` at `ce031619` against main `5d34744c`. Design: `comparison-plan.md`
rev 4.1. Line numbers are at `ce031619`.

## Verdict: MERGE AFTER FIXES

The default path is sound: no budget means nothing is sized and nothing is removed, and the cache
files, returns and persists the same entries as the baseline. The eviction rule and the marks are
conservative: an operation the rule does not know is pinned, an exception in the rule pins, and a
mark overrides an explicit `evictable=True`. I found no evictable answer that can recompute
differently. All four persistence and copy paths keep the entries, the budget and the evictable
set. mypy (`mypy`, 253 files) and ruff (check and format) are clean. `python -m tests.prose`
reports no new findings for the two edited pages.

The fixes below are a crash in the sizing walk under a budget, the CI cost of the new test module,
witnesses the plan names that are missing or cannot fail, and doc and docstring accuracy. None of
them changes the design.

Checks I ran (small, on a shared CPU): ruff and mypy; `tests.prose`; two W1 cases
(`ordinary` 9.0 s, `ltmle_hazard` 0.8 s, both pass); numpydoc `validate` on the new public
objects; timing of `_cache_eviction_rule` (0.01 to 0.06 ms per miss); `_payload_nbytes` on pandas
and Polars scalars and dtypes; an oversize-filing snippet. I did not run the module or the suite.
`progress.md` says the round-3 test changes were never re-run, so a full run of
`test_assessment_cache_budget.py` and of the targeted existing tests is still owed before the PR.

## Findings

### 1. major: the sizing walk raises `AttributeError` on pandas scalars and dtypes and on Polars dtypes

`src/cleverly/_assessment_cache.py:513-519` treats every object whose module starts with `pandas`
as having `memory_usage(deep=True)`, and every `polars` object as having `estimated_size()`.
`pd.NA`, `pd.Timestamp`, `pd.CategoricalDtype` and `pl.Float64()` have neither. I reproduced the
error for all four: `AttributeError: 'NAType' object has no attribute 'memory_usage'`, and the same
for the others. Under a budget, `_file` calls `_enforce` after it has stored the value
(`:445-457`). So any answer that holds one of these makes the assessment call raise *after*
filing. Setting `max_bytes`, `nbytes` and `info()` raise the same way. No `KINDS` fixture hits
this today, so nothing catches it.

Fix: size by capability, not by module. Use
`usage = getattr(item, "memory_usage", None)` and `size = getattr(item, "estimated_size", None)`,
and fall back to `sys.getsizeof` plus the generic walk when neither is callable. Add a W5 case that
sizes `{"a": pd.NA, "b": pd.Timestamp(0), "c": pd.CategoricalDtype(["x"])}` (and a Polars dtype
under `importorskip`) under a budget.

### 2. major: the new test module is far over the cost of a fast-suite module

`progress.md` puts the module at "about 8 min on 4 cores". The plan estimated 10 to 20 s for W1.
One `ordinary` build plus an `include_refits=True` fill takes 9.0 s, and the module repeats it in
about 11 tests: W1, the W1 control, `test_combined_reports_...`, `test_marks_credited_...`, W3,
W4c and its control, W6, the save test, the `replace` test, and W9b. Several tests also repeat work
the plan put elsewhere to avoid paying for it twice:

- `test_no_answer_the_rule_allows_marks_and_the_refits_do` (`:755-781`) repeats the W9b check
  that the `test_capability_row_sweep.py` hook already makes on every kind. Plan 4 W9(f) moved W9b
  into the sweep "at no extra fit cost". The only part the sweep lacks is "the refits do mark".
- `test_without_a_budget_nothing_is_sized_or_dropped` (`:563-573`) repeats the sweep hook's
  `sized == []`. Plan W6 says "no second sweep".
- `test_the_derived_ratio_fixtures_cover_both_outcomes` (`:902-912`) rebuilds the four kinds that
  the parametrized test before it has just built.
- `test_a_consistent_mechanism_request_still_runs_without_include_refits` (`:915-924`) is a
  subset of `test_a_consistent_mechanism_report_matches_a_plain_mapping` (`:960-969`), and each
  builds `ctmle_ordered` again.
- W4 builds three n = 20,000 point fits.

Fix: add a module-scoped fixture keyed by kind that builds and fills each kind once. Tests that
mutate the cache take a `copy.deepcopy` of the result, or record what they need from a single
fill. Drop the two duplicated sweep checks. Move "the refits do mark" into the sweep hook: record
the marks of refit rows and assert that they are non-empty where a refit row ran, except on
continuous survival. Fold the two consistent-mechanism tests into one. Merge the coverage test into
the parametrized one through a module-level dict of outcomes. Then measure the module with
`--durations` and record it in `progress.md`. A target near the plan's figure (well under a minute
of CPU) is reasonable.

### 3. major: the derived-ratio witness mirrors the production expression, and two pinned branches have no fixture

`test_a_derived_ratio_is_kept_exactly_where_its_retarget_fits_learners` (`:887-899`) computes its
expectation as `result.fitted_method == "adaptive_iptw" or refits_reduced_regressions(result)`.
That is the same expression `sensitivity/_derived.py:83-84` uses, so a wrong predicate fails both
sides equally and the test cannot fail. In addition, no fixture in `KINDS` is AdaptiveIPTW, and none
exercises the `response_sd` E-value, which `_evalue_row` declares a refit
(`assessment.py:5455-5457`). Plan W3 names both: "the refitting `evalue` and the derived ratio on
guarded DR-TMLE and AdaptiveIPTW". In practice the `fit_learner` mark probably pins both anyway,
but no test shows it.

Fix: assert the expectation independently of the predicate. For example, state per kind which
outcome is expected (`drtmle` → pinned; `known_score`, `or` → evictable), and check that the
pinned case's derived-ratio compute recorded a `learner_fit` mark, or bypassed `fit_learner` and is
listed as such. Add a small AdaptiveIPTW point fit and a `response_sd` E-value request whose
entries must stay after `evict()` and a 1-byte budget.

### 4. minor: an evictable answer larger than the budget empties the cache of every other evictable answer first

`_enforce` (`:409-425`) drops candidates in recency order, and the new answer is the most recent.
So a single oversize filing evicts every older evictable entry, then drops itself. Snippet: three
8 KB arrays under a 50 KB budget, then a 800 KB filing, leaves the cache empty. Plan 3.2 says such
an answer "is returned to the caller and not retained". The existing test
(`test_an_answer_above_the_whole_budget_is_not_kept`, `:529-533`) has no other entry, so it cannot
see the flush.

Fix: in `_file`, when `evictable` is true and the answer's size exceeds
`max_bytes - pinned bytes`, do not store it, or delete only that key, before running `_enforce`.
Add a case where the other entries survive an oversize filing.

### 5. minor: the docstring and the guide misstate what the budget bounds

`AssessmentCache` says that "a positive integer keeps the evictable answers within the budget"
(`:240-244`). The code bounds the *total*, pinned answers included (`_enforce`, `:413`), so
evictable answers get only `max_bytes - pinned_nbytes`. When pinned refits exceed the budget, every
summary is dropped the moment it is filed. That matches plan 3.2 (`nbytes <= max_bytes`), but the
docstring reads otherwise. The guide's "Such answers can keep the cache above the cap"
(`results-assessment.md`, new section) says the same thing only obliquely.

Fix: docstring: "keeps the whole cache within the budget by dropping evictable answers, least
recently used first. Pinned answers count toward the budget and are never dropped, so they can hold
the cache above it, and they leave less room for the rest." Add one plain sentence to the guide:
answers that are never dropped still count toward the cap, so a few large refits can leave no room
for the others.

### 6. minor: the guide says the elements are behind `omitted_confounding()` and `contour()`

The guide says: "The omitted-confounder elements behind `omitted_confounding()`, `contour()` and
`elements()` hold four numbers per row." `omitted_confounding` computes its elements through
`_combined_elements(_bound_draws(...))` and returns a `SensitivityBounds` of scalars
(`sensitivity/omitted_variable.py:2875-2930`). It files no `elements` entry, and stage 0 lists the
bound entries as independent of n. Only `elements()` answers retain the rows, including the
`elements` rows that `sensitivity.run_all()` and `assess()` run. A reader who calls only
`omitted_confounding()` would cap memory for nothing. "A derived risk ratio" also names an internal
entry that the reader never calls.

Fix: "The answers of `result.sensitivity.elements()`, which `assess()` and
`sensitivity.run_all()` also compute, hold four numbers per row, about 32 MB for each estimand and
`nu2_estimator` at a million rows." Name the E-value on a difference contrast as the call behind
the derived ratio, or drop that clause. Re-run `tests.prose` afterwards.

### 7. minor: two mutation controls do not exercise the witness they control

- The W1 control (`:162-182`) overwrites the cache entry with a tuple from outside the filing path,
  then re-implements the comparison loop. It never perturbs a *recomputation*. It would also still
  pass if W1's own comparison were broken, for example by comparing the snapshot with itself. Plan:
  "monkeypatched to perturb its answer on the second call". Fix: patch `score_check` (or the
  compute of `score_equations`) to return a report with one float nudged on its second call. Factor
  W1's body into a helper, and assert that the helper raises `AssertionError` under the patch.
- The W3 "mutation control for rule 1" (`:372-392`) shows the hazard, but no witness fails under
  it. Rule 1 alone pins only the continuous-survival refute and truncation-curve entries, which make
  no mark (`:778-781`). Fix: patch `_EVICTION_RULE[0]` to return `True`, and assert that
  `test_every_refit_answer_is_pinned("continuous_survival")` raises.

### 8. minor: missing parts of the planned witnesses

Each of these is named in plan section 4 and absent from the code:

- W1: "holds every row-scaling entry present that rule 1 allows". Only `sensitivity.elements` is
  checked (`:148-150`), and `ROW_SCALING` (`:68-72`) is unused. Assert that the entries for
  `diagnostics.nuisance_models` (on `ctmle_ordered` and `ltmle_isotonic` if present) and the
  unguarded `sensitivity.derived_risk_ratio` are evictable too.
- W2: the unseeded `simulated_confounding` entry and its alias (only `refute` is tested,
  `:265-278`).
- W3: an unseeded fit of each family. All `KINDS` fixtures are seeded.
- W4: the derived risk ratio, which needs the 1.25 upper bound. The ordered C-TMLE
  `nuisance_models` ratio, which must be at least 1 and is to be recorded. The sharing over-count
  of `nbytes` at most twice the retained bytes on `ordinary`.
- W5: "a hit reorders" is tested by calling `_touch` directly (`:509-514`). If `_cached` stopped
  touching on a hit, nothing would fail. Drive it with two real `_cached` hits.
- W7: "copies do not share side maps". After `other.evict()` the test checks only `len(cache)`
  (`:597-598`). Also assert `_state(cache)` is unchanged, which catches a shared `_evictable` map.
- W9(h): done, but see finding 2 for the duplicate.

### 9. minor: numpydoc on the new public class

`numpydoc.validate`: `AssessmentCache` gives `PR01 Parameters {'*args', '**kwargs'} not documented`,
and the `AssessmentCache.max_bytes` property gives `GL08 no docstring`. The class docstring
describes `max_bytes` under `Attributes`, which CLAUDE.md forbids for a property-backed attribute
("its name and type and no description"; numpydoc renders the property's docstring instead).
Neither class appears in `docs/api/results-assessment.md` today, so `nox -s docs -W` does not fail
yet. But `AssessmentCache` and `CacheEntry` are new `cleverly.assessment.__all__` exports that the
user guide tells readers to use.

Fix: move the `max_bytes` description into the property getter's docstring, and leave
`max_bytes : int or None` bare under `Attributes`. Document `*args` and `**kwargs` ("as for
`dict`") or add `# numpydoc ignore=PR01` on the `class` line. Add both classes to the API page's
autosummary. Run `nox -s docs`, which `progress.md` still lists as owed.

### 10. nit: accounting leaves out keys and side maps, and a size can go stale after an outside write

- `_size` counts the value only. The key string, a JSON dump of the normalized arguments, and the
  side-map records are not counted. That is a small under-count, against the stated rule that a
  budget "never retains more than it says". The W4 test adds `sys.getsizeof(key)` by hand
  (`:404-405`), which shows the gap. Fix: count `sys.getsizeof(key)` in `_size`.
- `_sizes` is validated by `id(value)` (`:368-374`). An outside `cache[key] = new` on a pinned
  key, whose old value nothing else references, can reuse the old address and keep the old size.
  Only outside writes are affected, and the effect is accounting only. Fix: store the value
  reference, as `_evictable` does, or pop `_sizes[key]` in `_prune` when the identity changes.

### 11. nit: the budgeted path is not safe for concurrent use

`_enforce`, `_prune`, `nbytes` and `info()` iterate the dict and the side maps. Two threads
assessing one budgeted result can raise `RuntimeError: dictionary changed size during iteration`.
At the baseline, a plain dict with single assignments did not have this failure. Fix: say in the
`Notes` that a budgeted cache is not safe for concurrent use from several threads, or snapshot the
keys (`list(self)`) before each loop. The comprehensions in `_prune` and `_enforce` already build
lists, but `nbytes` and `pinned_nbytes` do not.

### 12. nit: plan text that the code implements differently, with the same behavior

- Plan 3.1 says `__copy__` and `__deepcopy__` "never reach `__setstate__`". The code calls
  `__setstate__` on the copy after the items are in place (`:295-306`). The result is the same:
  independent side maps, with evictable keys bound to the copied values. Fix the plan text, or leave
  it.
- Plan 3.4 says the walk stops at `sklearn.base.BaseEstimator`. The code stops at any type with a
  callable `fit` (`:482-484`). That is broader and safe, because it only stops early. W4c covers the
  under-count risk.
- Copies and restores reset recency to insertion order. The plan says this for persistence, but a
  `copy()` also loses recency. Harmless.

## Answers to the specific checks

- **Default path.** With no budget, `_cached` stores the same packed object the baseline stored and
  returns it, and the alias is filed under the same key with the same value. The only extra work per
  miss is the rule (0.01 to 0.06 ms measured) and a context-variable frame. `_used` and
  `_evictable` hold one int or one reference per key, and the reference costs no extra memory.
  Nothing is sized: W6 holds, and so does the sweep hook. Persistence changes the pickled type to
  `AssessmentCache` with a small state tuple, which the plan accepts (no compatibility).
- **Eviction safety.** Rule 1 reads the resolved row through `_capability_for_arguments`, which
  applies the estimand and request gates (`assessment.py:2397-2405`, `:5473-5485`). The E-value is
  rebuilt per estimand, and `assume_consistent_mechanism` is pinned. Every facade operation goes
  through `_cached`, `_invoke` or `_dispatch`, and no compute reads the cache directly, so a
  recomputed combined report reads pinned rows back unchanged. Evictable computes read stored
  predictions, not learners (`omitted_variable.py`, `missingness.py`, `positivity.py`). I found no
  thread pool or `joblib.Parallel` outside `map_parallel`, and no wall-clock reads outside fit-time
  profiling.
- **Thread and context behavior of the marks.** Each frame is per context and is reset in
  `finally`, so an exception is safe (tested). A nested `_cached` call gets its own frame, and a
  hit opens none. A copied context shares the set objects, so marks still reach the frame, which is
  the right behavior. A worker thread does not inherit the context, and the `map_parallel` entry
  mark covers it.
- **Shared-test edit.** The `test_capability_row_sweep.py` hook only adds assertions
  (`marked == []`, `sized == []`). Its carve-out honors an explicit `evictable=False`, which is
  the correct semantics. It weakens no existing assertion and does not game the check. It calls the
  rule twice per filing, which is negligible.
- **Docs.** The architecture paragraph matches the code. The guide section is accurate except for
  findings 5 and 6, and its paragraphs stay within six sentences.

## Remediation (2026-11-18, implementing thread)

1. Fixed. `_payload_nbytes` sizes pandas and Polars objects by `memory_usage` /
   `estimated_size` only when the method exists; scalars and dtypes fall back to their shallow size.
2. Fixed. `_filled(kind)` builds and fills each kind once per worker and hands each test a fresh
   copy through the cache's own pickle path. W6 is removed (the sweep hook asserts `sized == []` on
   every kind) and W9b runs on `ordinary` only (refits mark; the sweep asserts `marked == []`).
3. Fixed. `_DERIVED_RATIO_EVICTABLE` states the outcome per kind. New witnesses: the guarded
   DR-TMLE ratio records a `learner_fit` mark and is pinned; an AdaptiveIPTW (declared mechanism)
   derived ratio records `learner_fit`, is pinned and survives `evict()` and a 1-byte budget; the
   `response_sd` E-value is pinned and survives both.
4. Fixed. `_file` drops an evictable answer larger than the whole budget alone; witness updated.
5. Fixed. The `max_bytes` property docstring and the guide say the budget bounds the whole cache,
   pinned answers included, and that pinned answers alone can exceed it.
6. Fixed. The guide names `elements()` and the `run_all()`/`assess()` paths.
7. Fixed. W1's body is a helper, and the control perturbs the recomputation (wrapping the
   `score_equations` compute) and asserts the helper raises. The rule-1 control patches the rule
   to allow everything and asserts the refit witness fails on continuous survival.
8. Done: W1 checks every row-scaling entry; W2 unseeded `simulated_confounding`; W4 sharing
   over-count at most 2x on `ordinary`; W5 hit reordering through real `_cached`; W7 copies keep
   separate side maps. Deferred to acceptance: the W4 derived-ratio and ordered C-TMLE
   `nuisance_models` ratios (measured at scale in M-runs, where tracemalloc noise is small). Not
   added: W3 unseeded fits per family. Rule 1 pins refits by row whatever the fit's seed, and the
   rule-1 control shows the witness fails without it; W2 covers an unseeded point fit.
9. Fixed. `Parameters` for `*args`/`**kwargs`; `max_bytes` has a property docstring and a bare
   Attributes entry.

Nits: left as recorded (key strings uncounted is conservative in the other direction by at most
the key length; sizes are recomputed on any rebinding; the cache is not thread safe, as the plain
dict was not).
