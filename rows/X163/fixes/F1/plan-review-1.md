# Review: X163-F1 fix plan (encode non-numeric covariates in the longitudinal containers)

Plan: `rows/X163/fixes/F1/plan.md`. Code: cleverly-tmle `7fec4e78`.

**Verdict: revise, then go.** The core design is right: decide by the narwhals schema, reuse the
point rules and `CategoricalEncoding`, keep nulls as `nan` across a column's indicators so the
existing presence checks apply, encode the long frame once before the pivot. No blockers. Four
majors: the parametric g-formula and the plasmode law treat the indicators as independent binaries;
`LongitudinalTreatment._check_prepared` refuses every prepared container with an encoded column;
`ContinuousLongitudinalData` has its own reader and still crashes; and a column that encodes to zero
indicators skips the presence check. The rest are minor.

## Verified facts

- Repro confirmed at `7fec4e78`. `p05_edges.py` raises `ValueError: Cannot cast str dtype to
  float64` for the pandas categorical and `ValueError: could not convert string to float: 'hi'` for
  the object string. `r12_categorical_ints.py` gives 0.390363 for the Categorical, the same as the
  float column, against 0.392435 for explicit dummies.
- Correction to the finding and plan text: the integer `Categorical` is read as its **category
  values** (10..50), not its codes (0..4). `nw.Series.cast(Float64)` gives `[10., 20., 30., 10.]`,
  and the "float codes" row of r12 casts the values.
- Narwhals 2.30.0 with pandas 3.1.2 classes these as `is_numeric() == False`: pandas
  `Categorical` with int, float or str categories; pandas `string`; `string[pyarrow]`; object
  columns; `boolean`; polars `Categorical`; polars `Enum`. So deciding by schema fixes the silent
  case. Under pandas 3, a plain object column of strings arrives as `String`.
- `to_numpy()` on a column with a null gives an object array holding `pd.NA` (string, arrow,
  boolean) or `nan`/`None` (object, Categorical, polars). `np.unique` on an object array that holds
  `nan` and strings raises `TypeError` (`'<' not supported between float and str`).
  `values == level` against `pd.NA` gives `NA`, and `float(NA)` raises. The point code never meets
  this because `_reject_null_labels` refuses nulls first. The plan keeps nulls, so it cannot reuse
  `_encode_covariates`' level and indicator code as written.

## Findings

### Major

**M1. The parametric g-formula (and the plasmode law) model each indicator as an independent
binary. A categorical with 3 or more levels gives a separation failure, or an incoherent joint
draw.** `gformula.resolve_covariates` (`longitudinal/gformula.py:380-470`) infers each 0/1 column
as `"binary"`. Each covariate model reads `table[:, :start]`, which includes the earlier indicators
of the same node (`:1367-1395`), so `seg__c | seg__b = 1` is perfectly separated. Probe
(`/tmp/x163review/gf_probe.py`, hand-made drop-first dummies of a 3-level node-2 covariate):

- `ParametricGFormula(...).fit` gives `DataError: the model of 'seg__c' at node 2: GLM: the
  binomial fit did not converge ... separation`.
- The documented workaround, `covariate_types={("seg__b", "seg__c"): "categorical"}`, gives
  `DataError: ... a row does not hold exactly one 1 among them`. The drop-first block holds an
  all-zero reference row, so the user has no way out.
- With a penalized `covariate_learner` the fit would run and draw rows with two indicators set,
  a covariate law that cannot occur. No error is raised.

`validation/_longitudinal_plasmode.py:170-182` (the `_Logistic.fit` per column on the earlier
columns) has the same problem.

Fix: with `covariate_encodings` recorded, `resolve_covariates` should group each encoding's
retained indicators into one `"categorical"` variable whose reference level is the all-zero row.
Otherwise, refuse a multi-indicator encoding explicitly in the g-formula and plasmode, naming the
source column. Add a g-formula test with a 3-level time-varying string. This bears on the
finding's claim that "every longitudinal route reads this container, so the fix covers X157,
X164-X168". The routes read it, but not all of them read the indicators coherently.

**M2. `LongitudinalTreatment._check_prepared` refuses every prepared container with an encoded
column.** `study.py:1966` compares `tuple(self.baseline)` with `tuple(data.baseline_names)`, and
`:1967` does the same for the time-varying blocks. `study.py:2307` does it for the time-to-event
design. After the fix, `data.baseline_names` holds `seg__b, ...` while the design names `seg`, so
`CausalStudy(LongitudinalTreatment(..., baseline=["W1", "seg"]), data=prepared)` raises "built
with baseline=...". The point design already maps back through `data.indicator_sources`
(`study.py:1041-1053`). Add the same mapping here, and a test of a prepared container with a
string baseline and a string time-varying column in both study paths. (The comparison already
misfires on a screened-out constant baseline. That is pre-existing, but it is worth fixing in the
same mapping by adding `dropped_covariates`, as the point path does.)

**M3. `ContinuousLongitudinalData.from_frame` (`survival/_longitudinal_data.py:210-211`) has its
own reader.** It uses `frame[b].to_numpy().astype(float)` for baseline and time-varying covariates
and never touches `LongitudinalData`. `ContinuousLongitudinalTMLE` therefore still crashes with a
raw `ValueError` on a string covariate after this fix. `ContinuousSurvivalData.from_frame`
(`survival/data.py`, the point-survival continuous grid) is the same. Either bring them into scope
by encoding, or at minimum refusing with a `DataError` naming the column, or split them into their
own fix-table rows. Correct the "every longitudinal route" claim in either case. These are the only
routes I found that build their data another way. Every other `LongitudinalData` is built by
`_build` from `from_frame` (`data.py:882`), `from_time_to_event` (`:1781`), or `from_long_panel`
(which calls `from_frame`, `panel.py:728`).

**M4. A column that encodes to zero indicators skips the presence check.** The plan turns a
one-non-null-level column into no indicator with the constant `UserWarning`. A numeric constant
column is checked for presence in `_build` before the screen drops it (`_check_presence` at
`data.py:2031`, then `check_covariates` at `:2043`; for the baseline, `check_covariates` refuses
`nan` before dropping). A one-level string column with a null while the unit is in the study, or a
value after the unit left, would therefore be silently accepted. That loosens the very missingness
contract the plan says "runs unchanged". Fix: run the presence check on the source column's null
mask (by source name) before dropping it, or keep the zero-indicator case on the screen path. Add
a test of a one-level column with a null while in the study.

### Minor

**m1. The null-safe level and indicator code is not specified.** Take levels from
`series.drop_nulls().unique()` in narwhals and sort them in Python, not from `np.unique(to_numpy())`,
which raises on `nan`/`pd.NA`. Build each indicator as `nan` where `series.is_null()` and
`(series == level)` elsewhere, computed in narwhals or with the null mask applied first. Use
narwhals `is_null()` as the one definition of missing, so `None`, `nan`, `pd.NA` and polars null
are all treated alike. That is the condition for "indicator is nan iff the original is null" to
hold. A literal string `"nan"` or `""` stays a level, which is correct.

**m2. Level names change when the column has a null.** For an integer `Categorical`, `to_numpy()`
gives `[10, 20, 30]` with no null and `[10., 20., 30., nan]` with one, so the names become
`R__20` or `R__20.0`. Longitudinal columns are routinely null after censoring, so in the wide path
the same column can be named differently at different nodes, and differently from the point path.
Taking levels from `drop_nulls().unique()` (python ints) fixes this. Pin it in a test.

**m3. The refusal messages will name indicators, not source columns.** The plan says a null while
the unit is in the study is refused "with the existing message naming the indicator's source
column". The existing messages name whatever name they are given: `_check_presence`
(`data.py:4607`), `check_covariates` "covariates [...] contain missing" for the baseline,
`_unit_level`'s "missing on the first row", and panel.py's "holds no value at any node" /
"no value at decision time". Say how the source name reaches them, either by passing a source map
or by checking the source column first (which also solves M4), and refuse once per source column
rather than once per indicator.

**m4. Column order.** The point `_encode_covariates` moves numeric columns first and encoded
columns after. The plan does not say which order it uses. Keep each column's indicators in place
of the source column, in the declared order, and say so. That keeps the order of the history
design, the Markov window and the duplicate-screen "keep first" rule predictable. It also keeps
"numeric path byte-identical" trivially true and a mixed frame stable when one column changes type.

**m5. Record name and helpers.** `LongitudinalData.covariate_encodings` diverges from
`CausalData.encodings` plus `indicator_sources`, which the shared code already reads by duck
typing: `_summary/_data.covariate_sources`, `study.py`, `refute._measurement_encodings`. Use
`encodings` and add `indicator_sources` so M2 and m6 reuse the existing helpers.

**m6. Name-based consumers will see indicators.** List these in the plan as either decided or
deferred:

- The summary "Adjusted for" line (`longitudinal/_summary.py:567`) will list `seg__b, seg__c`.
  The point summary shows the source (`covariate_sources`). Mapping through the sources is one line.
- Blip features (`_blip_features._atoms`), the longitudinal simulated-confounding benchmarks
  (`_simulated_confounding_longitudinal.py:352`) and `bootstrap_measurement_error`
  (`refute._node_columns`) all refuse the source name `seg`. The point versions understand
  encodings. Measurement error stays safe, because the existing all-0/1 refusal at
  `refute.py:3986` catches any indicator. A blip feature on `seg` could expand to its indicators,
  as a vector treatment name already does. At least the refusal should say "name the indicators
  `seg__b`, ..." rather than only list them.
- Dynamic rules: `seg__b@t` in the long panel, as planned. Document it in the `each_node` and
  long-panel sections. A rule written on `row["seg@2"] == "b"` now fails with a missing column.

**m7. Long panel versus wide: the reference level per node.** In the long panel, levels are fixed
over the whole panel. At a node where the reference level is absent, the retained indicators sum
to 1 on every row at risk. That is collinear with the intercept, but no indicator is constant or
duplicated, so the screen keeps them all. In the wide path the node's own levels give a different
reference and no collinearity. This does not affect the plan's 1e-12 test (same indicators on both
sides), but an unpenalized package `GLM` nuisance may fail at such a node. Hand-made dummies
already behave this way, so it is not new. Either note it, or drop at each node the first level
present there.

**m8. Collision rule scope.** Refuse a generated name that collides with a declared role, another
generated indicator, or a generated `@t` name (`panel.py:563-573` must run on the encoded names).
Do not refuse a collision with an undeclared frame column: the container never holds it. Levels
containing `@` (`seg__a@b`) confuse `refute._node_columns`' `rpartition("@")` in the wide path.
Refusing `@` in a generated name, or listing it as a known limit, is enough.

**m9. The long-panel plumbing needs one more sentence.** `from_long_panel` calls
`cls.from_frame(wide, ...)` on already-encoded numeric columns, so the encodings are lost unless
they are attached with `replace(built, encodings=...)` beside `panel=layout`. Encoding must also
precede the `generated` clash check (`:563`), `_refuse_outcome_copies` (`:691`, which itself calls
`column_array` on the baseline and time-varying names and would crash on a string), and the `kept`
and `omitted` sweep. `PanelLayout.baseline` and `PanelLayout.time_varying` then hold indicator
names, and `panel.omitted` lists each indicator separately. That is consistent with the planned
`to_long_panel` round trip. Add it to the fourth row of the user-guide table.

**m10. The zero-indicator case should also go to `dropped_covariates`, not only the warning.**
That way `validation_warnings` and the study check (M2) see it, as they see a screened constant.
State that this differs from the point path, which raises `DataError` for a constant non-numeric
column (`causal_data.py:2911`). The difference is sound for panels, where one node can hold one
level.

## Missingness semantics (question 3)

Given m1's null definition, the mapping is exact. Every indicator of a column is `nan` exactly
where the source is null, and 0/1 elsewhere, so each presence rule gives the source column's
answer on every indicator:

- `_check_presence`: missing while at risk is refused, and a value recorded after leaving is
  refused.
- `_unit_level`: missing on the first row but recorded later is refused. The clash check works
  because the encoding is injective, so two different labels differ on at least one indicator,
  the reference level included.
- The panel's leading-missing run gives one `omitted` entry per indicator. The "no value after
  first recorded" check behaves the same.

There are two exceptions. M4: zero indicators means no check. And an implementation that builds
indicators with `values == level` on `pd.NA` would raise, or would map null to 0 if done with
`fillna`. That mutation is a silent bias: a censored unit's null would become the reference level
and then trip the "recorded after leaving" refusal, while a null while in the study would turn
into a reference-level value. The tests need a deliberate-mutation control for it (see below).
A Boolean column with a null maps to `nan` through the Float64 cast, as now. The point path
refuses it, and keeping it is correct here.

## Tests (question 5)

Add to the plan's list:

- G-formula and plasmode with a 3-level time-varying string, either fitting a grouped categorical
  or refused by name (M1).
- `CausalStudy`/`LongitudinalTreatment` given a prepared container with an encoded baseline and an
  encoded time-varying column, wide and time-to-event (M2).
- `ContinuousLongitudinalTMLE` with a string covariate, encoded or refused by name (M3).
- A one-level column with a null while in the study is refused (M4).
- A deliberate-mutation control: the same frame with nulls coerced to the reference level must
  change the refusal outcome or the estimate. "Exact equals hand-made indicators" cannot see the
  null handling, because the hand-made frame is built the same way.
- polars `String`, `Categorical` and `Enum` inputs. The plan lists only pandas spellings, and
  polars nulls and `to_numpy` differ.
- An integer `Categorical` with a null, pinning the level names (m2).
- The summary "Adjusted for" line (m6).
- A long panel where the reference level is absent at a node (m7), at least with the default
  learners.
- The numeric-path byte-identity test as planned, plus a Boolean covariate unchanged (same name,
  same values, now with a recorded encoding).

## Studies

No registered study can move. Every non-numeric covariate on the longitudinal path crashes today,
so no committed artifact used one. The one integer-`Categorical` input that would change meaning
(values to indicators) does not occur: the only `pd.Categorical` in a longitudinal study
(`tests/studies/canonical_longitudinal_incremental.py:293`) labels an output sample frame, not a
covariate. A Boolean covariate keeps its name and its Float64 values. A numeric-only frame takes
the unchanged path, provided m4 (keep the order) holds or the encoder returns the frame untouched,
as planned. The point path is untouched. No regeneration is needed. Run the fast suite, and add
`tests/unit/test_study_*` for M2.

## Performance

At 100k rows by 100 columns, `drop_nulls().unique()` plus L comparisons per column is O(nL), which
is negligible. The indicators are float, so `_check_presence` takes its vectorized branch, not the
per-element `_categorical_value_is_present` loop. That is a reason to check the source column's
nulls through the narwhals `is_null()` mask (m3 and M4) rather than on the object array.
