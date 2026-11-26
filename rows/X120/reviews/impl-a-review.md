# Implementation review of X120 part (a): `longitudinal-survival`

Reviewer: independent implementation review, 2026-11-26. Branch `claude/x120-part-a`, worktree
`/home/user/x120a`, commits `9d67925e6` and `05396e5fa` on `origin/main` `e671bb7c5`. Every check ran
with `PYTHONPATH=/home/user/x120a/src` and the `cleverly-tmle` venv. Only targeted tests ran.

## Verdict

**Approve with changes.** Two findings block, and both are small fixes. N1 is correct and minimal,
and its tests catch a revert. The truth function is right. The notebook's numbers are fresh, and
each silenced warning is explained honestly. The blockers are a missing API object-index entry,
which fails a fast-tier test the PR body says passed, and one false sentence on the page.

## What I checked and confirmed

- **N1 code.** `study.py:8155-8166` builds `_ReportedRows(prefixes, declared)` and hands it to the
  engine. The study then narrows its result through the same `select`, so the warning and the
  result cannot disagree. The narrowing matches the old code: the prefix filter, then the
  horizon filter only when `restricted_horizons` is set, with `parameter_index is None` keeping
  every row. Only one call site of `warn_sparse_influence` exists (`estimator.py:6799`). The
  flagged set is `[row for row in report.rows if row.sparse]` on the same report as before
  (`sparse.py:510`), so which fits warn, and on which rows, does not change.
  `_longitudinal_engine` builds a fresh engine on each call, so setting the private attribute on it
  leaks nowhere. `_refit_template` clears the rule (`estimator.py:8835`). Restricted means join
  in `_with_restricted` after the warning (`estimator.py:6828`), so they never enter its report.
- **Mutation controls (run on scratch copies of `src`).** (m1) The study stops setting the rule:
  2 tests fail (`test_a_contrast_fit_names_the_level_and_its_one_reader`,
  `test_an_unbounded_contrast_claims_no_reader`). (m2) Every unreported row gets every reported
  row as a reader, the "contributors, not components" error: 3 tests fail. (m3) The refit template
  keeps the rule: `test_a_refit_template_drops_the_rule` fails. A full revert of `src` also fails
  at import (`_ReportedRows`). The sibling-contrast witness and the stripped-components mutation in
  `TestTheReportedRowsRule` are real nonzero controls.
- **Numpydoc.** `unreported : mapping of str to sequence of str, or None, default=None`,
  `_ReportedRows` documented under `Parameters`, and `select`, `_declared_nodes`,
  `_unreported_readers` and `_flagged_name` are complete. Doctests: 3 passed.
- **`competing_rule_truth`** (`datasets/longitudinal.py:783-893`). Its structure mirrors
  `competing_truth` with the split L2 panel of `longitudinal_rule_truth`. The tests pass: the Monte
  Carlo check within 4 SE (independent row-by-row sampler, `0.6*w1 + 0.9` matches `_L2`), the
  reversed indicator off by more than 10 SE, relapse plus death equal to
  `dynamic_survival_truth()` to 1e-10, horizon 1, convergence and refusals. 135 passed with
  `test_sparse_influence.py`. The notebook's truths (+0.0080 readmission and -0.1345 death at
  day 60, against never) agree with the plan review's 4M-draw Monte Carlo (+0.81 and -13.4 per
  100).
- **Freshness.** `pytest tests/unit/test_documentation_runtime.py -k longitudinal-survival`:
  9 passed. With `-m slow`: 1 passed (44 s). The stamp records `cleverly_worktree_clean: true` at
  `9d67925e6`. Outputs of cells that existed before are identical apart from the three added label
  lines (`contrasts` 2, `failure-mode` 1), as the PR says. `refute-fit` was removed, and
  `bootstrap`, `crossfit`, `rule-protocol` and `rule` were added.
- **Silenced warnings (re-run with silencing disabled).**
  - `contrasts`: names `cif_regimen[always, death @ t=1]` with reader
    `ate_regimen[always vs never, death @ t=1]`, as the comment says.
  - `failure-mode`: both fits flag `risk_regimen[never @ t=2]` at Kish 50 with coverage loss
    -0.000. The comment ("below 0.001") is true.
  - `crossfit`: flags the two death levels and `ate_regimen[always vs never, death @ t=2]`, with
    the cross-fitted advice "No validated interval exists". The comment says this, and the lesson
    reads only readmission rows.
  - `rule`: flags three death rows with the largest coverage loss 0.005, so "below 0.01" is true.
  - `bootstrap`: a BCa fit does not warn (`estimator.py:6791`), as the comment says.

  None of them hides a problem the page relies on.
- **Statistical claims.**
  - Labels: four `supported` rows at `G13.in_sample`. The cross-fitted rows are `supported` at
    `G13.cross_fitted` (all four, although the cell prints only the last). The rule rows are
    `G13.in_sample`. The eliminated risks and difference are `supported` at `G48.in_sample`. The
    event-free rows are `experimental`.
  - "Every interval contains its true value" holds for all ten intervals in `contrasts`.
  - Calibration: the out-of-fold slopes are 0.92 (0.44 SE from 1) and 0.72 (1.08 SE), so "within
    about one standard error" holds. The callback's in-sample witness is the right control.
  - The death-as-censoring reading and the method-evidence gap sentences match the study pages,
    including the per-row gap the plan review asked for.
- **docs_impact** with the PR body: PASS. **Prose** tests: 25 passed. Ruff check and format:
  clean.
- **Main path**: 1,978 of 2,000 words (`render_for_reader_review.py`; the PR says 1,982).

## Findings

### 1. BLOCKING: `competing_rule_truth` is missing from `docs/api/object-index.rst`, and a fast-tier test fails

`docs/api/datasets.md:128` adds `cleverly.datasets.competing_rule_truth` to the autosummary, but
`docs/api/object-index.rst` (the datasets block, `:292-312`) has no entry. As a result:

    pytest tests/unit/test_documentation_api.py -k test_the_categorised_pages_and_the_object_index_agree
    E  AssertionError: docs/api/*.md and docs/api/object-index.rst disagree. Only on a categorised
       page (no stub will be generated): ['cleverly.datasets.competing_rule_truth'].

No generated stub means the function has no API page. The PR body lists
`test_documentation_api.py` among the files that passed (the "7152 passed" run), which is not
true of the branch head. Fix: add the line to `object-index.rst`, next to
`make_longitudinal_competing` (`:311`). Check that `docs/api/generated/` gets the stub on the docs
build, rerun the test, and correct the PR body.

### 2. BLOCKING: "identified needs are above zero, the average" is false

`docs/examples/longitudinal-survival.ipynb:1662` (`rule-heading`). `identified_needs` is not
standardized. Its mean in the data is 0.44 (computed on the page's frame). Under the always offer it
is centred on 0.9 (`_L2 = {"w1": 0.6, "a1": 0.9}`). The page's own output says 78% of the patients
offered at discharge have needs above zero, which contradicts "the average". The data reading's
"(0 is average)" covers only age and readiness. Fix: drop ", the average". If a reference point
helps, name it truthfully, for example "above zero (most patients offered at discharge are)".

### 3. NON-BLOCKING: "bias-corrected bootstrap interval (BCa)" misnames the acronym

`longitudinal-survival.ipynb:1490`. BCa is the bias-corrected and accelerated interval. The plain
gloss after it ("limits follow any lopsidedness") is fine. Either expand the acronym fully or write
"a corrected bootstrap interval (BCa)", so the name a reader searches for matches.

### 4. NON-BLOCKING: the warning names no reader for a dropped grid-time risk that a reported restricted mean reads

With `restricted_horizons=`, the study drops the risks at the added grid times, but the reported
restricted mean is a linear sum of them (`estimator.py:8750-8800`). If one of those risks is
flagged, N1 says "which the fit does not report" and names no reader, although the restricted
mean's interval does read it. The text is not false, and `unreported`'s docstring limits readers
to MOVER `components`. Still, the tech-ref sentence ("names no reader for a contrast without
components") and the user-guide paragraph read as if nothing reported uses the row. Either list
the restricted means as readers, or add one clause to the technical reference. A follow-up is
fine.

### 5. NON-BLOCKING: user-guide wording "it warns about all of them"

`docs/user-guide/longitudinal.md:648-651`. "warns about all of them" reads as if every estimate
triggers a warning. Suggest: "and checks all of them for this warning".

### 6. NON-BLOCKING: crossfit cell prints the label of one row and the reading says "The rows"

`longitudinal-survival.ipynb` `crossfit` prints `flexible_row.support.label` for the last row
only, while the reading (`:1646`) says "The rows read `supported`". All four are `supported`
(callback-checked), so the claim is true. Printing the set, as `contrasts` and `rule` do, would let
the reader see it.

### 7. NON-BLOCKING: PR body details

- The attribution lines sit at the top of the body. The session reminder says to end the body
  with them.
- "Main path: 1,982" should be 1,978, the current measure.
- The checks list should say which test failed (finding 1) until it is fixed.

## Reader review (data-scientist persona, cold read of the new and rewritten sections)

The headline still comes first and quotes the supported route's numbers. Terms are glossed where
they first appear: folds, calibration slope, BCa (see finding 3), cross-fitting by analogy to
cross-validation, and the support labels by a link to their owning page. No paragraph exceeds six
sentences. The method-evidence table compares four rows across the same columns, so a table is the
right device. I found no boilerplate openers, page narration of the new outputs, or em dashes in
the new text.

Two sentences are heavy for this reader but accurate:
- `refute-checks-reading`'s "pass or fail only when a simulation study, or exact theory, backs the
  check".
- The method-evidence gap paragraph.

The `rule` lesson reads well apart from finding 2. The `bootstrap` lesson answers the warning
end-to-end, as the guide asks. The `crossfit` lesson names the mechanism before the output and
draws no general claim from one draw.
