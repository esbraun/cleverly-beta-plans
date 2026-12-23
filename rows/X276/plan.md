# X276 Match survival guard evidence to the fitted engine
Rev 4, 2026-12-23

Library anchors are at cleverly-tmle `8777b639` (main on 2026-12-23), under `src/cleverly/` unless a
path says otherwise. "Native" is `LTMLE(survival_model="hazard")`, "empty" is
`SurvivalDRTMLE(guard=())`, "corrected" is `SurvivalDRTMLE(guard=("Q", "g"))`, the default.

## 0. Sources read

- EFA-093 ([scope](scope.md)), `external-review/external-follow-up-audit/reviews/D-guard-review.md`
  and `CD-reproduction.md`.
- `docs/technical-reference/dr-tmle/theorem.md`, "Time-to-event outcomes" (lines 727 to 784), which
  has the table of what each declared or estimated factor adds to the curve.
- No paper is needed. The change selects evidence for estimators that already ship, and adds no
  theory. The statement that the correction is zero with every mechanism declared is the library's
  own exact-law result (the first row of that table), not a new claim.

## 1. The finding, confirmed on main

Seeded fits on law L-S-like data (`tests/unit/test_survival_drtmle.py::sample_frame`), ten folds,
logistic learners, risk at t = 5. "Same" means equal to native on every estimate and interval limit.

| case | native | empty on main | corrected |
| --- | --- | --- | --- |
| every mechanism estimated, n = 1,000 and 4,000 | arms experimental, difference supported, `G32.survival_per_horizon` | same numbers; all three supported, `G51.estimated` | other numbers; all three supported, `G51.estimated` |
| in sample, estimated | all supported, `G30.survival` | same numbers; experimental, no row | experimental, no row |
| bound 0.45 clips 23% to 73% of rows | `truncated_cumulative_plugin`, no interval | same estimates, but status `influence_curve` and an interval | `influence_curve`, experimental |
| no event at visit 1 (constant node) | interval with the boundary supplement | same estimates, but `constant_node_plugin`, no interval | `constant_node_plugin` |
| every mechanism declared | experimental, no row | same numbers; supported, `G51.declared` | within 3e-7; supported, `G51.declared` |

Three faults share one cause: `SurvivalDRTMLE` states what the class does, not what the fit does.

- **F1, the audit finding.** `_support_engine` is a class constant (`longitudinal/drift.py:1663`), read by
  `longitudinal_key` (`_support.py:2774`). An empty fit with an estimated mechanism cites a study of
  another estimator.
- **F2, statuses.** `_truncation_mode` (`longitudinal/estimator.py:10872`) reads the same constant, and
  `_boundary_kind = "drift"` (`drift.py:1667`, read at `estimator.py:11645`) is also a class
  constant. The first lets an empty fit report an interval that native withholds. The second
  withholds one that native reports, for a reason ("its curve subtracts residual-regression terms")
  that is false of it.
- **F3, partly declared fits, found while planning.** `G51.declared` (`_support_rows.py:8074`) lists
  `known_censoring@2` to `@5`, because on a `TimeToEvent` panel nobody is censored at visit 1. The key
  records no fact about visit 1. A wide panel (`LongitudinalData.from_frame`) that is censored at
  visit 1, with that factor estimated and the rest declared, gives the same key. The corrected fit
  then reads `supported` on `G51.declared`, whose limit says the correction is zero, although its
  drift record holds only visits 2 to 5 and $D_R$ is fluctuated and subtracted at visit 1. No study
  measured that mixture.

Point `DRTMLE` does not have F1: its key holds `guard` (`_support.py:2418`). The summary's method name
is right already, because it reads `result.drift` (`longitudinal/_summary.py:90`). So is the memory
guard (`_memory_guard.py:2903`). Partial guards are refused (`drift.py:1832`) and stay refused.

## 2. Scope

**Ships.** The support key, the truncation status and the constant-node status of a
`SurvivalDRTMLE` fit follow the algorithm the fit ran:

| guard | mechanisms | support key | truncation status | constant node |
| --- | --- | --- | --- | --- |
| `("Q", "g")` | all estimated, or all declared | as now | as now (`"off"`) | as now (withheld) |
| `("Q", "g")` | censoring declared at some visits and estimated at others | gains `estimated_censoring@t`, so no row matches | as now | as now |
| `()` | at least one estimated | native's key exactly | native's | native's |
| `()` | all declared | as now, `G51.declared` | native's | native's |

**The declared case keeps `G51.declared`.** With every mechanism held, the corrected loop fluctuates
only the hazard with native's clever covariate and subtracts nothing, so both solve one score
equation and differ only in stopping rule. The study scored both arms and the difference there. That
is the documented equivalence the scope asks to preserve. Measured at n = 1,000, the two differ by at
most 9.1e-6 standard errors ([review](plan-review.md), row check a).

**Statuses always follow the guard.** An empty fit has native's truncation and constant-node statuses
whether or not its mechanisms are declared. At a constant node it reports native's supplemented
interval, and `docs/technical-reference/longitudinal-tmle.md`, "A node with no event", gives its
label: "a supplemented estimate carries the support label its fit already has". The study
`boundary-node-ltmle` measured that supplement on hazard `LTMLE`, the algorithm the fit runs.

**No label is granted beyond measured evidence.** An empty in-sample fit gains `G30.survival`, and
an empty cross-fitted fit's difference gains `G32.survival_per_horizon`. Both are the estimator those
studies fitted, equal in every value (section 5, T1).

**Unchanged.** Every estimate, influence curve and plug-in standard error. What a fit refuses:
`cluster_variance="jackknife"` and `replicate_variance="refit"` stay refused on every
`SurvivalDRTMLE`, because the class accepts the other `LTMLE` settings only at their defaults and
native accepts them. This is why `_support_engine` stays a class constant: the two refusals at
`estimator.py:7097` and `7125` read it. Their text ("the drtmle construction is not" a smooth
finite-dimensional fit) is false of an empty guard, so an empty fit gets its own text (section 4).

**Out of scope.** Giving native a declared-mechanism row. Native reads experimental there, which
understates and does not mislead. The default correction's own statuses are also out of scope.

## 3. Theory

No estimand, influence curve or remainder changes. The linear-remainder check
(`guide/linear-remainder-audit.md`): the empty fit fits no reduced regression on an estimated index,
so it does not have the form. The corrected fit does have it and keeps its present treatment. F3
narrows where that fit reads supported.

## 4. Code

`longitudinal/drift.py`, on `SurvivalDRTMLE`:

```python
def _estimated_censoring(self, data) -> tuple[int, ...]:
    """The visits with a censored eligible unit whose retention is not declared."""

def _every_factor_declared(self, data) -> bool:
    """Whether the treatment and every visit's censoring are declared or hold no censoring."""

def _key_engine(self, data) -> tuple[str, ...]:
    """The engine whose studies measured this fit."""
    if self.guard or self._every_factor_declared(data):
        return self._support_engine
    return ("tmle",)

def _key_qualifiers(self, data) -> tuple[str, ...]:
    """``estimated_censoring@t`` where a drift-keyed fit declares some censoring but not all."""

def _truncation_mode(self) -> str:
    if self.guard:
        return super()._truncation_mode()
    return "auto" if isinstance(self.g_bounds, str) else "fixed"

def _boundary_reach(self, data, plans, **flags) -> str | None:
    if self.guard:
        return "drift"
    return super()._boundary_reach(data, plans, **flags)
```

- `_estimated_censoring` reads `eligible_censoring` (`longitudinal/collaborative.py:439`; `drift.py`
  already uses `all_censored_nodes` from there) and `_known_declarations` (`estimator.py:2010`). It
  must agree with the nodes `paper_view` holds, `no_censoring_nodes | known_censoring_nodes`
  (`drift.py:230`). `_known_declarations` already leaves out a declaration read in the tilted sample,
  which is an estimated factor.
- `_key_qualifiers` returns nothing when the key's engine is `("tmle",)`, so that key equals native's.
  It also returns nothing when no censoring is declared, so `G51.estimated` keys do not change.
- `_boundary_kind` becomes `None` by inheritance, and the class line at `drift.py:1667` goes.
  `tests/unit/test_boundary_node_variance.py:583` reads it and moves to a behavior check.
- Override `_jackknife_configuration_refusal(route)` (`estimator.py:7103`): with a route and an empty
  guard it returns an `API_REDIRECTION` record `EMPTY_GUARD_VARIANCE_REFUSAL`, else `super()`'s answer.
  Text: "SurvivalDRTMLE with guard=() is hazard LTMLE, and this class takes no refitted variance."
  Alternative: "Fit LTMLE(survival_model='hazard'), which takes cluster_variance='jackknife', or
  replicate_variance='refit' with n_folds=1." Both base refusal sites reach this method. It is not in
  `_settings_refusal`, which runs before the base checks and would hide their errors.
- `_truncation_mode`'s base docstring (`estimator.py:10872`) names `SurvivalDRTMLE` as always `"off"`:
  correct it.

`_support.py`, `longitudinal_key` (2702 to 2985): read `_key_engine(data)` when the estimator has it,
else today's expression, and add `_key_qualifiers(data)` to the qualifiers. Document
`estimated_censoring@t` beside `known_censoring@t` in the `SupportKey` docstring (557) and the
`long_row` docstring (`_support_rows.py:5350`). `SUPPORT_QUALIFIERS` gets no entry: it is looked up by
exact name (`_summary/_estimates.py:197`), and the fallback `SUPPORT_KNOWN_FACTORS` already says
"differs in which treatment and censoring mechanisms are declared known". Name the new qualifier in
the comments at `_summary/vocabulary.py:560` and `_estimates.py:200`.

`_support_rows.py`: no row changes. Rewrite the last sentence of `G51.declared`'s limit so that it says
an empty-guard fit reads this row too. Its docstring says when an empty guard leaves `G51`.

Assessment notes that describe a correction that did not run: `validation/_weight_longitudinal.py:1145`
(`IW_SURVIVAL_DRTMLE`) and `validation/_learner_longitudinal.py:495` test the class name. Both add
`and result.drift is not None`.

`path_method` (`validation/_interpretation.py:827`) names the method by class, so an empty fit misses
path evidence measured on hazard `LTMLE`. It returns `"LTMLE"` for a `SurvivalDRTMLE` whose guard is
empty. `fit_configuration` (578) keeps the class name. Its method axis does not separate hazard from
iterated-mean `LTMLE`, so mapping it would give an empty fit a placebo verdict measured on
iterated-mean fits. Native already has that fault, which is row X320. Until it is fixed, an empty
fit reads no verdict through that axis, the hazard E-value limit included, which is the safe side.

## 5. Tests

New module `tests/unit/test_survival_guard_support.py`, library tier. Shared fits are module fixtures.

- **T1, native parity.** For an empty fit with estimated mechanisms: the whole
  `result.config.support_key` equals native's, and for each arm and the difference the estimate,
  influence curve, status, interval, label, row, reason, evidence and limits are equal. `rmst()` is
  equal too, on a fit of horizons 1 to 5. Cases:
  cross-fitted at n = 1,000 and 4,000, in sample, clustered, treatment declared with censoring
  estimated, a clipping bound, and a constant node. Assert the literal expectation as well (arms
  experimental, difference supported on `G32.survival_per_horizon`), so that a change to native
  cannot pass unseen.
- **T2, corrected control.** On the same draws the corrected fit keeps `G51.estimated` on both arms and
  the difference, has drift records, and differs from native by more than 1e-4 in some estimate. This
  shows that T1 separates two algorithms.
- **T3, declared.** Empty and corrected both read `G51.declared` on all three targets at
  n = 1,000 and 4,000, with estimates within 1e-5 and standard errors within 1e-5. Native stays
  experimental. At a constant node the empty declared fit equals native on status, interval and
  `variance_source`, and the corrected one reports no interval.
- **T4, partly declared (F3).** The wide panel of section 1: the corrected fit is experimental with no
  `G51` row, its key holds `estimated_censoring@1`, and the summary prints the plain text of
  section 4. Control: the same panel with nobody
  censored at visit 1 reads `G51.declared`. The empty fit equals native.
- **T5, node agreement.** `_estimated_censoring` equals the visits the fitted drift records do not list
  as held, on the panels of T2, T3 and T4.
- **T6, invalid guards.** `("Q",)`, `("g",)` and `("g", "Q")` raise `CapabilityError` with
  `GUARD_REFUSAL`. The jackknife and refit settings raise the present text on the corrected guard and
  `EMPTY_GUARD_VARIANCE_REFUSAL` on the empty one. On the empty guard, both settings
  together keep the base refusal, and jackknife with `replicate_variance="bogus"` or `alpha=2.0`
  keeps the base error.
- **T7, replay.** `truncation_curve` of an empty fit equals native's in values and statuses, at the
  fitted bound and at a clipping bound. The corrected fit refuses it.
- **T8, notes.** The weight-calibration and learner-assessment notes about the correction appear on the
  corrected fit and not on the empty one. `path_method` gives `LTMLE` on the empty fit and
  `SurvivalDRTMLE` on the corrected one. `fit_configuration(...).method` gives `SurvivalDRTMLE` on both,
  and a two-visit placebo refutation of an empty fit has `passed is None`.
- **T9, study route.** `DRTMLEMethod(guard=())` on a `TimeToEvent` design gives the empty fit's labels.

Mutation controls, each by monkeypatch inside a test that expects the check to fail: `_key_engine`
returns the class constant (T1 labels fail); `_truncation_mode` returns `"off"` (T1 clipping case);
`_boundary_reach` returns `"drift"` (T1 and T3 constant nodes); `_key_engine` always returns `("tmle",)` for
an empty guard (T3 fails); `_key_qualifiers` returns `()` (T4 fails).

Also run: `test_survival_drtmle.py`, `test_known_node_support_keys.py`, `test_support_rows.py`,
`test_measured_targets.py`, `test_measured_target_inventory.py`, `test_boundary_node_variance.py`,
`test_longitudinal_bounds.py`, `test_scope_survival_drtmle.py`, `test_sweep_coverage.py`,
`test_plotting_result_matrix.py`, `test_weight_calibration_survival.py`,
`test_learner_assessment_longitudinal.py`, `test_summary_contract.py`, `test_support_key.py`.

## 6. Studies

None, and no rerun. No committed study fits an empty guard: `tests/studies/survival_dr_tmle.py:226`
fits the default guard and native. Its two configurations declare all mechanisms or none, so no
study key gains `estimated_censoring@t`. `tests/studies/support_cases.py:3079` keeps both `G51` cases.
Coverage of the arm risks of native cross-fitted hazard LTMLE is X316's question.

## 7. Plots and assessment

No new class, engine, target, family or estimand. The one new key value is the qualifier
`estimated_censoring@t`. Every plot reads estimates and statuses. An empty fit now has the statuses of
a native fit, which every plot already draws or refuses, so the plot matrix and
`KINDS` are unchanged. `truncation_curve` on an empty fit is supported (T7). Refutation reads
the class name through `fit_configuration`, which does not change. Simulated confounding and the
restricted means refuse on `result.drift`, which is `None` on an empty fit today, so they do not change.

## 8. Docs

- `docs/technical-reference/dr-tmle/theorem.md` 777 to 784: which row an empty guard reads, by declared
  mechanisms, and the partly declared case.
- `docs/technical-reference/longitudinal-tmle.md` 168: a guarded `SurvivalDRTMLE` does not read the
  truncation status, and an empty guard does.
- `longitudinal-tmle.md` near 2117, what the support key names: add `estimated_censoring@t`. The same
  page, "A node with no event": the supplement also reaches an empty-guard `SurvivalDRTMLE`.
- `docs/technical-reference/scope-and-refusals.md` 950 to 976: the new refusal's row.
- `docs/technical-reference/inference.md`: the constant-node section, if it names the drift-corrected
  fit without its guard.
- The `guard` parameter text of `SurvivalDRTMLE`, and of `DRTMLEMethod` where it describes a
  time-to-event design.
- Then `python -m tests.docs_impact` and the pages it lists. A new test module joins `tests/docs_map.py`
  or a tier list only if those files ask for it.

## 9. Order and overlap

One PR: hooks and key, tests, notes, docs. Checked against the open PRs on 2026-12-23. #1269, #1273,
#1275, #1276 and #1278 edit `_support.py`, but none edits `longitudinal_key`. #1269 and #1273 edit
`estimator.py` away from `_truncation_mode` and `_boundary_reach`. None edits `drift.py` or
`theorem.md`. #1277 and #1279 touch neither area. This row waits for none of them. Conflicts should
be textual only. #1269 adds a clustered condition to longitudinal records, which T1's clustered case
will compare without change, because it compares with native.

## 10. Nuisances

The plan ships no learner and reads no learner's class or settings. The new qualifier reads which
factors the data declare, which is a property of the design.

## 11. Open questions

None for Eric. Recommended and adopted above: keep `G51.declared` for the empty declared fit, and keep
the jackknife and refit refusals.
