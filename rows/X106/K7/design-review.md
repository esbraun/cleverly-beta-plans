# X106 part K7 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K7/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
(with the option-row rule M11 at the top of section 3) and 3.11 (not reopened here),
`external-review/scaling-assessment-2026-11-14/review-procedure.md`, and part I's comparison plan
(`rows/X106/I/comparison-plan.md`). Code: cleverly-tmle `b2cc2573` (main). Reviewer: Opus design
review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K7a `keep_fits=False` (E, bitwise) | REVISE | 1, 2, 3, 4, 5 |
| K7b planned-fit count (I, after part I merges) | READY to defer (its design is not reviewed here; it gets its own design review) | none (13 is minor) |

The K7a mechanism is sound: a prototype of the plan's two-pass design (below) is bitwise on the
estimates and summary facts and releases every dataset. The REVISE findings are a warning-stream
change the plan does not notice, a cell whose premise is false, a bitwise claim with no
baseline-anchored check, an API shape that fails silently, and a primary metric that 2.2 does not
accept on its own.

Counts: **blocker 0, major 5, minor 9, nit 2.**

## How the checks were made

Small diagnostic checks only, on this container (not the assessment's machine class), with
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, baseline `b2cc2573` from the main checkout's venv. They
count toward no pilot. Scratch directory `/tmp/claude-0/k7-dr` was deleted afterwards.

- Profile reproduction, the plan's cheap TMLE (`GLM(binomial)`, `LogisticRegression`, 3 folds),
  p = 4, binary candidates, `tracemalloc` in the calling process. At n = 20k: C = 5 call 1.03 s,
  peak 29.7 MiB, retained 20.4 MiB, retained with `fits` emptied 3.4 MiB; C = 20 call 5.83 s,
  peak 143.3 MiB, retained 119.5 MiB, without `fits` 5.8 MiB. These scale linearly to the plan's
  100k figures (703 / 5 = 141, 584 / 5 = 117). The "without fits" residue is about 2.6 MiB of
  constant first-call allocation (lazy imports) plus 8n bytes per entry.
- Prototype of K7a: a scratch copy of `variable_importance` that runs the pre-pass, drops each
  prepared dataset, re-prepares in the fit loop, stores the first fit's `summary().facts`,
  outcome name, `n` and the cautious list, and drops the fit. Against the baseline result on the
  same data: candidate, parameter, `psi`, `std_error`, `pvalue`, `adjusted_pvalue` and the
  influence-curve bytes equal for every entry (C = 5 and 20 at 20k), and the stored facts equal
  `first.summary().facts`. Weak references to every pre-pass dataset, fit-loop dataset and
  `TMLEResult` were dead at the start of the next fit **without** `gc.collect()`, and nothing was
  alive after return. Prototype peak and retained bytes: 20k C = 5 13.8 / 1.1 MiB, C = 20 33.0 /
  3.5 MiB; 100k C = 5 70.1 / 6.8 MiB, C = 20 165.6 / 18.4 MiB (against baseline 703 / 584).
- One candidate's prepare plus fit (the unit `keep_fits=False` holds at a time), 20k: peak 14.9 MiB
  at C = 5 (8 covariate columns) and 31.7 MiB at C = 20 (23 columns).
- `TMLEResult.summary()` at 100k, C = 10, warm: 4.9 ms per candidate; the importance summary
  47 ms; the call 6.6 s. `summary()` raised no warning under `simplefilter("error")`.
- Warnings: a 3-candidate run with a constant covariate and whole-number weights, recorded with
  `simplefilter("always")`, emits per candidate one `UserWarning` ("dropped 1 constant or duplicated
  covariate(s)", `data/validate.py:648`) and one `WeightingWarning` (`data/weighting.py:466`), all in
  the pre-pass. CPython 3.13.14: under the default filter a warning already shown once is shown
  again after a `warnings.catch_warnings()` block (2 displays instead of 1 in a 4-call check).
- Code read: `variable_importance.py` (all), `TMLE._prepare` (`estimators/tmle.py:2000-2095`),
  `CausalData.from_frame` and `records_data`/`warn`/`recording`/`suppressed`/`attach`
  (`_warnings.py:114-302`), `ParameterEstimate` fields (`inference/influence.py:1164-1185`), the
  matrix, sweep, summary-coverage, estimator-contract and summary-reader tests, the docs that name
  `variable_importance`, part K8's harness paragraph and part I's `refit_plan` text.

## Findings

### 1. Major (K7a). Re-preparing emits every `_prepare` warning a second time

`CausalData.from_frame` is decorated by `records_data`, and its checks call `cleverly._warnings.warn`,
which records the warning and then calls `warnings.warn`. Three warnings can fire in
`variable_importance`'s `_prepare` path: the dropped constant or duplicated covariates
(`data/validate.py:648`) and the two `WeightingWarning`s for count-like and concentrated weights
(`data/weighting.py:466, 534`). At baseline each fires once per candidate, all in the pre-pass,
before any fit warning. The plan's fit loop calls "the same deterministic `_prepare`" again, so a
`keep_fits=False` run emits 2C of each, interleaved with fit warnings. That changes what
`pytest.warns`, `catch_warnings(record=True)` and logging capture see. The plan's E mode claims only
"what the result retains changes", and no witness compares warnings.

The two obvious repairs are both wrong:
- `cleverly._warnings.suppressed(...)` around the second prepare also stops recording, so the
  re-prepared data's `validation_warnings` would be empty. `attach` would then leave those records
  off `fit_warnings`, and the fit summaries would lose their warning notes, which changes the
  importance summary's "fit cautions" note.
- `warnings.catch_warnings()` + `simplefilter("ignore")` resets the warning registry on exit (checked
  on 3.13.14), so under the default filter later fit warnings that the baseline shows once per
  location would be shown again for every candidate.

Fix:
- Add a private context in `cleverly._warnings` (a contextvar) under which `warn` records but does
  not call `warnings.warn`, and run the second `_prepare` inside it. The re-prepared data keeps its
  `validation_warnings`, and the displayed stream equals the baseline's.
- Witness: on a fixture with a constant covariate and count-like weights, the list from
  `catch_warnings(record=True)` + `simplefilter("always")` (class, message, order) is identical under
  `keep_fits=True` and `False`, and each fit's `fit_warnings` are equal. Mutation control: removing
  the mute makes it fail.
- State in the Mode paragraph that the warning stream is part of the bitwise claim.

### 2. Major (K7a). The peak-scaling cell's premise is false, so it fails by design

The plan says the `keep_fits=False` peak is "independent of C apart from the entries' influence
curves" and sets peak(C = 20) / peak(C = 5) at most 1.5. With `adjust_for_other_candidates=True`
(the measured configuration) one candidate's prepared data has `p + C - 1` columns, so its
prepared matrix and its fit's working set grow with C. Measured: one candidate's prepare plus fit at
20k takes 14.9 MiB at C = 5 and 31.7 MiB at C = 20; the prototype's whole-call peak ratio is
33.0 / 13.8 = 2.4 at 20k and 165.6 / 70.1 = 2.4 at 100k. The cell would return REVISE on a
correct implementation.

Fix:
- Correct the model: `keep_fits=False` peak is `O(n * (p + C))` for the one candidate in flight plus
  `8 * n` bytes per retained entry, against the baseline's `O(C * n * (p + C))`.
- Replace the cell with one that tests "one candidate at a time". Either (a) at C = 20, the
  `keep_fits=False` call peak is at most 1.25 times the peak of a single candidate's
  `_prepare` + `fit` at the same C plus the entries' bytes, or (b) the C in {5, 20} scaling at
  `adjust_for_other_candidates=False`, where each candidate's width is fixed at p, with the 1.5
  bound. Fix the choice before runs.

### 3. Major (K7a). The bitwise-versus-baseline claim has no baseline-anchored check

The Mode paragraph claims estimates, `to_frame()` and `summary()` text are bitwise "between
baseline, `keep_fits=True` and `keep_fits=False`". Every listed witness compares the two candidate
settings with each other, and both read the same new facts field. An extraction error shared by
both settings passes them all: facts taken from the last candidate instead of the first, the
cautious list in another order, `n` read from the wrong object. The existing summary reader
(`tests/unit/summary_fixtures/_point_readers.py:454`) checks the table, "Candidates" and "Rows"
only, not the method, outcome-model or treatment-model lines that come from the first fit. No cell
records outputs, so the acceptance runs do not check it either.

Fix:
- Harness: on every cell's fixture and on the warning and multi-parameter fixtures, each arm records
  hashes of `to_frame()` bytes, `summary()` and `summary(detail="full")` text, `repr`, the
  influence-curve bytes of each entry and the warning list. Baseline default, candidate default
  and candidate `keep_fits=False` must match. The acceptance packet reports this.
- Fast suite: keep a test-local copy of the baseline `_importance_summary` and `__repr__` that read
  `fits`, and compare its text with the stored-facts text on `keep_fits=True` results (plain,
  warning and multi-parameter fixtures). Mutation control: a variant that stores the last
  candidate's facts must fail it.

### 4. Major (K7a). An empty `fits` mapping refuses only on `[]` and degrades silently elsewhere

A `Mapping` whose `__getitem__` raises gives `len(fits) == 0`, `bool(fits) is False`,
`"A" in fits is False`, an empty `fits.items()` loop, and `fits.get("A") is None`, because
`Mapping.get` and `__contains__` catch `KeyError`. A user's loop over the fits does nothing and
says nothing. CLAUDE.md asks for an explicit refusal that explains what is missing, and the plan's
message reaches only the subscript. `KeyError` also prints its argument with `repr` quotes, which
garbles a long message. Nothing on the result records the setting, so X104's facade (and a user)
would have to infer `keep_fits=False` from emptiness. The precedent `keep_models` in
`longitudinal/sequential.py:1342, 1674` returns an empty tuple, which is the same silent shape.

Fix: record the setting on the result (a `keep_fits: bool` field), and make every read of `fits`
on a `keep_fits=False` result raise. The simplest form is a `fits` property over private storage
that raises `CapabilityError` with `RefusalReason.API_REDIRECTION` and `alternative` naming
`keep_fits=True`. Document it per CLAUDE.md's docstring rules: the field under `Parameters`, the
property-backed `fits` with name and type only. If the plan keeps a mapping or `None` instead, it
says why the silent cases are acceptable. The witness then covers `fits[...]`, `.get`, `in`,
iteration and `len`.

### 5. Major (K7a, evidence). The primary memory claim is `tracemalloc` only

Plan 2.2 requires a memory-focused component to state "its primary peak-RSS reduction", and the
procedure requires stage RSS labelled absolute or incremental. Every decisive memory cell here
uses `tracemalloc`; RSS appears only in the descriptive 300k capacity cell and the 10k control.
`tracemalloc` does not see native allocations such as liblinear's and BLAS working copies, so it
can disagree with what a user's process holds. The plan also has the "default unchanged" cell
judge wall time and retained bytes, without saying they come from separate runs. Part A's design
review finding 1 established that `tracemalloc` runs are never timed.

Fix: make incremental stage peak RSS (process-tree poller, K8's harness) primary or co-primary on
the C = 20 peak cell with a declared bound (for example candidate at most 1/2 of baseline), and
keep `tracemalloc` as the deterministic secondary. State that `tracemalloc` runs and timed runs
are separate processes.

### 6. Minor (K7a). The release witness does not watch the pre-pass datasets or the end of the call

The witness captures data and results through a `TMLE.fit` wrapper. The pre-pass datasets never
reach `fit`, so an implementation that kept them alive through the fit loop (the exact retention
K7a removes) would pass. The mutation control "keeps the prepared dict alive" does not say which
dict. The acceptance peak cell would catch this, but the fast suite would not. The prototype shows
that the stricter check holds: everything is released by reference counting, without
`gc.collect()`.

Fix: also capture weak references at `TMLE._prepare` (or `CausalData.from_frame`) in both passes.
Assert that every pre-pass dataset is dead before the first fit, that candidate k's data and result
are dead at the start of fit k + 1 without calling `gc.collect()` (so a reference cycle that delays
release, and raises the peak, fails), and that none is alive after return. Use two mutation
controls: one keeps the pre-pass data, and one leaves the previous iteration's result bound into
the next fit.

### 7. Minor (K7a). The docs locator points at the wrong text

`docs/technical-reference/point-treatment-tmle.md:1439-1452` is the known-mechanism carry table's
`variable_importance` row and the `known_score` paragraph. Neither describes retention. The
technical description of the procedure is `docs/technical-reference/validation-methods.md`
"Variable importance" (lines 3864-3878). `docs/architecture-invariants.md:287` states the refusal
order, which K7a keeps; it should say the order holds under both settings. The plan also omits the
prose procedure (`python -m tests.prose`, ledger) that plan section 3 requires.

Fix: name `validation-methods.md` "Variable importance" and the docstring as the doc changes,
check the invariants row, and list the prose step.

### 8. Minor (K7a). The facts field is unspecified, and the rollback line is inexact

The plan does not name the new field or give its type, whether it is a public constructor argument,
or where its docstring goes. Because the default path also reads the new field, "removing the
option restores the baseline" is not exact. The plan names no fallback if the default-unchanged
cell regresses.

Fix: name the field and its type (for example a small frozen dataclass holding the first fit's
facts dict, outcome name, row count and the cautious candidates in candidate order), document it
under `Parameters`, and state the rollback as "revert the PR". Name a fallback for a default-path
regression, for example storing facts only under `keep_fits=False` and reading `fits` otherwise,
gated by finding 3's oracle test.

### 9. Minor (cells). The nonregression cells' direction and sizing are not stated

2.2 defines its log ratio as baseline over candidate for an improvement. The "default unchanged"
cell (upper bound at most 1.05) and the "option cost" cell (at most 1.15) are judged the other way
round, and the plan does not say which ratio, which bound, or how n follows from the pilot against
those limits. The default path also gains C eager `summary()` calls. They cost about 5 ms each at
100k, about 0.8% at C = 10, so the expected ratio is near 1.01. The margin
`(log 1.05 - log 1.01) / 2` is about 0.02, and a pilot SD above roughly 0.02 sends n past 30
(REVISE).

Fix: state candidate over baseline and the upper 95% bound for both cells, and size n by the 2.2
formula against each limit. Predeclare what happens if the 1.05 cell sizes above 30, for example
running it at C = 20, where the fits dominate more, or using finding 8's fallback.

### 10. Minor (cells). There is no 1m cell and no reason for it, and the 10k control has no option arm

The procedure asks for 1m "where safe". From the measurements, `keep_fits=False` at 1m, C = 20 peaks
near 1.7 GiB, and the baseline retains about 5.8 GiB, inside K8's 12 GiB guard. A 1m cell is the
plan's headline case ("5.8 GiB for C = 20") and is affordable (baseline about 4 minutes). The 10k
control compares only the two defaults, so the option's small-data cost is unmeasured.

Fix: add a descriptive 1m, C = 20 cell (1 run per arm, guard, censoring rule if the baseline
stops), or say why it is unsafe. Add a `keep_fits=False` arm to the 10k control, judged against the
option-cost limit, or state that it is out of scope.

### 11. Minor (witnesses). The refusal and fixture witnesses are under-specified

The refusal tests that must "run under both settings" are not in `tests/unit/test_variable_importance.py`.
They are in about a dozen files (`test_fold_policy_rules.py:1804`, `test_selector_path_inference_reach.py:109`,
`test_inference_status_reach.py:218`, `test_outcome_adaptive_status.py:305`,
`test_estimated_weight_status.py:176`, `test_cluster_status.py`, `test_ctmle_derivative_strategy.py`,
`test_rule_and_intervention_declarations.py`, `test_known_mechanism_weights.py`, `test_few_cluster_reference.py`,
`test_adaptive_iptw_status.py`, `test_support_surfaces.py`). The plan does not name the multi-parameter
fixture, and it has no clustered (`id=`), weighted or polars run under `keep_fits=False`.

Fix: list the files and the mechanism (a `keep_fits` parametrization or a shared refusal table).
Name the multi-parameter fixture, for example a three-level candidate whose `ate` yields two
contrasts, and check that it does. Add one `id=` plus `weights=` run and one polars run to the
equality witness.

### 12. Minor (fast guard). The memory guard is sensitive to import state

The bytes retained after a call include about 2.6 MiB of first-call allocation, measured at 20k, which
is most of a `keep_fits=False` result's retention at n = 20k, C = 8 (about 1.2 MiB of curves). Under
`pytest -n auto` the import state depends on test order, so the bound can flake.

Fix: warm up with one small call before `tracemalloc` starts, and bound the retained bytes net of
the entries' curve bytes. A smaller n (for example 5k) keeps the 5x margin and costs less in the
fast tier.

### 13. Minor (K7b and handoffs). The deferrals need a recorded home

Deferring K7b until part I merges is acceptable. Plan 3.11 lists the count under K7, and part I's
plan leaves `variable_importance` to "G2 or a later part". But the plan says neither where K7b is
tracked nor whether row K7 stays open until K7b lands. The X104 refusal is handed over only as "K7
tells its owner".

Fix: record K7b, with its trigger and its own design review, in `rows/X106/progress.md` and the
X106 TRACKER line, and keep K7 open until K7b merges or is explicitly dropped. Record the X104
requirement (refuse a `keep_fits=False` result with `API_REDIRECTION`, read from the field in
finding 4) in X104's TRACKER row, not only in a message.

### 14. Minor (procedure). Supported configurations, library alternatives and cold or warm runs are not stated

The procedure's first, fourth and stress-dimension items are not visibly answered. Missing are
which templates (TMLE, a derivative `CTMLE`, `DRTMLE`, `AdaptiveIPTW`) and data options (`delta`,
`weights`, `id`, `adjust_for_other_candidates=False`) the option supports; that no library or
compiled alternative applies to a retention change; and that the path has no cache, so cold and
warm are the same.

Fix: one line each.

### 15. Nit (profile). Units

"23.6 GiB" for `8 * 1e6 * 59 * 50` bytes is 23.6 GB, or 22.0 GiB.

### 16. Nit (harness). The harness is incorporated by reference, and the sentinel is not named

"As part K8's plan" points at another plan under review. The `keep_fits` parameter is a natural
sentinel that differs between arms, and the baseline arm cannot receive it. Say so, and copy the
harness paragraph's concrete settings (poller interval, 12 GiB guard, isolation).

## Checks with no finding

- Diagnosis. Retention is `O(C * n * (p + C))` under the default
  `adjust_for_other_candidates=True` through `prepared` and `fits`, and the profile's figures
  reproduce at 20k, scaled. 29 MiB per candidate at 100k, of which 17.5 MiB is the covariate
  matrix, is consistent. Time is linear in C, and the plan rightly leaves the per-candidate fits
  alone.
- Nothing else of size is retained. The result stores the backend name, not the frame
  (`BACKEND_ROUTES` "field", `test_estimator_contract.py:466-501`). A `ParameterEstimate` holds its
  `n`-length influence curve and small fields. The prototype found no `CausalData` or `TMLEResult`
  alive after return. The retention (1/10) and peak (1/2) thresholds are achievable: about 18 vs
  584 MiB and 166 vs 703 MiB at 100k, C = 20.
- Determinism and refusals. `_prepare` and `from_frame` draw no random numbers. The prototype's
  re-prepared fits are bitwise. The pre-pass is unchanged, so every refusal still precedes the
  first fit, in the same order.
- Summary facts. `TMLEResult.summary()` is pure on a frozen result, emits no warning, and costs
  about 5 ms per candidate at 100k. Only `TMLE` defines `_summary_facts`, so the extraction is
  generic. Reading the facts from one field under both settings is a sound way to keep the text
  identical, given finding 3's baseline anchor.
- Name and default. `keep_fits` follows the `keep_models` precedent. The default `True` matches plan
  3.11's "explicit retention option", and CLAUDE.md's no-compatibility rule is respected because the
  plan adds the field and updates callers.
- Option row. No other function takes the option, and `CausalStudy` has no `variable_importance`
  route. The plotting matrix's `NOT_FITS` entry (`test_plotting_result_matrix.py:406`) and the sweep
  exemption under X104 (`test_sweep_coverage.py:84`) are correctly located.
  `ASSESSMENT_CAPABILITIES` has no variable-importance row. `variable_importance` is not on
  `EXAMPLE_TARGETS`.
- Weak references work on `CausalData` and `TMLEResult` (frozen dataclasses without slots).
- Study impact (none, bitwise E) and the owners are stated.

## Review 2

Stage: **plan review, round 2**. Reviewed: `rows/X106/K7/comparison-plan.md` rev 2, against
review 1's 16 findings. Same code (`b2cc2573`) and the same binding context. Reviewer: Opus design
review, 2026-11-15.

### Verdicts (round 2)

| component | verdict | gating findings |
| --- | --- | --- |
| K7a `keep_fits=False` (E, bitwise) | READY (implementation may start; R2-1 is fixed in the plan text before the first acceptance run) | none |
| K7b planned-fit count | READY to defer (unchanged; own design review after part I merges) | none |

Counts (round 2, new findings only): **blocker 0, major 0, minor 1, nit 2.**

### How the checks were made

The plan text was read against each review-1 finding. One small diagnostic ran on this container
with thread variables at 1, and scratch `/tmp/claude-0/k7-dr2` was deleted afterwards. It was a
prototype of the `keep_fits=False` loop at `adjust_for_other_candidates=False`, using rev 2's
fixture at 100k after one warm-up fit. The `tracemalloc` peak was 44.8 MiB at C = 5 and 56.3 MiB
at C = 20, a ratio of 1.26 against the new cell's limit of 1.5. The growth is about the 15 extra
entries' curves. I also searched `src/` and `tests/` for generic `getattr`/`hasattr` probes of
`"fits"`, and checked that `CTMLE`, `DRTMLE` and `AdaptiveIPTW` all subclass `TMLE`.

### Review-1 findings in rev 2

| finding | status |
| --- | --- |
| 1 warnings re-emitted | resolved: `muted()` records without displaying; there is a warning-list witness with a mutation control, and the warning stream is in the Mode claim. See R2-1 for the context's scope |
| 2 peak-scaling premise | resolved: the memory model is corrected, and the cell moves to `adjust_for_other_candidates=False`, where the prototype gives 1.26 against 1.5 |
| 3 no baseline anchor | resolved: harness output hashes across all three arms, plus a test-local baseline summary oracle with a last-candidate mutation |
| 4 silent empty mapping | resolved: a `keep_fits` field, and a `fits` property raising `CapabilityError` / `API_REDIRECTION` on every read, with a witness for each access form. See R2-2 |
| 5 tracemalloc-only primary | resolved: incremental peak RSS is primary on the peak cell, and tracemalloc and timed runs are separate |
| 6 release witness | resolved: captures at `_prepare` in both passes, no `gc.collect()`, a check after return, two mutation controls |
| 7 docs locator | resolved |
| 8 facts field, rollback | resolved: `ImportanceFacts`, rollback by revert, and a predeclared fallback |
| 9 cell direction and sizing | resolved. The C = 20 switch is set from the pilot before any acceptance pair, which the procedure allows |
| 10 1m cell, 10k option arm | resolved. The 1m baseline (about 240 s, roughly 7 GiB traced) fits the 900 s budget and the 12 GiB guard |
| 11 refusal and fixture witnesses | resolved: equality fixtures named, multi-parameter case asserted, a refusal table. See R2-3 |
| 12 guard import noise | resolved: warm-up, net of curve bytes, n = 5,000 |
| 13 recorded homes | resolved: K7b in progress and TRACKER, K7 open until K7b, X104 requirement in its TRACKER row |
| 14 configurations | resolved |
| 15 units | resolved |
| 16 harness and sentinel | resolved: the harness settings are copied in, and the sentinel is `keep_fits` acceptance |

### R2-1. Minor (K7a). The scope of `muted()` and of the warning claim needs one more sentence

The fit-loop bullet reads as if `muted()` could wrap both the re-prepare and the fit ("prepares the
candidate again ... inside a new private `muted()` context ...; then fits"). If the fit ran inside
it, the fit's own warnings would vanish from the display. The warnings witness uses a fixture with a
constant covariate and count-like weights, which raises only data warnings, so it would not catch
that.

Separately, `muted()` intercepts only `cleverly._warnings.warn`. A third-party warning raised
inside `CausalData.from_frame`, from pandas, polars or numpy, still reaches `warnings.warn` on
both prepares. Under `simplefilter("always")` it would then appear twice, against the Mode
paragraph's bitwise "displayed warning stream". Wrapping it with `catch_warnings` is not a remedy
(review 1, finding 1).

Fix:
- State that `muted()` wraps only the second `_prepare` call.
- Give the warnings witness a fixture that also raises a fit-time warning (the "fit that warns"
  fixture), so that a mute around the fit fails it.
- Scope the Mode claim to package warnings and say that a third-party warning from data
  preparation may repeat. Otherwise, show that none arises on the oracle fixtures and record that
  as the evidence.

### R2-2. Nit (K7a). Name the private storage behind `fits`

The plan does not name the private field behind the property. That field becomes a constructor
parameter, so the numpydoc check needs it documented under `Parameters` or the class definition
line's `# numpydoc ignore=PR01`. The package already has private dataclass fields, for example
`sensitivity/omitted_variable.py:2430`.

`CapabilityError` subclasses `ValueError`, not `AttributeError`, so `hasattr(result, "fits")` raises
on a `keep_fits=False` result instead of returning `False`. That fits the intent. No generic
`getattr`/`hasattr` probe of `"fits"` exists in `src/` or `tests/`. Say it in the docstring.

### R2-3. Nit (witnesses). Cover one subclass template, and two cheap refusal kinds

The plan names `CTMLE` (derivative), `DRTMLE` and `AdaptiveIPTW` as supported. All three subclass
`TMLE` and share `_summary_facts`, but the equality and oracle fixtures use plain `TMLE` only. Add
one subclass template, for example `DRTMLE`, to the oracle fixtures.

The refusal table could also cheaply include the undeclared-function refusal and the
empty-adjustment-set `DataError`. Both sit in the unchanged pre-pass.
