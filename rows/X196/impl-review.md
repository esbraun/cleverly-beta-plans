**Verdict: merge after fixes.** One major (X303) to fix with a test; no replan, no further review round needed.

Diff read: cleverly-tmle `4b1b2f40b...dd1ecaa8d`, plan rev 3. Probes ran in detached worktrees of both
commits, with `cleverly.__file__` checked.

Counts: 0 blockers, 1 major, 2 minors, 0 nits.

## Verified, no finding

- **Scope.** One commit per row, each within its plan section. No statistical code, label or support key changed.
- **Tests.** The seven edited modules pass (695 tests). Fourteen library mutations covering all eight
  rows each failed a test: X196 (call removed; finite filter), X197 (`select`; score label), X251, X252
  (vector complement; not-at-risk rows), X253, X300 (`missing` list), X303 (old cast; object route),
  X247 (resolved scale; IPTW; blip flag).
- **X303 numbers.** A cross-fitted `ContinuousSurvivalTMLE` fit (200 rows, float, float32, integer and
  boolean baselines) gives the same standard errors and influence curves, byte for byte, on both commits.
  The baseline matrix has the same dtype, layout and bytes as the old cast for float16/32/64, int8, uint64,
  integers above 2^53, bool, nullable `Float64`/`Int64`/`boolean` and arrow columns, on both
  routes, and for pandas, polars and pyarrow frames where tried. Object columns of int, mixed, `Decimal`, `Fraction`
  and NumPy scalars keep their direct-route bytes, polars `Object` included, and now build on the study route.
- **X247.** The note and the refusal agree for TMLE, CTMLE, DRTMLE, LTMLE, SDR, blip and its node fits
  (the tests), and for `RieszTMLE`, `IPSI` and TMLE with missing outcomes (probes, declared and
  undeclared). Adaptive IPTW stays plain. The node-fit flag survives `dumps`/`loads` and `refit`. Structural
  fits keep the plain advice, correctly.
- **X196.** The point design named by the message builds for every numeric column tried without a gap:
  float, nullable, arrow, sparse, numeric category, unsigned, pyarrow table. It is not named for text, object, `Decimal` or dates.
- **X197.** Integer, tuple, `NaN`, `None` and timestamp labels build; polars and pyarrow keep their type;
  repeated labels keep their refusal.
- **X251, X252, X253, X300.** The messages are true in the states tried, including 0/1, boolean, text and
  float levels for X252.
- **Docs.** The three edited pages match the code. A grep of `docs/` for the old messages and rules found no
  other stale page. Ruff check and format pass. `tests.docs_impact` still lists 11 routed pages that need a waiver in
  the PR body, which is not written yet. Mypy and `nox -s docs` were not run here.

## Findings

### 1. Major: X303, sparse numeric and boolean baselines no longer fit, and the message is false

`src/cleverly/survival/data.py:166-173` (`baseline_matrix`).

Input: a pandas sparse column, for example `pd.get_dummies(frame, columns=["g"], sparse=True)`, passed as
`baseline=` to `ContinuousSurvivalTMLE.fit`. At `4b1b2f40b` it fits. At `dd1ecaa8d` it raises
"covariate 'g_v' is Unknown, and a continuous-time survival fit reads numeric covariates only. Encode it as
0/1 indicator columns". The column already is a 0/1 indicator, so the remedy sends the user in a circle.
narwhals reports `Unknown` for pandas sparse and `longdouble`, and `refuse_non_numeric` refuses `Unknown`. The scope says "Keep
numeric estimates", and the plan says "no direct fit is lost" and lists numeric and boolean baselines as unchanged.

**Fix.** In the helper, when the narwhals dtype is `Unknown` and `column.to_numpy().dtype.kind` is in
`"fiub"`, cast that array to float; leave the rest to `refuse_non_numeric`. Complex and period columns stay
refused. Add a sparse float and a sparse boolean case to `test_numeric_baselines_keep_their_values`.

### 2. Minor: X303, an object column of complex numbers raises a plain `TypeError` on the study route

`src/cleverly/survival/data.py:194-196` (`_object_numbers`).

`complex` is a `numbers.Number`, so the column is admitted and `astype(float)` raises
"float() argument must be a string or a real number, not 'complex'". The study route raised a `DataError` naming
the column before; the direct route raised this `TypeError` already.

**Fix.** Test `isinstance(value, Real | Decimal | np.bool_)` instead of `Number`.

### 3. Minor: X196, a dose with a missing value no longer gets the missing-value refusal

`src/cleverly/data/mediation_data.py:32-46` (`_refuse_undiscrete_treatment`).

Input: more than 20 finite levels plus one `NaN`, null or infinite value. The old refusal was "a has 1 missing
value(s)"; the new one counts levels and names the continuous point design, which then refuses the
same frame ("a contains missing or non-finite values"). The docstring says a column with a missing value "is left to that
method's own refusals", and the plan says a missing value keeps its refusal. The test covers only 20 levels plus a gap. The
message itself is true. A treatment of unhashable values also now raises `TypeError` where it raised `DataError`.

**Fix.** Either return early when the column holds a null or non-finite value, with a test at more than 20
levels, or keep the order and correct the docstring to say that only a treatment within the limit is left to those refusals.

## The same defects in sibling modules (all predate this diff; not counted)

- **Plain `ValueError` for text (X303).** The time and event casts beside the fixed one:
  `survival/engine.py:1097-1098` and `survival/data.py:118-119`, on both routes. Text times that parse, such as
  `"1.5"`, still fit as numbers. The same casts are at `survival/_longitudinal_data.py:287-289`.
  `_external_score` (`study.py:7512`) raises it for a text score column.
- **A missing covariate with no column name (X303).** `survival/_longitudinal_data.py:291-306` says "every
  time-varying covariate value is a finite number", and a nullable boolean with a null raises a plain `TypeError`.
  The same container refuses object and sparse numeric columns with the indicator remedy.
- **Invalid keyword advice (X196).** None found: `longitudinal/data.py` passes its own remedy.
- **Unnamed arms (X252).** None: the censoring check has one probability per node and names the node.
- **Impute-or-indicator advice (X251).** None: `causal_data.py:3154` does not offer an indicator.
- **Cross-fitting advice (X247).** None: the only other printer is the structural summary, which needs no bounds.

## Remediation

| finding | result | reason |
| --- | --- | --- |
| major, X303 sparse columns | fixed | a column of a dtype narwhals does not know, that NumPy reads as numbers, is cast; sparse float and boolean cases added |
| minor, X303 complex objects | fixed | the object test admits real numbers, `Decimal` and booleans; a complex case added |
| minor, X196 missing value above 20 levels | fixed | the count returns early on a gap; the test covers 20 and 1,250 levels |
| sibling casts of time, event and score columns | filed | outside X303, whose scope keeps the other error types; a new TRACKER row holds them |

## Repeat review (d1e71fb27)

**Verdict: merge after fixes.** One major (X196) to fix with a test; no further review round needed.

Diff read: `dd1ecaa8d..d1e71fb27`. Probes ran in detached worktrees of `d1e71fb27` and `4b1b2f40b`, with
`cleverly.__file__` checked. The two edited test modules pass (113 tests); ruff check passes on `src` and those modules;
mypy passes on the two source files. `nox -s docs` was not run.

Counts: 0 blockers, 1 major, 1 minor, 1 nit.

Earlier findings:

- **Major, X303 sparse columns: fixed.** Sparse float, integer, unsigned and boolean columns, and `longdouble`, build on
  both routes; the values equal the base direct route. Sparse with `NaN` or infinity gets the missing-value refusal. Interval, Period, complex,
  category, date and duration columns are refused by name. New finding 2 is what is left of this.
- **Minor, X303 complex objects: fixed.** Python and NumPy complex objects are refused by name (pandas; Python complex in polars).
  Objects of NumPy scalars, `Decimal` and `Fraction` still build.
- **Minor, X196 missing value above 20 levels: fixed** for null, `NaN` and both infinities in float, `Int64`, `Float64` and
  arrow-backed pandas columns, and in polars and pyarrow frames, at 20, 21 and 300 levels. Integer columns count as before.
  The unhashable-value `TypeError` that finding 3 also named is not fixed; new finding 1 covers it.

### 1. Major: X196, a polars `Object` treatment no longer builds a mediation design

`src/cleverly/data/mediation_data.py:44` (`column.n_unique()`).

Input: `MediatedTreatment` on a polars frame whose binary treatment is
`pl.Series([0, 1, ...], dtype=pl.Object)`. At `4b1b2f40b` it builds and a natural-effects fit runs. At `d1e71fb27`
it raises polars' own "InvalidOperationError: `arg_unique` operation not supported for dtype `object`", for any number of
levels. `dd1ecaa8d` fails the same way, so the first review missed it; the remediation did not add it. A pandas column of lists with 20 levels
also built before and now raises "TypeError: unhashable type". Rated major because a valid fit is lost, as for the sparse columns.

**Fix.** Count as `encode_treatment` does, on the NumPy values:
`values = column.to_numpy()`; test the gap with `values.dtype.kind == "f" and not np.isfinite(values).all()`;
`distinct = np.unique(values).size`. Tried: both inputs build again, sparse and `longdouble` infinities get the missing-value
refusal back, and the two test modules pass. Add a polars `Object` binary treatment as a test.

### 2. Minor: X303, numbers of an unknown dtype that NumPy reads as objects are still refused

`src/cleverly/survival/data.py:193-195` (`_untyped_numbers`).

Input: a pyarrow `decimal256` baseline, or a pandas sparse column of object dtype that holds floats. The direct route fits both at
`4b1b2f40b`; now both are refused as "Unknown" with the indicator remedy. An all-null pyarrow column also gets that remedy, where the
direct route said "finite numbers".

**Fix.** For an `Unknown` column whose NumPy kind is `"O"`, continue to the object test instead of returning `None`. Tried:
both build, the all-null column gets the missing-value refusal, and Interval, Period, complex and sparse text stay refused by name.

### 3. Nit: X303, two object values raise a raw error on the study route

`src/cleverly/survival/data.py:202`. An object column holding `10**400` raises `OverflowError`, and one holding `Decimal("sNaN")` raises
`decimal.InvalidOperation`. The study route raised a `DataError` before; for `Decimal("sNaN")` the direct route already raised a raw error. Optional.

## Third review

**Verdict: merge.** The three findings of the repeat review are fixed. Two optional nits are left; neither needs another round.

Commit read: `2c79baf80` (diff `d1e71fb27..2c79baf80`, two commits). Counts: 0 blockers, 0 major, 0 minor, 2 nits.

Checks: 476 build probes (pandas, polars and pyarrow; treatments with 2, 3, 20 and 21 levels; baselines on the direct and
study routes) ran in detached worktrees of `4b1b2f40b` and `2c79baf80`, with `cleverly.__file__` checked, and were compared
case by case. The probes built containers; they did not run fits. The two edited test modules pass (119 tests); ruff check
and format pass on `src` and both modules; mypy passes on the two source files. The full fast suite and `nox -s docs` were not run.

Earlier findings:

- **Major, X196 polars `Object` treatment: fixed.** It builds with 2, 3 and 20 levels, and so do pandas columns of lists. Labels that do not
  sort give the base errors again.
- **Minor, X303 unknown dtypes read as objects: fixed.** `decimal256`, `decimal32` and sparse object columns build on both
  routes with the base values; all-null columns get the missing-value refusal.
- **Nit, X303 raw errors: fixed** for `10**400` in pandas and polars and `Decimal("sNaN")` in polars. Not fixed for `Decimal("sNaN")` in pandas (nit 1).

Inputs that built at `4b1b2f40b` and are now refused:

- Treatment: only the one in nit 2.
- Baseline, direct route: text, category and date columns, as planned. Also duration columns, `complex128` columns
  (the base dropped the imaginary part), and object columns that mix numbers with numeric text or hold a 0-d array. The
  study route refused all of these at the base, and the first two were accepted by the repeat review, so none is counted as a finding.

### 1. Nit: X303, `Decimal("sNaN")` in a pandas object column still raises a raw error

`src/cleverly/survival/data.py:201`. pandas' own null test raises `decimal.InvalidOperation` before the `try` at line 204, so both
routes raise it; the comment at line 206 says the case is caught. The input never built.

**Fix.** Start the `try` before line 201 and catch `(ArithmeticError, ValueError)`. Tried: the column is refused by name and
`test_longitudinal_text_covariates.py` passes (68 tests). Optional.

### 2. Nit: X196, numeric labels that differ only past float precision are now counted apart

`src/cleverly/data/mediation_data.py:47`. A treatment `2**53 + (i % 21)` has 21 distinct integers, which
`encode_treatment` merges into 11 levels when it casts to float. It built at the base and is now refused as 21 levels; `longdouble` labels
that differ by `1e-17` do the same. The base result merged distinct arms silently, so the refusal is the safer answer.

**Fix.** None recommended. To match the base exactly, count `values.astype(float)` when `values.dtype.kind in "fiu"`.

### Remediation (second and third reviews)

| finding | result | reason |
| --- | --- | --- |
| second review, major, X196 polars object treatment | fixed | the count reads the NumPy values, as the container does |
| second review, minor, X303 `decimal256` and sparse objects | fixed | both reach the object test |
| second review nit and third review nit 1 | fixed | a value past the float range or a signalling NaN is refused by name |
| third review nit 2 | rejected | the 21 labels it names were silently merged to 11 before; refusing is right |
