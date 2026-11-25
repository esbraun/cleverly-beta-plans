# X108 plan: example notebooks, shared upkeep, word budget and freshness guards

Rev 2, 2026-11-25 (review 1 applied: `reviews/plan-review-1.md`; the finding numbers are cited as R1-n), against cleverly-tmle main `95b494c8` (0.2.8). Rev 3, 2026-11-25: section 10 plans PR 5 and PR 6 against main `86db1420`, after PRs 1 to 4 merged and X124 closed. Scope: `rows/X108/scope.md`.
Evidence: the review files under `rows/X118` to `rows/X122` `reviews/`.

## 0. What was measured on main `95b494c8`

- **Stamps.** Every notebook records `cleverly_version` 0.2.3 (2), 0.2.4 (14) or 0.2.6 (6) and
  prints the same version in its `setup` cell; the package is 0.2.8. 21 of 22 stamps record
  `cleverly_worktree_clean: false`.
- **Execution time.** The stored cell timestamps span 3 s to 6 min per notebook (TWINS 57 min,
  mostly the download and its refits); the 21 offline notebooks total about 25 minutes. A full
  re-execution is cheap, so nothing here needs the local queue.
- **`--check` on main** (cloud, 4 workers): every notebook reports its `setup` version line; the
  figure repr `text/plain` beside each image moves from `700x450` to `1400x900` (a pixel-ratio
  difference between the Windows and cloud kernels; images are already out of the comparison, the
  repr is not). Moved numbers: listed per notebook in `progress.md` once the run ends (PT-S1 and
  PL-S2 are the known ones).
- **In-process replay.** Running a notebook's non-refit cells in one namespace, as
  `test_tutorial_semantics_at_documented_size` already does, and capturing each cell's stdout
  reproduces the kernel's stored stream text byte for byte on `randomized-pilot` except the version
  line (prototype; PR 2's entry gate repeats it for all 21).
- **Word budget.** `scripts/render_for_reader_review.py` gives main-path words over budget on 15
  notebooks: discharge-to-readmission 3136, treatment-rules 2825, weekly-outcomes 2697,
  schedules-and-intensity 2618, population-impact 2574, plots 2412, twins 2156,
  conditional-effects 2145, point-treatment-tmle 2123, survey-nonresponse 2079, dose-response 2077,
  collaborative-tmle 2050, randomized-pilot 2020, msm-projections 2009, separable-effects 2009
  (budget 2,000); interventions 2633 (budget 2,600). The gate lives only in that script; no test
  runs it.
- **Narration scope.** `narration_mismatches` (`tests/unit/tutorial_semantics/__init__.py:654`)
  matches each prose decimal against every stored output of the notebook, which is how PL-S3's
  0.090 passed. A prototype that scopes each markdown cell to the code outputs of its own level-1/2
  section leaves 313 unmatched decimals; about 260 sit in the `title` (At a glance) and `interpret`
  cells, which summarize the page by design, and about 50 in other cells (law parameters such as
  0.7, thresholds such as 0.0114 in a heading cell, and readings that quote another section).

## 1. Scope and PR split

Six PRs, in this order. (a)+(b) and (e) both unblock X118 to X121.

| PR | parts | what ships |
| --- | --- | --- |
| 1 | (a), (b) | Re-execute all 22 notebooks on main. Fix the interval sentence in each notebook that narrates a symmetric Wald interval where the summary now prints the skew-widened t or MOVER interval, with one link per page to `results-assessment.md`. Fix every prose number a re-execution moved. Install line: the 11 notebooks that say `cleverly[plot]` say `cleverly[all]` when the page imports pandas and plots (all 11 do), so one extra runs the page. |
| 2 | (d) | Freshness guards (section 3). |
| 3 | (e) | Main-path budget as a fast-tier test, and the trims that make all 22 pass (section 4). Decision text in `writing-for-readers.md` and `example-notebooks.md`. |
| 4 | (c) | EC-01, EC-02, EC-03: index rows for `conditional-effects` and `plots`, story counts, the seven missing matrix rows of "Worked examples by method family". |
| 5 | (f) | Shared "check the fit" block for the five longitudinal pages, after "Go deeper"; g-formula and SNM rows in the sensitivity table (MBT-15); a controlled-direct-effect row (EPI group 5). Separate plan section in a rev 2 once PR 3 lands, because it adds analyses. |
| 6 | (g) | Shared wording grep (TR-EV-04 pending comparator, WO-S2 copied refusal reasons), after X124 settles the records. |

PR 2 lands before PR 3 on purpose: the section-scoped narration check then holds every trim to
keeping a reading in the section of the output it reads. If PR 3's trims are ready first, they may
merge first; PR 2 then fixes what its check finds.

Out of scope: per-notebook content findings (X118 to X121), new tutorials (X122), code or message
changes (X123, X124).

## 2. PR 1: re-execution, interval sentences, install line

1. Executor fixes in `scripts/execute_notebook.py`, each with a witness in
   `tests/unit/test_execute_notebook.py`: (i) `comparable_outputs` skips a `text/plain` figure
   repr when an image sits in the same output, as `_output_text` already does (R1-13; the cloud
   image's `/etc/matplotlib/matplotlibrc` sets `figure.dpi: 200`, so the repr is
   platform-dependent and unpublished); (ii) it masks the kernel's temporary cell file name
   (`/tmp/ipykernel_<pid>/<hash>.py`) in stream text, without which `longitudinal-survival`
   fails `--check` on every run (R1-2); (iii) the kernel runs with `OMP_NUM_THREADS=1` and the
   BLAS equivalents (R1-14).
2. Run `--check` on all 21 offline notebooks and record each moved cell in `progress.md`.
3. Edit prose: the interval sentence (TW-S1, RP-3, GS-S1 pattern; grep `Wald` and `symmetric`
   in every notebook) with one link per page to `../user-guide/results-assessment.md#reading-a-summary`
   (the owning fact page is `technical-reference/inference.md`; R1-16), every number that moved,
   and the install line. Markdown only, so the edit
   order does not matter.
4. Re-execute all 22 with `scripts/execute_notebook.py` from a clean worktree at the branch head
   (TWINS downloads from `raw.githubusercontent.com`, reachable from the cloud), so each stamp
   records 0.2.8 and a clean worktree, one notebook at a time, committing each (parallel runs dirty
   the worktree flag; R1-8). Then `--check` each one (expect no moved cell), the fast
   notebook tests `-k <stem>`, the slow refit tests, the narration test, `python -m tests.prose`,
   and `nox -s docs`.
5. `EXPECTED`-style pins that read stored outputs (`check_stored()` for TWINS, callbacks that
   compare `stored_output`) follow the new numbers only where `--check` showed a real move; each
   such edit is listed in the PR body with the cause.

No analysis changes. The worktree-clean flag: execute from a committed head and commit only the
notebook, so the recorded flag is true.

## 3. PR 2: freshness guards (part d)

Starts after PR 1 merges (R1-11). Entry gate (R1-4): before any test lands, a prototype shows that
all 21 offline notebooks replay their stored stdout byte for byte in-process (after the masks
below), under `-n 1` and `-n 4`. Cells that cannot replay go in `UNREPRODUCED_CELLS` (below).

### 3.1 Stored outputs reproduce (fast tier)

Inline form: `test_tutorial_semantics_at_documented_size` captures each executed cell's stdout and
the `repr` that `_render` builds for its last expression (`_run_notebook`,
`tests/unit/test_documentation_runtime.py:756`), and after `check` asserts that it reproduces the
cell's stored `stdout` stream and non-figure `text/plain` outputs. No extra execution.

- **Isolation (R1-3).** Around each notebook, reset what a kernel starts fresh: pandas options
  (`pd.reset_option("all")`, with `display.width` 80 and the terminal-size probe disabled so
  `COLUMNS` cannot matter), numpy print options, the warnings filters, and native thread pools
  (`threadpoolctl.threadpool_limits(1)`, R1-14).
- **stderr (R1-2).** Not compared: pytest captures warnings, and the stored text carries kernel
  file names. A warning's content is a library message, not a result.
- **Masks.** Whitespace runs collapse; the provenance wall clock (`WALL_CLOCK`,
  `scripts/execute_notebook.py:34`) and the `cleverly <version>` line of `setup` are masked
  (section 3.3 guards the version).
- **Tokens (R1-6).** A number token is a maximal signed decimal not touching a letter, digit
  group or underscore; a hex digest, an id such as `4f60ba6043a32341`, or `C=1000000.0` inside an
  identifier compares as text. The text between number tokens must be equal.
- **Tolerance (R1-5).** Two numbers agree when they differ by at most one unit in the last place
  that both print; and at most one such one-unit difference is allowed per cell. So a single
  last-digit rounding change from a library release passes, while PT-S1 (three limits each moved
  by one unit in one cell) and PL-S2 (0.098 to 0.100) fail.
- **`UNREPRODUCED_CELLS`.** A callback-module mapping from cell id to the reason the in-process
  replay cannot match (expected empty). An entry fails when the cell id is gone or the cell now
  reproduces.

Mutation controls (unit tests of the comparator): a number moved by two units, three numbers each
moved by one unit, a changed word, an extra line, a dropped line, a changed hex id all fail; one
last-place rounding change and a re-chunked stream pass.

When a dependency release moves an output, the response is a re-execution PR that reads the
difference and updates the prose, never a pin (R1-7).

TWINS stays out of 3.1 (it needs the network); 3.3 and 3.5 cover it.

### 3.2 Refit cells (slow tier)

`test_tutorial_refits_at_documented_size` runs every cell; it applies the same comparison to all
cells.

### 3.3 Version stamp guard

`test_every_notebook_was_executed_on_the_current_version(path)` (fast tier, all 22 including
TWINS): the stamp's `recorded.cleverly_version` equals `cleverly.__version__`, and the `setup`
cell's stored `cleverly X` line equals it too. A release PR bumps `_version.py`, so the release PR
re-executes every notebook. `docs/development/releases.md` gains the step (TW-P3's release line,
R1-8): commit the version bump, then execute and commit one notebook at a time from the clean
head (about 30 minutes plus TWINS); if the TWINS data host is down, the release waits or the
release thread runs TWINS on the local machine, it does not skip the guard. Notebook PRs open
across a release bring in main and re-execute their notebook before merging; the guard names
this in its failure message.

Alternative considered: mask the version and rely on a checklist line only. Rejected: the stale
version line is how 14 notebooks drifted unseen.

### 3.4 Section-scoped narration (PL-S3)

`narration_mismatches` gains a per-cell form. A markdown cell's scope (R1-1) is its innermost
section (from the nearest heading at or above it, of any level, to the next heading of the same
or higher level) plus the code cells that sit directly in each ancestor section before its first
subsection. So each "Go deeper" lesson (level 3) is its own scope. Re-measure the misses with
this rule before fixing them.

Exceptions, each explicit:

- **Summary cells**: `title` and `interpret` (the outline's At a glance and conclusion) match the
  whole notebook, because they summarize it. A follow-on (open question 3) narrows them.
- **Declared cross-references (R1-12)**: a callback module may define
  `NARRATION_SOURCES: dict[str, dict[str, str]]`, `{markdown cell id: {literal: source code cell
  id}}`. An entry is stale, and fails, when the markdown cell id is gone, the literal is no longer
  in that cell, the source cell no longer prints a match, or the source cell is now in scope. Each
  stale kind has a mutation control.

The misses on main are fixed by moving a sentence or adding a `NARRATION_SOURCES` entry first, so
PR 2 changes as few code cells as possible (R1-11); a new print only where no stored output has
the number; `UNPRINTED_DECIMALS` reasons for law parameters. Mutation control: the PL-S3 shape (a
reading narrating a number printed only in another section) fails; the same literal declared in
`NARRATION_SOURCES` passes; a second, undeclared literal in that cell still fails.

### 3.5 TWINS signature binding (TW-P3, R1-9)

`test_static_notebook_calls_bind_to_the_current_api` (fast tier, TWINS, and any `STATIC_ONLY`
notebook): parse the code cells, resolve each `cleverly` name, class and method call that resolves
statically (imports, constructors, and methods on names bound to a constructor or a fit result
whose type the parse knows), and bind its arguments with `inspect.signature(...).bind`. Mutation
control: a renamed keyword fails.

### 3.6 Docs (R1-7)

The policy that no notebook check fails on a library edit is reversed for stored text: update
`contributing.md:115`, `testing-strategy.md:241-249`, the docstrings at
`scripts/execute_notebook.py` (module), `tests/unit/test_documentation_runtime.py:55` and
`narration_mismatches`; `example-notebooks.md` test table gains the new tests, the comparison
rule, `NARRATION_SOURCES` and `UNREPRODUCED_CELLS`, and the response when a dependency moves
output; `releases.md` the re-execution step.

CI cost: 3.1 and 3.4 read data the fast tier already builds, 3.3 reads metadata, 3.5 parses code.

## 4. PR 3: main-path word budget (part e)

1. **Gate.** `test_every_notebook_passes_the_gated_reader_measures(path)` in
   `tests/unit/test_documentation_runtime.py`, importing `measure` and `BUDGETS` from
   `scripts/render_for_reader_review.py` (one source of the rule), asserting
   `report.failures == []`: all three gated measures, not only words (R1-10). It also asserts one
   level-2 "Go deeper" heading after the `interpret` cell on every page; `plots` gains one in its
   trim. All 22 notebooks, TWINS included (markdown only). Any dropdown a trim adds uses a `:::`
   fence (R1-15: a backtick fence hides its numbers from the narration check).
2. **Trims, 15 notebooks.** Markdown edits, in this order of preference: cut redundancy and
   machine-writing tells (`writing-for-readers.md` tells table); move theory, comparisons and
   further checks to "Go deeper" (with their code cells, keeping each reading in its section);
   move exact conditions into a Details dropdown only where it holds formulas or exact conditions
   (the accuracy reviewer checks no main-path explanation hides there). Keep every scientific
   claim: a claim ledger per notebook (claim, fate) goes in `rows/X108/claims/<stem>.md`, as the
   reader-review procedure asks. Where a code cell moves, that notebook is re-executed.
3. **Review.** Per notebook, an accuracy review of the diff against its ledger. The persona review
   applies to whole-page rewrites only, which trims are not; the five pages over by more than 500
   words (discharge, treatment-rules, weekly-outcomes, schedules, population-impact) get one
   persona round each because a 15 to 35 percent cut changes how the page reads.
4. **Decision text.** `writing-for-readers.md` (the budget row: "trim, and put new checks and
   analyses after Go deeper") and `example-notebooks.md` (outline section: new material goes after
   "Go deeper"; the gate test in the test table).
5. Interaction with X118 to X121 (R1-11): they own per-notebook content. Their parts that add no
   main-path text may proceed before PR 3; a part that adds main-path text waits for PR 3. PR 3
   starts after PR 1 merges.

## 5. Tests and checks per PR

Targeted only, in the cloud: `pytest -q tests/unit/test_documentation_runtime.py -k <stem>` per
touched notebook, the new tests by name, the narration tests, `-m slow -k <stem>` where refit
cells or callbacks change, `python -m tests.prose` (judge, `--update`, ledger reasons), `ruff`
on the tree, `nox -s docs`. CI runs the rest.

## 6. Plots and assessment

Not applicable: no estimator, engine, target or option changes.

## 7. Docs and roadmap

Pages: the 22 notebooks, `docs/examples/index.md` (PR 4), `example-notebooks.md`,
`writing-for-readers.md`, `testing-strategy.md`, `releases.md`. Roadmap: X108 leaves
`docs/roadmap.md` (Documentation table) in the PR that finishes the row (PR 6, or PR 5 if (g) has
nothing left), and joins the delivered page.

## 8. Order and dependencies

PR 1 first and merged before PR 2 and PR 3 start (R1-11); PR 2 and PR 3 then run on separate
branches and the second to merge brings in main. PR 4 any time. PR 5 after PR 3. PR 6 after
X124's record fixes merge. The plans PR for this rev marks in the X118, X121 and X122 scopes the
findings X108 discharges: PT-S1, PL-S1, PL-S2, PL-S3, TW-S1, TW-P3, RP-3 (and its four sibling
notebooks), the GS-S1 pattern, MP-S1, EC-01 to EC-03.

## 9. Open questions (recommended answers)

1. Should the version guard force re-execution in every release PR? Recommended yes (3.3); cost
   about 30 minutes in the cloud plus TWINS, inside the release thread.
2. Numeric tolerance in 3.1: one unit in the last place both print. Recommended; tighter fails on
   library rounding (CLAUDE.md), looser hides PL-S2-sized moves.
3. Should summary cells also be scoped? Recommended no: they restate section results, and the
   section readings they restate are scoped. Kept inside this row, not a new roadmap row
   (project rule; R1-15): PR 6 scopes At a glance to the estimate cell (as `example-notebooks.md:83` already says) and
   key `UNPRINTED_DECIMALS` to cells. Rev 3: PR 2 already keyed `UNPRINTED_DECIMALS` to cells;
   section 10.2 replaces "the estimate cell" with "the main path" and says why.

## 10. Rev 3: PR 5 and PR 6

Measured on main `86db1420` and `8394abfb` (cloud) by running each notebook's cells in one process
and calling the checks on every fitted result. Review 3 (`reviews/plan-review-3.md`, cited R3-n):
implement after fixes; the fixes are applied below.

### 10.1 PR 5 (part f): check the fit over time

**What exists.** None of the five longitudinal pages (`weekly-outcomes`, `sequential-offers`,
`sequential-pricing`, `longitudinal-survival`, `discharge-to-readmission`) calls
`covariate_balance`, `plotting.weights`, `plotting.overlap`, `diagnostics.truncation_curve` or
`diagnostics.influence`. Each one prints `assess().report("support")`.

**What runs** (each call takes about a second):

| page | balance over time | weights figure | weight-cap curve | influence rows |
| --- | --- | --- | --- | --- |
| weekly-outcomes, longitudinal-survival, discharge-to-readmission | runs | runs | runs | runs |
| sequential-offers | runs | needs `regimens=` (5 regimens, at most 3 per panel) | refused at any cap of 0.02 or more: capping a probability the design declares moves the estimate with no gain in variance, and 0.0156 is the discount plan's three-week probability (0.25 cubed). A grid below 0.0156 still moves the estimates through the estimated consent model (R3-3) | runs |
| sequential-pricing | refused: the prices are a continuous treatment (state once, from the message; R3-4) | runs | runs | runs |

**The template** (R3-16). On each page, a lesson under "Go deeper" titled "Weights and balance week
by week" (or the page's time unit), so it does not repeat the main-path "Check the weights and the
models". It has two code cells, each followed by its reading, all inside the lesson, so the
section-scoped narration check ties each reading to its own outputs. The lesson sits after every
refit cell's bindings and reads only names that non-refit cells bind (R3-13), so `REFIT_CALLS` and
the fast tier's split stay as they are.

1. **Balance.** `sensitivity.covariate_balance(result).average(over="history")` printed for the
   confounding and censoring checks, before and after weighting. The averaged statistic is the one
   to read. The largest difference in a single stratum can grow after weighting while the average
   falls (weekly-outcomes' tracking-loss check: 0.475 to 0.741 per stratum, 0.243 to 0.068
   averaged; R3-1). The reading defines a standardized difference in plain words. It says the
   feedback rows (an earlier treatment against a later covariate) stay or grow by design, because
   weighting does not remove a treatment's own effect on later records. It says balance covers only
   the recorded covariates, so it is not evidence against a missing confounder.
2. **Weights.** `plotting.weights(result, regimens=...)` for at most three regimens, the ones the
   main answer compares, with `plotting.overlap(result, regimen=..., censoring=True)` for the main
   regimen where it adds to the reading (R3-6; otherwise the reading says why not). The same cell
   prints the plotted per-week weight summary, so the figure has its non-image companion in its
   own cell (R3-5).
3. **Cap curve.** `result.diagnostics.truncation_curve(bounds=...)` with the page's own grid. The
   curve prints no standard errors, so the cell divides each move by the full fit's standard error
   and prints that (R3-7). The reading says the curve shows how much a week's estimate leans on its
   largest weights, and that it is not a validity check. Where the fit refuses a pair, the reading
   gives the refusal's reason in one sentence, taken from the message.
4. **Influence.** `result.diagnostics.influence()` rows for the estimates the main answer reads at
   the last time point. The reading defines "influence" in plain words. It says the effective-rows
   figure is the information behind that interval, a different quantity from the support report's
   effective sample size, and names both (R3-7).

`interpret` gains at most one sentence on what the lesson found. The five pages have 24 to 28
main-path words left (R3-12), so each sentence is paid for by an equal trim, and the gate holds.

**Tests.** None of the calls is in `REFIT_CALLS`, so the cells run in the fast tier. Each
callback's `check` asserts what the readings claim, read from the namespace, with ranges rather
than exact values for counts that the stored text also prints (R3-14). For example, the averaged
confounding difference after weighting is below its before value, and the narrated cap moves are
under the stated number of standard errors. Each of the five notebooks is re-executed, and the fast
and slow semantic tests are run for each.

**Dev guide.** `example-notebooks.md` gets a row in its checks table: "weights and balance over
time (longitudinal fits)", with the calls above and how to read them, including the three cautions
from step 1 and the one from step 3.

**MBT-15 (R3-2).** Two rows in the "Sensitivity analysis for each kind of fit" table:
- **Parametric g-formula.** Refit without one recorded covariate at a time and print each move in
  standard errors (a benchmark, not a bound). `simulated_confounding()` runs on a g-formula fit
  under the same condition as the longitudinal TMLE row (no time-varying covariate after the first
  decision). model-based-over-time's fit has one, so it is refused there. Every other entry point
  and the truncation curve are not available; each reason is quoted from the `AssessmentItem` text.
- **Structural nested mean (blip) fit.** The same refit benchmark. Every `cleverly.sensitivity`
  entry point is not available, with no omitted-variable bound or E-value (no representer is
  derived), stated in one sentence.

**Controlled direct effect (EPI group 5; R3-11).** A row for a point fit with an intermediate
(`ControlledDirectEffect`). The omitted-variable bound is a bound only in the registry's O2
configuration. `evalue()` reads each arm, and its confidence-limit E-value is descriptive.
`simulated_confounding()` runs on the intermediate and outcome axes only (F15). `marginal_bounds`
refuses (X87). Each fact is checked against `population-impact`'s `direct_fit` and the code before
the row is written.

### 10.2 PR 6 (part g): shared wording

1. **Refusal reasons (R3-10).** The grep terms are `refus`, `not defined`, `no derivation`, `is not
   derived`, `has no bound` and `has no derivation`, over the markdown of the 22 notebooks. The site
   list (21 sentences for `refus`, plus the others) is committed as `rows/X108/claims/refusal-sites.md`,
   with each site's verdict against the code. Each wrong reason is rewritten from the message the
   code raises. The known wrong one is WO-S2: weekly-outcomes' `sensitivity-reading` says the replay
   is refused because "a weekly outcome is a time-indexed process for which that shift is not
   defined". The code's first reason is that each node's outcome enters the next node as a covariate
   (`sensitivity/_simulated_confounding_longitudinal.py`, roadmap F13). The fix links F13 and F16,
   and adds one sentence that the tracking-loss tilt is refused for a longitudinal fit (F16 part d).
   Each rewritten reason gets a callback check that calls the refused entry point, catches the
   `CapabilityError`, and asserts that its message carries the phrase the prose paraphrases. That
   ties the prose to the code, not to itself.
2. **TR-EV-04 (R3-15).** The adaptive-IPTW record's `pending_reference` is X117 part (b)'s decision
   (and X124 (f) in the roadmap), and that decision is still open. randomized-pilot's
   `method-evidence` says the comparison with `drtmle` "is pending". It becomes: "This study does not
   run the R package; a separate study, [adaptive IPTW against drtmle](...), compares the two on the
   same simulated data." That is true under either reading. The record is not touched.
3. **Summary scope (R3-8).** `title` and `interpret` read only the code cells on the main path,
   before "## Go deeper", found with the same heading match the word-budget gate uses. A summary
   that quotes a lesson declares the quote in `NARRATION_SOURCES`. Measured on main: 3 decimals
   need a declaration (discharge-to-readmission `interpret` 2.15 and 4.1, separable-effects `title`
   -16.5). "The estimate cell" in `example-notebooks.md` is too narrow, because interventions' At a
   glance quotes three fits, each from its own estimate cell, as the page's outline intends. These
   are reworded to "the printed numbers of the main path": the outline row, `example-notebooks.md`
   lines 86 to 87 ("may quote any cell"), the `SUMMARY_CELLS` comment and the `narration_scopes`
   docstring. A mutation control shows that a summary quoting an undeclared lesson number fails.

**Discharged findings.** The plans PR for rev 3 marks WO-U2, WO-U3, WO-U4, WO-U9, MBT-15 and WO-S2
(X119) and the EPI sensitivity-table note (X118) as covered by X108. TR-EV-04 stays with X117 (b),
apart from the notebook sentence.

**Order (R3-9).** X124 is closed, so the dependency in section 8 is met. PR 6 merges first: it is
smaller, and it sets the summary rule that PR 5's new `interpret` sentences must meet. PR 5 then
brings in main. Both edit `weekly-outcomes.ipynb` (PR 6 its `sensitivity-reading`, PR 5 a new
lesson and `interpret`), so merging in that order avoids a notebook conflict. PR 5, landing last,
removes X108 from `docs/roadmap.md` and adds its row to the delivered page. The roadmap's X108
entry gains the part (g) line it lacks (R3-15).
