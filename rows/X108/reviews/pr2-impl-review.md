# X108 PR 2: implementation review

Branch `claude/x108-pr2`, diff `e53c190f..claude/x108-pr2`, against plan section 3 (rev 2).
This was a read-only review. I worked in a `git archive` copy of the branch with
`PYTHONPATH=<copy>/src`.

## What I ran

- `tests/unit/test_notebook_freshness.py`, plus `test_documentation_runtime.py -k "freshness or
  narrat or section or static or current_version"` at `-n 4`: 81 passed, 1 failed. The failure is
  `current_version[twins]`, which records 0.2.3. That one is expected until PR 1's TWINS
  re-execution lands.
- `-k semantics_at_documented_size -n 4 --dist loadgroup`: all 21 passed in 106 s. This also
  covers part of entry gate R1-4 (in-process replay under `-n 4`). I did not run `-n 1` for every
  notebook.
- Mutation run on `plots.ipynb`. I edited the stored outputs as follows: `forest` 1.192 to 1.194,
  `fit` two limits each moved by one unit, and `tilt` 0.588 to 0.589. The test failed on `forest`
  and on the second change in `fit`, and let `tilt` through, as designed.
- `tests/unit/test_documentation_prose.py` and `test_documentation_links.py` pass. `ruff check`
  and `ruff format --check` are clean.

## Findings

### 1. should-fix: new notebook-wide `UNPRINTED_DECIMALS` entries switch off checks on real results in other cells

`narration_mismatches` skips a literal in `UNPRINTED_DECIMALS` wherever it appears in the
notebook (`if literal in allowed: continue`). Several entries added to fix one reading also turn
off the check on a result-bearing reading of the same literal:

- `separable_effects.py` `"0.7"` ("a reading aid, 0.7 to 1.3"). It also exempts the `title`
  cell's "+1.0 (0.7 to 1.4)", which is a published CI limit printed by `effects`.
- `collaborative_tmle.py` `"0.45"` (the law's `intercept=0.45`). It also exempts
  `failure-reading`'s "worth only 0.45 of its size", which is the ESS share 0.4496 printed by
  `failure-mode`.
- `interventions.py` `"0.9"` (the size of the printed -0.9 in `sensitivity-other`). It also
  exempts `incremental-fit-reading`'s "0.9 standard errors above the true 0.024", which
  `incremental-fit` prints.

Today all three numbers are correct, so nothing wrong is hidden yet. But if any of those outputs
moved and was re-executed, the prose would go stale with no narration failure. That is the
"papers over" pattern this PR exists to close.

**Fix.** Make the exemption scoped to cells: for example, let `UNPRINTED_DECIMALS` take a
`"cell-id: literal"` key, or add a `{cell: {literal: reason}}` map that the scoped test reads.
Move these three entries to the cell they belong to, which is `refute-reading`, `generated-intro`
and `sensitivity-other-reading`. Rewording the prose also works, for example "1.3 down to 0.70"
or quoting the signed "-0.9".

### 2. should-fix: some new entries are derived results, not law parameters, and nothing ties them to their output

Plan section 3.4 reserves `UNPRINTED_DECIMALS` for law parameters. These entries are printed
results rewritten in another form, and no callback checks them:

- `cross_fitting.py` `"0.6"`: the printed 0.0063 written as 0.6%.
- `interventions.py` `"0.9"`: the absolute value of -0.9.
- `schedules_and_intensity.py` `"0.2"`: the absolute value of -0.2.
- `twins_causal_inference.py` `"0.08"`: the absolute value of -0.0818.

If the output moves, the prose does not fail. A `"0.0578"` absolute-value entry already existed
in `point_treatment_tmle.py`, so this follows existing practice, but the PR adds four more.

**Fix.** For each one, either add a callback assertion that recomputes it from the stored
output, or quote the signed or decimal form the output prints. Alternatively, teach the matcher
an explicit declared form, such as `NARRATION_SOURCES` with a percent or absolute-value
transform.

### 3. should-fix: one `NARRATION_SOURCES` entry is a coincidental match

`population_impact.py` maps `"assessment-heading": {"0.01": "estimate"}`. The prose says the fit
caps chances at "0.01 for answering", which is the missingness model's floor. The `estimate`
cell never prints that floor. The literal is satisfied by the coincidental `0.011` std. error or
by the offer cap `0.009532`, since a two-decimal literal matches anything within ±0.005.

**Fix.** Print the response-model floor and point the entry at that cell, or give the setting a
cell-scoped unprinted reason under finding 1. Separately, consider refusing a `NARRATION_SOURCES`
literal when the named cell has more than one value that rounds to it. Two-decimal literals such
as `0.01` and `0.2` are prone to this. The other entries I checked (all 30, listing below) are
the same quantity.

### 4. should-fix: static binding skips the fit result, so most of the TWINS API surface is unchecked

`_returned_class` calls `typing.get_type_hints`. That raises a `NameError` for
`IdentifiedEffect.estimate`, because the forward reference `EffectCurveResult` does not resolve.
The method then returns `None`, so `result` gets no type. As a result, every `result.summary`,
`result.assess`, `result.diagnostics.refute/truncation_curve`,
`result.sensitivity.evalue/benchmark/simulated_confounding` and `result.nuisance...` call goes
unbound. These are the calls most likely to break on a rename.

Only 20 of the notebook's calls resolve: constructors, `study.identify`, `att_effect.estimate`,
`summary_lines`, and `plotting.overlap`. Attribute chains (`result.diagnostics.refute`) and
subscripts (`result["att"]`) are never followed either. Plan 3.5 names "methods on names bound to
... a fit result whose type the parse knows".

**Fix.** Resolve the return annotation with the defining module's namespace plus
`cleverly.__dict__`, and fall back to the shared base class for a union. Follow property and
attribute return annotations one level for `.diagnostics` and `.sensitivity`. Add a mutation
control on a method of a fit result, for example `result.diagnostics.refute(no_such=1)`.

Smaller precision issues in the same module:

- `ast.walk` is breadth-first, so an assignment later in a cell retypes a name before calls
  earlier in that cell are checked.
- An assignment from something other than a call does not clear a name's type, and neither does
  a `for` or `with` target. A stale type then gives a false "has no attribute" failure.

### 5. should-fix: pandas column truncation depends on an import-order accident

pandas registers `display.max_columns` as 0 when `pandas.io.formats.console.is_terminal()` is
true, which it is in a plain pytest process. With 0, `print(df)` truncates to the terminal
width. A kernel registers 20.

In a bare pytest test, `reset_option("all")` followed by `print(df)` of a 6-column frame prints
`...` columns. Inside this module's harness the default happened to be 20, so `plots` and
`cross-fitting` pass. Their `print(frame.head())` lines are 93 and 103 characters wide, so they
depend on this.

`_fresh_kernel_state` relies on that default. It does not set `display.max_columns`, and the plan
(R1-3) asked for the terminal probe to be disabled. If the import order changes, for example
because another test module imports pandas first in a worker, or with a different pytest or
xdist layout, many notebooks would fail with "the text around the numbers differs".

**Fix.** After `reset_option("all")`, set `display.max_columns` to 20, `display.width` to 80,
and `display.max_rows` to 60, the values a kernel registers.

### 6. should-fix: the thread cap misses native libraries loaded inside the block

`threadpool_limits(limits=1)` limits only the pools already loaded when it is entered. A library
whose OpenMP runtime first loads inside a notebook cell keeps all cores. An example is a cell
that fits scikit-learn's `HistGradientBoosting*` directly, outside cleverly's own per-fit
limiter. Which libraries are loaded at that point depends on what the xdist worker ran before.

cleverly's `learners/_threads.py` already runs its own fits single-threaded, so the exposure is
limited to direct library calls in cells. The kernel, by contrast, gets
`OMP_NUM_THREADS=1` and the other variables from `SINGLE_THREAD_ENVIRONMENT` at start.

**Fix.** Import `sklearn.ensemble`, `scipy.linalg` and the optional learner libraries before
entering the limit, or set `SINGLE_THREAD_ENVIRONMENT` in the session environment from
`conftest` before any import.

### 7. nit: plan masks missing

- The provenance `WALL_CLOCK` mask from plan 3.1 is not applied in `tests/notebook_freshness.py`.
  No notebook prints the provenance line today. The first one that does will fail with a
  confusing message. Reuse `scripts/execute_notebook.WALL_CLOCK` and `KERNEL_CELL_FILE`.
- Warnings filters are not reset. This is harmless because stderr is not compared, but it is
  listed in R1-3.
- `FIGURE_REPRS` is now defined three times, in `execute_notebook`, `tutorial_semantics` and
  `notebook_freshness`. Import one of them.

### 8. nit: comparator edges

- The rounding allowance is one per cell. One systematic one-unit change repeated in several
  cells (for example `fit`, `forest` and a `truncation` row) passes. The plan accepts this, but a
  per-notebook cap of one or two would close it at little flake risk. Consider it after the
  first library bump.
- `unit = max(last places)` means a precision change hides a move of up to one coarse unit
  (`0.1` against `0.19` passes).
- Fresh output whose repr carries an address, such as `[<matplotlib.lines.Line2D at 0x...>]`
  or a `Styler`, can never reproduce. None does today.
- Docstring lines in `notebook_freshness.py` (module docstring) and `_run_notebook` run past 100
  characters.

### 9. nit: heading parsing edges

- `_FENCE` toggles on any line that starts with ``` or ~~~. A ```` fence containing ``` lines,
  or a `~~~` line inside a ``` block, therefore flips the state wrongly.
- Headings inside MyST `:::` dropdowns are treated as real sections, and the section stays open
  for the code cells that follow.
- Setext headings (`===` underlines) are ignored.

No notebook hits any of these today: I scanned every markdown heading, and none is inside a
dropdown or fence. Each is still worth a small unit test, or an explicit refusal for a heading
inside `:::`.

### 10. nit: the version guard has no permanent mutation control

TWINS is a live witness today. After PR 1 lands, nothing shows that
`test_every_notebook_was_executed_on_the_current_version` can fail. Add a synthetic-notebook
control (wrong stamp version, wrong `setup` line) in the same way the narration test does.

### 11. nit: docs accuracy

- `contributing.md` says "the fast tier also compares what each notebook's cells print". It
  covers only the offline tutorial notebooks, and only their non-refit cells: TWINS is excluded,
  and refit cells are checked only in the slow tier.
- `contributing.md` also says "a library change that moves a published number therefore fails",
  which is true only beyond one last-place change per cell. Say "a tutorial notebook's
  non-refit cells" and name the one-rounding allowance as `testing-strategy.md` does.
- `example-notebooks.md` does not say that an `UNPRINTED_DECIMALS` entry exempts the literal in
  every cell. With finding 1 fixed, state the cell scope.
- Otherwise the contributor-page prose follows the writing rules: no em dashes or boilerplate,
  and paragraphs of six sentences or fewer.

## Checked and fine

- Tokenization. Hex ids, `C=1000000.0` and versions compare as text, and counts must be equal.
  The version line is masked only when it is a whole line.
- `unreproduced` staleness. It reports a gone cell and a cell that reproduces again. Refit-cell
  exemptions are correctly not judged in the fast tier.
- Scope construction. The direct cells of an enclosing section are only those before its first
  subsection, so the code matches the plan's rule. All four stale kinds and the PL-S3 shape have
  mutation controls.
- `NARRATION_SOURCES` entries. All 30 resolve to the same quantity (probability limits, true
  values, protocol thresholds, `[0.01, 1]` floors), except the one in finding 3.
- New probe-backed `UNPRINTED_DECIMALS` entries are verified against committed logs:
  `longitudinal 0.1380` by `_check_probe_log`, `schedules 0.97` by `_assert_sweep_log`, and
  `point 0.05` by an assertion on `truth.log`. `sequential 0.25`, `collaborative 0.3`, `0.1` and
  `0.9`, `population 1.0` and `interventions ±0.2` are law or code settings.
- Plan items 3.3 (all 22 notebooks), 3.4, 3.5 (present, but see finding 4) and 3.6 (all listed
  docstrings and pages) are covered. CI cost is small: the 21 semantic tests took 106 s at `-n 4`,
  with no extra execution.

## Verdict

**merge after fixes.** Before merge, fix 1, 3 and 4, plus 5, which is a one-line robustness fix.
Findings 2 and 6 should land in this PR, or be filed against the row with an owner.
