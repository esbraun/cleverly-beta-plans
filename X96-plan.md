# X96 plan: trim and differentiate the example notebooks (rev 2)

## Rev 2

Resolves reviews/x96/X96-plan-review.md (1 blocker, 5 majors, 7 minors). All adopted except m5's
fast-suite run: Eric's project rule forbids the full suite in cloud sessions, so targeted tests run
here and CI runs the suite. Changes against rev 1, which override sections 2 and 3 below:

- B1/M4 cross-fitting: keep the `sensitivity` cell (`robustness_value()`, nu^2; not a refit) with a
  short reading and this page's 0.419 in the conclusion; drop the benchmarks cell
  (`sensitivity-benchmarks`) and link point-treatment for the benchmarked reading. The repeated-folds
  reading gains one sentence: a bound on a repeated fit takes the median, and no study covers its
  limits. At a glance says the page builds on point-treatment (m7).
- B1b/M1 collaborative-tmle: keep the stress surface (the only sensitivity output reading the
  collaborative fit). Keep-list corrected: the omitted-variable bound is on the standard TMLE fit
  and does not cover the collaborative selection. Remove only the E-value.
- M2/M3 survey-nonresponse keeps generated outcomes (the 400-refit `simulated_outcome` failure on a
  missing-outcome fit) and its E-value (missing-at-random SD plug-in); only "Two checks this page
  cannot run" folds into one sentence (markdown only). population-impact defers to survey: remove
  its generated outcomes, fold its refused-checks section into one sentence, link
  `survey-nonresponse.ipynb` for known-effect checks on missing outcomes; keep refutation, tilt,
  bound and risk-ratio E-value.
- m2/m3 rule text lists what point-treatment runs; the exception test is per check ("its reading
  changes or adds to the page's conclusion for that target or generator"); a simulated surface whose
  induced treatment association stays near zero qualifies only when it is the page's sole
  sensitivity output on its fit (collaborative). The outline's Go deeper row is edited too. Sensitivity
  table rows edited so no row requires a removed section; new rows for eliminated and separable
  survival fits (X91 A, D); the censored TimeToEvent replay (X91 C) noted on the longitudinal row.
  The adaptive TMLE row goes in the X90 PR (feature not on main; agreed with that thread).
- m4 the cross-fitting and interventions 400-refit findings go in a Details dropdown under each
  page's refutation reading, decimals kept in UNPRINTED_DECIMALS.
- M5 claim ledger: reviews/x96/X96-claim-ledger.md, one fate per claim of each removed cell.
- m1 counts corrected: 20 notebooks; code calls on HEAD: refute 17, simulated_outcome 11,
  simulated_confounding 7, evalue 7, truncation_curve 3.

## Rev 1

Requested by Eric, 2026-11-09 22:31Z: "examine the old tutorials and consider whether any are
redundant. we want to cover the library methods with clear workflows, but we dont need repeats
that clutter. pick the stronger examples if there is full redundancy, and consider changes to make
the examples more differentiated and net valuable where there is overlap."

Docs-only row: no estimator, study or registry change. One cleverly-tmle PR.

## 1. Audit result

Inventory: 21 notebooks under `docs/examples/`, 118k words of cells and outputs. Method coverage is
the "Worked examples by method family" table of `docs/development/example-notebooks.md`; every
change below keeps that table true.

**No notebook fully repeats another**, so no notebook is removed. Each page fits at least one
method family or failure mode that no other page shows. The closest pairs:

| pair | shared | what only each one shows |
| --- | --- | --- |
| point-treatment-tmle / cross-fitting | same generator (`navigation_data`, n=3,000), same ATE, same boosted learners, 5 folds, `q_bounds`; point-treatment already fits CV-TMLE. Main path, protocol, conditions and the whole sensitivity section are near copies | point-treatment: wrong-model lesson, full checks battery. cross-fitting: in-sample vs out-of-fold, `repeats=3`, teams (`cluster=`), team plasmode |
| interventions / schedules-and-intensity | odds change (`Incremental`) and dose raise (`Shift`) explained twice | interventions: binary treatment, `Rule` regime, single continuous MTP with a cap. schedules: three-level incremental, `JointPolicy` on two doses, non-additivity. Distinct enough; schedules already links interventions |
| sequential-offers / weekly-outcomes | retailer, three weeks, consent censoring, LTMLE setup prose | offers: logged probabilities, three offer levels, paired contrasts, g-computation comparison. weekly: repeated outcome curve, `IPSIMethod`, `SDRMethod`. Distinct |
| longitudinal-survival / discharge-to-readmission | readmission, censoring | competing death and `eliminate=` vs one-treatment `TimeToEvent` and two-decision clusters. Owned by the parallel survival-docs thread (section 4) |
| plots / point-treatment-tmle | overlap, truncation curve, E-value, marginal bounds, simulated confounding | plots draws each as a figure on a weak-overlap law; keep both |

**The real clutter is one checks battery copied onto most pages.** `docs/development/example-
notebooks.md` ("Run the checks below on the fit of the page as well. The tutorial runs each one
that the fit supports") makes every page run refutation, generated outcomes, E-value, a
simulated-confounder grid and often the truncation curve, each with a 150 to 400 word reading that
re-explains the same tool. Counts from the audit: `refute` on 17 pages, `simulated_outcome` on 12,
`simulated_confounding` on 11, `evalue` on 8, `truncation_curve` on 7. Several readings say of
themselves that the check gives no number to act on ("the number to report stays the bound").

## 2. Rule change (docs/development/example-notebooks.md)

Replace the "run every supported check" rule with:

- `point-treatment-tmle` teaches every point-treatment check in full (refutation, generated
  outcomes, omitted-variable bound, E-value, marginal bounds, simulated confounding, truncation
  curve). `plots` draws them.
- Every other page runs the refutation checks (short reading) and the sensitivity analysis the
  sensitivity table names for its fit, because its conclusion needs them.
- It adds a further check only when the check behaves differently for that fit or teaches its own
  lesson: a declaration the fit needs (C-TMLE `assume_consistent_mechanism`), a different target
  (MSM slope, a counterfactual mean), a different generator (time-to-event, missing outcomes,
  clusters), an in-page verdict at L2, or a reading that changes the page's conclusion. Otherwise
  it names the check in one sentence and links `point-treatment-tmle.ipynb`.
- A refused check is stated in one sentence inside the reading that needs it, not in a separate
  "checks this page cannot run" section.

The sensitivity table keeps its rows; its "Add `evalue()` and `simulated_confounding()`" phrases
move to "on the point-treatment page; elsewhere only under the rule above". Its MSM row drops the
mandatory slope surface.

## 3. Notebook changes

Each changed notebook is re-executed with `scripts/execute_notebook.py`, its callback module in
`tests/unit/tutorial_semantics/` is updated (`REFIT_CELLS`, assertions on removed names,
`UNPRINTED_DECIMALS` entries of removed prose), and its readings are reworded where a removed
section was cited. Every scientific claim of a removed section is either redundant with the page
that keeps the tool or moves, in plain words, to the reading or Details dropdown that needs it.

### 3.1 cross-fitting: make it the sequel of point-treatment

- "Describe the study" and "What must hold for a causal answer": keep the code cells (the fit
  needs them), cut each reading to two or three sentences that point to point-treatment-tmle for the
  protocol fields and the four conditions.
- Remove the main-path "What if a confounder is missing?" (cells 25 to 28). Same law, question,
  learners and folds as point-treatment, whose bound it repeats. The conclusion keeps the
  no-unrecorded-confounder caveat and links the point-treatment bound.
- Go deeper: remove the repeated fit's sensitivity bound (cells 37 to 38), "Test the method on
  outcomes with a known effect" (39 to 41; its 400-refit pass moves to one sentence in "How we know
  the method works" with the probe path), the E-value (45 to 47) and "Simulate a hidden factor at
  the team level" (48 to 50; its own reading says the grid says little about confounding).
- Keep: in-sample vs out-of-fold (the page's point), teams, the fit check (its in-sample ESS
  contrast is unique), `random_common_cause(seed_spread=True)` and `subset`, `repeats=3`, the team
  plasmode (only clustered generated-outcome check, L2 verdict).
- Update the index row and the At a glance if a number changes on re-execution.

### 3.2 Other point-treatment pages

| notebook | remove | keep |
| --- | --- | --- |
| collaborative-tmle | E-value (cells 40 to 42); "Mislabel offers and outcomes on purpose" (43 to 45, a mislabeling grid the reading itself discounts) | refutation, C-TMLE bound with its declaration, generated outcomes (both methods pass at L2 in page) |
| survey-nonresponse | generated outcomes (37 to 39, L1 only); E-value (41 to 43); "Two checks this page cannot run" becomes one sentence in the bound reading | bound, missingness tilt, refutation |
| population-impact | generated outcomes (45 to 47); "Two checks this page cannot run" becomes one sentence | bound on `CounterfactualMean`, risk-ratio E-value (binary outcome, no conversion), refutation |
| msm-projections | "Simulate a hidden confounder" (49 to 51; mislabeling swaps, the reading defers to the bound) | slope bound, refutation, known-slope generated test (different target), coding and weights lessons |
| interventions | "Test the methods on outcomes with a known effect" (51 to 53); its 400-refit findings (the raise and a null screen pass; the screen and nudge miss the bias band, with the follow-up) move to two sentences under "How we know the methods work" | screen bound, nudge treatment-model lesson, screen refutation, mislabeled offers (shows the nudge carries flipped offers through its treatment model) |
| treatment-rules | the generated-outcome half of "Try to break the result" (cells 42 tail to 44) | rule and random-offer bounds, refutation |

Not changed: point-treatment-tmle, plots, conditional-effects, dose-response, schedules-and-
intensity, sequential-offers, weekly-outcomes, sequential-pricing, model-based-over-time (their
checks are already specific to the fit), and twins-causal-inference (the real-data capstone shows
a full report; re-executing it needs an ~80 minute data download).

### 3.3 Index

`docs/examples/index.md`: update only the existing rows whose wording changes (cross-fitting).
No row is added or removed.

## 4. Coordination with the adaptive TMLE / survival docs thread

Thread cmsg_01SGEzGjUnRawkmyRzYxJfL9BEsqzuBszGc2hDMAqgqdm5 plans new tutorials. Sent it the audit
findings (survival already on two pages; adaptive TMLE as a sequel of randomized-pilot; follow the
new checks rule). File split: X96 does not edit longitudinal-survival, discharge-to-readmission or
randomized-pilot, or their callbacks. In example-notebooks.md X96 edits only the checks rules and
the sensitivity table, not the method-family table. In index.md it edits existing rows only.

## 5. Checks

Per changed notebook: `ruff format`/`ruff check` on the notebook, `scripts/execute_notebook.py`,
`--check`, `pytest -q tests/unit/test_documentation_runtime.py -k <stem>` (fast) and `-m slow -k
<stem>`, `test_the_derived_refit_cells_are_the_reviewed_ones`, `tests/unit/test_documentation_links.py`.
Then `python -m tests.prose`, `--update`, judged ledger rows, and `nox -s docs`. No full suite in
the cloud; CI runs it.

## 6. Done when

Every listed section is gone or reworded, the method-family table is unchanged except where a
row names a removed section, every changed notebook re-executes clean, CI is green, and the PR is
merged.
