# X38 plan: long-panel adapter and policy history (rev 1)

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

A time-varying column that is missing on **every** row at a node (a lag that does not exist at the
first decision) is left out of that node's block; `history_names(t)` shows it. A column that is
missing on **some** at-risk rows at a node is refused by the existing presence check. This is the
one place the adapter decides content, and the docs and a test name it.

**Future values.** Code cannot tell from data whether a column labelled as time-varying was
measured before the row's decision. The contract states it: `time_varying` columns are measured
before that row's decision. A measurement taken after the decision (the response to the offer at
`t`) belongs to row `t + 1`; the docs give the one-line `groupby(unit).shift()` that moves it. The
refusals above close the leaks that data can show: a varying "baseline", an outcome declared in a
second role, and a rule that reads a later node (the existing `_evaluate` refusal, tested on an
adapted panel).

### 1.3 The layout and the inverse

New frozen dataclass `PanelLayout` (in `data.py`, exported from `cleverly.longitudinal`):
`unit` (column name), `time` (column name), `decision_times` (tuple of the original labels, in node
order), and the long column name of each role (`treatment` components, `time_varying`, `censoring`,
`outcome` or `event` by cause, `baseline`, `cluster`, `weights`). New container fields:
`panel: PanelLayout | None = None` (shared) and `unit_ids: Any | None = None` (row field: one ID per
row). Both go into `_ROW_FIELDS` / `_SHARED_FIELDS`, so `subset` indexes `unit_ids` and the field-cover
test passes.

`LongitudinalData.to_long_panel()` returns one row per unit and node at which the unit is in the
study (uncensored and event-free before the node), sorted by unit then time, in the backend the data
came from. Columns: the unit and time columns (original labels), baseline, time-varying covariates,
the treatment labels (vector nodes split back into their component columns, continuous doses as
numbers), censoring if declared, the outcome repeated on every row of the unit (missing when
censored) or the per-row event indicators. It refuses a container that `from_long_panel` did not
build. Two documented differences from the input: weights come back normalized to mean one, and a
covariate dropped at a node (constant or duplicated there) comes back missing at that node.

### 1.4 Policy history

A rule at node `t` reads `history_frame(t)`, whose columns on an adapted panel are the baseline
names and `"{column}@{s}"` for `s <= t`. A policy density reads `policy_frame(t)`, which adds
`"{treatment}@{s}"` for `s < t`. New helper `cleverly.longitudinal.latest(frame, column)` returns
the column `"{column}@{s}"` with the largest `s` in `frame`, so one rule can be written for every
node: `lambda h: latest(h, "engagement") > 0`. In a policy frame `latest(q, "offer")` is the
previous offer. It raises `KeyError` naming the column when no `@` column exists, and reads only
the frame it is handed, so it cannot reach a later node.

Nothing about what the frames hold changes. The `history_frame` docstring and the user guide gain
the panel naming.

### 1.5 Policy definitions through persistence

Give the policy objects that hold user callables a `__reduce__` that pickles their fields with
`cloudpickle`: `DynamicRegimen`, `Rule`, `Stochastic`, and the `policy.py` classes with callable
fields (`ModifiedPolicy`, `Piecewise`; the implementer lists them from `interventions/policy.py`).
cloudpickle pickles an importable function by reference, as today, and a lambda, closure or
`__main__` function by value. So a saved result keeps the code of each rule, density and map it was
fitted with, and a restored result re-evaluates its regimens on new data. The restore path skips
`__post_init__` (the object was validated when built) and sets the fields with `object.__setattr__`.

Add `cloudpickle>=3.0` to the core dependencies (joblib 1.6 already requires it) and refresh
`uv.lock`. Learners and other components keep today's contract (importable and pickle-compatible),
and `test_non_picklable_components_fail_at_save` keeps passing unchanged. `serialize.py`'s error
text keeps naming "nuisance estimators and custom callables" but says that policy callables are
saved by value. Trust model unchanged: the artifact was already arbitrary code (joblib), and the
docs already say to load only trusted files.

Alternative considered: a code-free description record plus a clearer save refusal for lambdas. It
keeps the documented lambda examples unsaveable and loses the ability to re-evaluate a restored
policy, so it is the weaker option.

### 1.6 Study design and estimation entry points

New design `LongPanel` in `study.py` (exported from `cleverly`), mirroring `TimeToEvent`: frozen
dataclass with the `from_long_panel` roles, `prepare()` calling it, `_check_prepared` reconciling a
prepared container's `panel` layout with the declared roles. Add it to the two
`isinstance(design, (LongitudinalTreatment, TimeToEvent))` sites (`study.py:2733`, `:2870`) and to
the type unions and docstrings that list designs. `LTMLE.fit` / `SDR.fit` / `IPSI.fit` already accept
a prepared `LongitudinalData`; nothing new there.

Summary: a fit on an adapted panel adds one settings line, `decision times: <labels> (column
'<time>'), unit column '<unit>'`, from `config`. Add `decision_times` and `unit_name` to the result
config, set from `data.panel` (None otherwise).

## 2. Tests (new `tests/unit/test_long_panel.py`, plus edits)

| test | checks |
| --- | --- |
| round trip | long -> container -> `to_long_panel()` equals the canonical input (pandas and polars), with irregular censoring (units leaving at different nodes), unsorted rows and shuffled units, string treatment labels, a vector node and a survival `event=` variant |
| unsorted invariance | shuffled input gives a container equal field by field to sorted input |
| refusals | one test per row of 1.2: duplicate rows, a gap, late entry, rows stopping without censoring, rows after censoring, varying baseline, varying outcome, a role used twice, a time outside `times=`, a name collision |
| a rule that reads the future | on an adapted 3-node panel, a rule reading `"L@3"` at node 2 raises the `_evaluate` `DataError`; `latest` reads only the current node (nonzero witness: a rule built with `latest` and one written per node with explicit names give identical assignments, and a mutation that reads `"L@{t+1}"` differs) |
| history names | `history_names(t)` and `policy_names(t)` on an adapted panel equal the documented names; an all-missing lag at node 1 is absent from block 1 and present later |
| wide equivalence | `LTMLE` on the adapted panel and on the hand-built equivalent wide frame: estimates, standard errors and influence curves equal (`rtol=1e-12`), with censoring, a dynamic rule using `latest`, and a nonzero targeting update asserted (witness that the comparison is not between two untargeted fits). Same for `SDR` with one static plan |
| study path | `CausalStudy(frame, LongPanel(...)).identify(...).estimate(...)` matches the direct fit; a prepared container whose layout disagrees with the design is refused |
| persistence | a fit with a lambda rule, a closure-based `Stochastic` node and a `latest` rule saves and loads; the restored regimens re-evaluate to the same `(n, T)` assignment on the restored data; a subprocess load (fresh interpreter) of an artifact whose rule was defined in `__main__` succeeds and re-evaluates; `to_long_panel()` on the restored data equals the original; the summary carries the decision-times line |
| field cover | `_ROW_FIELDS`/`_SHARED_FIELDS` cover test updated for `unit_ids` and `panel` |

## 3. Documentation

| file | change |
| --- | --- |
| `docs/user-guide/longitudinal.md` | new section "Read a long panel" after "Declare temporal roles": the role table, the naming, the convention for post-decision measurements, `latest`, `to_long_panel`, the refusals table. Rewrite the Persistence section: policy callables are saved by value. Example runs in the fast tier with explicit learners |
| `docs/user-guide/results-assessment.md` persistence section | one sentence on policy callables |
| `docs/api/study-design.md`, `docs/api/object-index.rst` | `LongPanel`, `from_long_panel`, `to_long_panel`, `PanelLayout`, `latest` |
| `docs/roadmap.md` | delete the X38 section and its milestone row; update references in X41 ("After X38") and X42 (dependency) |
| docstrings | numpydoc; `Examples` only if the object is on the task spine (`EXAMPLE_TARGETS`); add `LongPanel` and `from_long_panel` there, since they are a primary entry point |
| prose ledger | `python -m tests.prose --update`, judge findings |

## 4. Order of work

1. `PanelLayout`, fields, `from_long_panel`, refusals, `to_long_panel`, `latest`; tests 2 rows 1-5.
2. `LongPanel` design and summary line; study-path test.
3. Persistence (`__reduce__`, dependency, lock); persistence tests.
4. Docs, roadmap, prose ledger, `nox -s docs`, ruff, mypy, fast suite in the background.
5. Implementation review (Opus, medium per the usage control), remediation, PR, CI, merge.

## 5. Open questions for the plan review

- Q1. Node index or original time label in generated names (chosen: index, labels in the layout).
- Q2. `latest` as a helper versus an alias column in the frame (chosen: helper; an alias would break
  the `history_names` <-> matrix correspondence that `test_the_history_names_are_the_history_columns`
  pins).
- Q3. By-value persistence scope (chosen: policy objects only, not learners).
- Q4. The all-missing-lag rule in 1.2.
