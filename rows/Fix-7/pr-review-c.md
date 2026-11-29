# Fix-7 part C: PR review (#896)

2026-11-29, Opus, medium effort. Branch `claude/fix7-c` @ `5642266`. The registration is
`82c341c..5642266`, and the run artifacts are `ae1c857..82c341c`. Read only. Probes and mutations
ran on a `git archive` copy in scratch.

**Verdict: merge.** The two minors are cheap page edits. They can go in before merge, and nothing
needs to be rerun.

Counts: 0 blockers, 0 majors, 2 minors, 4 nits.

The owner decision on the three paired bounds is not re-raised. Its explanation checks out (see
below).

## Verified, no finding

- **Declared readings against the artifacts.** Every line of section 5 holds:
  - paired `[always]`, `[treat then continue]` and `[never]` read `equivalent`, with bounds
    -0.0025, -0.01125 and -0.0125;
  - ATE always and ATE treat-then-continue read `equivalent`, with bounds -0.0075 and -0.0125 and
    calibration excess upper 0.013965 and 0.016762;
  - `both_wrong` is identical to before: bias -0.025117 to -0.015148, margin 0.016733, SE ratio
    0.66401, red;
  - the calibration cell keeps its verdict: red, coverage 0.927777 to 0.952936, SE ratio and both
    efficiency ratios unchanged;
  - all ten `lmtp` truth rows match the declared coverage and SE ratio exactly, and 10/10 pass;
  - totals: 5/5 equivalent, 34/36 properties. No `passed` flag changed in `properties.csv`.
  - `reference-inference.csv.gz` keeps its manifest hash, so it is byte-identical.
- **The owner-accepted explanation is accurate.** Cleverly rows, `ae1c857` against `82c341c`:
  - estimates differ by at most 3.3e-16 and SEs by at most 1.4e-17. Property replicates differ by
    3.3e-16 and 2.8e-17;
  - 35 `covered` flags flip, as the PR says;
  - the old cleverly CIs are exact symmetric Wald (difference 0.0);
  - the new mean CIs equal `expit(logit(p) ± z·se/(p(1-p)))` to 2e-16, and the contrast CIs are
    asymmetric, consistent with MOVER;
  - the arithmetic holds. For `[never]`, 0.93625 - 0.94 = -0.00375 with bound -0.0125, and
    0.93125 - 0.94 = -0.00875 with bound -0.01875 (the BD-P1 `hajek` row). ATE always:
    0.9375 - 0.935 = 0.0025. ATE treat then continue: 0.94125 - 0.945 = -0.00375. The "before"
    coverages in the PR table match the old `performance-tests.csv`.
- **The owner narrowing is consistent.**
  - `red_cells.py`: `RM18-boundary` lists 1 + 1 + 3 + 1 = 6 cells, and `RM18-fixed-weights` lists
    1.
  - The generated `red-cells.md` shows 6 and 1, and the total falls from 289 to 286.
  - `support_dispositions.py` and the G04 `MEASURED_LIMITS` in `_support_rows.py` keep only the
    calibration limit, at 0.9278 to 0.9529.
  - Roadmap rows 588 and 589 name the same cells and bounds. The Fix 4 line at 50 is left to the
    last Fix-7 registration, as the PR body says.
- **Nonzero witness for `paired.py` and the renamed test.** The step-1 check rebuilds the `lmtp`
  side from the `hajek` rows of `reference-inference.csv.gz`, never from the primary rows, so it
  is not self-referential. I ran two mutations on a scratch copy:
  - `REGISTERED_CONVENTION = "native"`: step 1 fails;
  - `REGISTERED_CONVENTION = "hajek"` with the pre-run (native) `equivalence.csv` restored: step 1
    fails.

  `test_the_hajek_convention_moves_every_mean_row` still witnesses native ≠ Hájek on every mean
  row. The frozen `bd-p1-validation.csv` keeps "native reproduces equivalence.csv", as the README
  says.
- **Generated pages match their generators.**
  - `test_method_evidence.py` and `test_study_provenance.py`, selected with
    `-k "weighted-ltmle-crossfit or weighted_ltmle_crossfit or provenance_revision or ledger or red_cell or red-cell or grid or generated or every_registered_study_has_a_row or matrix_links or off_grid_list or every_page_is_placed"`:
    1964 passed, 183 skipped. This includes the gated R-runner hash and the declared-threshold
    test.
  - `test_red_cell_ledger.py`, both RM18 diagnostic files and
    `test_weighted_ltmle_crossfit_convention.py`: 153 passed.
  - `test_support_dispositions.py`, `test_support_rows.py` and `test_docs_map.py`: 646 passed.
  - Ruff check and format pass on the changed files.
- **Four added measured-value rows.** The manifest's `failure_bound` is 0.01 for both
  implementations, and 0.01 × 800 = 8. The names and wording follow `mtp-boundaries.md`, and
  `test_method_evidence.py:4182-4185` reads them.
- **Hand-written cells.**
  - Validation grid: 5/5 equivalent, the Hájek comparator SE, "`cleverly`'s shipped pointwise 95%
    intervals", lowest coverage 0.9300 (`lmtp` `[always]`), worst standardized bias 0.0572, and
    eight limits, which matches the page.
  - `longitudinal-tmle.md:2455` says the study fails two property cells.
  - No other page outside the roadmap still says "native Horvitz-Thompson intervals", 2/5 or three
    underpowered rows for this study.
  - `run_study.R`, the hook and the fixture README carry no stale description. The single `z` in
    `reference_artifacts` is still defined before both of its uses.
- **Study page, Hájek-convention prose (`:38-47`).** The formulas match `run_study.R:59-80`. The
  "weighted influence-function mean" wording is C-n1's accepted phrase. The intervals row (`:34`)
  matches the artifacts, as checked above. The coverage and SE-ratio sentence at `:146-148`
  matches `performance-tests.csv`.
- **docs_impact.** With the PR's waiver line, `python -m tests.docs_impact --base origin/main`
  reports PASS. The `docs/technical-reference/index.md` waiver is true: row 38 links the study as
  "reporting cross-fitted weighted", which is unchanged.

## Findings

### m1 (minor): the page's pooled-update narrative lost its antecedent

`cross-fitted-weighted-end-of-study-longitudinal-tmle.md:150-161`.

The registration deleted the `ey_regimen[never]` paragraph, which held the link to the
code-by-runtime diagnostic at `985849c6`. Two phrases still point back to it:

- the next paragraph begins "One property cell **also** went red under the pooled update";
- then "**The same diagnostic** attributes this move to the pooled code too".

"The same diagnostic" now has no referent and no link. "The two near-boundary failures" (`:157`)
also counts the paired row that is no longer red. The added sentence at `:160-161` patches this
after the fact.

Smallest fix:

- `:150` becomes "One property cell went red under the pooled update."
- Replace "The same diagnostic" with "A declared [code-by-runtime diagnostic](…985849c6…#what-the-runtime-isolation-found)
  at commit `985849c6`". That is the link the deleted paragraph held.
- Replace "The two near-boundary failures therefore stay" with "The near-boundary failure
  therefore stays", and the sentence at `:160-161` can then go.

### m2 (minor): the native-comparison table labels only its last column

`cross-fitted-weighted-end-of-study-longitudinal-tmle.md:139-143`.

The header reads `estimand | coverage difference | 99% lower endpoint | with the native standard error`.
The first two columns hold the Hájek run's values (0.00625 / -0.0025 and so on), and only the
last holds the native, pre-Fix-7 reading. Nothing in the header says which run the first two
columns come from. Since the table follows a paragraph about the native SE, a reader can take
every column as native.

Smallest fix: header
`estimand | coverage difference (Hájek) | 99% lower endpoint (Hájek) | before Fix-7 (native SE)`.

### n1 (nit): two PR-body numbers are slightly off

- "`ci_lower` and `ci_upper` move by up to 0.0053": `ci_lower` moves by up to 0.00523, but
  `ci_upper` moves by up to 0.00569. Write "up to 0.0057".
- "estimates and standard errors match … to 1e-16": the estimates differ by up to 3.3e-16. Write
  "to 4e-16".
- The interval change also moves rejection rates in the property cells, by up to 0.036 in
  `root_n_and_efficiency/static__n_500`, and none of those verdicts changes. The body mentions
  coverage only. Add "and rejection rates".

### n2 (nit): the `inference_scale` follow-up in the PR body is unnecessary

`inference_scale` is the scale on which the row reports its standard error and
`inference_estimate`, not the shape of its interval: `schema.py:35-37` and `:101-109`, and
`performance.py:178-186`, map the truth to it. The cleverly rows report an identity-scale `psi`
and SE, so `identity` is correct even though the CI is range-logit or MOVER.

Fix: drop the "Possible follow-up" paragraph, or say that the label is correct.

### n3 (nit): the page credits the diagnostic file with a check the hook makes

`:45-47` says `reference-inference.csv.gz` "confirms … that the primary rows read the Hájek one".
The file is unchanged by the run. It is the `reference_artifacts` hook, and the step-1 test, that
compare the primary rows with it.

Fix: "The study's reference hook checks that the native result is the Horvitz-Thompson form and
that the primary rows read the Hájek one. `reference-inference.csv.gz` records all three
conventions."

### n4 (nit): a stale local name in `paired.reproduces_committed`

`tests/diagnostics/rm18_boundary/paired.py:186`: the local `native` now holds the
registered-convention rows.

Fix: rename it to `registered`.
