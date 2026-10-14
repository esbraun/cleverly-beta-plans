# X38 plan review (plan rev 1, code at bb7a0ce5)

**Verdict: amend then implement.** The design is sound in outline (delegate to `from_frame`, keep
the history frames unchanged, no estimator change). Two defects would give silently wrong answers
on realistic customer panels, and the persistence mechanism has a simpler, more complete
alternative. Fix the findings below in rev 2. No replan is needed.

Counts: blocker 2, major 4, minor 9, nit 1.

The accepted premise holds. No estimator, target or influence-curve code changes, so the row
registers no study, and the linear-remainder check does not apply. One caveat: the B2 fix below
adds a refusal to the shared wide path. The shipped generators never write an event on a censored
row (command under B2), so it should be study-neutral. The implementer greps the study generators
under `tests/studies/` to confirm this.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `from_frame` at `data.py:276`, roles as listed, validates then calls `_build` | true |
| `from_time_to_event` near `data.py:670` (actual 631); `TimeToEvent` at `study.py:906` (907) | true |
| `history_frame` / `policy_frame` contents and omissions (`data.py:1537-1614`) | true |
| `_evaluate` refuses a later column with a `DataError` naming node and columns (`regimen.py:478`) | true |
| constant or duplicated `L_t` dropped per node into `dropped_covariates` (`data.py:1033-1049`) | true; the float cast itself is `utils/frames.py:170` |
| `serialize._write` runs `joblib.dump(result)` (`serialize.py:54`), lambda rule fails with the generic `TypeError` | true (probe below) |
| a `__main__` `def` rule "saves" but loads only in the defining process | true (pickled by reference to `__main__.rule`) |
| the user guide's dynamic-rule example uses a lambda (`docs/user-guide/longitudinal.md:66`) | true |
| joblib 1.6 requires `cloudpickle>=3.0`; cleverly declares `joblib>=1.3` | true for the venv, but `uv.lock` pins joblib **1.5.3** (`uv.lock:1058-1059`), which has no cloudpickle dependency (minor m5) |
| `isinstance(design, (LongitudinalTreatment, TimeToEvent))` at `study.py:2733` and `:2870` | true; the type unions are at `study.py:2999`, `:3009`, docstrings `:2960-2975` |
| adding fields to `_ROW_FIELDS` / `_SHARED_FIELDS` makes `subset` index `unit_ids` | **false**: `subset` (`data.py:1290-1344`) lists each row field by hand in `replace(...)` (minor m1) |
| "every existing check runs unchanged ... nothing after censoring" covers the adapter's leaks | **false** for events: the wide path silently ignores an event on a censoring-0 row (blocker B2) |
| `latest` "reads only the frame it is handed, so it cannot reach a later node" | true, but it can silently read an **earlier** node (blocker B1) |
| nothing hashes or compares pickled bytes of policy objects | true: `_plan_fingerprint` (`longitudinal/estimator.py:563`) digests arrays; `provenance.fingerprint_array` digests arrays; `protocol.fingerprint` digests canonical JSON; the only byte comparisons in tests compare an artifact with itself (`test_serialization.py:710, 873, 894`) |
| `frame_from_dict` preserves labels for pandas and polars | true when the treatment scatter is an object array (check 5) |
| no reference to X38 outside `docs/roadmap.md` (lines 215, 221, 625, 723) | true |

## Findings

### B1 (blocker). `latest` silently reads an earlier node when a node's covariate was screened out

`_build` drops a constant or duplicated `L_t` column per node (`data.py:1043-1049`), and
`history_names(t)` then omits it. On the wide path a rule that names the dropped column fails
loudly (`KeyError`, re-raised by `_evaluate`). `latest(h, "eng")` instead returns `eng@{t-1}`.
That is a different regimen, with no error. Only a `DataWarning` about the dropped column is
emitted. Customer panels hit this often: a covariate that is 0 for every active customer in one
week, or a weekly indicator that duplicates another column in a short panel.

Evidence: `.venv/bin/python /tmp/claude-0/x38/review/drop_probe.py`. The script builds a two-node
wide frame where `eng@2` is constant.

```
history_names(2): ('W', 'eng@1', 'spend@1', 'spend@2') | dropped: ('eng@2',) | warnings: ["dropped 1 constant or duplicated covariate(s): ['eng@2']"]
a latest() over this frame picks: eng@1
```

The rule "offer when engagement > 0" assigns every unit at node 2 by `eng@1`, not by the
constant `eng@2`.

Remediation (choose one, and pin it with a witness):

- Make the node explicit: `latest(frame, column, node)` reads `"{column}@{node}"` and raises
  `KeyError` naming the dropped or absent column. Document the per-node idiom
  `tuple(Rule-or-lambda for t in 1..T)`.
- Or keep `latest(frame, column)` and have it refuse when `"{column}@{s}"` for the frame's own
  node is absent. Read the frame's node from the panel layout, not from the largest suffix in the
  frame. A whole block can be absent (Q4), so the suffix is not a reliable node marker.

Test: on a panel where `eng@2` is constant among the at-risk rows, a `latest`-based rule at node 2
raises. A mutation that restores the fallback makes the test fail. Keep the plan's existing
`latest` witness as well.

### B2 (blocker). An event on a censoring-0 row is silently discarded

`_read_followup` (`data.py:2133-2292`) orders `A_t, C_t, Y_t`. It asks `Y_t` only of rows still
uncensored after `C_t` (`required = alive & ~happened`). An event value on a row with `C_t = 0` is
neither read nor refused. The plan delegates to this path and states that it refuses data after
leaving the study. It does not refuse this case. In long customer panels, "had the event at `t` and
left" is commonly encoded on one row as `censoring = 0, event = 1`. The adapter would then drop the
event, and the risk estimate would be biased downward.

Evidence: `.venv/bin/python /tmp/claude-0/x38/review/event_censor_probe.py`. Unit 0 has `C1 = 0`
and `Y1 = 1`.

```
accepted; unit 0 event matrix: [False, False] uncensored: [False, False]
```

This also contradicts the module docstring: "Data recorded after `C_t = 0` is refused rather
than ignored" (`data.py:36-38`).

Remediation:

- In `from_long_panel`, refuse a non-missing event value on a row whose censoring value is 0. Name
  the unit, the time and the ordering `A_t, C_t, Y_t`. State the two encodings. An event at `t`
  is `censoring = 1, event = 1`. A loss after an event-free interval `t` is `censoring = 0` with
  the event missing, because `Y_t` is unobserved once `C_t = 0`.
- Fix the pattern, not the instance. Add the same stray check to `_read_followup` for event
  columns on censored rows (a `1` at least; a `0` too, for symmetry with `_check_presence`).
- Add one long test and one wide test.
- Shipped generators are clean: `.venv/bin/python /tmp/claude-0/x38/review/gen_probe.py` reports
  `event recorded on a censored row: 0` for `make_longitudinal`, `make_longitudinal_survival` and
  `make_longitudinal_weighted`. Grep the study generators under `tests/studies/` before you call
  the change study-neutral.

### M1 (major). The refusals catch a leaked outcome only by column name

Roadmap item 4 asks the adapter to "refuse a panel column that would let a rule read future values
or final outcomes". The plan refuses one column in two roles and a varying baseline. It misses the
two leaks that data can show and that long panels typically carry:

- **An outcome copy under another name.** For example, `converted_by_end` repeated on every row
  and listed in `time_varying` or `baseline`. Refuse a `baseline` or `time_varying` column whose
  per-unit values equal the declared outcome on every unit with an observed outcome. On survival,
  refuse an `L_t` column equal to the same row's event indicator on every at-risk row. Name both
  columns, and say why.
- **A late-recorded "baseline".** This is a unit-level column that is missing on the unit's first
  row and present only on later rows, such as `lifetime_value` filled on the last row. The
  constant-within-unit check passes it. Require every `baseline`, `cluster` and `weights` value to
  be present on the unit's first row. Allow repeats or missing values afterwards. Refuse otherwise,
  naming the unit and the first time with a value.

Add a refusal test for each case, plus the test rows listed in m6.

### M2 (major). Use one whole-graph cloudpickle dump instead of `__reduce__` on policy classes

The plan's `__reduce__` design has these weaknesses:

- **It splits shared callables.** One callable shared across two regimens becomes two objects after
  a load. The outer pickle memo cannot see inside each object's cloudpickle blob.
- **It breaks equality.** A restored regimen no longer `==` its original. Any test that extends
  `_assert_same_graph` (`tests/unit/test_serialization.py:64-115`, final `assert left == right`)
  to a dynamic regimen fails for this reason.
- **It changes copy semantics.** `copy.copy` and `copy.deepcopy` of every policy object become a
  cloudpickle round trip, because both go through `__reduce_ex__`. Closures and their captured
  state are re-created by value.
- **It misses user classes.** A user-written `Intervention` class or callable object defined in a
  notebook, used on the point path, is a policy definition. A `__reduce__` on the shipped classes
  does not reach it.

Evidence: `.venv/bin/python /tmp/claude-0/x38/review/reduce_probe.py` models the plan's design.

```
same regimen object across config/recipe: True
(rule, rule) within one regimen stays shared: True
rule shared across two regimens stays shared: False
restored equals original (dataclass ==): False
copy.copy keeps the lambda object: False
```

A better option is a one-line change in `serialize._write`: replace `joblib.dump(result, stream)`
with `cloudpickle.dump(result, stream)`. Keep the header and the loader (`joblib.load`) unchanged.
cloudpickle pickles importable functions and classes by reference, as today. It pickles lambdas,
closures and `__main__` objects by value, with one memo for the whole graph.

`whole_probe.py` checks the graph with the existing gzip header and `joblib.load`.
`fresh_save.py` then fits `LTMLE` with a `__main__` lambda rule that closes over a global and
saves the result. `fresh_load.py` loads it in a fresh interpreter.

```
header {'h': 1} | recipe is config: True | shared across regimens: True | within: True | call: 2
saved ey_regimen[dyn]: 0.54811 (se 0.1014, 95% CI [0.34932, 0.7469], p=6.51e-08)
fresh interpreter re-evaluates equal: True | recipe regimen is config regimen: True
```

Consequences to plan for:

- Learners defined in `__main__` also become saveable (Q3 below). Change
  `test_non_picklable_components_fail_at_save` and `test_a_failed_save_keeps_the_earlier_artifact`
  (`test_serialization.py:865-875, 898-901`) to use a genuinely unpicklable component, such as a
  `threading.Lock` attribute.
- Repoint the monkeypatch in `test_a_failed_destination_write_preserves_the_os_error_and_earlier_artifact`
  (`:877-895`) from `joblib.dump` to the new dump call.
- State in `serialize.py` and in the persistence docs that by-value callables load only under the
  same Python minor version. CI runs 3.11 to 3.13.
- No `__post_init__` question arises, because default dataclass pickling already restores state
  without `__init__`.

### M3 (major). The fresh-interpreter persistence test must save in a subprocess

The plan's test loads in a fresh interpreter "an artifact whose rule was defined in `__main__`".
Suppose the test module defines the rule with `def`. Joblib then pickles it by reference to
`tests.unit.test_long_panel.rule`, which the subprocess can import. The test passes with or
without the change, so it passes for the wrong reason.

Remediation:

- Run the fit and the save in subprocess A (`python -c` or a script, so the rule truly lives in
  `__main__`), with one lambda rule and one closure-based `Stochastic` node. Load and re-evaluate
  in subprocess B.
- Add a control: the same script on the `joblib.dump` path fails to save (the lambda) or fails to
  load in B (a `def` in `__main__`).
- Compare restored regimens behaviourally (the re-evaluated `(n, T)` assignment), not with
  `_assert_same_graph`'s `==` on callables.

### M4 (major). The all-missing-lag rule can silently drop a confounder at a later node (Q4)

Section 1.2 omits a time-varying column from any node at which it is missing on every row. The
intended case is a lag at node 1. As written, the rule also covers a column missing on every row at
node 3 after a recording outage. That silently removes a confounder from the adjustment set at
that node, which changes the identification assumption. It also feeds B1, because the whole node-3
block can vanish.

Remediation:

- Omit a column only on a **leading** run of nodes, before its first node with any value.
- Refuse an all-missing node after the column was first observed. Name the column and the node.
- Record the omissions in `PanelLayout` and report them in the summary beside `dropped_covariates`.
- Test both directions.

### Minor

- **m1.** `unit_ids` must be indexed explicitly in `subset` (`data.py:1334-1344`). The field-cover
  test (`tests/unit/test_ltmle_bootstrap.py:81-84`) checks only the tuples, and the identity-subset
  test cannot see a missing index. Add a non-identity subset assertion on `unit_ids`.
- **m2.** `to_long_panel` cannot return the original cluster IDs. `_build` keeps only
  `encode_clusters` codes (`data.py:1110`), so store the original per-unit cluster labels or
  document their absence. Also state that known-probability columns are not returned, or return
  them.
- **m3.** `LongPanel` with `event=` needs an `outcome` attribute. `_identify_longitudinal` reads
  `design.outcome` (`study.py:2900`). Mirror `TimeToEvent.outcome` (`study.py:1019-1022`), or read
  the name from the data.
- **m4.** The docs list is incomplete:
  - `docs/technical-reference/scope-and-refusals.md` is the refusal registry, and the new refusals
    belong there. It already holds the `from_time_to_event` rows (`:331`, `:362`).
  - `docs/technical-reference/longitudinal-tmle.md` describes input layouts (`:428`, `:463`).
  - `tests/unit/test_estimator_contract.py:166` pins `cleverly.__all__` and needs `LongPanel`.
  - `LongitudinalData` is not in `docs/api/object-index.rst`. Publish only the new methods: the
    class's `from_frame` docstring uses the loose `name:` form (`data.py:296+`), which numpydoc
    validation (`docs/conf.py:86-92`) would reject if the class were published whole.
- **m5.** Correct the dependency note. The lock pins joblib 1.5.3, so adding `cloudpickle>=3.0`
  adds a locked package. Joblib does not already require it there.
- **m6.** Several refusal rows of section 1.2 have no test in section 2:
  - a varying `cluster` or `weights` column;
  - a missing unit or time;
  - unsortable (mixed-type) unit IDs;
  - the unit or time column declared in another role. Also add the unit and time columns to the
    two-roles check.
- **m7.** B1 item 4 also names "observed actions that contradict the evaluated policy". The plan
  is silent on a lagged-treatment column (`groupby(unit).shift()` of `offer`) declared as
  `time_varying`. Such a column is not a leak. Among followers it equals the assigned arm, and
  non-followers are masked. Under a policy or an MTP the observed earlier arm is the history that
  `policy_frame` already exposes (`regimen.py:35-44`). Say so in the docs, so the customer-panel
  tutorial can use it.
- **m8.** Customer data makes long horizons easy. Each `L_t` block accumulates into
  `covariate_history`, and the evidence covers two nodes now and three to five after X39. State
  that limit in the guide. Also state that `times=` cannot coarsen a grid, because any unlisted
  time is refused. Separately, a treatment that is constant within every unit becomes `T` decision
  nodes with degenerate mechanisms. Either point the user to the held design or refuse it with
  that instruction.
- **m9.** `latest(q, "offer")` finds no column on a vector node, whose policy-frame name is
  `"offer@s+channel@s"`. Specify and test its vector-node behaviour.

### Nit

- **n1.** Two citations are off by about one line, and the float cast is at `utils/frames.py:170`,
  not in `data.py:1030-1050`. None of this affects a conclusion.

## Checks with no finding

- **Check 3 (earlier treatments).** The adapter changes neither frame. `history_frame` holds no
  treatment. `policy_frame` holds `"{treatment}@{s}"` for `s < t` only, which matches the
  `regimen.py` module docstring (`:24-44`). The leaks the plan leaves open are B2, M1 and M4.
- **Check 4 (hashing).** No fingerprint or provenance hash digests pickled bytes (table above).
- **Check 5 (`frame_from_dict`).** Object arrays survive both backends.
  `.venv/bin/python /tmp/claude-0/x38/review/frames_check.py` printed:

  ```
  pandas str+None dtype= str -> [('a','str'),('b','str'),(nan,'float'),('a','str')]
  pandas bool+None dtype= object -> [(True,'bool'),(False,'bool'),(None,'NoneType'),(True,'bool')]
  pandas int+None dtype= object -> [(1,'int'),(0,'int'),(None,'NoneType'),(2,'int')]
  polars str+None dtype= String -> [('a','str'),('b','str'),(None,'NoneType'),('a','str')]
  polars bool+None / int+None / tuple+None dtype= Object -> values and None preserved
  ```

  `_categorical_value_is_present` treats both `nan` and `None` as missing. Requirement: scatter
  treatment components into **object** arrays, never float. A float scatter turns `0/1` labels
  into `0.0/1.0`, and then `treatment_levels` differs from the wide path.
- **Wide-equivalence witness.** The nonzero-update assertion is present. A fit on the same rows in
  the same (sorted) order shares folds, so equality cannot pass by accident.

## Open questions

- **Q1 (generated names).** Use the node index. Labels can be floats or dates, and every message and
  `history_names` already uses the index. Keep the labels in `PanelLayout` and in the summary line.
- **Q2 (`latest`).** Keep a helper rather than an alias column, for the reason the plan gives.
  The helper must not fall back to an earlier node (B1).
- **Q3 (by-value scope).** Use a whole-result cloudpickle dump (M2). It covers learners as a side
  effect, which is harmless: importable objects stay by reference, and the trust model is
  unchanged. Rewrite the two "fails at save" tests with a truly unpicklable object, and document
  the same-Python-minor-version condition.
- **Q4 (all-missing lag).** Allow a leading run only. Refuse a later all-missing node, and report
  each omission (M4).

Scratch scripts cited above are in `/tmp/claude-0/x38/review/` (`drop_probe.py`,
`event_censor_probe.py`, `gen_probe.py`, `reduce_probe.py`, `whole_probe.py`, `fresh_save.py`,
`fresh_load.py`, `frames_check.py`). Delete them after rev 2 is accepted.
