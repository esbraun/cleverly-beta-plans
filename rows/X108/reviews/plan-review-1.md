# X108 plan review 1 (plan rev 1)

Reviewed against cleverly-tmle main `95b494c8`, read-only. Probes were run with the repo venv
(pandas 3.1.1, numpy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2). No notebook was executed and
no test suite was run. The standing decision (2,000/2,600-word main path, trims, new material after
"Go deeper") is not reopened here.

What the plan gets right: the order (re-execute first, then guards, then trims), the decision to
build 3.1 on the semantic run so the fast tier gains no execution, the mutation controls for the
comparator, the gate importing `measure`/`BUDGETS` from the script (one source of the rule), and
the per-PR targeted checks. The measurements in section 0 reproduce: 16 pages fail the
`render_for_reader_review.py` gate, with the counts the plan gives. Stamps are 0.2.3 x2, 0.2.4 x14
and 0.2.6 x6, and 21 of 22 record a dirty worktree.

## Findings

### 1. Section scope at level 1/2 turns all of "Go deeper" into one section (blocking)

- Evidence: `docs/development/example-notebooks.md:76-78` says "each lesson under 'Go deeper'
  is level three". All 21 pages that have "Go deeper" use `## Go deeper` in `method-evidence`,
  with `###` lessons under it. In `point-treatment-tmle`, for example, `generated-outcomes`,
  `truncation-curve`, `evalue`, `odds-bounds` and `simulated-confounding` would all share one
  scope. The main path has `###` subsections too: `interventions` has `regime-support`,
  `incremental-fit`, `failure-mode` and `shift-support`, and `schedules-and-intensity` puts six
  `###` subsections under "The second question". Plan 3.4 ("from its level-1 or level-2 heading
  to the next one").
- Why it blocks: under the standing decision, new checks and analyses go after "Go deeper", and
  PR 3 moves theory and further checks there. So the PL-S3 guard ends up weakest exactly where
  content grows. A reading in the E-value lesson that quotes a number from the odds-bounds lesson
  would pass, and that is the PL-S3 shape. (PL-S3 itself would be caught, because `plots` has
  only `##` sections.)
- Fix: scope each markdown cell to the code cells of its innermost section (heading of any
  level), plus the code cells that sit directly in its ancestor sections and not in a sibling
  subsection. That lets `### Is there enough data for this rule?` read `regime-fit`, its parent's
  cell, and does not let one Go deeper lesson read another. Heading-less `*-heading` cells, such
  as `data-heading` and `identify-heading`, continue the current section. Re-measure the
  prototype's misses under this rule before sizing the "~50 fixed one by one" work.

### 2. In-process capture cannot reproduce stored stderr; `--check` always flags it (should-fix)

- Evidence: `longitudinal-survival` cell `estimate` stores a `stderr` stream that begins
  `/tmp/ipykernel_13736/2270749957.py:15: SparseInfluenceWarning: ...`. In-process, pytest
  records warnings rather than writing them to stderr, so the capture in plan 3.1 never sees this
  text. The path also carries the kernel's PID, so `comparable_outputs`
  (`scripts/execute_notebook.py:79-117`) reports this cell as moved on every `--check`. PR 1
  step 4 expects no moved cell, and that cannot hold here.
- Fix: in PR 1, mask `ipykernel_\d+[/\\]\d+\.py:\d+` (POSIX and Windows temp paths) in
  `_mask_wall_clock`/`comparable_outputs`, with a unit witness. In 3.1, either compare `stdout`
  only, or capture warnings with `warnings.catch_warnings(record=True)` +
  `simplefilter("default")` and format them as `showwarning` would, path masked. Keep the warning
  text compared: "Kish 42, relative SD 0.153" is result-bearing. Text written straight to fd 1/2
  by native code also escapes `redirect_stdout`, and ipykernel captures it. That is one more case
  for finding 4's escape hatch.

### 3. Global state leaks between notebooks in one xdist worker, and pandas reads the terminal (should-fix)

- Evidence: 19 setup cells call `pd.set_option("display.width", 130)` and
  `pd.set_option("display.max_columns", 20)` in the pytest worker process. The setting persists
  into the next notebook that worker runs. `conditional-effects`, `dose-response`,
  `trial-with-external-data` and `twins` do not set `max_columns`, and
  `trial-with-external-data` sets neither. Outside a kernel, pandas defaults to
  `max_columns=0` (probe: `max_columns 0 width 80`), which sizes `print(df)` from the terminal.
  Probe: the same 12-column frame printed with `COLUMNS=40` gives `col0 col1 ... col10 col11`,
  and with `COLUMNS=200` it gives all twelve columns on one line. The kernel uses
  `max_columns=20` and `width=80` regardless of terminal. Several pages print frames by `repr`:
  `print(frame.head().round(3))`, `print(comparison.round(4))`, `print(pd.DataFrame(...).round(4))`.
  So a page's fresh text depends on which notebook the worker ran before it, and on `COLUMNS` or
  `pytest -s`.
- Fix: in `_run_notebook`, reset to kernel-equivalent state around each notebook:
  `pd.reset_option("all")` then `display.max_columns=20`, `np.printoptions()` defaults, and
  `warnings.catch_warnings()`. Restore everything afterwards, so the semantic tests also stop
  leaking options into unrelated tests. Add a witness: run a notebook that sets `width` and then
  one that does not, and assert the second prints as in a fresh process.

### 4. Make the all-21 replay match an entry gate, with a tight escape hatch (should-fix)

- Evidence: plan section 0 rests the robustness claim on one prototype (`randomized-pilot`, which
  has only `stdout` and no frame `repr` prints). Plan 3.1 says to decide the cache-versus-inline
  form "in implementation".
- Fix: after PR 1 re-executes, require the in-process replay to match all 21 offline notebooks
  under `-n auto` with two worker counts, and once with `-p no:xdist`, before PR 2's comparator
  goes in. Fix the inline form now, with the semantic test asserting reproduction after `check`.
  A session cache across parametrized tests breaks under xdist, because they land on different
  workers. If a cell cannot be reproduced in-process for a stated reason (stderr from native
  code, RNG order after a skipped refit cell), list it in a per-module
  `UNREPRODUCED_CELLS: dict[str, str]` with a reason. Fail when an entry names a missing cell or
  a cell that now reproduces, in the same way as `UNPRINTED_DECIMALS`.

### 5. A flat 1-ULP tolerance passes the 1-unit moves PT-S1 actually showed (should-fix)

- Evidence: PT-S1 (`rows/X118/reviews/ex-point-treatment-tmle.md:77`). Every `sensitivity` limit
  moved by exactly one unit (0.1099 to 0.1098, 0.1342 to 0.1341, 0.2230 to 0.2231), from one
  rule change (`6fb0dd9`), and the prose quote of 0.1099 went stale. The plan's rule passes all
  three. It catches PT-S1 only through `odds-bounds`, where the moves were 2 units or more.
  `sensitivity` is a refit cell (`point_treatment_tmle.py:29-34`), so only 3.2 sees it.
- Rationale: a rounding perturbation from a library change (around 1e-12 relative, or
  solver-tolerance size) flips a printed last digit only for a value sitting on a rounding
  boundary. Several 1-unit moves in one cell are therefore a real change, not noise.
- Fix: allow at most one number per cell to differ by one unit in the last place, and fail any
  other difference. Add a mutation control in which three numbers in one cell each move by one
  unit. Integers can keep the 1-unit allowance: "Kish 42" is a rounded float.

### 6. Number tokenizer: identifiers and hashes must compare as text (should-fix)

- Evidence: stored outputs print study IDs such as `4f60ba6043a32341` (`cross-fitting`
  `team-clusters`), `25ab381bb7861344` and `72d3d09b51187e29`. A digit tokenizer like
  `_OUTPUT_NUMBER` splits these into numbers, and it reads `12e4` inside a hex string as
  scientific notation. One digit of a hash moving by one would then pass, though an ID is
  identity, not a measurement.
- Fix: a number token must not touch `[A-Za-z_]` on either side, except a `e±d` exponent attached
  to a mantissa. Keep a sign with its number (`-0.0001` vs `0.0000` is a 1-unit move, not a text
  change), and read Unicode minus as ASCII. Add the hash case to the mutation controls.

### 7. PR 2 reverses a documented policy and must say what happens when a dependency moves output (should-fix)

- Evidence: `docs/development/contributing.md:115` ("Edit library code and no notebook gate
  fails"), `docs/development/testing-strategy.md:241-249`, the `tests/notebooks.py:17-27`
  docstring, the `tests/unit/test_documentation_runtime.py:52-55` docstring, and the
  `scripts/execute_notebook.py:11-15` docstring all state that no fast check sees a moved output.
  Plan 3.5 updates only `example-notebooks.md`, `testing-strategy.md` and `releases.md`. Versions
  float (CLAUDE.md), so a scikit-learn or pandas release that moves a published number by more
  than the tolerance turns the fast tier red on every open PR, with no repository change.
- Fix: list all five places in 3.5 and rewrite each. State the response in `contributing.md`: a
  library PR that moves a printed number re-executes the affected notebooks (offline, minutes
  each) and fixes the prose in the same PR. A third-party release that moves one gets a
  re-execution PR, not a version pin, unless it breaks a method (CLAUDE.md policy). Record the
  maintainer's agreement with this reversal in the PR body.

### 8. Version guard: release flow details, TWINS fallback, PRs open across a release (should-fix)

- Evidence: `docs/development/releases.md:62-68` (bump, run checks, merge). Plan 3.3 and open
  question 1. The plan's own clean-flag rule (section 2, "execute from a committed head and commit
  only the notebook") requires serial execution: four parallel workers, as in section 0's
  `--check`, dirty each other's tree. TWINS takes about 57 minutes and needs
  `raw.githubusercontent.com`.
- Fix: in `releases.md` step 2, write the sequence: commit the bump, then for each notebook run
  `execute_notebook.py`, commit it, and continue to the next, from a clean tree. Say who runs it
  (the release thread, in the cloud). Give TWINS a fallback for when the download host is down,
  because otherwise the version test blocks the release. Either cache the dataset in the release
  environment, or let the TWINS row of the version test accept the previous version with a dated
  reason that a test expires. Note in `releases.md` that a
  notebook-editing PR opened before a release must re-execute after it. Otherwise its merge puts
  an old-version stamp on main, and main goes red.

### 9. TW-P3's fast signature-binding test is missing from part (d) (should-fix)

- Evidence: TW-P3 (`rows/X118/reviews/ex-twins-causal-inference.md:299-310`) asks for "a
  fast-tier test that parses the code cells and binds each `cleverly` call to its signature" plus
  the release line. The plan delivers only the release-time guard, so an API rename that breaks
  TWINS still goes unseen for a whole release cycle.
- Fix: add to PR 2 a fast test that parses TWINS's cells, resolves each `cleverly` name and
  attribute call that it can resolve statically, and binds the call with
  `inspect.signature(...).bind`. Include a mutation control: a renamed keyword fails.

### 10. The budget gate checks only words, and the Go deeper boundary it trusts is unguarded (should-fix)

- Evidence: `scripts/render_for_reader_review.py:350-359` gates three measures: repeated bold
  openers, step numbers, and main-path words. `writing-for-readers.md:168-172` marks all three
  "(gated)". All 22 pass the first two today (probe), so asserting them is free. The main path
  ends at the first heading containing "go deeper" (`measure`, lines 416-418). Renaming or
  moving that heading upward would therefore pass the gate. Today it follows `interpret` on 21
  pages, and `plots` has none.
- Fix: assert `report.failures == []`. Also assert that each page with a Go deeper heading has
  exactly one, at level 2, after the `interpret` cell. For `plots`, either add the heading in its
  trim or state the exemption (this touches PL-P1, owned by X118).

### 11. PR order: concurrent notebook edits, and a stricter block on X118 to X121 than the scope sets (should-fix)

- Evidence: plan section 8 starts PR 2 and PR 3 on PR 1's unmerged branch at the same time. Both
  edit the same notebooks: PR 2's "print the number" is a code change that forces re-execution
  and a new stamp, and PR 3 moves code cells. `.ipynb` stamps and outputs conflict on every
  rebase. Plan 4.5 holds all X118 to X121 work until PR 3 lands. Scope (e) only requires that
  (e) land before those rows add main-path text.
- Fix: merge PR 1 before PR 2 and PR 3 start. Within PR 2, prefer `NARRATION_SOURCES` entries or
  moved sentences over new prints, so it changes no code cell where it can. Let X118 to X121
  parts that add no main-path text (code fixes, corrections such as PL-S4) proceed. Alternatively,
  ship the gate with per-page ceilings at today's counts (stale once a page is under budget) so
  those rows cannot grow a page. Update the X118 to X122 rows/TRACKER to mark the findings X108
  discharges, so nobody redoes them: PT-S1, PL-S1, PL-S2, PL-S3 (fixed by PR 2's misses),
  TW-S1, RP-3, the GS-S1 pattern, MP-S1, and EC-01 to EC-03.

### 12. `NARRATION_SOURCES` keyed by cell still lets a new wrong number through (should-fix)

- Evidence: plan 3.4 maps a markdown cell to source cells. Once `gamma-reading` declares
  `policy` as a source, any later decimal in `gamma-reading` that `policy` happens to print
  passes. That is how 0.090 passed in PL-S3. "An entry that the cell no longer needs" is not
  defined.
- Fix: key the mapping by literal, as `{cell_id: {literal: source_cell_id}}`. An entry is stale
  when the cell id is gone, the literal is gone from the cell, the source no longer prints a
  match, or the source is now in scope. Give each stale kind a mutation control.

### 13. Figure repr: drop it from the comparison rather than pin it in the executor (nit)

- Evidence: plan 2.1 prefers setting the inline backend's dpi or pixel ratio. When an image sits
  beside the `text/plain` figure repr, myst-nb publishes the image, so the repr is not what
  readers see. `_output_text` (`tests/unit/tutorial_semantics/__init__.py:518-544`) already skips
  it. The repr also depends on the floating matplotlib-inline version.
- Fix: skip the figure repr in `comparable_outputs` when an image is present, with a witness,
  matching `_output_text`.

### 14. Pin native thread counts in both runs (nit)

- Evidence: `HistGradientBoosting*` runs in `cross-fitting`, `dose-response`, `interventions`,
  `point-treatment-tmle`, `survey-nonresponse` and `twins`. Its OpenMP threads default to all
  cores, which differ between the executor machine and CI runners. Under `-n auto`, every worker
  also oversubscribes the CPU.
- Fix: set `OMP_NUM_THREADS=1` (and the BLAS equivalents) in the kernel environment in
  `execute_notebook.py`, and use `threadpoolctl.threadpool_limits(1)` around `_run_notebook`.
  This removes one variable from both runs, and it is faster under xdist.

### 15. Summary-cell and `UNPRINTED_DECIMALS` exemptions are wide (nit)

- Evidence: about 260 of the 313 scoped misses sit in `title` and `interpret`, which stay
  matched against the whole notebook. `UNPRINTED_DECIMALS` is keyed by literal across the whole
  notebook, so a law value such as 0.7 is exempt in every cell.
- Fix: accept the plan's deferral (open question 3), but open a follow-on roadmap item. The
  outline already says At a glance uses "the printed numbers of the estimate cell"
  (`example-notebooks.md:83`), which suggests a natural scope. Also key `UNPRINTED_DECIMALS`
  entries to cells under the scoped form. Require a `:::` fence for any dropdown PR 3 adds:
  `_NOT_NARRATION` strips a backtick fence whole, which would hide its numbers. All 81 dropdowns
  use `:::` today.

### 16. Small accuracy points in the plan text (nit)

- `WALL_CLOCK` is at `scripts/execute_notebook.py:34`, not 33.
- Plan 2.4 says TWINS downloads from `raw.githubusercontent.com`. Confirm that the cloud
  environment's allowlist covers it before PR 1 is scheduled.
- In PR 1, the link for the interval sentence should target
  `results-assessment.md#reading-a-summary`, which explains the t and skew widening (lines
  34-42). The owning fact page for intervals is `technical-reference/inference.md`.

## Verdict

implement after fixes
