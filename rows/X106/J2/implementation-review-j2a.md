# X106 part J2a implementation review

Stage: implementation review (independent, Opus subagent), 2026-11-18.
Candidate: worktree `/tmp/claude-0/wt_j2a`, branch `claude/x106-part-j2a`, six commits on main
`70ccd44` (`40c836d` a1, `8166496` a2, `49be990` a3, `175920a` a4, `ab924ef` tests, `a4b1e8e`
docstrings). Baseline worktree: `/tmp/claude-0/wt_main`. Plan: `comparison-plan.md` rev 2,
sections "J2a", "Acceptance cells", "Semantics and witnesses", "Studies".

Scope: the code and tests of J2a, against the plan's rules for mode E (bitwise), the weak-valued
cache, the read-only declaration, the fast-suite guards and mutation controls, numpydoc. Out of
scope: the timed and traced acceptance cells (M1 to T2, P1, P2, N1, N2), which belong to the
acceptance packet; J2c and J2d.

## Verdicts

| component | verdict | reason |
| --- | --- | --- |
| a1 shared per-plan and per-node arrays | READY | bitwise and layout-equal to main on 15 configurations; sharing confirmed at 1 and 3 folds; keys safe; the M1 wording and n2 to fix in the same PR |
| a2 cleaned blocks and cached designs | READY | bitwise including F-order, views, strided blocks, NaN and inf; no shipped writer into a design found |
| a3 shared regimen arm | READY | value-identical by construction; no in-place writer found; m2 (no direct test), m4 and n1 recommended |
| a4 presence check | READY | exactly `_categorical_value_is_present` on every type class; zero per-cell calls through `from_frame` |
| `_fit_cache.py` mechanism | READY (docstring fix, M1) | identity safety holds (sources held); callbacks and clearing correct; "peak can only fall" is not literally true (M1, m1) |
| tests (`test_longitudinal_fit_cache.py` and retargets) | REVISE (light) | the listed mutation controls fail them except a3's, and two guards are weaker than the plan text (m2, m3) |
| docstrings | READY | numpydoc form correct; two wording nits |

Counts: 0 blocker, 1 major, 4 minor, 5 nit.

The REVISE on tests is a short, local change (one a3 unit test, strengthen the lifetime test);
it does not need a new design review.

## Findings

### Major

**M1. The guarantee "the cache never keeps an array alive that the fit without it would have
freed: the fit's peak and its retained memory can only fall" is false as written.**
`src/cleverly/longitudinal/_fit_cache.py:10-16`, repeated in the plan (J2a, "One mechanism"). Two
mechanisms keep arrays alive beyond main:

1. The held cleaned blocks (`held`, `data.py:3210-3231`), which the same docstring names three
   lines later as an exception the first sentence does not carve out.
2. An entry holds its *sources* strongly while its value lives, and several sources are
   themselves arrays or array holders: `at_risk`/`following` hold their `RegimenMasks`
   (`data.py:4035-4062`); `clever`/`counterfactual` hold `at_risk`, `trained_on`, the cumulative
   product and the numerator's base array (`sequential.py:3945-3969`). A record that retains
   `at_risk` (every LTMLE, SDR and IPSI step) therefore keeps its regimen's masks alive to the end
   of the draw, where main recomputed them per horizon and dropped them. This is load-bearing,
   not incidental: with sources not held (scratch mutation M-src below) the cross-horizon sharing
   of `clever` disappears, because each horizon then gets fresh masks and so fresh `at_risk` keys.

Measured (tracemalloc, one run per arm, n = 5,000, T = 4 unless stated, three folds, explicit GLM
and logistic learners, scratch `peak.py`/`wide.py`): fit peak main → candidate

| fixture | peak MiB | retained MiB |
| --- | --- | --- |
| LTMLE end of study | 7.715 → 7.425 | 7.526 → 7.228 |
| LTMLE survival, H = 4 | 13.243 → 10.109 | 13.055 → 9.895 |
| SDR end of study | 12.565 → 12.649 (+0.7%) | 9.888 → 9.896 |
| IPSI end of study | 13.919 → 14.016 (+0.7%) | 11.184 → 11.184 |
| MTP shift (assessment `mtp`, T = 2) | 8.408 → 8.529 (+1.4%) | 7.038 → 6.889 |
| learned regimen (T = 2) | 4.472 → 4.576 (+2.3%) | 3.760 → 3.688 |
| MSM | 5.258 → 5.236 | 4.839 → 4.683 |
| LTMLE, 100 baseline covariates, T = 2, n = 20,000 | 107.92 → 98.45 | 27.93 → 27.32 |
| SDR, same panel | 113.93 → 104.47 | 32.58 → 32.58 |

The rises are of the order of the held blocks (about 0.1 to 0.2 MiB here), well inside P1's 1.05,
and the wide-covariate case falls (the candidate avoids main's join-then-fill double copy), so
the behaviour is acceptable. The claim is not. Retained bytes did fall or stay equal on every
fixture, which matches the design: entries are cleared when the draw returns.

Fix: reword the module docstring and the plan to what holds: "Outside the held cleaned blocks
(the panel's covariate size, once per panel object read in the draw), the cache keeps alive only
the sources of a value some reader still holds (the masks, products and numerator a shared array
was computed from), which are bool masks or arrays the records keep anyway. Retained memory after
the fit can only fall; the peak can rise by at most those." Severity is major because design-review
finding 1 is answered by this sentence and P1/P2's rationale cites it; the code needs no change.

### Minor

**m1. Held blocks accumulate per panel object in a draw.** `held("clean_blocks", (self,), ...)`
(`data.py:3225`) holds blocks for every `LongitudinalData` object whose `covariate_history` is read
inside the draw, not only the prepared panel (for example `frequency.distinct_rows`'s subset, or a
nested fit on another panel, since `fit_cache` reuses an outer cache, `_fit_cache.py:84-86`). I found
no shipped path that reads many distinct panels inside one draw, so this is bounded today; the
plan's "exactly the panel's own covariate size" should say "per panel object read in the draw".

**m2. a3 has no direct test, and its mutation control does not fail any test the plan lists.**
Scratch mutation "always reuse the observed result" in `apply_logistic`
(`fluctuation/iterative.py:1370-1373`): `test_longitudinal_fit_cache.py` 23/23 pass,
`test_fluctuation.py`, `test_best_iterate.py`, `test_step_bound.py` and
`test_longitudinal_node_bounds.py` pass. It is caught elsewhere
(`test_cluster_ratio_variance.py::...::test_one_over_the_size_targets_the_cluster_average`; a
point `tmle(...)` gives ATE 0.0 instead of 0.0987). The same mutation in `map_arms` is caught by
`test_fluctuation.py::TestInitialFit::test_shrinking_keeps_the_logit_finite`. The fast-suite
bitwise witness replaces only `fit_cache`, so a3 and a4 run in both arms and the witness says
nothing about them against the shipped computation. The plan names the targets ("must fail on a
point TMLE fit with two arms and on a bounded node fit"); add a unit test in
`test_longitudinal_fit_cache.py` that (i) `apply_logistic`, `_solve_linear`'s `moved` and
`map_arms` return, for an arm that is the observed array, the same object, and for an arm equal
in value but a different object, a separately computed array bitwise equal to
`expit(logit(arm) + H_arm @ eps)`; (ii) a two-arm point fit and a bounded node fit with a policy
arm differ from the observed result. Then record the mutation against that test.

**m3. The entry-lifetime guard is weaker than the plan's text.**
`test_an_entry_lives_only_while_its_value_does` (`tests/unit/test_longitudinal_fit_cache.py:172-192`)
checks that the entry disappears, but not that its sources are released, and it calls
`gc.collect()` first, so a value freed only by the cycle collector would pass. Scratch mutation
"keep every entry's sources in a module list" (sources never released): 23/23 pass. Mutations that
drop source holding, hold the value strongly, or never clear the cache are caught. Add a
`weakref.ref(source)` that is alive while the value lives and dead after `del value` (no
`gc.collect()`; CPython refcounting), and assert `not cache.entries` before any `gc.collect()`.
`test_the_cache_is_inactive_outside_a_fit` (`:131-134`) checks only `active()`; the plan says
"inactive and empty". Emptiness is unobservable after the reset unless the test keeps the cache
object, so either keep a reference through a patched `_FitCache` or drop "empty" from the plan.

**m4. `step.targeted` is now the same writeable array as `fluctuation.targeted.observed` and
`fluctuation.targeted.arms[regimen]`.** Confirmed on every LTMLE step (10/10 at H = 4). On main
they were three equal arrays. These are not frozen, unlike the a1 arrays, whose read-only flag the
plan justifies as "an in-place write through one record cannot change another". I found no shipped
or study code that writes into any of them (grep over `src/`, `tests/studies/`, `tests/canonical/`
for subscripted and augmented writes, `out=`, `copyto`, `fill`). Either freeze the shared arm in
`_fluctuate_node` or add one line to `SequentialStep`'s docstring ("``targeted`` may be the
fluctuation's observed array itself").

### Nits

**n1.** `InitialFit.map_arms`'s docstring states a contract on callers ("Every ``fn`` passed here is
a function of its argument alone", `fluctuation/iterative.py:212-216`). True of all current callers
(`shrink_probabilities`, `bound.unscale`, `values[index]` in `targeting.py:950`, `tmle.py:7823`,
`ctmle.py:5651`), but nothing enforces it; say it as a requirement ("``fn`` must be a function of
its argument alone").

**n2.** `RegimenFit.cumulative_numerator` is also read-only on a policy fit (seen on the `mtp`
fixture); the `RegimenFit` docstring (`sequential.py:871-875`) names "the cumulative products"; add
"and the policy numerator". `SequentialStep`'s note (`:685-686`) says "at another horizon"; the
arrays are also shared across causes of a competing-risk fit.

**n3.** Plain `pickle.dumps` (protocol 4, the 3.13 default) of a result gives shared and
*writeable* arrays on load; `result.save()` uses cloudpickle (protocol 5) and keeps the flag. The
plan's "Pickling keeps the flag and the sharing" holds for protocol 5 only. The docstrings' "copy
before writing" covers it; adjust the plan sentence.

**n4.** Rollback: the tests commit `ab924ef` reads `_covariate_history` and `_history_design`
(`test_longitudinal_fit_cache.py:254`, `:264`), so "J2a ships a1 and a3 alone" (plan, Acceptance
cells) needs those two tests reverted with `8166496`, not only the a2 commit.

**n5.** Plan header names the J2a candidate branch `claude/project-thread-6so5bq`; the candidate is
`claude/x106-part-j2a`. The implementer's `mut.sh` applied mutations in `/home/user/cleverly-tmle`
(branch `claude/project-thread-6so5bq`, uncommitted), whose `sequential.py` and test file differ
from the candidate only cosmetically (docstrings, class rename, `noqa`); mutation results recorded
from there carry over, but the packet should say where they ran.

Not a J2a finding, for the packet: main's `SequentialGComputation` default simultaneous band is
not deterministic across processes (two main runs differ in the third decimal of the band), so a
bitwise cell for the baselines must set `simultaneous=False` or seed it.

## How each point was checked

**1. Mode E.** Scratch `probe.py` fitted each configuration in a fresh process per arm (PYTHONPATH
to each worktree, import path checked), walked every dataclass field, `__dict__`, dict, list and
tuple of the result, and recorded for each array its dtype, shape, C/F contiguity, writeable flag,
ownership and a hash of `tobytes(order="A")` (so a layout change shows, unlike `child.py`'s
`ascontiguousarray` digest). Configurations at n = 1,500: LTMLE survival H = 4 at 3 folds and at 1
fold, with weights, at `n_jobs=2`; LTMLE end of study, with `repeats=2`; SDR; IPSI; the assessment
`mtp`, `learned`, `msm`, `hazard`, `long_sdr`; `SequentialGComputation`; `SequentialIPW`. Result:
zero content, dtype, shape or layout differences and identical path sets on all 15; the only
differences are the writeable flag on `cumulative`, `cumulative_unbounded`, `cumulative_numerator`,
`at_risk`, `trained_on`, `clever` (none on the hazard fit). After each fit, `summary()`,
`diagnostics.support/nuisance_models/influence/score_equations/run_all`,
`diagnostics.truncation_curve([0.01, 0.05, 0.1])`, `to_frame()`, `pickle`, `save`/`load`,
`validate`, `assess`, `curve`, `refit` gave identical output in both arms (the gcomp band
excepted, above). `markov_order` is not an `LTMLE` keyword (it is `with_markov_order` on the data);
that path is covered by the branch's own `test_option_markov_order*` runs in `t3.log`.

`covariate_history`, `window_covariates` and `history_design(t, include_current)` were compared
directly (scratch `layout.py`), outside and inside `fit_cache()`, on a `from_frame` panel (F-order
baseline), an F-order baseline, column views of one F-order matrix, and strided views, with NaN,
`+inf` and `-inf` injected: identical bytes, shape, strides and contiguity to main in all cases.
Filling per block then joining equals joining then filling because `nan_to_num` copies with
`order="K"` and `concatenate` picks its layout from its inputs' stride order, the same before and
after the fill.

Sharing was confirmed by identity on the candidate at 1 and 3 folds (one `cumulative`, one
`cumulative_unbounded` and one `clever` per node across four horizons; `targeted is
fluctuation.targeted.observed` on 10/10 steps).

a3 aliasing: grep over `src/cleverly` for writes into `targeted`, `.observed`, `.arms[...]` items and
the `map_arms`/`apply_logistic` results; every subscripted write found targets a freshly allocated
array (`submodel.py:1600-1610`, `ipsi.py:632-642`, `hazard_backward.py:1255-1263`,
`tmle.py:6996`, `ctmle.py:3902`). Point TMLE and CTMLE files run on the candidate:
`test_step_bound.py`, `test_best_iterate.py`, `test_cluster_ratio_variance.py`,
`test_ctmle_logistic_plugin.py`, `test_ctmle.py`, `test_band_scale.py`: 414 passed. (These are not in
`t3.log`'s list; a3 changes shared fluctuation code, so I recommend adding one point TMLE and one
CTMLE file to the targeted list.)

a4: `_present_objects` (`data.py:4289-4316`) against `_categorical_value_is_present`
(`:4319-4328`). Branch 1 converts only exact `float`/`float64`/`float32`/`float16` (exact in
float64; `np.isfinite` is the function's float branch). Branch 2 requires no `NoneType`, no
`float`/`np.floating` subclass and no pandas `NAType`, the only cases where the function returns
`False`. Everything else (`longdouble`, float subclasses, Python `int` mixed with absent values) uses
the loop. Empty columns give `ones(0)` as before; `datetime64('NaT')`, `Decimal('NaN')` and strings
are present in both. Through `from_frame` (scratch `a4.py`): main makes 12,000 per-cell calls on an
end-of-study, a survival and a string-label panel; the candidate makes none.

**2. The weak-valued cache.**
- Identity: keys are `id`s of sources, and the entry holds the sources, so an id cannot be reused
  while the entry is in the dict; the entry leaves the dict in the value's weakref callback, and the
  sources go with it. `held` keeps its sources in `strong` for the draw. Safe.
- Stale callbacks: `_drop` deletes only when the dict's entry still owns the dying weakref
  (`_fit_cache.py:141`), so a replaced entry (a tuple value with one dead part, recomputed) is not
  removed by its predecessor's callback. Weakrefs of a replaced or cleared entry are freed before
  their referents and never fire. `entries.clear()` in `finally` may trigger callbacks (sources
  dropping their last reference); CPython's `dict.clear` detaches the table first, so those see an
  empty dict.
- Cycles: the callback closes over the weak `cache_ref` and `key` only; no value references the
  cache; sources do not reference their values (checked for every cached reader). Values are freed by
  refcount (`test` mutations: a strong hold through the callback is caught).
- Tuple values: each part weak; a hit requires every part alive; `cumulative_with_unbounded` callers
  that discard the raw part (`sdr.py:288`, `frequency.py:371`) simply recompute, correctly.
- Non-weakrefable values: `compute()` result is frozen before the `weakref` attempt and returned
  unshared on `TypeError` (`:184-187`). No current reader returns one (`cumulative_numerator`'s
  `None` returns before `cached`).
- Threads and processes: a `ContextVar`; new threads in CPython 3.13 start with an empty context,
  loky workers never see it. The `n_jobs=2` LTMLE survival fit is bitwise equal to main with every
  shared array present and read-only as at `n_jobs=1`. Arrays sent to loky workers by cloudpickle
  (protocol 5) arrive read-only; no worker-side writer into masks or designs was found.
- Nesting: an inner `fit_cache()` reuses the outer cache; keys include the identity of plans and
  mechanisms, so an inner fit shares only identical inputs (m1 for blocks).
- Peak: M1.

Scratch mutations of `_fit_cache.py` against `test_longitudinal_fit_cache.py` (scratch copy of
`src/` and `tests/`, never the candidate): sources not held: 1 failure (sharing guard); sources
never released: 0 failures (m3); value held strongly through the callback: 2 failures; cache kept
and never cleared after the fit: 1 failure.

**3. Read-only arrays.** Grep over `src/cleverly`, `tests/studies`, `tests/canonical` for subscripted
and augmented assignment to names that receive cached arrays (`cumulative`, `bounded`, `raw`,
`at_risk`, `trained_on`, `clever`, `counterfactual`, `following`, `followed`, `uncensored`,
`event_free`, `numerator`, `design`, `history`), for `out=`, `copyto`, `fill`, `sort`, `put`, and for
every caller of `history_design`, `covariate_history`, `window_covariates`, `cumulative_with_unbounded`,
`cumulative_numerator`, `masks`, `_clever_covariate`. Every write found is into a fresh local
(`hazard_backward.py:1633-1634`, `drift.py:1430-1431`, `hazard.py:4194-4195`,
`collaborative.py:2354-2355`, `separable.py:1234-1235`, `sdr.py:807`, `weights.py:267-269`,
`hazard.py:1586-1587` copies first). Study code reads `cumulative_unbounded`, `targeted`, `clever`,
`trained_on` only (`canonical_mtp_pricing_censored.py:343`, `_learned_regimen_law.py:746` copies,
`_isotonic_binding_law.py:392-406`, `long_horizon_mutations.py:217-224`). `policy_frame` and
`frame_like` pass column views of the read-only history into `frame_from_dict`; pandas 3.1 copies
(and returns read-only `to_numpy()` under copy-on-write anyway). The post-fit readers in point 1
ran without error. The learner refusal test passes.

**4. Tests.** Read every test against its plan claim; applied in scratch: drop the bounds from the
cumulative key, drop the numerator view, drop the node (numerator `None` branch), drop
`include_current`, widen a4's float test to every `float`/`np.floating` subclass: each fails exactly
the intended test. a3 "always reuse": m2. Lifetime: m3. The bitwise witness (`:121-128`) compares psi,
variance, influence-curve bytes and `summary()` with the cache context replaced, as the plan states.
`test_the_covariate_blocks_are_cleaned_once_per_panel` compares to `nan_to_num(nan=0.0)` without the
`posinf`/`neginf` arguments; harmless because `from_frame` refuses infinite covariates (checked:
`_check_presence` rejects them), and NaN is exercised by the survival witness.

The shared-test retargets (`test_longitudinal_markov_order.py:706-715`,
`test_longitudinal_mixed_node.py:538`, `:648`, `test_longitudinal_mixed_node_mutations.py:117`,
`:175`, `test_longitudinal_mtp_censored.py:211`, `test_option_markov_order_design.py:84-98`,
`test_option_markov_order_witness.py:164-168`) move source-text edits to `_history_design`, which now
holds the edited lines verbatim; `history_design` dispatches to `self._history_design` on every path
(cached or not, observed or plan treatment), so a class-level patch still reaches every design.
Other tests that patch `covariate_history`, `cumulative_with_unbounded`, `cumulative_numerator` or
`_clever_covariate` by replacing the whole method still reach every reader, since the cache sits
inside those methods. Results: `t3.log` (below).

**5. Docstrings and tooling.** `cached` and `held` use `name : type` with one entry per parameter;
the module is private and not rendered, so its helpers without sections raise no build finding.
The `SequentialStep` and `RegimenFit` additions sit before `Parameters` and add no section. `ruff
check` on the changed files, `ruff format --check src tests`, and `mypy` on `_fit_cache.py` and the
test file: clean. I did not run `nox -s docs`.

**Targeted run (`/tmp/claude-0/j2/t3.log`, read, not re-run).** `pytest -q -n 2 --dist loadgroup`
over `test_longitudinal*`, `test_sequential*`, `test_sdr*`, `test_ipsi*`, `test_option_markov_order*`,
`test_influence_gateaux_longitudinal*`, `test_long_horizon_mutations.py`,
`test_cross_fitted_longitudinal_msm.py`, `test_pooled_longitudinal_targeting.py`,
`test_repeated_outcome*_mutations.py`, `test_categorical_ipsi_mutations.py`, `test_hazard_*`,
`test_isotonic_binding_witness.py`, `test_option_ratio_trim_witness.py`, `test_fluctuation*`,
`test_point_survival_*`, `test_survival_ctmle*`, `test_planned_fits.py`: 4,007 passed, 4 skipped
(calibration-pilot skips in the hazard study-design files), `EXIT 0`, 26 min 42 s. This covers the
plan's named targeted files and the retargeted mutation tests; with the six point TMLE and CTMLE
files above (414 passed), a3's shared fluctuation code is exercised on both sides.
