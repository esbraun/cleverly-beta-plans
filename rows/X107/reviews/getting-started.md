# Docs review: Getting started

Section: `docs/getting-started/` (`index.md`, `installation.md`, `quickstart.md`, about 2,100 words)
in `esbraun/cleverly-tmle` at origin/main `d30703e68f980df2d99ab31f3a14281df3307c3e`.

Counts: **STALE 5, MISSING-USE 5, MISSING-PAGE 1** (11 findings: 9 size S, 2 size M, none L).

Method: read the three pages, `CLAUDE.md`, `docs/development/writing-for-readers.md` and
`docs/technical-reference/index.md`. Ran every quickstart fence verbatim in a fresh venv
(`pip install -e ".[all]"`, version 0.2.8) and ran the extra calls named below. Checked the
installation page against `pyproject.toml`, `noxfile.py` and `tests/conftest.py`. Nothing was edited.
"Verified" means I ran it or read the cited line. "Guess" is marked.

## What checked out

- The quickstart runs as written on an `[all]` install, with no warnings. Its printed numbers match
  the prose: difference in means 1.62 against ATE 1.50, estimate 1.513, 95% interval 1.422 to 1.603,
  probability limits [0.01471, 0.9853], 0.0% capped, effective-share 0.973 and 0.972 per arm (the
  page says "above 0.97"), robustness value 0.514.
- The data-law claims hold (`src/cleverly/datasets/synthetic.py:516-532`): `age` (`W4`) has no arrow
  into the offer, `discharge_risk` raises both offer and score, `prior_utilization` and
  `medication_burden` push the other way, and the effect is constant so ATT equals ATE.
- `index.md:5` is true for all four inputs: pandas, Arrow-backed pandas, polars and `pyarrow.Table`
  all fit and return the same estimate, and `to_frame()` on a `pyarrow.Table` study returns a
  `pyarrow.Table` (but see GS-S4).
- Installation core dependency list, the `all` extra (pandas, polars, matplotlib), Python 3.11 or
  newer (CI matrix 3.11 to 3.13), the example version 0.2.8, `nox -s docs`, and the worktree-refusal
  sentence (`tests/conftest.py:60-80`) all match the code. The two headings the quickstart links to
  in `validation-methods.md` and `examples/index.md#the-shared-study-design` exist.
- Fast tier already executes the quickstart fences (`tests/unit/test_documentation_runtime.py:297`).

## STALE

### GS-S1 (S) The interval is not a Wald interval

`quickstart.md:113` (also 162-166 and 123) says "The Wald interval from that influence curve is
valid under ...". The interval this fit returns is the skew-widened t: `result["ate"].interval_scale`
is `"skew_t"` with `effective_df` 1766.8 (verified with `result.to_frame()`), and the page's own
printed Note [1] says "The interval of ate is widened on the side where a skewed outcome makes
misses more likely ... Its t distribution has 250 or more degrees of freedom". The page never
explains that note. Evidence: `docs/technical-reference/inference.md` (the paragraph "An unclustered
estimate of a continuous outcome ... takes the skew-widened t"), `src/cleverly/_summary/vocabulary.py:636-641`,
`docs/technical-reference/method-evidence/asymmetric-wald-intervals.md`, `tests/unit/test_asymmetric_default.py`.
Fix: say in plain words that the 95% interval is a t interval that widens on the side the outcome's
skew points to (on this fit it is centred to three places: 1.513 minus 1.422 is 0.0905 and 1.603 minus 1.513 is 0.0905), keep the three validity
conditions as written, and link `inference.md` for the construction. For a binary-outcome ATE the
default is MOVER (same page), so the sentence must name the case it describes.

### GS-S2 (S) The coverage evidence and the "partly supported" row disagree with the fit's own label

`quickstart.md:178` and `214` say the registered study covers "a bounded-outcome law" and "No study
covers this unbounded law". The fit prints no label, but `result.to_frame()["support"]` reads
`supported` for exactly this fit (verified). `src/cleverly/_support_rows.py:62,409-412` keys row
`T01.continuous` on `CONTINUOUS = ("gaussian", "unbounded")` and `:340-398` adds the omitted-variable
limit study (a `LinearRegression` outcome, ordinary TMLE, in-sample) to it. The canonical study page
(`method-evidence/canonical-point-treatment-tmle.md`) still lists its intervals as "pointwise 95%
Wald" on a bounded law, while the shipped interval for this fit is the skew-widened t (GS-S1).
Guess: line 214 is now wrong (the fit is covered by a row), or the row's evidence does not measure
the skew-t interval; I could not tell which from the cell keys alone, so the fix thread should read
the row's cells first. Fix: print the label (`result.to_frame()`), name the owning page
(`writing-for-readers.md`, "Facts a reader page borrows"), and rewrite both cells to say what the
row covers, linking the study page instead of restating it. Also check whether the canonical study
should be regenerated for the skew-t default (that is a code-side question, not a docs one).
Size S for the docs, possibly more on the code side.

### GS-S3 (S) The page's assumption names differ from the names the code prints

`quickstart.md:62-70` names consistency, no unmeasured confounding and positivity. The summary the
same page prints at `:100` names well-defined treatment, no hidden confounding and overlap, and
`writing-for-readers.md` says to write "overlap". A reader matching table to output sees four names
that do not line up. Fix: use the printed labels, put the textbook name in parentheses once, and
say the same word for overlap throughout (`:69`, `:177`).

### GS-S4 (S) Core install cannot run the quickstart, and `pyarrow` is not in any user extra

`installation.md:27-33` says to install `all` for "pandas, polars, and plotting support", and the
quickstart (`:75-89`, `:137-141`) never says it needs it. On a core-only install
`make_linear_ate(...)` raises `ImportError: no dataframe backend found; install cleverly[pandas] or
cleverly[polars]` (verified in a venv with no extras), and `frame.rename` and `population.loc` need
pandas. `index.md:5` and `README.md:36` advertise `pyarrow.Table` and Arrow-backed pandas input, but
`pyarrow` appears only in the `dev` extra (`pyproject.toml:74`); `make_linear_ate(backend="pyarrow")`
raises `ImportError: backend 'pyarrow' requested but pyarrow is not installed` on an `[all]` install
(verified). Fix: say the quickstart needs `cleverly[all]` (or `cleverly[pandas]`), name the three
extras `pandas`, `polars` and `plot` (`pyproject.toml:48-51`), and add one sentence that Arrow input
needs `pyarrow` installed separately.

### GS-S5 (S) Contributor setup sits on the reader page and has drifted from the contributor page

`installation.md:56-85` (development install, docs build, editable-install refusal) is contributor
content on a data-scientist page. It installs `".[dev]"` while `docs/development/contributing.md:35`
and `CONTRIBUTING.md:25` install `".[dev,docs]"`; `nox -s docs` installs the docs extra itself
(`noxfile.py:62`), so nothing breaks, but the two copies can drift. Fix: keep one sentence and a link
to `development/contributing.md`; drop the duplicate commands and the conftest sentence.

## MISSING-USE

### GS-U1 (M) The real-data path is named but never shown

`quickstart.md:125-127` tells the reader to use flexible learners, cross-fitting and `q_bounds`, and
the quickstart then shows only `cross_fit=False` with two linear learners. A reader who deletes
`cross_fit=False` gets `CapabilityError: a cross-fitted fit of a continuous outcome (Y,
family='gaussian') needs a declared q_bounds ...` (verified). `effect.estimate(q_bounds=(lo, hi), ...)`
works (verified). `README.md:119` writes `Targeting(q_bounds=...)`, which as `targeting=Targeting(...)`
fails with `ValueError: targeting must be 'iterative' or 'one_step'` (verified), so the two pages
show two spellings and neither says where the object form goes. The default learner library is
three sklearn candidates (HistGradientBoosting, RandomForest, lasso; `src/cleverly/learners/library.py:32`,
`user-guide/methods-learners.md:258-262`) and costs 30 to 120 seconds per fit (`CLAUDE.md`); neither
`installation.md` nor the quickstart says either. Fix: add an "On your own data" section with one
cross-fitted call (a binary outcome needs no `q_bounds`), small explicit learners so it runs in
seconds, a sentence naming the default library and its cost, and one spelling of `q_bounds`.

### GS-U2 (S) Sensitivity and stress checks that change a decision are not shown

The quickstart reads one sensitivity number (0.514, `:195-199`) and one equation check. The same
`assess()` output prints an E-value row (3.52 and 3.34) that the page never reads, and its Not-run
table lists the covariate benchmark, refutation, truncation curve and simulated-confounder checks.
None is shown or linked. The benchmark is the natural reading of 0.514:
`result.sensitivity.benchmark(covariates=["W1"])` runs in the quickstart's setting and prints
outcome-side strength 0.870, treatment-side 0.020, estimate 1.775 without `W1` (verified; the
writing guide's own example, "a confounder as strong as `discharge_risk`", is this call). Plots are
not shown either (`examples/plots.ipynb`, `docs/api/plotting.md`), although the extra is installed.
Fix: after the 0.514 paragraph, add the benchmark call and one sentence reading it, read the E-value
row in one sentence, and link `user-guide/results-assessment.md` and `examples/plots.ipynb` for
refutation, balance, truncation and figures.

### GS-U3 (S) The methods list in the output is not explained

The summary at `:100` lists `tmle`, `adaptive_iptw`, `collaborative_tmle`, `drtmle` and "8 other
methods cannot estimate this question". The "Why TMLE" section (`:108-127`) explains settings, not
the choice among the four, and `effect.available_methods()` (README, `workflow.md:104`) is not
mentioned. Fix: one paragraph saying the other three answer the same question, when each is the
reason to switch (links to `user-guide/methods-learners.md`), and naming `available_methods()`.

### GS-U4 (S) Pages written for this reader are not linked from the front door

`user-guide/reading-output.md` ("Read cleverly's output") explains every label and row name the
quickstart prints, and the quickstart re-explains the Checks, Results and Not-run tables itself
(`:181-193`), which is the drift pattern `writing-for-readers.md` warns about. It is linked only from
`examples/index.md:10`, `user-guide/index.md` and `docs/api/plotting.md`. `quickstart.md:218-227`
also omits `user-guide/data-design.md`, `capabilities.md` (what is refused) and the longitudinal,
survival and conditional-effects guides. Fix: link `reading-output.md` at the first printed table
and replace the inline table explanation with two sentences plus the link; add `data-design.md` and
`capabilities.md` to "Choose the next path".

### GS-U5 (S) The quickstart fakes "your data" by renaming a simulated frame

`quickstart.md:80-89` renames synthetic columns so the page can read like real data, and never shows
loading a file or checking column types. `examples/plots.ipynb` and the other tutorials carry the
comment "With your own data, load your data frame here, such as `pd.read_csv(...)`", and
`user-guide/data-design.md` holds the column-role rules. Fix: add a two-line "your data" comment
beside the rename and a link to `data-design.md`.

## MISSING-PAGE

### GS-P1 (M) No route from the front door to a non-point-treatment analysis

`getting-started/index.md:14-16` points only to `workflow.md` and `results-assessment.md`. A reader
whose question is time-to-event, repeated treatments, a policy, a dose, an effect that varies with
age or a trial with external data gets a point-treatment quickstart and no pointer. The routing
table exists: `examples/index.md` "Find the example for your problem" lists 22 analyses, and
`user-guide/index.md` lists the guides, but neither is linked from `getting-started/index.md` or the
quickstart. Fix: turn `index.md` into a short "pick your path" page (the quickstart for one
treatment and one outcome, then one line per other family linking its example and guide), without
copying the examples table.

## Outside the section (not counted)

- `tests/e2e/test_backends_and_api.py:520-548`: `test_the_readme_quickstart_runs` says it executes
  the README quickstart "as written" but drives the older `TMLE(...).fit(...).single()` estimator
  API, not `CausalStudy`. The README fence is covered by `PRELUDES["README.md"]` in
  `tests/unit/test_documentation_runtime.py`, so this is a docstring and test-name mismatch only.
- GS-U1 touches `README.md:119` as well.

## Suggested grouping for roadmap rows

- One row, quickstart statement fixes: GS-S1, GS-S2, GS-S3 (touches code-side question in GS-S2).
- One row, install and extras: GS-S4, GS-S5, plus the Arrow-input sentence in `index.md`.
- One row, real-data path and next steps: GS-U1, GS-U2, GS-U3, GS-U4, GS-U5, GS-P1.
