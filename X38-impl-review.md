# X38 implementation review

Reviewed: `git diff bb7a0ce5..370374e` on `claude/project-thread-osmtic` (db10bcc code and tests,
370374e docs). Reviewer: Opus, adversarial pass, 2026-10-14.

**Verdict: fix and re-review** (finding 1 changes which columns enter a node's history on
ordinary data; finding 2 is a refusal the row's acceptance item 4 relies on).

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 1 |
| minor | 4 |
| nit | 2 |

## Findings

### 1. blocker: the node order is the sort order of the time labels, even for strings and a declared `times=`

Evidence. `panel.py:284` maps the times through `np.unique`, and `panel.py:288-292` sorts a
declared `times=` the same way. String labels therefore take lexicographic order. Probe
`/tmp/claude-0/x38/impl-review/probe1.py`:

```
[string week labels default] OK: ('w1', 'w10', 'w2', 'w3', 'w4', 'w5', 'w6', 'w7', 'w8', 'w9')
[declared times order jan/feb/mar] OK: ('feb', 'jan', 'mar')
```

Week 10 becomes node 2. Every later node's history then holds `eng@2`, which is week 10's value,
so a rule at week 2 reads week 10 and the fit adjusts for future covariates. The container builds
without a message. A declared `times=["jan", "feb", "mar"]` is silently reordered, and the docs
say so in a way that hides it: `times` is "the decision times, in any order"
(`data.py` docstring; `docs/user-guide/longitudinal.md` role table), and `time=` "Values must
sort". This is the leak the roadmap row's item 2 ("Preserve temporal order") and item 4 forbid.
`LongPanel._check_prepared` compares `tuple(sorted(self.times))` (`study.py`), so it has the same
assumption. No test reads a panel with `times=` accepted (only the refusal,
`test_refuses_a_time_outside_the_declared_grid`).

Remediation.
- A declared `times=` is the node order as given. Do not sort it. Refuse duplicates as now.
- Without `times=`, accept only numeric, datetime or timedelta time columns (numpy kind
  `iufmM`, or pandas/polars temporal). Refuse string, categorical and mixed object labels with a
  `DataError` that asks for `times=` in time order (or an ordered categorical's categories, if
  you choose to support that explicitly).
- `_check_prepared`: compare `tuple(self.times)` to `layout.decision_times` without sorting.
- Tests: a string-label panel without `times=` is refused; the same panel with
  `times=["w1", ..., "w10"]` gives `decision_times` in that order and `history_names(2)` built from
  week 2; a deliberate mutation that sorts the declared grid fails that test.
- Docs: the role table and the docstring say that `times=` gives the node order and that
  undeclared labels must be numbers or dates.

### 2. major: the outcome-copy refusal misses a copy recorded on only some rows, and the final outcome then reaches `history_frame(T)`

Evidence. `_refuse_outcome_copies` (`panel.py:735-747`) compares the row values of each covariate
with the outcome on every row where the outcome is recorded (`np.array_equal(values[rows],
target[rows])`). A covariate that is missing on any of those rows never compares equal. Two
encodings the docs allow defeat it:

- Outcome and copy recorded on the last row only (`outcome=` is "one value per customer, on any
  of its rows"). The copy is a time-varying column whose leading run is missing, so the M4 rule
  omits it at nodes 1 to T-1 and keeps it at node T. Probe
  `/tmp/claude-0/x38/impl-review/probe3.py`:
  ```
  built; omitted: (('final', 1), ('final', 2))
  history at node 3: ('w', 'l@1', 'l@2', 'l@3', 'final@3')
  final@3 equals outcome: True
  ```
- A baseline copy recorded on the first row only (allowed by `_unit_level`: "A unit may leave the
  column missing on some rows"). Probe2 case "outcome copy only on first row": built, with
  `baseline_names == ('w', 'leak')`.

The plan's M1 specifies a comparison of **per-unit** values. The scope page claims the reader
refuses "a long-panel covariate that equals the outcome, or the row's event, on every row where it
is recorded", which the code does not do.

Remediation. Compare per unit, over units where both are recorded. For a baseline column use the
`_unit_level` result already in `payload`. For a time-varying column, compare the outcome with the
covariate on each row where both are recorded, and refuse when every such row is equal and the
column is recorded for the units carrying at least two distinct outcome values (keep the
constant-outcome guard). Add both encodings above as tests, and a mutation control (row-level
comparison) that fails them. Align the scope-page sentence with the rule actually applied.

### 3. minor: `LongPanel._check_prepared` does not reconcile the known mechanisms

Evidence. `LongitudinalTreatment` and `TimeToEvent` compare `treatment_probabilities` and
`censoring_probabilities` with the prepared container (`study.py:878-884`, `:1064`).
`LongPanel._check_prepared` does not, so a container built without known probabilities and
passed with a design that declares them (or the reverse) is accepted, and the fit uses the
container's mechanism silently.

Remediation. Add the two comparisons (the generated per-node column names come from
`node_name(column, t)`), and one case to `test_the_study_path_matches_the_direct_fit`.

### 4. minor: the user guide says every refusal message names the unit and the time

Evidence. `docs/user-guide/longitudinal.md`, "What the reader refuses": "Each refusal raises
`DataError` before any learner, and the message names the unit and the time." The two-roles,
outcome-copy, event-copy, held-treatment, name-collision, time-varying-outage and `times=`
messages name columns or times but no unit (`panel.py:491`, `:743`, `:755`, `:779`, `:508`,
`:618`, `:296`).

Remediation. "The message names the column, and the unit and the time where the refusal concerns
one row."

### 5. minor: `docs/architecture-invariants.md` still describes persistence as a joblib round trip

Evidence. `docs/architecture-invariants.md:325-333`: "Persistence round-trips the complete result
graph with joblib" and "a header pickle and then the result pickle". The writer is now
`cloudpickle.dump` (`serialize.py:70`), and by-value callables add the same-Python-minor-version
condition, which is a cross-module constraint and belongs on this page.

Remediation. Say the header is a joblib pickle and the result a cloudpickle stream read by
`joblib.load`, and add the minor-version condition beside the trusted-artifact sentence. Run the
prose ledger for that file.

### 6. minor: no test accepts a panel with `times=`

Evidence. `tests/unit/test_long_panel.py` uses `times=` only in the refusal test. The remap at
`panel.py:301-302` and the `_check_prepared` times comparison have no positive witness. Folded into
finding 1's tests; listed so that the fix covers it even if finding 1 is resolved another way.

### 7. nit: the serialize module docstring says "two joblib pickles"

`serialize.py:7`: "one gzip stream ... that holds two joblib pickles in sequence". The second is
now a cloudpickle stream. Reword.

### 8. nit: float or integer unit identifiers come back as an object column

`to_long_panel` (`panel.py:809-811`) returns `unit_ids` as stored; `_sorted_unique` on the
`dtype=object` column keeps an object array, so a float `id` column returns with dtype `object`
(probe2 "float unit ids"). The round-trip tests pass with `check_dtype=False`. Optional: cast
`unit_ids` through `_column_of`.

## Checks with no finding

| check | result |
| --- | --- |
| 1. reshape | unit/time indexing, duplicate, late, gap, stop and after-leaving logic correct on adversarial panels; object vs float scatter; vector nodes and known probabilities keyed by `"o@1+ch@1"` build (probe2); continuous dose round-trips; datetime times work; cluster codes and labels follow `subset` (re-coded over the selected codes); `to_long_panel` event, censoring, outcome repetition and dropped covariates match the docstring. Exception: findings 1 and 8 |
| 2. refusals | each fires on its named case (mutation table below); held-treatment check passes with one switching unit; first-row rule tolerates later missing values. Leak routes: finding 1 (order) and finding 2 (copy). A binary covariate equal to a binary outcome on all 12 units of a tiny panel is refused; accepted as the declared heuristic |
| 3. wide `_read_followup` | refuses any event value after `C = 0` and before an event, at that node or later. That is broader than plan B2 (that row only), and it matches the wide path's existing refusal of covariates after leaving (probe1: `'L2' is recorded for 5 unit(s) that had already left`). `make_longitudinal_survival` writes `nan` after leaving (docstring); X38-progress.md records the generator probe. Competing-risk test edit is arithmetic-neutral |
| 4. serialize | header still `joblib.dump`; loader `joblib.load` reads both; `OSError` passes through unwrapped and the temp file is removed (`test_a_failed_destination_write_...` patches `cloudpickle.dump`); no repo code compares artifact bytes. `tests/unit/_inference_status_support.py:270` and `test_post_fit_assessment_battery.py:1501` call `joblib.dump` directly as test fixtures of bare dumps, which is intended |
| 5. LongPanel | `prepare` and `_check_prepared` cover roles; `outcome_role` gives `'r'` or `{'relapse': 'r', 'death': 'd'}` and survival and competing study paths estimate and match a direct fit (probe2). Exception: finding 3 and the times comparison in finding 1 |
| 6. test strength | mutation table below; every guarded block fails its test |
| 7. docs | numpydoc checks GL06, GL07, PR01, PR02, PR04, PR10, RT01 pass on all nine new objects; MyST anchors resolve (`#declare-a-dynamic-rule`, X39 `###` heading); no stale X38 reference; no em dash; `python -m tests.prose` exit 0 with no unjudged finding. Exceptions: findings 1, 2 (claim), 4, 5 |
| 8. gates | `ruff check .` pass; `ruff format --check .` 1093 files formatted; `mypy` no issues in 114 files; `pytest -n 2` on test_long_panel, test_serialization, test_longitudinal_data, test_documentation_*, test_estimator_contract: 2644 passed |

## Mutation spot checks

Run on a `git archive HEAD` copy at `/tmp/claude-0/x38/impl-review/mut` with
`PYTHONPATH=<copy>/src:<copy>`, so the repository was never edited. Each file was restored from
its backup and re-hashed: panel.py `9a5095e8...`, serialize.py `e1319fd0...`, data.py
`79cb8366...`, equal to the repository.

| mutation | test(s) | result |
| --- | --- | --- |
| `cloudpickle.dump` -> `joblib.dump` in `_write` | fresh-interpreter persistence; shared callable | 2 failed |
| `NodeRule.__call__` falls back to `t - 1` on `KeyError` | screened-out each_node test | failed |
| covariate block of node `t` taken from node `t - 1` | LTMLE wide equivalence, round trip (pandas, polars) | 3 failed |
| `_refuse_outcome_copies` skipped | outcome copy, event copy | 2 failed |
| `_refuse_held_treatment` skipped | held treatment | failed |
| wide `stray` refusal disabled | wide event-on-censored-row | failed (the long-panel test still passes, as it should: its own check in `panel.py` fires) |
| subset cluster relabel disabled | cluster labels follow subset | failed |
| first-row rule disabled | baseline recorded after first row | failed |
| later-outage refusal disabled | leading lag / outage | failed |

Wide-equivalence witness: the largest targeting `|epsilon|` is 0.357 on both fits, far above the
1e-6 floor, so the equality is between two targeted fits. The persistence control fails at save
with "not serializable", for the stated reason.

Scratch kept for findings 1 and 2: `/tmp/claude-0/x38/impl-review/probe1.py`, `probe3.py`.

## Re-review of d64c8a6

Reviewed: `git show d64c8a6` (fixes for findings 1 to 7). Reviewer: Opus, 2026-10-14.

**Verdict: fix (small), then merge.** The blocker and the major are resolved and each has a test
that fails under a reverting mutation. Two minors remain cheap to close before merge (R1, R2);
R3 to R5 can be follow-ups.

### Status of the earlier findings

| # | status | evidence |
| --- | --- | --- |
| 1 blocker | fixed | probe1: `w1..w10` without `times=` now raises `DataError ... not numbers or dates ... Pass times=`; declared `["jan","feb","mar"]` gives `('jan', 'feb', 'mar')`. `_check_prepared` compares `tuple(self.times)` unsorted |
| 2 major | fixed | probe3 now raises `'final' equals the outcome 'y' on every row where both are recorded`; the first-row baseline copy is refused (`test_refuses_an_outcome_copy_recorded_on_one_row_only`) |
| 3 minor | fixed in code, untested | see R1 |
| 4 minor | fixed | user guide: "A message about one unit names the first such unit, and the decision time when one applies" |
| 5 minor | fixed | `architecture-invariants.md` names cloudpickle in a joblib-readable gzip stream and the same-minor-version condition |
| 6 minor | fixed | `test_a_declared_grid_is_taken_in_the_order_given` compares every time-varying block and the treatment with the numeric-label reference |
| 7 nit | fixed | `serialize.py` docstring says "two pickles" |
| 8 nit | open (declined) | not re-probed |

### Mutation controls (on `git archive d64c8a6` at `/tmp/claude-0/x38/rereview/mut`)

| mutation | result |
| --- | --- |
| declared grid sorted again | `test_a_declared_grid_is_taken_in_the_order_given` fails (late-entry refusal on `'feb'`) |
| unordered-label refusal disabled | `test_labels_that_do_not_sort_in_time_need_a_declared_grid` fails (a gap refusal fires instead of the intended message) |
| outcome-copy rows back to `np.isfinite(target)` only | `test_refuses_an_outcome_copy_recorded_on_one_row_only` fails (DID NOT RAISE) |
| `_check_prepared` compares `sorted(self.times)` | declared-grid test fails |
| `_check_prepared` probability entries removed | **all 42 tests in `test_long_panel.py` pass** (R1) |

Both edited files were restored and re-hashed equal to the repository (panel.py `42b9298e...`,
study.py `775cc593...`). Gates on the copy: `ruff check`, `ruff format --check`, `mypy` on the
changed files pass; `test_documentation_prose.py`, `test_long_panel.py`, `test_serialization.py`,
`test_longitudinal_data.py`: 191 passed; `python -m tests.prose` exit 0.

### Regression probes (`/tmp/claude-0/x38/rereview/probe_re.py`, `probe_copy.py`, `probe_prob.py`)

Accepted and sorted in time: pandas `datetime64[ns]`, tz-aware datetime, `datetime.date` objects,
`uint8`, nullable `Int64`, float times, polars `Int64`, `Date`, `Datetime`, `Datetime(us, UTC)`.
Declared `times=` accepted as a list of `np.int64`, a numpy array, floats for an integer column,
`pd.Timestamp`, `np.datetime64`, `DatetimeIndex`, `datetime.datetime`, and Timestamps on a polars
datetime column. `LongPanel(times=np.array([1, 2, 3]))` reconciles with a built container.
Refused as intended: strings (including `"1","2","3"`), bool, polars `String`, pandas `Period`,
ordered categorical.

The outcome-copy comparison does not produce false refusals in practice: a sparse time-varying
column is refused by the existing later-outage rule anyway, and an independent binary column on
six rows was refused in 0 of 200 seeds. A sparse but strongly predictive binary column (90 percent
agreement on 6 rows) is refused in 73 of 200 seeds by the copy check, but the outage rule refuses
those panels too, so only the message differs. A complete binary column agreeing with a binary
outcome on every row is refused only on very small panels, which the docs state as the heuristic.

### New findings

#### R1. minor: the known-probability reconciliation (finding 3) has no test

Evidence. Removing both probability tuples from `LongPanel._check_prepared` leaves
`tests/unit/test_long_panel.py` at 42 passed. The code itself works (`probe_prob.py`: a container
built with `treatment_probabilities` and a design without them, or the reverse, raises
`DataError`).

Remediation. Add the mismatch case to `test_the_study_path_matches_the_direct_fit` or a sibling
test, for both directions and for `censoring_probabilities`.

#### R2. minor: timedelta time columns are now refused

Evidence. `_orders_in_time` accepts `int`, `float`, numpy numbers, `np.datetime64` and `date`, but
not `datetime.timedelta`. A pandas `timedelta64` column, a polars `Duration` column and Python
`timedelta` objects all raise `... not numbers or dates ... Pass times=`. Before d64c8a6 they
sorted correctly, and a timedelta sorts in time. The docs now say "numbers or dates", so the docs
match the code, but the refusal is unnecessary.

Remediation. Add `datetime.timedelta` (covers `pd.Timedelta`) and `np.timedelta64` to the
`isinstance` tuple, add one pandas `to_timedelta` case to `test_dates_sort_in_time`, and say
"numbers, dates or durations" in the three docs.

#### R3. minor (follow-up): a status column whose last-row value is the outcome still leaks

Evidence. `probe_copy.py`: a time-varying `status` that holds interim 0/1 values at nodes 1 and 2
and the outcome at node 3 builds; `status@3` is in `history_names(3)` and equals `data.outcome` on
every unit. The per-row rule cannot catch it because earlier rows differ. The scope page states the
per-row rule accurately, so this is a coverage gap, not a false claim.

Remediation (optional). Also compare each time-varying column with the outcome per node, over
the units recorded at that node, with the same at-least-two-outcome-values guard, and refuse a
node-level copy.

#### R4. nit: a declared numeric or date grid in the wrong order is accepted silently

Evidence. `times=[3, 2, 1]` on an integer column builds with `decision_times == (3, 2, 1)`, so a
typo reverses the history. When every declared label passes `_orders_in_time`, the reader can
refuse a grid that is not increasing at no cost to string grids.

#### R5. nit: `LongPanel` compares `treatment_probabilities` as an ordered tuple

Evidence. A container built with `{"x": "px", "y": "py"}` and a design with
`{"y": "py", "x": "px"}` raises the mismatch `DataError`. Compare as dicts (or sort the pairs).

### Remediation of the re-review (commit 4e65bf0)

| finding | fix | test |
| --- | --- | --- |
| R1 | none needed in code | `test_a_prepared_panel_must_declare_the_same_known_probabilities` |
| R2 | `_orders_in_time` accepts `timedelta` and `np.timedelta64`; docs say "numbers, dates or durations" | `test_durations_sort_in_time` |
| R3 | time-varying columns are also compared with the outcome per decision time | `test_refuses_a_status_column_that_equals_the_outcome_at_one_node` |
| R4 | a declared grid of numbers, dates or durations must increase | `test_refuses_a_declared_grid_that_is_not_increasing` |
| R5 | `LongPanel` compares known probabilities as mappings | the R1 test, with a reordered mapping |
