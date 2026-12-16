# X136 C, implementation review 7 (adversarial): a saved result stores the data once

Branch `x136-c`, commit `b3d276b6` on `origin/main` (`3ca2c22a`). Reviewed `git diff origin/main`
(`src/cleverly/study.py`, `tests/unit/test_study_source_columns.py`, two doc pages). I ran
probes against `origin/main` and against the branch: an export of `origin/main`'s `src`, and
`_external_score` and `assess_score` called on many designs, dtypes and backends. I also ran
`tests/unit/test_study_source_columns.py`, `test_test_tiers.py` and
`test_score_assessment_tmle.py`: 108 passed.

## Verdict: fix then merge

The mechanism is correct. Adjustment scores are read bit for bit as before, no estimate moves,
and `_source` has no reader besides `_external_score`. The saved-size property holds: the ratio is
1.157 against 2.066 with the whole frame, and the bound is 1.3. One finding contradicts the
owner's condition that "no feature is lost": a two-phase design's phase-one auxiliary column was
a working external score on main and is now refused (finding 1). The other findings are small.

## Answers to the six checks

1. **Role lists.** Every column-naming field of `PointTreatment`, `TrialWithExternalData` and
   `MediatedTreatment` is listed. This includes the replicate columns and strata (`fpc` is
   refused at construction), `CaseControl.columns` (`matched_set` and `matched_on`), the
   treatment-probability columns, and the two-phase columns. `RANDOMIZED_INTERCEPT` is added to
   the prepared copy only, never to the caller's frame. No design renames a caller's column
   except through encoding: categorical indicators are named `col__level`, and a boolean keeps
   its name. Those columns are listed by their source name, so they leave `_source`. One listed
   entry is wrong: `phase_one`, finding 1.
2. **Bit identity.** A retained numeric adjustment column is written by `_encode_covariates`
   through `column_array`, a narwhals `cast(Float64)`. That gives the same doubles as main's
   `to_numpy().astype(float)`. Measured identical for float64, float32, int64 (above 2**53
   too), nullable `Int64`, polars `Int32`, bool (pandas and polars), and an exact duplicate
   that reads its twin. Twins are found by an exact byte comparison in `check_covariates`, so
   the twin's bytes are the column's bytes. Polars nulls and NaNs are refused at `prepare` on
   both branches. A two-phase filled column is refused as before. Main read NaN there, and the
   branch checks `two_phase.filled`. Main and branch return different results in only three
   cases, all of them refusals: a pandas `Categorical` adjustment column (main read its
   category values), a constant dropped adjustment column, and the two-phase cases of finding
   1. **No estimate changes.** `_unused_columns` runs after `prepare` and reads the caller's
   frame only.
3. **Refusing other design columns.** For the outcome, treatment, indicators, weights, cluster,
   replicates, sampling probability and certainty columns, the refusal is right. Two refusals
   could reject a valid score:
   - A phase-one auxiliary column, which can be a function of W only (finding 1).
   - A `treatment_probabilities` column, which is by definition a function of W only (finding
     3).
4. **Other readers.** I grepped `src` and `tests` for `._source`, `"_source"`,
   `__getstate__`, `__reduce__`, `CausalStudy.__new__`, `_study=` and copy or replace of a
   study. The only reader is `IdentifiedEffect._external_score`, line 7536. `replace(effect,
   ..., _study=self)` carries the study itself, and no subset, `with_data`, refutation,
   two-phase or refit path rebuilds a study from `_source`. A study built from a prepared
   `CausalData` now gets `None` and reads adjustment scores from its covariates. On main,
   `as_frame(CausalData)` raised a `TypeError`, so this is an improvement.
5. **Memory.** `frame.select(unused)` does not copy on pandas 3.1.1 (copy-on-write) or polars
   2.1. `np.shares_memory` is True for both. Pandas older than 3 without copy-on-write copies
   only the unused columns. No case copies the whole frame. For pandas, see finding 4.
6. **Tests and docs.** The size test and its mutation control are sound. The size test's
   margin is wide: 1.157 measured against a bound of 1.3. Coverage of the role list and the
   docs wording have gaps (findings 5 and 6).

## Findings

1. **Medium.** `src/cleverly/study.py:882` (`self.phase_one` in `PointTreatment._role_columns`).
   A phase-one auxiliary column that is no other role is listed as used, but no reader of the
   prepared data returns it as supplied. It lives only in `TwoPhaseRecord.phase_one`, encoded.
   So `_design_score` refuses it ("has a role in the design").
   - On main, a two-phase study scored by such a column completed end to end. I measured
     `assess_score("Aux", computed_from=["W"], ...)` with `Aux = 1 + W` in `phase_one=` and
     not in the adjustment set. Main gave the same psi as the identical score column `S`
     (1.679068, -0.087223, 0.080607). The branch raises a `DataError`.
   - Two-phase cohorts often record exactly such a cheap baseline risk score on every row, so
     this is a lost feature.
   - **Fix:** drop `self.phase_one` from the list. A phase-one column that is also the outcome,
     treatment or an adjustment column is still listed through that role. The others are then
     kept in `_source`. They are few, and they are not stored as supplied elsewhere. Add the
     `Aux` case as a test.
   - **Related, low.** An adjustment column that is recorded on every row but left out of
     `phase_one=` was readable on main. On the branch it is refused by the `filled` branch of
     `_design_score` (line 9852) with "must hold one finite value per study row", which is
     false for the caller's column. Refusing is fine: the stored copy is filled. The message
     should say that the column is phase-two only, so the study holds it filled outside phase
     two, and that the user should name it in `phase_one=` if it is recorded on every row.

2. **Low.** `src/cleverly/study.py:9826` (the `_unused_columns` gate) keeps unused columns for
   designs that can never read them.
   - The gate is "prepared data is `CausalData`". `MediationData` subclasses `CausalData`, so
     a `MediatedTreatment` study keeps its unused columns. `assess_score` refuses mediation
     estimands, so nothing reads them.
   - `TrialWithExternalData` also keeps them. `identify(ConditionalContrast(...))` is refused
     on that design (measured), so `_external_score` is unreachable there too.
   - This wastes storage and contradicts the plan note's list "(`PointTreatment`,
     `TrialWithExternalData`)" in one case and its "nothing else reads" rationale in both.
   - **Fix:** keep columns only for `PointTreatment`, through `isinstance` or a design flag.
     Then `MediatedTreatment._role_columns` (line 1273) and `TrialWithExternalData._role_columns`
     (line 1560) can go. Otherwise, at least exclude `MediationData` and correct the
     `_unused_columns` docstring.

3. **Low.** `src/cleverly/study.py:9849-9862`. A `treatment_probabilities` column (the known
   P(A = a | W)) was accepted as a score on main, and the branch refuses it as "has a role".
   Such a column is a fixed function of W, so the refusal reason does not apply to it. This is
   rarely useful as a CATE score, but the old behavior did not need a refusal. **Fix:** either
   leave the known-probability columns out of `_role_columns`, which costs one column per
   level, or keep the refusal and list it in the docs refusal row as a deliberate narrowing.
   The constant and categorical-adjustment refusals (check 2) are fine as they are: a constant
   score has no spread, and a categorical label is not a magnitude. The docs row already names
   "an encoded categorical".

4. **Low.** `src/cleverly/study.py:9836` (`frame.select(unused).to_native()`). On pandas with
   copy-on-write, the selection is a view into the caller's blocks. A frame with one
   consolidated float block, such as `pd.DataFrame(ndarray)`, `read_csv` output or a
   concatenation, then pins the whole block in memory for the life of the study. I measured an
   8 MB base held behind a one-column `_source`.
   - The pickle is unaffected: the saved size property holds, and the pickled `_source` is
     160 KB.
   - Main pinned the whole frame, so this is no regression. It still falls short of
     `docs/architecture-invariants.md` "Dataframes and labels" ("do not pin input memory")
     and of the in-memory reading of "stores the data once".
   - **Fix (optional):** for a pandas result, take `.copy()` of the selection. It copies only
     the unused columns. Polars columns are separate buffers, so polars needs nothing.

5. **Low (test).** `tests/unit/test_study_source_columns.py:123`. The role-list test covers
   missingness, weights, cluster and the trial `source` only. Nothing would catch a future
   design field that names a column and is not added to `_role_columns`. That would be
   harmless, since the column would only be stored twice. Nothing catches a wrongly listed
   field either, the finding 1 class.
   - **Fix:** add a structural test. For each `PointTreatment` field that names columns,
     build a design with a fresh column in that role and assert that the column leaves
     `_source`. Add the finding 1 auxiliary-score case as the witness that a non-role column
     stays.
   - Also add one bool or int adjustment-column score. The current adjustment test uses
     float64 only.

6. **Low (docs).**
   - `docs/user-guide/results-assessment.md:90-92` says that the other columns are kept "for a
     point-treatment design". The code also keeps them for trial and mediation designs. Fix
     the code (finding 2) or the text.
   - The reflowed paragraph leaves line 96 at 154 characters. The surrounding prose wraps at
     100.
   - `docs/technical-reference/conditional-effects.md:335` lists the readable columns
     correctly. After finding 1, add the phase-one column. The refusal row at line 914 needs
     the finding 3 decision.
   - Run `python -m tests.docs_impact --worktree` before handoff. `nox -s docs` was not run in
     this review.

## Not findings (checked)

- **Arrow input.** A pyarrow `Table` is kept as a pyarrow `Table` and scores identically.
- **Case-control and two-phase row counts.** Neither prepare reorders or drops rows, so reading
  covariates by row agrees with main's frame read.
- **Strata and `treatment_adjustment` columns.** Both are subsets of the adjustment set, so they
  are readable from the covariates.
- **Tiers.** The new module imports `tests.unit.test_score_assessment_tmle`, not
  `tests.studies`, so it belongs in the `every` tier. `test_test_tiers.py` passes.

## Remediation check (commit `97b77c86`)

**Verdict: merge.** All six findings are resolved, and I found nothing new broken.

I re-ran both earlier probes against the new commit: the `_external_score` matrix and the
end-to-end two-phase and memory script.

| finding | resolution | checked |
| --- | --- | --- |
| 1 phase-one auxiliary | `phase_one` is no longer in `PointTreatment._role_columns`. A phase-one column with another role stays listed through that role. The refusal of a filled adjustment column is scoped to `column in design.adjustment`. Its message now says that the column is "recorded in phase two only ... name it in phase_one=". | The probe score `Aux` is read again. End to end, its psi (1.679068, -0.087223, 0.080607) equals that of the identical column `S`, as on main. Filled columns `Wi` and `X` give the new message. A filled outcome or treatment still falls through to the role refusal. The new tests cover both the witness and the refusal. |
| 2 keep for designs that can read | `_unused_columns` and `_design_score` gate on `isinstance(design, PointTreatment)`. The trial and mediation `_role_columns` are removed. No subclass of `PointTreatment` exists in `src`. | The new test asserts `None` for trial and mediation studies. |
| 3 known probabilities | The known-probability columns are left out of the role list, so they are kept in `_source`. | The probe reads `P1` as a score again, and a test covers it. |
| 4 pandas pin | The pandas selection is copied with `nw.dependencies.is_pandas_dataframe`, which exists in narwhals 2.28. | `np.shares_memory` is now False for pandas and still True for polars. The copy holds only the unused columns. The size test still passes. |
| 5 tests | A structural test classifies every `dataclasses.fields(PointTreatment)` entry. A new field fails until someone classifies it. A field is classified as a role, a score column or a field that names no column. Each role and score field is checked with a fresh column `N`. New int and bool adjustment-score tests check against float copies. | The test passes. The field set equals the dataclass's 26 fields. |
| 6 docs | The technical reference names `PointTreatment`, boolean adjustment columns, phase-one columns and known-probability columns. The refusal table has a role row and a separate phase-two row. The long line in the user guide is rewrapped. The user guide's "for a point-treatment design" is now accurate. | No line in the user guide exceeds 100 characters. `ruff format --check` is clean. |

Everything else that the earlier probes compared reads as it did in the first pass. That
includes float32, int64 above 2**53, nullable Int64, polars, arrow input and the duplicate
twin. The Categorical and constant-column refusals are unchanged and acceptable.

**Commands run:**

- `test_study_source_columns.py`, `test_test_tiers.py` and `test_score_assessment_tmle.py`:
  114 passed.
- `test_known_mechanism_study_design.py`, `test_case_control_known_prevalence_design.py` and
  `test_serialization.py`: 101 passed.
- `ruff check` and `ruff format --check` on the changed files: clean.
- `mypy cleverly/study.py`: clean.

**Not run:** `nox -s docs` and `tests.docs_impact`. They belong to the handoff gate.
