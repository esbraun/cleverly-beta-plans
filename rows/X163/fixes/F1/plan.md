# X163-F1 fix plan: encode non-numeric covariates in the longitudinal containers

Rev 2 (plan review 1, [plan-review-1.md](plan-review-1.md): 4 major, 10 minor, folded below).
Correction: an integer-category `Categorical` is read today as its category values, not codes.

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

1. **One encoder before any numeric read.** `longitudinal/data.py`
   `_encode_covariate_columns(frame, names) -> (frame, names, encodings)`: by narwhals schema
   (numeric passes; `Boolean` stays one 0/1 column; everything else, including `Categorical`,
   `Enum`, `String`, object, is encoded; narwhals 2.30 reports an integer-category pandas
   `Categorical` as non-numeric, verified). Levels from `drop_nulls().unique()` on the column,
   sorted; level names from the non-null values with the column's own dtype, so a null does not
   turn `20` into `20.0` (m2); first level dropped; names `f"{column}__{level}"`; more than 50
   levels refused with the point message. Masks use `is_null()`, never `== level` on a null (m1).
   A null becomes `nan` in every indicator of that column. The indicators keep the source
   column's place in the declared order (m4).
2. **Zero-indicator columns (M4, m10).** A column with one non-null level gives no indicator.
   Before dropping it, its null mask goes through the same presence checks as a numeric column
   (missing while in study refused, value after leaving refused), then it is listed in
   `dropped_covariates` with the constant-column warning. This differs from the point path, which
   raises on a constant covariate; the longitudinal screen already drops constants.
3. **Where.** `from_frame` (baseline once, each wide time-varying block separately);
   `from_time_to_event` (baseline); `from_long_panel` on the long frame before the `@t` clash
   check, `_refuse_outcome_copies`, `_unit_level` and the pivot (m9), so a time-varying column
   has one level set across nodes. Not on treatment, censoring, outcome, weights, cluster or
   probability columns.
4. **Record (m5).** `LongitudinalData.encodings: tuple[CategoricalEncoding, ...]` and
   `indicator_sources: dict[str, str]` (generated name to source), attached after the inner
   `from_frame` on the long-panel path; carried by refits, replay and `save`/`load`.
5. **Names users see (m3, m6).** Refusal messages that name a covariate map an indicator to its
   source through `indicator_sources` ("column 'seg' (indicator 'seg__b@2')"). The summary's
   "Adjusted for" line lists source names, as the point summary does. Dynamic rules read the
   indicator names (`seg__b@t`), as point rules read the encoded design; the user guide says so
   with an example. Blip features and simulated-confounding benchmarks that take covariate names
   accept the source name and expand it, or refuse it naming the indicators; the implementation
   picks the one their code supports and the PR says which.
6. **Study design check (M2).** `LongitudinalTreatment._check_prepared` (`study.py:1966`, `:2307`)
   maps the container's names back through `indicator_sources` before comparing with the
   declaration, as the point design does (`study.py:1041-1053`).
7. **Routes that cannot model an encoded categorical (M1).** The parametric g-formula
   (`gformula.resolve_covariates`) and the longitudinal plasmode law
   (`validation/_longitudinal_plasmode.py:170-182`) would model each indicator as an independent
   binary. With a source column of three or more levels they refuse before fitting, naming the
   column and saying that a categorical covariate needs a categorical model there; two-level
   columns (one indicator) proceed.
8. **Other containers (M3).** `ContinuousLongitudinalData.from_frame`
   (`survival/_longitudinal_data.py:210`) and `ContinuousSurvivalData` read covariates with their
   own cast and keep crashing. They belong to X171 and X170. This fix makes them refuse a
   non-numeric covariate with a `DataError` naming the column (one schema check each), and the
   finding file routes the encoding there.
9. **Collisions (m8).** Refuse a generated name only when it collides with a declared column or a
   generated `@t` name; a level containing `@` is refused (it breaks `refute._node_columns`).
10. **Reference level absent at a node (m7).** On the long-panel path one level set serves every
   node; when the dropped level is absent at a node, the indicators sum to one there. The existing
   collinearity handling of linear learners covers it (it is the same as any collinear block);
   a test pins that the fit runs and the estimate equals the wide fit on the same indicators.
11. **Round trip.** `to_long_panel` returns the indicator columns; the user-guide table gains a row.

## Tests (targeted)

- Wide and long: object, pandas `string`, Arrow string, `category`, polars `String` and
  `Categorical`, integer-category `Categorical` with and without a null; each equals, to 1e-12,
  the same fit on hand-made indicators, in sample and cross-fitted. Deliberate-mutation controls:
  the category-values fit (today's silent path) and a nulls-to-reference coercion must both
  differ from the encoded fit.
- Long panel: string baseline and time-varying column with a leading missing run (`panel.omitted`
  lists the indicators); a rule reading `seg__b@2`; long equals wide; reference level absent at a
  node.
- Refusals: null while in study names the source column; value after leaving; one-level column
  with a null while in study (M4); 51 levels; collision; `@` in a level; g-formula and plasmode
  with three levels; continuous-time containers with a string covariate.
- `CausalStudy(frame, design=LongitudinalTreatment(...))` and `LongPanel` with a string covariate
  fit (M2); summary "Adjusted for" names the source.
- `save`/`load` keeps `encodings`; numeric-only frames give byte-identical history designs
  (pinned), so no study moves.
- Targeted runs: new module, `test_long_panel.py`, `test_longitudinal_data.py`, g-formula,
  plasmode and study-design tests; CI runs the rest.
- Docs: user guide `longitudinal.md` (text covariates, rule names, round-trip row); TR "Long-panel
  input"; the docs-impact step decides the rest.
