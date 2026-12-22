# Batch D plan: refusals and input checks

Rev 3, 2026-12-22

Rows X196, X197, X247, X251, X252, X253, X300 and X303, one section each. Code is cited at
cleverly-tmle `4b1b2f40b`. Each finding was confirmed by reading that code. Every change is a message,
an input check or a summary note. None changes a fitted number, a label or a statistical rule, so
no study runs, no estimand or support key is added, and no plot or assessment operation changes.
Each row is its own commit with its own tests, on branch `claude/project-thread-1g6v3h`.

## X196 Continuous dose in a mediation design

- **Now.** `MediationData.from_design` (`data/mediation_data.py:123`) calls `CausalData.from_frame`,
  which reaches `encode_treatment` with its default remedy (`data/validate.py:446`,
  `causal_data.py:1088`). That remedy names `treatment_kind=`, which `MediatedTreatment` has not.
- **Change.** `from_design` counts the distinct finite treatment values before it builds the
  base container, beside its existing count of the confounder, and only when the treatment is a
  string that names a column. Above `MAX_TREATMENT_LEVELS` it
  raises one `DataError` (`invalid_declaration`) that names the column, the count and the limit, says a mediation
  design needs a discrete treatment, and says the package does not group a dose by itself. The
  way on: an exposure with at most 20 levels defined before the analysis. For a column NumPy
  reads as integers or floats only (not `Decimal`, which the point design refuses), it also names `PointTreatment(treatment_kind='continuous')`, which gives effects of the dose
  with no split into direct and indirect parts; a text column would be refused there.
- **Unchanged.** `CONTINUOUS_REMEDY` for designs that take the keyword. A missing column, a
  missing value and a thin arm keep their own refusals.
- **Tests.** The audit's 1,250-row frame refuses once, names `a`, and does not offer the keyword on
  this design; the caller's frame is unchanged; a two-level control builds; the recommended point
  design builds on the same frame; pandas and polars; exactly 20 levels plus a NaN (a true NaN in
  polars) gets the missing-value refusal; 25 text levels refuse without the point design; an absent
  treatment keeps its `DataError`.

## X197 Unused column with a non-string label

- **Now.** `_unused_columns` (`study.py:9799`) runs `frame.select(unused)`, and narwhals refuses a
  label that is not a string.
- **Change.** Keep the column, by position: `frame[:, positions]`. A role label must be a string,
  as the user guide says; an unused label is not a role, every other design already ignores one,
  and position is lossless where renaming can collide (`7` and `"7"`). `_external_score`, through
  which `assess_score`, `targeting_curve` and their `compare=` read the kept columns, refuses a
  label that is not a string: narwhals reads an integer key as a row.
- **Unchanged.** The X147-F5 refusal of a role label, and of unclaimed columns that
  `CausalData.from_frame(covariates=None)` would read as covariates.
- **Tests.** Integer, tuple and string unused labels build and give the same prepared arrays; the kept frame holds the
  labels `7` and `"7"` with their own values, and `assess_score` on `"7"` reads the string-labelled
  column; `assess_score` and `targeting_curve` refuse `7`, and a tuple, by name; the caller's frame is unchanged after
  success and after a refusal.
- **Docs.** `user-guide/data-design.md`, "Column names and text columns": only a column with a
  role needs a string name.

## X247 Cross-fitting advice without its outcome-bound requirement

- **Now.** The in-sample note (`_summary/vocabulary.py:654`, added at
  `estimators/_point_summary.py:783`) says "cross-fitting ... gives out-of-fold predictions". The
  engine refuses that fit on a continuous outcome with no declared `q_bounds` (`tmle.py:6067`).
- **Change.** When cross-fitting would meet that refusal, the note adds: cross-fitting a
  continuous outcome needs its lowest and highest possible values, declared as
  `q_bounds=(lower, upper)`; they come from how the outcome is measured, not from the data; without
  them the fit cannot be cross-fitted. The warning sentence stays.
- **The condition reads the request.** `result.config.q_bounds` is the resolved scale: with
  nothing declared it holds the padded observed range, and with `(0, 1)` declared it is `None` (the identity).
  Both read the wrong way round. The condition is therefore `data.family != "binomial"` and
  `result.estimator.q_bounds is None`, the engine's own test. `AdaptiveIPTW` has no outcome
  scale and never refuses, so its note stays as it is. A result with no estimator record reads
  `result.method.targeting.q_bounds`.
- **Same defect, longitudinal.** `LTMLE` refuses the same way
  (`longitudinal/estimator.py:11351`), `BlipProjection` through it, and their summaries print the
  same advice (`_summary.py:753`, `_blip_summary.py:185`). They get the same sentence under the same
  condition. A blip hands each node fit the padded observed range as `q_bounds` when none was
  declared (`blip.py:1518`), so the inner estimator carries a private flag that its scale was read
  from the data, and the node fit's note reads it. The inner scale does not change.
- **Structural nested means are left alone.** `StructuralNestedMean` has no `q_bounds` and
  cross-fits an undeclared continuous outcome, so the sentence would be false there.
- **Tests.** The five recorded cases (undeclared in sample and cross-fitted; declared `(0, 1)` in
  sample and cross-fitted; undeclared bounded), short and full summaries. A parametrized test
  asserts the sentence appears exactly when the same fit with `cross_fit=True` refuses: continuous
  undeclared, continuous declared at `(0, 1)` and at a wider range, binary, CTMLE, DRTMLE,
  adaptive IPTW, LTMLE, SDR and a blip. The node fits of an undeclared and a declared blip; a result
  with `estimator=None`; a cross-fitted structural fit of an undeclared continuous outcome runs.
- **X237** owns interval performance. The note makes no coverage claim about the bounded route.
- **Notebooks.** `cross-fitting.ipynb` declares `q_bounds`, and `sequential-pricing.ipynb` has a yes/no outcome,
  so neither printed note moves.

## X251 Missing numeric adjustment

- **Now.** `check_covariates` (`data/validate.py:681`) offers a missingness indicator as an
  alternative to imputing. The original column still fails.
- **Change.** The message keeps "contain missing or non-finite values", then says: the fit needs a finite value there, the package does not impute the named columns, and
  adding a missingness indicator leaves those values as they are. It says how to handle them is a
  choice to make before the fit, and recommends no strategy. It makes no claim about every row: a two-phase design
  admits a gap outside phase two (`two_phase.py:888`).
- **Tests.** One gap with and without a new indicator in the adjustment set: both name `age_z` and
  neither names the indicator; an infinite value; the complete control builds; the frame is unchanged; outcome and
  treatment gaps keep their own refusals.

## X252 Invalid assignment probability

- **Now.** `known_mechanism` (`data/known_mechanism.py:835`) reports the rule and no column.
- **Change.** The rule stays, followed by each offending arm in level order with its row count:
  the column name and arm for a column mapping, the arm for an array mapping or an `(n, K)` array,
  and `P(A = 1 | W)` alone for an `(n,)` vector, whose complement the caller never wrote. A
  vector's row counts when either arm fails, since a value such as 1e-17 fails only through its
  rounded complement.
- **Same defect, longitudinal.** `_node_matrix` (`:1181`) names the node only. It gets the same
  arm list, with column names when they were declared, and an `(n, T)` array names the second
  level only. The partial-NaN count reads only rows where another arm is given. Its closed interval and its rule that a row
  is NaN in every arm or none stay.
- **Unchanged.** The open interval, the finite rule, the sum check and its text.
- **Tests.** A gap in each column; both columns; 0 and 1 as values; the mapping in reverse order;
  three arms; the array forms; 1e-17 in a vector; the clean control; the frame unchanged; the sum refusal; the node
  forms, the `(n, T)` array and a row not at risk among them.

## X253 Duplicate panel key

- **Now.** `_index` (`longitudinal/panel.py:341`) says "(unit, decision time) pair(s)" and names
  neither column.
- **Change.** Name both columns with the count and the first pair, keep the one-row rule, and add
  that a label reused by two units, for example in two clusters, must be made unique first.
- **Tests.** The local-ID panel names `person` and `visit` with 20 pairs and unit 0 at 10;
  reversed row order gives the same message; the unique-ID control builds; a site that varies
  within a person still names `site`; the frame is unchanged.

## X300 Fay pattern mismatch

- **Now.** `_ADJUSTED_FAY` (`data/replicates.py:177`) asserts that the agency adjusted the
  weights and asks for `id=` and `degf=`, even when one was passed. `fay_adjusted` shows only that some
  factor is not exactly one of `rho` and `2 - rho`.
- **Change.** The message says that: the column, the two expected factors, and that some row fits
  neither or cannot be told apart. It asks first to check the columns, `type=` and `rho=` against
  the agency's documentation. Then, only if the agency documents Fay weights adjusted within the
  replicate, it asks for what is missing: `id=`, `degf=`, or both.
- **Unchanged.** `fay_adjusted`, the condition that refuses, and every estimate.
- **Tests.** JK1 columns declared Fay at 16 and 32 PSUs, with and without `id=`, and through
  `CausalStudy`, which refuses while it prepares the data, before a method says whether to split, name the
  mismatch and do not assert an adjustment; the wording for a missing `id=`, a missing `degf=` and both; adjusted Fay
  with both builds; the existing BRR, JK1 and unadjusted Fay tests pass unedited apart from the
  matched phrase.
- **Docs.** `scope-and-refusals.md:176`, the clause on adjusted Fay columns.

## X303 Continuous-time survival baselines

- **Now.** `ContinuousSurvivalTMLE._container` (`survival/engine.py:1080`) casts each baseline with
  NumPy, so a text column raises a plain `ValueError` and numeric-looking labels fit as numbers.
  `ContinuousSurvivalData.from_frame` (`survival/data.py:114`) refuses both.
- **Change.** One helper in `survival/data.py` builds the baseline matrix for both routes: it
  refuses text, categories and dates with `refuse_non_numeric`, casts with `column_array`, which
  reads a nullable null as NaN where the old cast raised `TypeError`, and names the columns that hold a missing or non-finite value,
  which both routes report without a name today. The type check runs before the time and event casts on both
  routes. Planning uses the same `_container`.
- **Object columns.** `refuse_non_numeric` refuses every object column, and the direct route fits
  one that holds numbers or booleans today. The helper admits an object column whose non-null values are all
  numbers or booleans, and casts it through NumPy with nulls read as NaN (polars has no cast
  from an object column), so no direct fit is lost and the study route gains the same columns.
  `refuse_non_numeric` itself, which `ContinuousLongitudinalTMLE` also uses, does not change.
- **Unchanged.** Numeric and boolean baselines, `ValueError` for an empty `baseline`, and the
  discrete-time encoding.
- **Tests.** Text, numeric-looking text, a pandas category of numbers and a polars string, in
  `fit`, `planned_fits` and the study route: `DataError` naming the column. The indicator remedy
  fits. The matrix equals the old cast bit for bit on float, float32, integer, boolean and object
  columns of floats, booleans and `Decimal`. A NaN and a null in nullable `Float64`, `Int64` and
  `boolean` columns are named.
- **Docs.** `continuous-time-survival.md`, the paragraph after the refusal table: add the text
  covariate to the `DataError` list.

## Checks and order

Order of commits: X196, X197, X251, X252, X253, X300, X303, X247. Then ruff, mypy, the edited test
modules and those of the changed modules, `tests.prose`, `tests.docs_impact`, `nox -s docs`, and one
implementation review. Open questions: none.
