# Docs review: `docs/examples/trial-with-external-data.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (`cleverly` 0.2.8). The notebook was read
cell by cell against `CLAUDE.md`, `docs/development/writing-for-readers.md`,
`docs/development/example-notebooks.md` and `docs/technical-reference/index.md`, and every API
call and narrated claim was checked against the code. Nothing was edited and no PR was opened.

How it was checked:

- `python scripts/execute_notebook.py docs/examples/trial-with-external-data.ipynb --check` ran
  the whole notebook (it has no refit cell, about 10 s). It reproduces every stored output except
  the version line, so all narrated numbers are current (ETD-S1).
- `pytest tests/unit/test_documentation_runtime.py -k trial-with-external-data` passes (7 tests).
  `python -m tests.prose --path` reports only the two `unlinked-claim` rows that
  `tests/prose-report.md` already records as accepted.
- The probes behind each finding are in
  [`probes/ex-trial-with-external-data-probes.py`](probes/ex-trial-with-external-data-probes.py).
  Their output is quoted below. Anything I could not verify is marked **guess**.

## What the notebook uses

| piece | where |
| --- | --- |
| `TrialWithExternalData(source=)` design, `CausalStudy(frame, design=)` | `identify` |
| `TrialATE(population="trial")` and `TrialATE(population="pooled")` | `identify`, `comparison` |
| `AdaptiveTMLEMethod(models=, runtime=)` at the defaults (`form="cv"`, `force_arm=False`, five folds) | `estimate`, `comparison` |
| `PointTreatment` + `ATE()` + `TMLEMethod(cross_fitting=CrossFitting(enabled=False))` as the pilot-alone comparator | `estimate` |
| `result.estimate`, `.support.label`, `support_report()`, `working_models` (`effect.selected`, `bias.selected`, `dictionary.phi_keep`, `psi_keep`) | `estimate`, `assessment` |
| `effect.summary()` (identification), explicit linear and logistic learners, one seed | `identify`, `estimate` |

It calls no protocol, no `summary()` of a fit, no `assess()`, `validate()` or `diagnostics`, no
plot, and none of `form="pooled"`, `force_arm`, `source_learner`, `working_basis`, `missingness`,
`outcome_family` or `planned_fits`. It is the only `CausalStudy` tutorial with no `StudyProtocol`
and no `assess()`, and one of three with no plot.

## Findings

Sizes: S is one edit with a callback tweak, M is a new cell or section with its callback,
L is a new generator or study. Each finding names its cell by id.

### STALE

**ETD-S1** · STALE · cell `setup` and the execution stamp · S

- Evidence: the stored output is `cleverly 0.2.4` and the stamp records 0.2.4 at 26d6a178;
  `src/cleverly/_version.py:5` says 0.2.8. `--check` exits 1 and the diff is that one line. No
  test gates the version, so the fast tier is green. Eight other notebooks carry 0.2.3 to 0.2.6
  stamps.
- Fix: re-execute with `scripts/execute_notebook.py` at the next regeneration. Do it in one sweep
  with the other stale stamps. It changes no number. **Guess:** whether a sweep belongs to this
  review or to a hygiene row.

**ETD-S2** · STALE (wrong mechanism) · cells `plan`, `association-reading`, `data-reading` · S

- Evidence: the reading says the pooled gap (7.57) is off "because the records' offered patients
  are sicker and their hospitals score differently". In the generator the records' offset
  (`records_shift = 3 + 2 * prior_utilization`) is added to both arms, so it does not move the
  unadjusted offered-minus-other gap. On 2,000,000 rows the population pooled gap is 7.179 with
  the offset and 7.211 without it. The miss comes from confounding by `discharge_risk` and from
  an effect that grows with risk. `plan` repeats the offset as a reason pooling is wrong.
- Fix: say that the miss comes from who was offered, and that the offset matters to a pooled fit
  only through the records' different mix of arms. If the page should show an offset that bites,
  give the records an arm-dependent part in `simulate`. That moves every number on the page, so
  it needs a rerun and the `index.md` row (7.57 against 6.05) updated, which makes it size M if
  taken.

**ETD-S3** · STALE (unstated limit) · cell `estimate-reading` · S

- Evidence: the reading says both fits use the same models, "so the comparison shows the records'
  contribution and not a change of models". The pilot-alone fit is in sample
  (`CrossFitting(enabled=False)`) and the borrowed fit is cross-fitted. The page never says why.
  A cross-fitted fit of a continuous outcome is refused without `q_bounds` (`CapabilityError`
  from `src/cleverly/estimators/tmle.py:4253`, probe output
  "needs a declared q_bounds"). `example-notebooks.md:114` asks the reading to name this kind of
  requirement in one sentence.
- Fix: add one sentence: the pilot-alone fit is in sample because a cross-fitted continuous
  outcome needs a declared `q_bounds`, and the pilot's score has no known range.

### MISSING-USE

**ETD-M1** · MISSING-USE (required) · no `protocol` cell · M

- Evidence: `example-notebooks.md:152-201` requires a protocol step with
  `dataclasses.replace(navigation_protocol(), ...)`, `"\n".join(protocol.summary_lines())`, the
  `changed_fields` assertion and `assert_protocol_recorded` in the callback. Every other
  `CausalStudy` tutorial has it. It runs on this design: `CausalStudy(frame, design=design,
  protocol=navigation_protocol())` fits, and `result.provenance.protocol_fingerprint` equals the
  protocol's fingerprint (`src/cleverly/estimators/atmle_result.py:1075`).
- Fix: add the `protocol` cell between `association` and `identify`. Derive it from
  `navigation_protocol()` and change the fields a randomized pilot with outside records changes
  (target population, eligibility or assumption rationale, and the strategies' versions). Pass it
  to `CausalStudy`. Update the callback and the `index.md` "shared study design" count.
- Related, outside this notebook: `AdaptiveTMLEResult.summary(detail="full")` prints no protocol
  lines, while the `TMLEResult` full summary does (probe: protocol text absent from the adaptive
  result's full summary, present in the point-treatment result's). `src/cleverly/estimators/_atmle_summary.py`
  has no `protocol` reference. That is a code gap for the owner of the summary, not a notebook edit.

**ETD-M2** · MISSING-USE (required) · cell `assessment` · M

- Evidence: `example-notebooks.md:276` says an adaptive fit runs `result.diagnostics.support()`,
  `score_equations()`, `nuisance_models()` and `corrections()`. The notebook names them in
  `interpret` and runs none, and it never calls `assess()` or `validate()`. Probes on the
  notebook's fit: `validate()` gives 3 rows, passed; `assess()` gives 16 rows, 4 run and passed
  (equations solved, overlap, outcome and treatment models, corrections) and 12 not run, each
  with a reason that names the working-model projection; `score_equations()` reports influence
  8.3e-4 against a tolerance of 0.058 and `converged=True`; `corrections()` reports one pass,
  converged. Both guarantees are read from the stored fit, so no cell refits.
- A reading that the printed columns support: `nuisance_models()` lists each fold's selected bias
  columns, and every one of the five folds holds a `prior_utilization` term (folds 0, 1, 3 and 4
  hold `prior_utilization` itself, fold 2 holds `prior_utilization_hinge0`). The generator's
  offset is `3 + 2 * prior_utilization`. This shows the reader that the fit found the right
  driver, which the current "3 of 44 terms" count cannot.
- Fix: extend `assessment` to print the `assess()` checks (pass or fail, and the count of rows not
  run with the common reason), the `score_equations` pass with the ratio to its tolerance (never
  the raw residual: `effect_model` is 2.2e-17, below the 1e-8 rule at `example-notebooks.md:211`),
  `corrections` convergence, and the bias columns by fold. Add the assertions to `check`.

**ETD-M3** · MISSING-USE (required) · cell `estimate` · S

- Evidence: `example-notebooks.md:221` says to show a full library `summary()` once and say which
  lines matter. The notebook prints `effect.summary()` for the question and hand-built lines for
  the fits, so a reader never sees the fit's own summary. Its note [2] says the interval is
  widened on the skewed side and need not be centred, and `to_frame()` reports
  `interval_scale = skew_t`. Note [3] and [4] repeat the membership floor and the term counts.
- Fix: print `borrowed.summary()` once and read the lines the page uses (the support label, the
  external-arm row, and the interval-scale note).

**ETD-M4** · MISSING-USE · no figure anywhere · M

- Evidence: `plots.ipynb` does not draw an adaptive fit, and this page has no figure. Probes:
  `cleverly.plotting.overlap(borrowed)` (the trial rows' treatment probability above and every
  row's trial-membership probability below, with the 0.01 floor and the share of external rows
  under it; `src/cleverly/plotting/_overlap_time.py:617`), `forest(alone, borrowed, ...)` (mixes
  a `TMLEResult` and an adaptive result on one axis, takes `truth=`) and `influence(borrowed)`
  draw. `balance`, `calibration`, `learners` and `weights` refuse with a reason, so none of them
  belongs on the page. `docs/user-guide/trial-with-external-data.md` already shows `overlap`.
- Fix: draw the forest of pilot alone, with records and (under Go deeper) all patients, with the
  truth line, and the overlap plot in `assessment`. Print the values beside each figure
  (`test_every_published_figure_has_a_non_image_companion`), and add each figure's
  `cleverly.plotting.notes` sentence to the reading.

**ETD-M5** · MISSING-USE · "Go deeper" · S

- Evidence: `estimate-reading` says the narrowing happens "because the records differ from the
  pilot by the same amount in both arms". That is a statement about the generator and no run
  tests it. `AdaptiveTMLEMethod(force_arm=True)` (`src/cleverly/methods.py:2136`, the user guide's
  options table) removes the gain by construction. On this data it gives 6.42, standard error
  0.69, interval 5.07 to 7.78, against 0.46 with the default and 0.67 for the pilot alone. It
  takes 1.3 s.
- Fix: one short Go-deeper cell that prints the `force_arm=True` fit beside the default and reads
  the standard errors, with the claim kept to this draw. The technical reference's exact-law
  numbers (`adaptive-tmle.md`, 0.48 against 1.00 on law `a0`) are the evidence to link.
  `form="pooled"` (0.3 s: 6.31, standard error 0.37) is the other listed option and fits the
  same cell as a quick-check line, but a single draw where the faster form is narrower should
  not be read as a property.

**ETD-M6** · MISSING-USE · "Go deeper", reading `interpret` · M

- Evidence: `interpret` says "report a fit with flexible learners" and shows none. The headline
  fit uses `LinearRegression` and `LogisticRegression`. **Guess (not run):** the outcome model has
  no arm-by-covariate or source-by-covariate terms, while the generator has an effect of
  `5 + 2 * discharge_risk` and an offset in `prior_utilization` on record rows, and enrollment
  depends on `discharge_risk` (the selective-enrollment condition that `adaptive-tmle.md`'s S6
  study and Karim 2026 describe). A boosted outcome learner
  (`HistGradientBoostingRegressor(max_depth=3, max_iter=100, learning_rate=0.05,
  early_stopping=True)`) gives 5.95, standard error 0.37, interval 5.23 to 6.67 in 2.1 s. The
  treatment learner stays logistic, so the `example-notebooks.md:210` rule on boosters below
  10,000 rows is not hit. `effect.planned_fits(method=...)` previews the fit count (75, exact)
  before a heavier fit runs.
- Fix: a Go-deeper cell with one flexible fit, printed beside the linear fit, and a reading that
  does not promote one over the other from a single draw. Keep it in the 60-second budget for
  non-refit cells. **Guess:** whether the simple-learner fit should then say it is misspecified,
  which the reader review should decide.

**ETD-M7** · MISSING-USE (required) · cell `assessment-reading` · S

- Evidence: `example-notebooks.md:242` says an overlap reading names the fitted model and what it
  cannot see. The reading gives "the lowest estimated chance that a record row could be a pilot
  row is 0.014" and does not say that the model is a logistic regression on the three
  covariates (linear in them, so it cannot see a bend or an interaction), or that this value is
  the initial membership probability before targeting
  (`_overlap_time.py:685`: "initial trial-membership probabilities; targeting then moves them").
- Fix: name the trial-membership model and both limits in one sentence. The same sentence belongs
  to `comparison-reading`, which quotes the same 0.014.

**ETD-M8** · MISSING-USE (required) · cell `method-evidence` · S

- Evidence: `example-notebooks.md:314-319` asks for a table with one row per fit (section, link
  to the registered study page, same law or another law), a sentence for each uncovered part,
  and a link to the method's "Validation issues special to this method" section. The cell is one
  paragraph with the two study links and one sentence on learners and sample size, and it covers
  neither the second fit (`population="pooled"`) nor the pilot-alone comparator by name.
- Fix: rewrite as the table. Rows: the trial effect (study `adaptive-tmle-trial`, scenarios of
  other laws), the all-patients effect (the `h2_pooled` scenario), and selective enrollment
  (`adaptive-tmle-selective`). State the gaps (this page's learners, 560 trial rows, five folds).
  The technical link waits on ETD-P1.

**ETD-M9** · MISSING-USE (required) · cells `identify`, `estimate` · S

- Evidence: `example-notebooks.md:223` asks for a comment on each line a reader changes for their
  own data. Only `source=` has one. The outcome, treatment and adjustment names in `identify` and
  `estimate` have none.
- Fix: add the comments. No output changes.

**ETD-M10** · MISSING-USE (optional, lower priority) · none · M

- Evidence: the user guide lists missing outcomes (`TrialWithExternalData(missingness=)`), a
  binary outcome (`outcome_family="binomial"`) and a controls-only external group as options, and
  the technical reference documents the missing-outcome form and a registered scenario for each
  (`a5`, `b1y`, `a4`). The page shows none. All run cheaply on the page's frame with a separate
  seeded stream: with 20% of scores dropped at random, the missingness fit gives 6.34, standard
  error 0.54; a binary outcome from the median split gives 0.27, standard error 0.03. A patient-
  reported 30-day score is a natural place for non-response.
- Fix: leave the notebook as is and keep these on the user-guide page, unless the next rewrite
  wants a missing-answers cell. **Guess:** whether the examples index should say that
  `survey-nonresponse.ipynb` covers the single-population version. If added, draw the missing
  indicator from its own named seed so no stored number moves.

### MISSING-PAGE

**ETD-P1** · MISSING-PAGE · `docs/technical-reference/adaptive-tmle.md` · S

- Evidence: the heading "Validation issues special to this method" exists in six entries
  (`point-treatment-tmle.md:3039`, `cv-tmle.md:852`, `collaborative-tmle.md:602`,
  `msm-projections.md:349`, `longitudinal-tmle.md:3546`, `dr-tmle/index.md:193`) and not in
  `adaptive-tmle.md`, whose sections end at "Evidence" (line 413) and "Reading list". The
  notebook's `method-evidence` cell has nothing to link under the rule at
  `example-notebooks.md:319`.
- Fix: add a short section that gathers what is special: every fit carries
  `working_model_projection`, no refutation or sensitivity analysis is derived (the
  `inference_gap` refusals, F40), and the studies ran at their own learners. Link from the
  notebook after ETD-M8.

## Observations outside this notebook (not counted)

- `docs/technical-reference/adaptive-tmle.md` contradicts itself on study S6. The "Evidence"
  paragraph says S6 has a committed result, and the results table (line 509) says "study S6 |
  pending the declared run". Verify against `method-evidence/adaptive-tmle-selective.md`; I did
  not read the study artifacts. Hand to the technical-reference reviewer.
- `docs/workflow.md:45` and `docs/getting-started/quickstart.md` name only `PointTreatment` and
  `LongitudinalTreatment` as designs, and neither mentions `TrialWithExternalData`. Hand to the
  workflow and getting-started reviewers.

## Counts

| kind | count | findings |
| --- | --- | --- |
| STALE | 3 | ETD-S1, ETD-S2, ETD-S3 |
| MISSING-USE | 10 | ETD-M1 to ETD-M10 (ETD-M10 optional) |
| MISSING-PAGE | 1 | ETD-P1 |

A natural grouping for roadmap items: ETD-M1, M2, M3, M7, M8, M9 and S3 are `example-notebooks.md`
conformance for this page (one notebook thread, size M in all); ETD-M4, M5, M6 are the added
teaching content (one thread, size M); ETD-S1 joins the stamp sweep; ETD-P1 is a short edit of
the technical entry that M8 depends on; ETD-S2 and M10 need a decision on whether to change the
generator.
