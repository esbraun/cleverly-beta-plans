# X163-F1 fix plan: encode non-numeric covariates in the longitudinal containers

Finding: [X163-F1](../../../../external-review/library-audit-2026-12-06/findings/X163-F1.md).
Base: cleverly-tmle `main` @ `7fec4e78`; branch `claude/project-thread-tv7w2e` (after X163-F4).

## Defect

Every longitudinal container reads covariates with `column_array`'s `Float64` cast
(`utils/frames.py:183`): `LongitudinalData.from_frame` (`data.py:906`, `:921`), the time-to-event
constructor (`data.py:1786`), and `from_long_panel` (`panel.py:617` baseline, `:668` time-varying).
A string, pandas `string`, Arrow string or `category` column raises a raw narwhals `ValueError`;
a `Categorical` with numeric categories is silently read as its codes. The point container
one-hot encodes non-numeric covariates (`data/causal_data.py:2855` `_encode_covariates`, first
sorted level dropped, `CategoricalEncoding` recorded, more than 50 levels refused, nulls refused).

## Change

1. **One encoder, applied to the frame before any numeric read.** A helper in
   `longitudinal/data.py`, `_encode_covariate_columns(frame, names) -> (frame, names, encodings)`,
   reuses the point rules: decide by the narwhals schema (numeric dtypes pass; `Boolean` becomes
   one 0/1 column as in the point path; every other dtype, including `Categorical` and `Enum`
   whatever their categories, is encoded); levels are the sorted distinct non-null values; the
   first is dropped; generated names `f"{column}__{level}"` as in the point path; more than 50
   levels raises `DataError` with the point message. Unlike the point path, a null is kept: a
   longitudinal column is null after a unit leaves, and a leading run in a long panel is allowed.
   A null becomes `nan` in every indicator of that column, so the existing missingness checks
   (refuse a value missing while the unit is in the study; allow it after) run unchanged on the
   indicators. A generated name that collides with an existing column, or with a generated `@t`
   name, raises `DataError`. A column with one non-null level yields no indicator and is reported
   like a constant column the screen drops (same `UserWarning`).
2. **Where it runs.**
   - `from_frame`: on `baseline_names` once and on each time-varying block separately (a wide
     time-varying column is its own column per node, so its levels are its own).
   - `from_long_panel` (`panel.py`): on the long frame before `_unit_level` and the pivot, for
     `baseline=` and `time_varying=`, so a time-varying column keeps one level set across nodes
     and `history_names` read `seg__b@t`.
   - the time-to-event constructor: on its baseline names.
   - Not on treatment, censoring, outcome, weights, cluster or probability columns (each has its
     own rules already).
3. **Record.** `LongitudinalData.covariate_encodings: tuple[CategoricalEncoding, ...]` (default
   `()`), reusing the point class, so a refit, a replay and `save`/`load` carry it. A dynamic rule
   reads the indicator names, as a point rule does (`history_frame` holds the design).
4. **Round trip.** `to_long_panel` returns the indicator columns; the user-guide table "The
   result differs from the input in three ways" gains a fourth row.

## Tests (targeted)

- Wide: an `object`, a pandas `string`, an Arrow string and a `category` covariate in `baseline`
  and in a time-varying block each fit, and give estimates equal to 1e-12 to the same fit on
  hand-made indicator columns (exact), in sample and cross-fitted; a `Categorical` with integer
  categories equals the indicator fit, not the codes fit (the silent case: a
  deliberate-mutation control is the codes fit, which must differ).
- Long panel: a string baseline and a string time-varying column with a leading missing run;
  `history_names`, `panel.omitted`, a rule reading `seg__b@2`, and the long fit equals the wide fit
  on the same indicators to 1e-12.
- Null while in study refused with the existing message naming the indicator's source column;
  51 levels refused; a one-level column warns like a constant; a collision refused.
- `save`/`load` keeps `covariate_encodings`.
- Rerun `tests/unit/test_long_panel.py`, `tests/unit/test_longitudinal_data.py` and the
  longitudinal dtype tests found by grep.
- Docs: user guide `longitudinal.md` (a sentence in "Declare temporal roles" and the round-trip
  table row), TR "Long-panel input" if it lists column types; the docs-impact step decides the
  rest. No study regenerates: numeric inputs take the unchanged path (the encoder returns the
  frame untouched when every covariate is numeric; a test pins byte-identical history designs).
