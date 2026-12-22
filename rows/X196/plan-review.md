**Verdict: amend then implement.** The amendments are plan text; no re-plan and no study is needed.

Plan read: `rows/X196/plan.md` rev 1, plans commit `dec616289`. Code read: cleverly-tmle `4b1b2f40b`.
Every probe below ran against a detached worktree of that commit (`cleverly.__file__` checked).

Counts: 1 blocker, 4 majors, 7 minors, 0 nits.

No row has to leave the batch. No row changes a statistical rule or needs a study. X303 as written
does stop some inputs that fit today (finding 3).

## Verified claims

| Row | Claim | Verdict |
| --- | --- | --- |
| X196 | The mediation route reaches `CONTINUOUS_REMEDY`, whose keyword `MediatedTreatment` lacks | true |
| X196 | `PointTreatment(treatment_kind='continuous')` builds on the audit-shaped 1,250-row frame | true for a numeric dose only (finding 4) |
| X197 | `frame.select` refuses non-string labels; `frame[:, positions]` keeps them | true: integer, tuple and NaN labels, and `7` beside `"7"`; also works on polars and pyarrow |
| X197 | Every other design ignores an unused label | checked for `MediatedTreatment` (builds); `_unused_columns` returns `None` for every design but `PointTreatment` |
| X197 | Keeping the column is right | yes: lossless, and scope allows it. Repeated labels are still refused before the selection |
| X247 | `config.q_bounds` is the resolved scale, `estimator.q_bounds` the request | true for TMLE (`None` against `(-4.92, 6.28)`), false for blip node fits (finding 2) |
| X247 | Condition matches the refusal | true by running both fits: TMLE, CTMLE, DRTMLE, LTMLE, SDR, blip. `AdaptiveIPTW` cross-fits undeclared |
| X247 | The structural estimator refuses the same way | **false** (finding 1) |
| X247 | Other summaries carry the advice | no: only the four sites the plan lists. Learned-rule fits skip the note; dose-response, mediation and ATMLE summaries do not print it |
| X247 | Neither notebook output moves | true: `cross-fitting.ipynb` cell 20 passes declared support; the `sequential-pricing` note is on a binary outcome |
| X251 | An indicator leaves the original column refused | true: per-column minima and maxima, `validate.py:676-686` |
| X252 | The rule names no column; the names are in `columns` | true |
| X253 | `_index` knows both names and sorts the pairs, so row order does not matter | true |
| X300 | `fay_adjusted` shows only that a factor matches neither value or both | true (`replicates.py:552`) |
| X300 | JK1 columns declared Fay refuse at 16 and 32 PSUs unless both `id=` and `degf=` are given | true: with both, the container builds. The plan rightly leaves that alone |
| X303 | The direct route casts text; the study route refuses it | true: `"1"/"2"` text, a category of numbers and even a datetime column build on the direct route |
| all | No fitted number moves | true except finding 3 |

## Findings

### 1. Blocker: X247, structural nested means never need `q_bounds`

The plan says the structural summary has the "same defect" and gets "the same sentence under the
same condition". `StructuralNestedMean` has no `q_bounds` setting (`longitudinal/structural.py`
names it only in `check_model`, lines 3982-4240). Probe on a continuous outcome, 400 rows:
`hasattr(m, "q_bounds")` is `False`, and `n_folds=5` with no declaration fits. The sentence would
be false there, and `result.estimator.q_bounds` would raise `AttributeError`.

The planned "one structural case each way" also cannot be built. An in-sample structural fit has
inference only when every learner is a `GLM` (`structural.py:2798-2800`), and then no learner is
flexible. Probes with a tree, ridge, lasso and OLS all gave `no_inference` and no in-sample note.

**Remedy.** Drop structural from the change and leave `_structural_summary.py:230` as it is.
State the reason in the plan. Replace the test with one that shows a cross-fitted structural fit of
an undeclared continuous outcome runs. If the shared text gets a new key, structural keeps the old one.

### 2. Major: X247, a blip node fit holds the resolved range as its request

`BlipProjection._inner_q_bounds` (`longitudinal/blip.py:1518-1529`) hands each inner `LTMLE` the
padded observed range. Probe, undeclared in-sample blip: the parent has `estimator.q_bounds` `None`,
while `node_fits[0].estimator.q_bounds` is `(-4.77, 6.60)`. The node fit's `summary()` prints
`in_sample_flexible`. Under the planned condition it would omit the requirement although the blip
refuses to cross-fit. This is the requested-versus-resolved confusion the scope file asks to avoid.

**Remedy.** Give the node fit the parent's request, for example a private flag on the inner
estimator that the scale was derived, read by the note's condition. Do not change the inner scale.
Test the node fit's summary for an undeclared and a declared blip.

### 3. Major: X303, object-dtype numeric baselines fit today and would be refused

`refuse_non_numeric` refuses the narwhals `Object` type. Probe through
`ContinuousSurvivalTMLE._container`: object columns of floats, of booleans and of `Decimal` all
build now; `ContinuousSurvivalData.from_frame` refuses all three. So the shared helper takes away
direct fits, against the plan's "Unchanged. Numeric and boolean baselines" and the scope's "Keep
numeric estimates". The message would also tell the user to encode a numeric column as indicators.

**Remedy.** In the shared helper, admit an `Object` column whose non-null values are all numbers or
booleans, as `_refuse_text` in `utils/frames.py` already does, and refuse the rest. Leave
`refuse_non_numeric` itself alone, because `ContinuousLongitudinalTMLE` uses it. The study route then
accepts these columns too; say so in the plan. Test object floats and booleans bit for bit on both
routes, and object text as refused. If the plan prefers to refuse, it must list the change under
"Change" and advise converting to a numeric dtype.

### 4. Major: X196, the way on is false for a text exposure

The refusal is reached by any column with more than 20 levels, not only a dose. A 25-level text
exposure in `MediatedTreatment` reaches it today. Following the planned advice,
`PointTreatment(treatment_kind='continuous')` then raises "a is not numeric (object), so it cannot be
treated as continuous". The scope requires that any recommended next step works. The current
message is conditional ("if the treatment is really continuous"); the plan drops the condition.

**Remedy.** Offer the point design only when the column is numeric (or word it "if `a` is a numeric
dose"), and say "dose" only there. Add a test with 21 or more text levels.

### 5. Major: X252, the longitudinal vector form is not covered

The plan reports `P(A = 1 | W)` alone for a point `(n,)` vector, because the caller never wrote
the complement. `known_node_mechanisms` builds the same complement for an `(n, T)` array
(`known_mechanism.py:1126-1129`) and passes both columns to `_node_matrix`. "The same arm list"
would then blame both arms for every value outside `[0, 1]`, one of them an arm the caller never supplied.

**Remedy.** Say that an `(n, T)` array names the node and its second level only. Pass that to
`_node_matrix`, and add the case to "the node forms".

### 6. Minor: X252, two counting details

- A vector value of `1e-17` is inside (0, 1), but its complement rounds to 1 and the check refuses
  (probe: refused). Counting bad rows on the vector alone reports zero rows. Count a row when
  either arm fails, and test it.
- In the partial-NaN refusal, count an arm's NaN only on rows where another arm is given. A row that
  is NaN in every arm is a unit not at risk, not an error.

### 7. Minor: X303, the cast must change for "a nullable null is named" to hold

A nullable boolean column with a null raises `TypeError: float() argument must be a string or a real
number, not 'NAType'` at `.to_numpy().astype(float)` on both routes, before any finiteness check. So
the old cast cannot stay. **Remedy.** Name the cast in the plan: `column_array`, which returned `nan`
for nullable `Float64`, `Int64` and `boolean` in the probe. Include nullable boolean in the test.

### 8. Minor: X251, "the package fills none in" is false on a two-phase design

`prepare_two_phase` admits a missing phase-two-only adjustment outside phase two and fills it
(`two_phase.py:888-896`). A frame with such gaps builds. With one infinite value in phase two it
reaches this message, which would say every row needs a value and nothing is filled. **Remedy.** Say
that the package does not impute the named columns and that an indicator does not replace the missing
value, without the "on every row" and "fills none in" generalities. Also cover an infinite value: the
message says "missing or non-finite", so its advice should not speak of a gap only.

### 9. Minor: X197, a kept non-string column is reachable by `assess_score`

With positional selection in place, `_external_score(7, ...)` says "the score column 7 must hold one
finite value per study row", because narwhals reads `source[7]` as a row (`study.py:7511`). A tuple
label raises a raw `TypeError`. The first message is false: the column holds one finite value per
row. **Remedy.** Refuse a non-string score label in `_external_score` with a `DataError` that asks
for a string name. Test both, beside the `"7"` case, which the probe confirmed reads the right column.

### 10. Minor: X196, the early count must not pre-empt other refusals

Two traps sit "beside the existing count of the confounder". On polars, `drop_nulls().n_unique()`
counts NaN as a value (probe: 3 for `1, 2, NaN, null`), so 20 levels plus a NaN would read as 21. The
planned test catches this only if the polars frame holds NaN and not null. `column_array` raises
`KeyError` for an absent column and `frame[0]` is a row, while `from_frame` refuses both as `DataError`.
**Remedy.** Count finite values, and only when the treatment is a string that names a column. Test
polars with a true NaN, and an absent treatment through `from_design`.

### 11. Minor: X247, a result with no estimator record still prints the note

`_learner_specs` falls back to `result.method.models` when `result.estimator` is `None`
(`_point_summary.py:91`). Probe: `dataclasses.replace(result, estimator=None)` prints the note, so the
planned condition raises `AttributeError` in `summary()`. Saved and loaded results keep the estimator.
**Remedy.** Without an estimator, read the method's declared targeting bounds, or, when neither is
recorded, print the sentence conditionally. Add this case, and add CTMLE, DRTMLE and SDR to the
parametrized test.

### 12. Minor: X300, the scope's "with and without splitting" is not tested

The scope asks for both PSU counts with and without splitting; the audit's checks were in-sample and
cross-fitted. The plan varies `id=` instead. The refusal is raised while the data are built, before
any split, so the risk is low. **Remedy.** Run the JK1-as-Fay case once through the study route with
`CrossFitting` on and off, or state in the plan why the container test covers both.

## Remediation (plan rev 2)

| finding | adopted | plan section changed |
| --- | --- | --- |
| 1 | yes | X247: structural nested means left alone, with the reason and a test that they cross-fit |
| 2 | yes | X247: a private flag on the blip's inner estimator |
| 3 | yes | X303: object columns of numbers or booleans are admitted on both routes |
| 4 | yes | X196: the point design is named for a numeric column only |
| 5 | yes | X252: an `(n, T)` array names the second level only |
| 6 | yes | X252: both counting rules |
| 7 | yes | X303: `column_array` is the cast |
| 8 | yes | X251: no claim about every row |
| 9 | yes | X197: `assess_score` refuses a label that is not a string |
| 10 | yes | X196: finite values, only when the treatment names a column |
| 11 | yes | X247: the `estimator=None` case and three more estimators |
| 12 | yes | X300: the study route with cross-fitting on and off |

## Repeat review (plan rev 2, 35927cd66)

**Verdict: amend then implement.** Three one-sentence amendments; no replan and no further review.

New counts: 0 blockers, 0 majors, 3 minors, 1 nit. Code and probes: cleverly-tmle `4b1b2f40b` in a
detached worktree (`cleverly.__file__` checked). Only the sections the fixes touched were read.

### Earlier findings

| finding | state |
| --- | --- |
| 1 | resolved: structural nested means are out, with the reason and a test |
| 2 | resolved: the scale is derived exactly when the blip's own `q_bounds` is `None`, which `_node_estimator` can see; the flag follows the existing private-attribute pattern (`_record_support`) |
| 3 | resolved for pandas object columns; the chosen cast loses polars `Object` columns (new finding 13) |
| 4 | resolved for text; "numeric column" needs a definition (new finding 14) |
| 5 | resolved |
| 6 | resolved: both counting rules match the checks in `known_mechanism` and `_node_matrix` |
| 7 | resolved for nullable dtypes: `column_array` maps the null to NaN |
| 8 | resolved: the new wording stays true on a two-phase design and for an infinite value |
| 9 | resolved for `assess_score`; `targeting_curve` has the same defect (new finding 15) |
| 10 | resolved: a non-string treatment label is refused by the design before `from_design` |
| 11 | resolved: every method class whose summary uses this note has `targeting.q_bounds` |
| 12 | resolved in substance; the added test cannot vary the split (new finding 16) |

### 13. Minor: X303, `column_array` refuses a polars `Object` column that fits today

The plan says "no direct fit is lost". Probe: a polars frame whose baseline has dtype `pl.Object` and
holds floats fits today through `ContinuousSurvivalTMLE.fit`, with the same estimates as the float
column. `column_array` refuses it: "cannot cast 'Object' type". Object floats and booleans both fail.
Pandas object columns of floats, booleans, `Decimal` and mixed values equal the old cast bit for bit,
as do polars `Decimal`, `Float32` and `Boolean`. A pandas object column holding `pd.NA` is
also refused by the cast, with "holds values that are not [numbers]" and not the missing-value message.

**Remedy.** For an admitted object column, set nulls to NaN and cast the NumPy array to float; use
`column_array` for every other dtype. Add a polars `Object` column of floats and an object column with `pd.NA`.

### 14. Minor: X196, a polars `Decimal` dose counts as numeric but the point design refuses it

narwhals reports `is_numeric()` as `True` for `Decimal`. Probe on 25 levels:
`PointTreatment(treatment_kind='continuous')` raises "a is not numeric (object)". A dtype test
would therefore still recommend a design that refuses. Integer, nullable `Int64`, pyarrow integer and
polars integer columns all build. A pandas object column of numbers is refused there too.

**Remedy.** Define numeric as the point design does: the column's `to_numpy()` dtype kind is `f`, `i` or
`u`. Add the `Decimal` case to the test beside the 25 text levels.

### 15. Minor: X197, `targeting_curve` also reads the kept columns

The plan calls `assess_score` "the one reader of the kept columns". `targeting_curve`
(`study.py:7861`) and the effect curve's `compare=` (`_curve_assessment.py:1137`) read them through the same
`_external_score`. Probe: `targeting_curve(7, ...)` gives the same false message, "the score column
7 must hold one finite value per study row". A check placed in `assess_score` alone leaves it.

**Remedy.** Put the check in `_external_score`, correct the sentence, and test `targeting_curve(7)`.

### 16. Nit: X300, the study-route test cannot vary cross-fitting

`CausalStudy.__init__` calls `design.prepare(data)`, so the refusal is raised before a method is named.
**Remedy.** Test the construction once and say in the plan that no split setting can reach the refusal.

### Remediation (plan rev 3)

| finding | adopted | plan section changed |
| --- | --- | --- |
| 13 | yes | X303: object columns are cast through NumPy, nulls as NaN |
| 14 | yes | X196: numeric means the dtype kinds the point design reads |
| 15 | yes | X197: the check sits in `_external_score`, tested through both callers |
| 16 | yes | X300: construction is tested once, with the reason |
