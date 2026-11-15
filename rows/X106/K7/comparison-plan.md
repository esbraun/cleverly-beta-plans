# X106 part K7 comparison plan: variable importance retention

Rev 2.1, 2026-11-15. Rev 2.1 takes review 2's findings (R2-1 to R2-3). Rev 2 adopts every finding of [design review 1](design-review.md) (5 majors,
9 minors, 2 nits; numbers cited where each change lands). Owner (implementation and harness): cloud thread "Profile AdaptiveIPTW,
importance and Cox at scale". Implementation review: an Opus medium subagent of the same thread,
independent of the implementer's context. Plan: `rows/X106/plan.md` rev 3, section 3.11 (K7: "an
explicit retention option (summaries only) and the part I count"). Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`.

Baseline: cleverly-tmle main `b2cc2573`, re-pinned to the branch point when the PR opens.
Candidate: branch `claude/x106-part-k7`. Evidence: `rows/X106/K7/evidence/<date>/`. Machine: the
assessment's cloud class (4-core quota, 16 GiB, thread variables at 1). Harness (16): part A's
`child.py`, `drive.py`, `stats.py` copied and adapted: `PYTHONPATH=<arm worktree>/src`,
`cleverly.__file__` and HEAD in every record, refusal when the imported path is outside the arm's
worktree; sentinel: whether `variable_importance` accepts `keep_fits` (the baseline cannot), read
back per run; process-tree RSS polled every 20 ms; 12 GiB parent guard; seeded arm order; every
attempt kept. `tracemalloc` runs and timed runs are separate processes (5).

## Profile (stage 0, done before this plan)

`variable_importance` (`variable_importance.py:223-466`) prepares one `CausalData` per candidate
and asks each one's inference status before the first fit (`:391-435`), holds every prepared
dataset in `prepared` through the fit loop, and keeps every candidate's `TMLEResult` in
`VariableImportanceResult.fits` (`:436-457`). With `adjust_for_other_candidates=True` (the
default), each prepared dataset carries `p + C - 1` covariate columns, so the retained memory is
`O(C * n * (p + C))`, quadratic in the candidate count. Measured at baseline `b2cc2573` with the
assessment's cheap TMLE (`GLM(binomial)`, `LogisticRegression`, 3 folds), n = 100k, p = 4
standard-normal covariates, C binary candidates, `tracemalloc` in the calling process:

| C | call s | prepare one candidate s | peak MiB during call | retained by the result MiB | retained without `fits` MiB |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1.10 | 0.026 | 65 | 33 | 3.4 |
| 10 | 7.50 | 0.056 | 287 | 217 | 9.6 |
| 20 | 23.7 | 0.096 | 703 | 584 | 17.3 |

About 29 MiB per candidate at C = 20, n = 100k, of which the prepared covariate matrix is
`8 * n * (p + C - 1)` = 18 MiB. At 1m rows that is 5.8 GiB for C = 20, and at C = 50, p = 10 the
prepared datasets alone are 23.6 GB (22.0 GiB), above the machine (15). The entries themselves (estimate,
influence curve, adjusted p-value) stay small. Time is C full fits plus C prepares; the fits
dominate (one candidate's fit is about 1.2 s at 100k against a 0.1 s prepare at C = 20), and the
plan does not change the per-candidate fits (different treatment roles share no nuisances
without a derivation, assessment "variable_importance").

Diagnosis: memory is the scaling problem, through retention; time is linear in C and not
addressed.

## Component K7a `keep_fits=False` (new option; outputs E, bitwise)

Option: `variable_importance(..., keep_fits: bool = True)` (the name follows `keep_models`
elsewhere in the package). `True` keeps every fit, as today. `False`:

- the pre-pass prepares each candidate, raises the fold-policy, outcome-scale and status refusals
  exactly as now (same order, so every refusal still precedes the first fit), then drops the
  prepared data and keeps the adjustment set;
- the fit loop prepares the candidate again (the same deterministic `_prepare`; it draws no random
  numbers) inside a new private `cleverly._warnings.muted()` context that wraps that second
  `_prepare` only, never the fit (1, R2-1): a contextvar under which
  `warn` records on the active recorder but does not call `warnings.warn`, so the user sees each
  data warning (dropped constant or duplicate covariates, the weighting warnings) once, from the
  pre-pass, as today, while the re-prepared data and the fit record them as they would have; then
  fits, extracts the estimates and the summary facts, and drops the data and the fit before the
  next candidate;
- the result records the setting.

Result changes (4, 8):

- new field `keep_fits: bool`;
- new field `facts: ImportanceFacts`, a frozen dataclass in `variable_importance.py` holding the
  first fit's summary facts (`Mapping[str, str]`), the outcome name, the row count, and the
  candidates whose fit summaries carry a warning note, in candidate order. It is filled on every
  run, and `summary()`, `__repr__` and `_repr_html_` read it, so their text does not depend on
  `keep_fits`;
- `fits` becomes a property over a new field `kept_fits: Mapping[str, TMLEResult]` (documented under
  `Parameters`; empty when not kept) (R2-2). On a `keep_fits=False` result every read of it
  raises `CapabilityError` with `RefusalReason.API_REDIRECTION` and an alternative naming
  `keep_fits=True`, so `.get`, `in`, iteration and `len` cannot degrade silently. `hasattr(result, "fits")` raises too,
  because `CapabilityError` is not an `AttributeError`; the docstring says so. Docstring:
  `keep_fits` and `facts` under `Parameters`; `fits` listed with name and type only (numpydoc
  rule for property-backed attributes). No backward compatibility (CLAUDE.md): callers and tests
  are updated in the same change.

Memory model (2): `keep_fits=False` peaks at one candidate's prepared data and working set,
`O(n * (p + C))` with other candidates adjusted for, plus `8 * n` bytes per kept entry; the
baseline retains `O(C * n * (p + C))`. Time adds C prepares (about 8% at C = 20, 100k) and, on
both settings, C eager `summary()` calls (about 5 ms each at 100k).

Supported configurations (14): every template `variable_importance` accepts (TMLE, a derivative
`CTMLE`, `DRTMLE`, `AdaptiveIPTW`), with `delta`, `weights`, `id` and
`adjust_for_other_candidates` either way. No library or compiled alternative applies to a
retention change. No cache: cold and warm runs are the same.

Option row (plan section 3, M11): `variable_importance` only. Plots: `VariableImportanceResult`
has no plot; its matrix entry (`tests/unit/test_plotting_result_matrix.py:406`) gains the note
that a `keep_fits=False` result has no fits to plot. Assessment: X104 (facades for variable
importance, not built) must refuse a `keep_fits=False` result with `API_REDIRECTION`, read from
the `keep_fits` field; recorded in `rows/X106/progress.md` by this part's plans PR and sent to the
X104 owner's thread, since a thread edits only its own TRACKER row (13). Sweep:
`tests/unit/test_sweep_coverage.py:84` exempts `VariableImportanceResult` under X104; unchanged.
Docs (7): the docstring, `docs/technical-reference/validation-methods.md` "Variable importance"
(one paragraph on `keep_fits`), and `docs/architecture-invariants.md:287` (the refusal order holds
under both settings); `python -m tests.prose` and the ledger procedure.

Mode: `to_frame()` bytes, every entry's estimate, standard error, p-value, adjusted p-value and
influence-curve bytes, the ordering, `summary()` and `summary(detail="full")` text, `repr` and the
displayed warning stream (class, message, order) are **bitwise** across baseline, candidate
default and candidate `keep_fits=False` (1, 3). No analysis changes, so no study.

Fallback (8): if the default-unchanged cell regresses, the default path reads `fits` as the
baseline does and `facts` is filled only under `keep_fits=False`, gated by the baseline-oracle
witness below.

## Component K7b planned-fit count (I, after part I merges)

Part I (`IdentifiedEffect.planned_fits()`, `cleverly.PlannedFits`, private
`cleverly._planned_fits.refit_plan`) is not on main; its comparison plan leaves
`variable_importance` to "G2 or a later part ... as candidates times `refit_plan`". K7b is a
separate, later PR of K7 once part I merges: a read-only preview `variable_importance_plan(...)`
or a `planned_fits=` path (the shape is set against part I's merged API and gets its own short
design review), counting candidates times each candidate's preflighted plan, fitting nothing,
with part I's counting witness. K7b does not block K7a. It is recorded with its trigger (part I merged) and its own design review
in `rows/X106/progress.md` and the X106 TRACKER line, and K7 stays open until K7b merges or is
explicitly dropped (13).

## Cells and thresholds (fixed now)

Memory cells: incremental stage peak RSS from the poller is primary on the peak cell, with
`tracemalloc` in separate runs as the deterministic secondary (5); 3 runs per arm for
deterministic metrics (spread above 1% reported). Time cells: plan 2.2 counts (5-pair pilot, n by
the formula against the cell's limit, at least 7, REVISE above 30). Acceptance ratios are baseline
over candidate; nonregression and cost ratios are candidate over baseline, judged on the upper 95%
bound (9). Budgets: 120 s at 10k, 300 s at 100k, 900 s at 1m. Fixture: seed 20261114, p
standard-normal covariates, C binary candidates `A_j ~ Bernoulli(expit(0.2 W_{j mod p}))`,
`Y ~ Bernoulli(expit(-0.4 + 0.3 mean(A) + 0.3 W_0))`, the assessment's cheap TMLE
(`GLM(binomial)`, `LogisticRegression(max_iter=1000)`, 3 folds, seed 20261114).

| cell | arms | metric | rule |
| --- | --- | --- | --- |
| retention, 100k, p = 4, C = 20 | baseline default vs candidate `keep_fits=False` | `tracemalloc` bytes the result keeps alive after the call and `gc.collect()` | candidate at most 1/10 of baseline (expected 18 vs 584 MiB) |
| peak, 100k, p = 4, C = 20 | same | incremental stage peak RSS (primary); `tracemalloc` peak (secondary) | candidate at most 1/2 of baseline on both (expected 166 vs 703 MiB traced) |
| one at a time, 100k, p = 4, C in {5, 20}, `adjust_for_other_candidates=False` | candidate `keep_fits=False` | `tracemalloc` peak at C = 20 over C = 5 | at most 1.5 (each candidate's width is fixed at p, so the peak is flat in C apart from the entries) (2) |
| default unchanged, 100k, p = 4, C = 10 | baseline vs candidate, both default | call wall; retained bytes | wall upper 95% bound at most 1.05; retained bytes within 1 MiB plus the facts field. If the formula sizes n above 30, the cell runs at C = 20 instead, where fits dominate more, before any REVISE (9) |
| option cost, 100k, p = 4, C = 10 | baseline default vs candidate `keep_fits=False` | call wall | upper 95% bound at most 1.15 (memory-focused component, plan 2.2) |
| small-data control, 10k, p = 4, C = 5 | baseline vs candidate default; baseline vs candidate `keep_fits=False` | wall, incremental RSS | default arm: plan 2.2 limits; option arm: the 1.15 cost limit (10) |
| capacity, 1m, p = 4, C = 20 | baseline default vs candidate `keep_fits=False` | peak RSS, completion | descriptive, 1 run per arm under the 12 GiB guard; a baseline stop is censored (10) |

Output oracle (3): on every cell's fixture, plus the warning, multi-parameter, clustered-weighted
and polars fixtures below, each arm records hashes of `to_frame()` bytes, `summary()` and
`summary(detail="full")` text, `repr`, each entry's influence-curve bytes and the displayed warning
list. Baseline default, candidate default and candidate `keep_fits=False` must match; the
acceptance packet reports it.

## Witnesses (fast suite)

In `tests/unit/test_variable_importance.py` unless named:

- Equality under `keep_fits=False` and `True` on: a plain fixture; a fixture whose fit warns (so
  the "fit cautions" note is exercised); a multi-parameter fixture (a three-level candidate whose
  `ate` yields two contrasts, asserted); an `id=` plus `weights=` fixture; a polars frame (11); a
  `DRTMLE` template (R2-3).
  `to_frame()` equal with floats compared by bytes, entries byte-identical, summaries and `repr`
  identical.
- Baseline oracle (3): a test-local copy of the baseline `_importance_summary` and `__repr__` that
  read `fits`, compared with the stored-facts text on `keep_fits=True` results of the plain,
  warning and multi-parameter fixtures. Mutation control: a variant that stores the last
  candidate's facts must fail it.
- Warnings (1, R2-1): on a fixture with a constant covariate and count-like weights, and on the same
  fixture with an estimator whose fit itself warns (`PositivityWarning`), the
  `catch_warnings(record=True)` list (class, message, order, under `simplefilter("always")`) is
  identical under both settings, every warning class included (so no third-party warning raised
  while the data is built is shown twice on these fixtures), and each fit's recorded `fit_warnings`
  are equal. Mutation
  control: without `muted()`, the list differs.
- Refusals (11): the existing variable-importance refusal tests (`test_fold_policy_rules.py`,
  `test_selector_path_inference_reach.py`, `test_inference_status_reach.py`,
  `test_outcome_adaptive_status.py`, `test_estimated_weight_status.py`, `test_cluster_status.py`,
  `test_ctmle_derivative_strategy.py`, `test_rule_and_intervention_declarations.py`,
  `test_known_mechanism_weights.py`, `test_few_cluster_reference.py`,
  `test_adaptive_iptw_status.py`, `test_support_surfaces.py`) stay as they are; a shared table in
  `test_variable_importance.py` reruns one representative of each refusal kind (fold policy,
  derivative arrays, outcome scale, withheld status, missing candidate) under `keep_fits=False`,
  with a learner that counts its fits: same class and message, zero fits.
- Release (6): weak references captured at `TMLE._prepare` in both passes and at `TMLE.fit`
  (wrappers with named arguments, per the C1 lesson). Every pre-pass dataset is dead before the
  first fit; candidate k's data and result are dead when fit k + 1 starts, without
  `gc.collect()`; none is alive after return. Mutation controls: one variant keeps the pre-pass
  data; one keeps the previous result bound.
- `fits` on a `keep_fits=False` result: `[]`, `.get`, `in`, iteration and `len` each raise
  `CapabilityError` with `API_REDIRECTION` (4).
- Memory guard (12): after one warm-up call, at n = 5,000, p = 4, C = 8, the bytes a
  `keep_fits=False` result keeps alive, net of its entries' influence-curve bytes, are below a
  fixed bound that the default exceeds by at least 5x.

## Study impact

None: no fitted number changes.

## Rollback

Revert the PR (8). The fallback for a default-path regression is stated under K7a.
