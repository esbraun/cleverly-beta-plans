# X312 plan: name text time, event and score columns

Rev 1, 2026-12-24

Code is cited at cleverly-tmle `946392b3`. No estimator, study or registered result changes, so the
theory, study and plot sections of the template do not apply.

## Findings confirmed

Every route below reads a column with `frame[x].to_numpy().astype(float)`:

| route | columns |
| --- | --- |
| `survival/engine.py:1096-1097`, `ContinuousSurvivalTMLE._container` | time, event |
| `survival/data.py:119-120`, `ContinuousSurvivalData.from_frame` | time, event |
| `survival/_longitudinal_data.py:287-292`, `ContinuousLongitudinalData.from_frame` | start, stop, event, covariates |
| `study.py:7522`, `IdentifiedEffect._external_score` | external score |

A probe of that cast over pandas, polars and pyarrow columns shows:

1. Text that is not a number raises a plain `ValueError` with no column. Text that is a number
   (`"2"`), bytes, and a category of numbers are read as numbers without a word.
2. A nullable boolean with a null raises a plain `TypeError`. Elsewhere a null becomes `NaN`, and the
   finite check that follows names the role but no column (only the score names it).
3. A date, timestamp or duration is read as its count since 1970, or of its storage unit.

One more defect in the same block: `_longitudinal_data.py:296` reads `decision=` with `astype(bool)`,
so the text `"False"`, a `NaN` and a `2` all mark a decision visit. The treatment model would then
learn from visits where no treatment was decided. It is fixed here (`guide/science.md`, "Defects
found along the way").

## Why not `column_array` as it stands

`utils/frames.py` `column_array` names a text column, but its narwhals cast is not the cast these
routes use. On pyarrow data it refuses an integer above 2^53 and moves a decimal by one unit in the
last place, and it reads a polars date as a number. A pandas sparse column of text would still be
parsed. So these routes keep NumPy's cast, behind a check.

## Code

1. `utils/frames.py`: new `numeric_column(frame, name, role) -> FloatArray`.
   - Calls `_refuse_text`, which gains an optional `role`, so its message starts
     `the time column 'T' is read as numbers and is stored as String`. Without a role the message is
     unchanged.
   - Reads `to_numpy()`. For an object array it refuses any text or bytes value, and sets nulls to `NaN`.
   - Refuses every NumPy kind other than float, integer, boolean and object: dates, durations, complex.
   - Casts with `astype(float)`, and turns a failed cast into a `DataError` that names role and column.
2. The four routes call it. The covariates of the longitudinal route keep `refuse_non_numeric` first.
3. The finite and range checks of the three survival routes keep their sentence and add the role and
   column that breaks it. For covariates that is each such column.
4. `decision=` is read by `numeric_column`, and a value other than 0 or 1 is refused by name.

All refusals are `DataError`, which is a `ValueError`, so a caller that catches `ValueError` still does.

## What a caller can notice

Numeric columns give bit-identical arrays. Newly refused, where they were read as numbers before:
numeric-looking text and bytes, categories of numbers, dates, durations, complex numbers, and a
`decision=` value other than 0 or 1.

## Tests

One new module, `tests/unit/test_numeric_column_roles.py`:

- `numeric_column` returns exactly `to_numpy().astype(float)` for float, integer (above 2^53 too),
  boolean, nullable, object, sparse, arrow and decimal columns of each backend.
- Each refused kind raises `DataError` with role and column, text in a sparse column included.
- Each route and role, with word text and with numeric-looking text, raises `DataError` with role and
  column, with every learner replaced by one that fails when fitted.
- A null in each longitudinal covariate role names its column, and only that one.
- `decision=`: text, `NaN` and `2` are refused; `True/False` and `1/0` give the same container.

## Docs

The refusal tables in `docs/technical-reference/scope-and-refusals.md` if they list these checks, the
`decision` parameter's docstrings, and whatever `tests.docs_impact` lists.
