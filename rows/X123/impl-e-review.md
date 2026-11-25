# X123 part (e) implementation review

Branch `claude/x123-e` at `6e74f37` (one commit on `origin/main` `d30703e`). Plan: `plan-e.md` rev 2.

**Verdict: merge after fixes.** Counts: 0 blocker, 1 major, 2 minor, 3 nit.

## Verified

- Plan conformance: every item in plan sections 1, 3, 4, 6 and 7 is built (`_evalue.py`, the
  `confounding` dispatch with the `CandidateReports` redirect and the new `TypeError` text,
  `EValue.plot` with its doctest, the matrix wording fixes and per-kind test, the notebook cell,
  callback and reading, and the API, technical-reference and user-guide sentences). Nothing outside
  the plan changed in `src/`, `tests/` or `docs/`, apart from the notebook outputs in the major below.
- Correctness, traced on the ATE fit (r = 1.6, point 3.07, limit 2.67), the negated fit (r < 1,
  limit read from `risk_ratio_ci[1]`), and the CDE fit for `rr`, `ate` and `or`. On `or` the stored
  `risk_ratio` 1.703 is already sqrt(OR), and the figure takes a second root, so OR enters as OR^(1/4),
  as `validation-methods.md` says. The guard `_check_consistent` is separate from the fold, so a
  dropped fold or root gives `nan` from `_evalue_of` and is refused, not matched by symmetry. A `nan`
  limit and a limit at or below 1 are handled, and `limit_drawn` agrees with the guard.
- Refusal texts match plan section 1 exactly: `INVALID_DECLARATION` text, the mismatch `ValueError`
  with " after the per-arm square root", `max_strength` text, `API_REDIRECTION` text and alternative,
  and the `TypeError` prefix that `test_projection_composition_operations.py:100` pins.
- I ran these source mutations, each restored by byte compare: drop the per-arm root (fails
  `test_a_controlled_direct_effect_takes_the_square_root`), drop the below-null fold (fails
  `test_a_ratio_below_the_null_uses_its_reciprocal`), make the guard a no-op (fails
  `test_dropping_the_square_root_is_refused`), and always draw the limit curve (fails
  `test_a_limit_at_the_null_draws_no_limit_curve`).
- Tests: `test_plotting_evalue.py`, `test_plotting_result_matrix.py` (35 E-value kinds, including
  the four `variable_importance*` redirects, `constant_fold` with limit 1, and the
  `drtmle+constant_pair` linear-remainder sentence), `test_plotting_confounding.py`,
  `test_projection_composition_operations.py`, `test_sweep_coverage.py` and `test_plotting_core.py`
  all pass (1113 passed). No new sweep or matrix exemption.
- Docs gates: `test_documentation_api.py` (it includes the `EValue.plot` doctest),
  `test_documentation_prose.py`, `_links.py` and `_examples.py` pass (5656 passed).
  `python -m tests.prose` shows no new finding on the touched pages, so the ledger needs no new
  rows. `sphinx-build -W --keep-going` builds clean. `ruff check`, `ruff format --check` and `mypy`
  on the changed modules are clean.
- Notebook: I ran the cells through `evalue` in-process. The `evalue` stream output matches the
  stored output, and `_check_evalue` passes on the fresh figure. The figure notes carry the curve
  definition, the assumption and the conversion.
- Notebook DPI: no 200-dpi leak. Every stored PNG has the 100-dpi pixel size of its figure (for
  example forest 711x350, the same as on main), and the reprs match the figure sizes.
- Docs claims: the technical-reference paragraph and the CDE "figure" row match the code. The
  vertex test the paragraph cites exists. The user-guide sentence defines the links in plain words.
  It copies no refusal list and links the API page.

## Findings

### major-1: notebook re-execution changed the font of all 13 figures, not only the E-value figure

`docs/examples/plots.ipynb`, every `image/png` output. Plan section 7 says "Only the `evalue` cell's
figure output changes". The implementer unset `MATPLOTLIBRC` to drop the container's
`figure.dpi: 200`. That also dropped the rc's `font.family: Inter`, so every figure now renders in
DejaVu Sans. Main's `plots.ipynb` and all 21 other committed notebooks render in Inter at 100 dpi
(I compared the images by eye). The visible results:

- Every PNG changed bytes, 15 to 30% smaller.
- The `balance` repr moved from 640x281.201 to 640x272.962, and the `zipper` repr from 640x413.256
  to 640x408.11.
- The `simulated-confounding` PNG grew from 710x483 to 710x519.
- Repro: I rendered the `balance` figure in-process with an rc that is
  `/etc/matplotlib/matplotlibrc` minus `figure.dpi`. It gives 651x292 px, the same as main. With
  `MATPLOTLIBRC` unset it gives 651x284 px, the same as the branch.

CI never renders or compares the stored images: `nb_execution_mode = "off"`, `--check` drops
`image/*`, and no test compares a figure repr. So either font passes CI. The result is a published
page that looks unlike the rest of the site, and a whole-notebook image diff the plan did not
expect.

Smallest fix: re-execute with
`MATPLOTLIBRC=<dir holding the container rc without its figure.dpi line> python scripts/execute_notebook.py docs/examples/plots.ipynb`.
The image diff should then be the `evalue` cell only. An Inter-rendered E-value figure is 589x571 px.

If the maintainer prefers stock matplotlib defaults for the docs, re-render every notebook in one
separate change. That decision does not belong in this row.

Also name in the handoff: the `exact-curve` table moved from (0.054, 0.098) to (0.053, 0.100) for
"offered relapse 1.0". This row touches no estimation code, so the move comes from main's drift
since `250bd62` (428 commits; the main notebook was stale). No prose narrates these numbers.

### minor-1: the subtitle wraps badly, and the right third of the figure is empty

`src/cleverly/plotting/_evalue.py:254` and `:286`. Plan section 3 names
`_confounding._header(axis, title, subtitle, share)`, which narrows the subtitle to the axes. The
code calls `_core.header` directly. In the notebook the subtitle wraps to a last line holding only
the word "converted". Equal aspect inside a 6.4x5.6 figure also leaves about 170 px of the 629 px
width blank on the right. Failing input: the notebook's `evalue.plot(...)`.

Fix: call `_header(...)` from `_confounding`, and use a near-square default `figsize`, for example
(5.6, 5.6). Check that `assert_text_inside` still passes.

### minor-2: two planned assertions are missing

`tests/unit/test_plotting_evalue.py:245-249`. Plan section 4 says the ATE notes carry neither the
`experimental` text nor the descriptive-limit sentence. The test checks only "experimental". Plan
section 4's conventions also list `legend="right"`, which no test exercises.

Fix: assert that `above.limit_descriptive` is False and that no `limit_reading.sentence` is in the
notes. Add a `legend="right"` call to `test_the_formatting_keywords_apply`.

### nit-1: `GID_DIAGONAL` is redefined instead of reused

`_evalue.py:43` redefines `GID_DIAGONAL` instead of importing `_confounding.GID_DIAGONAL`, as plan
section 3 says. The value is identical today. Searching the sibling modules found no other copy.

### nit-2: the reading cell and the figure notes disagree on "on or beyond"

The `evalue-reading` cell says "one beyond the curve for the interval limit could move that limit
to zero". The figure notes say "on or beyond". Use "on or beyond" in both.

### nit-3: small departures from the plan's dimensions and words

The default `figsize` is (6.4, 5.6) where the plan says (6.4, 5.4), which minor-1 supersedes. The
notebook axis words read "(risk-ratio scale, converted)" where the plan says "(risk ratio,
converted)". Both are harmless.

## Not run

The full `--check` re-execution and `test_documentation_runtime.py -k plots` could not finish in
this session. The unchanged `gamma` cell (`marginal_bounds`) passed its 120 s cell timeout here,
where the implementer's run took 12 s. That points to this machine's load, not to the change. I
checked the callback and the `evalue` cell output in-process instead.
