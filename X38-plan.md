# X38 plan: long-panel adapter and policy history (rev 2)

Rev 2 adopts every finding of X38-plan-review.md (2 blockers, 4 majors, 9 minors, 1 nit).
Changed sections are marked [rev 2].

Row: docs/roadmap.md "X38. Long-panel adapter and policy history" (main at bb7a0ce5).
Milestone B1. Readiness: no new theory. Dependency: none. Branch:
`claude/project-thread-osmtic` in cleverly-tmle, from bb7a0ce5.

## 0. What ships today (read before planning)

| fact | where |
| --- | --- |
| `LongitudinalData.from_frame` reads one wide row per unit. Roles: `outcome` (str / per-node list / cause mapping), `treatment` (per-node list; vector nodes; one str = held decision), `baseline`, `time_varying` (one block per node), `censoring` (one column per node), `id` (cluster), weights, `continuous_treatment`, known `treatment_probabilities` / `censoring_probabilities`. It validates and calls `_build`. | `src/cleverly/longitudinal/data.py:276` |
| `from_time_to_event` is the precedent for a second constructor plus a study design (`TimeToEvent`) whose `prepare()` calls it. | `data.py` ~670, `study.py:906` |
| A rule reads `history_frame(t)` = `[W, L_1..L_t]` by name (`history_names`). A policy density reads `policy_frame(t)` = history plus earlier treatments under `treatment_names`. Neither frame holds `A_t`, a censoring column, the outcome or a later column. Omission is the enforcement. | `data.py:1537-1600` |
| A rule that reads a column measured later raises `DataError` naming the node and the columns it had. | `regimen.py:479` (`_evaluate`) |
| `numeric covariates only`: `matrix_from_columns` casts to float. Constant or duplicated `L_t` columns are dropped per node (`dropped_covariates`). | `data.py:1030-1050` |
| Persistence: `serialize._write` runs `joblib.dump(result)`. A result whose regimen holds a lambda, a closure or a notebook (`__main__`) function fails with the generic "not joblib-serializable" `TypeError`, or loads only in the process that defined the function. The user guide's own dynamic-rule example (`docs/user-guide/longitudinal.md:57`) uses a lambda, so that documented result cannot be saved. Probe: module-level `def` rule saves; lambda rule fails (`/tmp/claude-0/x38/probe_save.py`, 2026-10-14). | `src/cleverly/estimators/serialize.py:54` |
| joblib 1.6 requires `cloudpickle>=3.0`; cleverly declares `joblib>=1.3` only. | `uv.lock`, `importlib.metadata.requires("joblib")` |

No estimator, influence curve, target or study changes. Every number a fit computes on an adapted
panel is the number it computes on the equivalent wide frame. So no registered study moves, and
the row registers no study (acceptance is unit tests). No interval claim changes, so the
linear-remainder check does not apply.

## 1. Deliverables

### 1.1 `LongitudinalData.from_long_panel`

```python
LongitudinalData.from_long_panel(
    data, *, unit, time, treatment, baseline, time_varying=(), censoring=None,
    outcome=None, event=None, times=None, cluster=None, weights=None,
    weights_type="probability", weights_estimated=False, family="auto",
    continuous_treatment=False, treatment_probabilities=None,
    censoring_probabilities=None,
)
```

| role | long-panel meaning | wide node it becomes |
| --- | --- | --- |
| `unit` | the customer ID; one trajectory per value | the row of the container (`unit_ids`) |
| `time` | the decision time; sortable values | node index `t = 1..T` in the order of the grid |
| `times` | optional declared grid; default: sorted unique observed times | the node order; a time not in the grid is refused |
| `treatment` | one column (or a list: a vector node) holding the decision at that row | `"{column}@{t}"` per node, labels preserved |
| `time_varying` | columns measured at that row **before** the row's decision | block `t`: `"{column}@{t}"` |
| `baseline` | unit-level columns measured before the first decision | `W`, original names |
| `censoring` | `1` when the unit is still observed after the row's decision | `"{column}@{t}"` |
| `outcome` | end-of-study outcome, one value per unit (repeated on rows or on some rows only) | `outcome`, original name |
| `event` | per-row event indicator (survival), or `{cause: column}` (competing risks) | `"{column}@{t}"` per cause |
| `cluster` | account or store ID, constant within a unit | `id=` of the cluster contract |
| `weights` | unit-level weight | `weights=` |
| `treatment_probabilities` | `{level: column}` holding `P(A_t = level | past)` on each row | per-node mapping |
| `censoring_probabilities` | one column with `P(C_t = 1 | past)` on each row | per-node mapping |

Exactly one of `outcome` and `event` is required. `continuous_treatment=True` declares every node
continuous (a dose column); a vector treatment node stays categorical, as on the wide path.

**Names.** A generated name is `"{column}@{t}"` with `t` the node index, which is the index every
error message, `history_names(t)` and the docs already use. The original decision-time labels are
kept in the layout (1.3) and reported. The node index, not the label, goes into names because
labels can be dates or floats and their `str()` is not a stable column name. A generated name that
collides with a declared column is refused with both names.

**Implementation.** Reshape with numpy, not a dataframe group-by, so pandas and polars share one
path: read each role column with `column_array`, map units to sorted unique IDs
(`np.unique(..., return_inverse=True)`), map times to grid positions, scatter into `(n_units, T)`
arrays, build a wide frame in the input backend with `frame_from_dict`, and call `from_frame` with
the generated roles. Then attach the layout and `unit_ids` with `dataclasses.replace`. Delegating to
`from_frame` means every existing check (monotone censoring, nothing after censoring, absorbing
events, outcome missing only through censoring, presence of covariates at at-risk rows, known
mechanism validation) runs unchanged, and the wide-equivalence acceptance holds by construction
for the arrays. The test still checks it end to end (2).

**Unit order.** Rows of the container follow the sorted unique unit IDs. Unsorted input therefore
gives the same container as sorted input. IDs that do not sort (mixed types) are refused.

### 1.2 Refusals, all before any learner, each naming the unit and the times

| condition | refusal |
| --- | --- |
| a missing unit ID or decision time | `DataError` naming the column and the count of rows |
| two rows with the same `(unit, time)` | `DataError` naming the first duplicated unit and time and the count |
| a time outside a declared `times=` grid | `DataError` naming the value |
| a unit whose first row is not at the first grid time (late entry) | `DataError`: late entry is a different observation scheme |
| a gap: a unit with rows at grid times `s < u` but not at a grid time between | `DataError` naming the unit and the missing time ("intermittent observation is not censoring") |
| rows stop before the last grid time with no censoring `0`, no event, and the outcome declared at the end | `DataError` naming the unit and its last time, with the instruction to declare `censoring=` |
| a row after the row with censoring `0`, or after the event row | `DataError`: data after leaving the study (the wide check says the same; the long message names the unit and time) |
| a unit-level column (`baseline`, `cluster`, `weights`, `outcome`) with more than one distinct non-missing value within a unit | `DataError` naming the column and unit. For `baseline` the message says a varying column is time-varying, and reading a later value as `W` would let a rule read the future. For `outcome` it says an end-of-study outcome holds one value per unit, and a per-row outcome is `event=` (survival) or needs a declared summary |
| one column declared in two roles (for example the outcome as a time-varying covariate) | `DataError` naming the column. This is what keeps a final outcome out of every history frame |
| a column containing `@` that would collide with a generated name | `DataError` naming both |
| [rev 2, B2] a non-missing event value on a row whose censoring value is 0 | `DataError` naming the unit, the time and the order `A_t, C_t, Y_t`. It states the two encodings: an event at `t` is `censoring = 1, event = 1`; a loss after an event-free interval is `censoring = 0` with the event missing. The same refusal is added to the wide path in `_read_followup` (any non-missing event value on a row with `C_t = 0`), because that path silently drops it today |
| [rev 2, M1] a `baseline` or `time_varying` column whose per-unit values equal the end-of-study outcome on every unit with an observed outcome, or (survival) an `L` column equal to the same row's event indicator on every at-risk row | `DataError` naming both columns: the column is the outcome under another name, and a rule could read it |
| [rev 2, M1] a `baseline`, `cluster` or `weights` value missing on the unit's first row but present later | `DataError` naming the unit and the first time with a value: a unit-level column is measured before the first decision |
| [rev 2, m6] the unit or time column declared in another role; unsortable (mixed-type) unit IDs or times | `DataError` naming the column |
| [rev 2, m8] a treatment that is constant within every unit over its rows, with `T > 1` | `DataError`: this is one baseline decision held over every node; build the wide frame and declare it with `treatment="A"` (held design) |

[rev 2, M4] A time-varying column that is missing on every row at each node of a **leading** run
(a lag that does not exist before its first value) is left out of those nodes' blocks.
`PanelLayout.omitted` records each `(column, node)` and the summary reports it beside
`dropped_covariates`. A column that is missing on every row at a node **after** it was first
observed (a recording outage) is refused, naming the column and the node, because dropping it
would remove a confounder from that node's adjustment set. A column missing on **some** at-risk
rows at a node is refused by the existing presence check.

[rev 2, B2] The wide-path change to `_read_followup` could move a registered study only if a study
generator writes an event on a censored row. The review's probe found none for
`make_longitudinal`, `make_longitudinal_survival` and `make_longitudinal_weighted`; the
implementer also checks the generators in `tests/studies/point_survival_common.py`,
`canonical_known_node_mechanisms.py`, `canonical_ltmle.py`, `ltmle_crossfit_properties.py` and
`categorical_longitudinal_common.py`, and records the result in X38-progress.md. If any writes
one, that study is regenerated in this row.

**Future values.** Code cannot tell from data whether a column labelled as time-varying was
measured before the row's decision. The contract states it: `time_varying` columns are measured
before that row's decision. A measurement taken after the decision (the response to the offer at
`t`) belongs to row `t + 1`; the docs give the one-line `groupby(unit).shift()` that moves it. The
refusals above close the leaks that data can show: a varying or late-recorded "baseline", an
outcome declared in a second role or copied under another name, an event dropped on a censored
row, and a rule that reads a later node (the existing `_evaluate` refusal, tested on an adapted
panel).

[rev 2, m7] A lagged-treatment column (`groupby(unit).shift()` of the treatment) declared as
time-varying is not a leak. Among the followers of a deterministic plan it equals the arm the plan
assigned, and non-followers are masked. Under a policy or an MTP the earlier observed arm is the
history `policy_frame` already exposes (`regimen.py:35-44`). The guide says so.

### 1.3 The layout and the inverse

New frozen dataclass `PanelLayout` (in `data.py`, exported from `cleverly.longitudinal`):
`unit` (column name), `time` (column name), `decision_times` (tuple of the original labels, in node
order), and the long column name of each role (`treatment` components, `time_varying`, `censoring`,
`outcome` or `event` by cause, `baseline`, `cluster`, `weights`), [rev 2] `cluster_labels` (the
original cluster IDs in `np.unique` order, which `encode_clusters` codes index) and `omitted`
(the leading-run omissions of M4). New container fields:
`panel: PanelLayout | None = None` (shared) and `unit_ids: Any | None = None` (row field: one ID per
row). Both go into `_ROW_FIELDS` / `_SHARED_FIELDS`. [rev 2, m1] `subset` lists row fields by
hand (`data.py:1334-1344`), so add `unit_ids` there explicitly, and add a non-identity subset test
on `unit_ids`.

`LongitudinalData.to_long_panel()` returns one row per unit and node at which the unit is in the
study (uncensored and event-free before the node), sorted by unit then time, in the backend the data
came from. Columns: the unit and time columns (original labels), baseline, time-varying covariates,
the treatment labels (vector nodes split back into their component columns, continuous doses as
numbers), censoring if declared, the outcome repeated on every row of the unit (missing when
censored) or the per-row event indicators. It refuses a container that `from_long_panel` did not
build. Documented differences from the input: weights come back normalized to mean one; a
covariate dropped at a node (constant or duplicated there) comes back missing at that node; known
probability columns are not returned. [rev 2, m2] Cluster IDs come back as the original labels,
from `PanelLayout.cluster_labels`.

### 1.4 Policy history [rev 2, B1 and m9]

A rule at node `t` reads `history_frame(t)`, whose columns on an adapted panel are the baseline
names and `"{column}@{s}"` for `s <= t`. A policy density reads `policy_frame(t)`, which adds
`"{treatment}@{s}"` for `s < t` (a vector node keeps its `"+"`-joined name,
`"offer@1+channel@1"`). Nothing about what the frames hold changes. The `history_frame` docstring
and the user guide gain the panel naming.

Rev 1's `latest(frame, column)` is dropped: when `_build` screens out a constant or duplicated
`L_t`, it silently read `L_{t-1}` (review B1, `drop_probe.py`). Instead, a new helper
`cleverly.longitudinal.each_node(rule, n_times)` returns a tuple of `n_times` callables. Node `t`
calls `rule(frame, t)`. One function then serves every node and names its column explicitly:

```python
DynamicRegimen("engaged", each_node(lambda h, t: np.where(h[f"eng@{t}"] > 0, "offer", "none"), 3), rule_kind="known")
```

A screened-out or absent `eng@t` raises `KeyError`, which `_evaluate` re-raises as `DataError`
naming the node and its columns. The callables are instances of a small frozen dataclass
`NodeRule(rule, time)` with `__call__` and a `__name__` property (`"{rule name}@{t}"`), so
`describe_plan` prints them and they pickle. A policy density per node is written as a tuple
comprehension of `Stochastic` nodes, each wrapping a `NodeRule`. Witnesses: a rule built with `each_node` and the hand-written per-node tuple give
identical assignments; on a panel where `eng@2` is constant among at-risk rows, the `each_node`
rule raises; a mutation that reads `eng@{t-1}` gives a different assignment.

### 1.5 Policy definitions through persistence [rev 2, M2 and M3]

Replace `joblib.dump(result, stream)` in `serialize._write` (`serialize.py:63`) with
`cloudpickle.dump(result, stream, protocol=...)` (the protocol joblib uses). Keep the header write
and the loader (`joblib.load`, which reads a plain pickle stream) unchanged. cloudpickle pickles
importable functions and classes by reference, as today, and lambdas, closures and `__main__`
objects by value, with one memo for the whole graph. So shared callables stay shared, dataclass
equality and copy semantics of the policy objects do not change, and user-written intervention
classes in a notebook are covered. Probe evidence: review M2 (`whole_probe.py`, `fresh_save.py`,
`fresh_load.py`).

Consequences:

- Add `cloudpickle>=3.0` to the core dependencies and refresh `uv.lock` (the lock pins joblib
  1.5.3, which does not require cloudpickle, so this adds a locked package; review m5).
- The `TypeError` text says that importable objects are saved by reference and other callables
  by value, and that a by-value callable loads only under the same Python minor version. The
  persistence docs say the same.
- `test_non_picklable_components_fail_at_save` and `test_a_failed_save_keeps_the_earlier_artifact`
  switch to a genuinely unpicklable component (an attribute holding a `threading.Lock`). The
  monkeypatch in `test_a_failed_destination_write_preserves_the_os_error_and_earlier_artifact`
  targets the new dump call.
- Learners defined in `__main__` become saveable as a side effect. Trust model unchanged: the
  artifact was already arbitrary code.

### 1.6 Study design and estimation entry points

New design `LongPanel` in `study.py` (exported from `cleverly`), mirroring `TimeToEvent`: frozen
dataclass with the `from_long_panel` roles, `prepare()` calling it, `_check_prepared` reconciling a
prepared container's `panel` layout with the declared roles. Add it to the two
`isinstance(design, (LongitudinalTreatment, TimeToEvent))` sites (`study.py:2733`, `:2870`) and to
the type unions and docstrings that list designs. `LTMLE.fit` / `SDR.fit` / `IPSI.fit` already accept
a prepared `LongitudinalData`; nothing new there.

[rev 2, m3] `LongPanel` has an `outcome` attribute, as `TimeToEvent` does (`study.py:1019-1022`),
because `_identify_longitudinal` reads `design.outcome` (`study.py:2900`): the outcome column, or
for `event=` the event column (cause mapping: the tuple of per-cause columns, as the wide design
spells it).

Summary: a fit on an adapted panel adds one settings line, `decision times: <labels> (column
'<time>'), unit column '<unit>'`, from `config`. Add `decision_times` and `unit_name` to the result
config, set from `data.panel` (None otherwise).

## 2. Tests (new `tests/unit/test_long_panel.py`, plus edits)

| test | checks |
| --- | --- |
| round trip | long -> container -> `to_long_panel()` equals the canonical input (pandas and polars), with irregular censoring (units leaving at different nodes), unsorted rows and shuffled units, string treatment labels, a vector node and a survival `event=` variant |
| unsorted invariance | shuffled input gives a container equal field by field to sorted input |
| refusals | one test per row of 1.2, each failing if the check is removed: missing unit or time, unsortable IDs, duplicate rows, a time outside `times=`, late entry, a gap, rows stopping without censoring, rows after censoring, varying baseline / cluster / weights / outcome, late-recorded baseline, a role used twice (including the unit and time columns), an outcome copy under another name, an event copy in `L`, an event on a censored row (long and wide), a later all-missing node, a constant-within-unit treatment, a name collision |
| a rule that reads the future | on an adapted 3-node panel, a rule reading `"L@3"` at node 2 raises the `_evaluate` `DataError`; the `each_node` witnesses of 1.4 |
| history names | `history_names(t)` and `policy_names(t)` on an adapted panel equal the documented names, including a vector node; a leading all-missing lag is absent from block 1, present later, and recorded in `PanelLayout.omitted` and the summary |
| wide equivalence | `LTMLE` on the adapted panel and on the hand-built equivalent wide frame: estimates, standard errors and influence curves equal (`rtol=1e-12`), with censoring, a dynamic rule using `latest`, and a nonzero targeting update asserted (witness that the comparison is not between two untargeted fits). Same for `SDR` with one static plan |
| study path | `CausalStudy(frame, LongPanel(...)).identify(...).estimate(...)` matches the direct fit; a prepared container whose layout disagrees with the design is refused |
| persistence | [rev 2, M3] subprocess A (a script, so the rules live in `__main__`) fits on an adapted panel with a lambda rule, a closure-based `Stochastic` node and an `each_node` rule, and saves; subprocess B loads it, re-evaluates every regimen's `(n, T)` assignment on the restored data and compares it with the assignment A wrote beside the artifact (behavioural comparison, not `==` on callables); `to_long_panel()` round-trips; the summary carries the decision-times line. Control: the same script with the dump monkeypatched back to `joblib.dump` fails to save. In-process: a callable shared by two regimens is one object after `loads(dumps(...))` |
| subset | `subset` on a non-identity index carries `unit_ids` |
| field cover | `_ROW_FIELDS`/`_SHARED_FIELDS` cover test updated for `unit_ids` and `panel` |

## 3. Documentation

| file | change |
| --- | --- |
| `docs/user-guide/longitudinal.md` | new section "Read a long panel" after "Declare temporal roles": the role table, the naming, the convention for post-decision measurements, `latest`, `to_long_panel`, the refusals table. Rewrite the Persistence section: policy callables are saved by value. Example runs in the fast tier with explicit learners |
| `docs/user-guide/results-assessment.md` persistence section | callables saved by value; the same-Python-minor-version condition |
| [rev 2, m4] `docs/technical-reference/scope-and-refusals.md` | the new refusals, beside the `from_time_to_event` rows (`:331`, `:362`); the wide-path event-on-censored-row refusal |
| [rev 2, m4] `docs/technical-reference/longitudinal-tmle.md` | the long-panel input layout beside the wide and time-to-event layouts (`:428`, `:463`) |
| [rev 2, m4] `tests/unit/test_estimator_contract.py:166` | add `LongPanel` to the pinned `cleverly.__all__` |
| [rev 2, m8] guide | the evidence covers two nodes now and three to five after X39; every `L_t` block accumulates into the history design, so long horizons cost data; `times=` cannot coarsen a grid; the lagged-treatment note of m7 |
| `docs/api/study-design.md`, `docs/api/object-index.rst` | `LongPanel`, `LongitudinalData.from_long_panel`, `LongitudinalData.to_long_panel`, `PanelLayout`, `each_node`. Publish the methods, not the whole class: `from_frame`'s docstring uses the loose `name:` form that numpydoc validation rejects (review m4) |
| `docs/roadmap.md` | delete the X38 section and its milestone row; update references in X41 ("After X38") and X42 (dependency) |
| docstrings | numpydoc; `Examples` only if the object is on the task spine (`EXAMPLE_TARGETS`); add `LongPanel` and `from_long_panel` there, since they are a primary entry point |
| prose ledger | `python -m tests.prose --update`, judge findings |

## 4. Order of work

1. `PanelLayout`, fields, `from_long_panel`, refusals, `to_long_panel`, `latest`; tests 2 rows 1-5.
2. `LongPanel` design and summary line; study-path test.
3. Persistence (`__reduce__`, dependency, lock); persistence tests.
4. Docs, roadmap, prose ledger, `nox -s docs`, ruff, mypy, fast suite in the background.
5. Implementation review (Opus, medium per the usage control), remediation, PR, CI, merge.

## 5. Open questions (answered in review, adopted in rev 2)

- Q1. Node index in generated names; labels in the layout and the summary.
- Q2. No alias column. `latest` is replaced by `each_node` (B1).
- Q3. Whole-result cloudpickle dump (M2).
- Q4. Leading run only; later all-missing nodes refused; omissions reported (M4).
