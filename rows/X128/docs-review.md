# X128 docs review: `variable_importance` -> `rank_exposures`

Reviewed: `git -C /home/user/tmle-x128 diff 3adb64f fc6f5ec` (worktree at fc6f5ec), against
`.claude/rules/documentation.md` and `docs/development/writing-for-readers.md`. Read in full:
`docs/user-guide/rank-exposures.md`, the "Exposure ranking" section of `validation-methods.md`,
the head of the evidence page, the notebook's changed markdown cells, and the public docstrings of
`src/cleverly/exposure_ranking.py`. Every other listed page was read at each changed line and
searched for leftovers.

## Verdict

**Fix, then merge.** The rename is complete in code, API pages, toctrees and anchors. No link
points at `#variable-importance` any more, and `#exposure-ranking` and `rank-exposures.md#large-runs`
resolve to real headings. Five problems need fixing first: two stale "variable importance" strings
that tell a reader the old name (1, 2), one overstated claim about the R packages on the main user
page (3), two article errors left by the mechanical replacement (4), and a docstring that says
"rank" without saying what the ranking is by (5).

## Findings

### 1. major: stale name in the technical-reference landing table (not in the diff)

`docs/technical-reference/index.md:62`, in the "Inference, diagnostics, and sensitivity" row:

> the [step-down max-T adjustment of variable importance](method-evidence/variable-importance.md)

Replace with:

> the [step-down max-T adjustment of exposure ranking](method-evidence/variable-importance.md)

The diff did not touch this page, and it was not on the review list. It is the only place outside
history files and file paths that still names the method "variable importance" as its current
name.

### 2. major: stale link text in the refusal table

`docs/technical-reference/scope-and-refusals.md:157`, third column: `[variable importance](validation-methods.md#exposure-ranking)`.
The mechanical replacement changed the anchor but not the link text. Replace with
`[exposure ranking](validation-methods.md#exposure-ranking)`.

### 3. major: the user guide overstates what `tmle3` and `varimpact` call "variable importance"

`docs/user-guide/rank-exposures.md:84-86`:

> The TMLE literature and R packages such as `tmle3` and `varimpact` call the causal target here
> *variable importance*;

This does not match the evidence page (`method-evidence/variable-importance.md:12-16`), and it is
unsourced:

- The evidence page says `varimpact` "targets a data-adaptive CV-TMLE parameter", which is not
  the target here. Only `tmle3_vim` is close: per-candidate TMLE fits, but with one-tailed
  Benjamini-Hochberg (the `rank_exposures` docstring calls out the same one-tail difference).
  So "call the causal target here" is too strong for `varimpact`.
- The evidence page and the docstring name the function `tmle3_vim`, while this page names the
  package `tmle3`. Pick one; `tmle3_vim` is the more precise.
- "The TMLE literature" has no source. `docs/references.md` has no variable-importance entry, so
  the material-claim rule (evidence for each claim) fails. Either drop the phrase or add a
  reference entry and cite it (van der Laan 2006, *Statistical Inference for Variable
  Importance*, Int. J. Biostat. 2(1); check the citation before adding it).

Suggested replacement for lines 84-88, kept to one statement of the distinction (lines 82-84 are
already accurate, and nothing else on the page repeats the point):

> candidate can predict the outcome well and still have no effect on it. Some causal-inference
> tools, such as R's `tmle3_vim` and `varimpact`, use the name *variable importance* for related
> causal targets; `cleverly` calls this function `rank_exposures` so that it is not read as a
> predictive measure. The [method reference](../technical-reference/validation-methods.md#exposure-ranking)
> says what the procedure computes.

The paragraph then has five sentences, which meets R8. Apart from this sentence, the page states
the causal-versus-predictive distinction once and correctly. The notebook's `protocol-reading`
cell states it once too ("Each row is a causal effect, not a predictive feature importance like a
random forest's"), which is fine.

### 4. minor: "A exposure-ranking" left by the mechanical replacement

"A variable-importance" became "A exposure-ranking" in five places:

- `docs/technical-reference/validation-methods.md:854`: line ends `... named separately. A`.
  Change `A` to `An`.
- `docs/technical-reference/validation-methods.md:3319`: line ends `... the stored draws. A`.
  Change `A` to `An`.
- `src/cleverly/assessment.py:4251`, in the public `refute()` docstring:
  `A\n exposure-ranking run still records` becomes `An\n exposure-ranking run still records`.
- `src/cleverly/assessment.py:5615`, in the private `_interpreted` docstring:
  `A exposure-ranking report` becomes `An exposure-ranking report`.
- `src/cleverly/assessment.py:1632`, in a comment: `A\n # exposure-ranking row` becomes `An`.

The same error appears in two test comments: `tests/unit/test_estimator_contract.py:553` and
`tests/unit/test_planned_fits_refit.py:149`. The second also reads "keep no estimator", which
should be "keeps".

The other "an exposure-ranking run" sentences are grammatical (`architecture-invariants.md:645`,
`scope-and-refusals.md:637`, the `KEEP_FITS_REFUSAL` message, the docstrings). Optionally, nit:
in the technical reference, "A `rank_exposures` run" is more direct than the compound
"exposure-ranking run". Not required.

### 5. minor: the docstrings say "rank" but not what the ranking is by

The new name promises a ranking, but neither public docstring says how the rows are ordered.
The code sorts by adjusted p-value (`exposure_ranking.py:1264`). The user guide says so
(rank-exposures.md:59-62), but the API page does not.

- `src/cleverly/exposure_ranking.py:1`, the module summary:
  "Rank candidate exposures by their causal effects, from ..." suggests ranking by effect size.
  Replace with: `"""Rank candidate exposures by the evidence for a causal effect, from explicitly repeated target parameters.`
  (That is over 100 characters: wrap it, or shorten it to
  `"""Rank candidate exposures by the evidence for a causal effect of each."""`.)
- `rank_exposures`, its Returns entry (around line 1154): replace
  `One entry per candidate, with its estimate and adjusted p-value.` with
  `One entry per candidate and contrast, sorted by adjusted p-value, so the clearest evidence of
  an effect comes first rather than the largest effect.`
- Optional: one sentence in the `rank_exposures` extended summary, "Each row is a causal effect
  of intervening on that candidate, not a predictive feature importance." The API page carries no
  causal-versus-predictive statement now, and the module docstring states it only as "not a new
  influence function".

### 6. minor: the study id `variable-importance` is never explained

The id shows up in three places a reader of the new name meets:

- the evidence page's URL;
- `validation-methods.md:4380` ("citing the `variable-importance` study") and :4385;
- the summary note every under-4,000-row run prints, including the user-guide example
  ("The run has 1,000 rows, and the `variable-importance` study measures ...", from
  `exposure_ranking.py`, now in code font after fc6f5ec).

For a statistician, code font marks it as an identifier, and the H1 "Exposure ranking with
step-down max-T adjustment" makes the subject clear. Still, nothing says why the id differs from
the function. Add one sentence to the evidence page's provenance paragraph
(`method-evidence/variable-importance.md`, around line 521, before "The [manifest]..."):

> The study keeps the id `variable-importance`, and its modules and artifacts keep the
> `variable_importance` file names, from the function's name when the study ran; renaming them
> would rewrite the recorded artifacts.

And at `validation-methods.md:4380`, change "citing the `variable-importance` study" to
"citing the `variable-importance` study (its registered id, from the function's earlier name)".

The data-scientist pages need nothing more. `rank-exposures.md:127` and notebook cells
`estimate-reading` and `method-evidence` show link text ("the study", "simulation study",
"exposure ranking with step-down max-T adjustment"), not the slug.

### 7. nit: `roadmap-delivered.md` is half renamed

`docs/roadmap-delivered.md:33` (X104) now reads "and variable importance runs each operation on
every candidate's own fit ([variable importance](technical-reference/validation-methods.md#exposure-ranking))".
Rows X125 (:10) and X114 (:16) were renamed, so X104 is inconsistent with them. Either treat the
page as history like the release notes (and revert the X125 and X114 prose, keeping only the
link targets), or finish it:

> and `rank_exposures` runs each operation on every candidate's own fit ([exposure ranking](technical-reference/validation-methods.md#exposure-ranking))

Finishing it is the smaller change.

## Checked and clean

- `docs/user-guide/index.md`, `capabilities.md`, `run-time-and-memory.md` (the
  `rank-exposures.md#large-runs` anchor exists), `topics/estimands.md` (toctree path), and
  `docs/examples/index.md`.
- `docs/api/object-index.rst` and `results-assessment.md` ("On an `ExposureRankingResult`" has
  the right article).
- `inference.md`, `point-treatment-tmle.md`, `collaborative-tmle.md`, `dr-tmle/theorem.md`,
  `evidence.md`, `validation-grid.md` (the row moved to keep alphabetical order),
  `references.md`, and `architecture-invariants.md`.
- The evidence page title and body. Its 144 table rows change only the function name, from
  `tests/studies/evidence/descriptions.py`.
- The notebook's markdown cells and its re-executed summary title "Exposure ranking".
- `README.md` does not name the method.
- No new em dashes, bold openers or narration in the changed prose. Release notes keep the old
  name, as intended.

## Release notes: yes, an Upgrade notes line is needed

`variable_importance` shipped in released versions (`release-notes-0.2.9.md:81` documents its
`protocol=`), and the rename removes every old name with no alias. Under the template, a user
must act, so the next release notes need an **Upgrade notes** bullet. Suggested text:

> - Replace `variable_importance()` and `variable_importance_plan()` with `rank_exposures()` and
>   `rank_exposures_plan()`. The result classes are now `ExposureRankingResult`,
>   `ExposureRankingEntry` and `ExposureRankingFacts`, the module `cleverly.variable_importance`
>   is now `cleverly.exposure_ranking` (`variable_importance_support` is now
>   `exposure_ranking_support`), and the summary is titled "Exposure ranking". The old names are
>   removed. A ranking saved by an earlier release does not load, because its classes moved; run
>   it again. ([#PR](PR-URL))

The last sentence follows from the serializer, which pickles classes by reference
(`estimators/serialize.py:9-12`). The old module path no longer imports, so loading fails before
the `VersionMismatchWarning`. Confirm this at release time.

## Remediation (cleverly-tmle `x128-impl` after fc6f5ec)

| finding | adopted | change |
| --- | --- | --- |
| 1 | adopted | `technical-reference/index.md:62` link text "step-down max-T adjustment of exposure ranking" |
| 2 | adopted | `scope-and-refusals.md:157` link text "exposure ranking" |
| 3 | adopted | the suggested sentence, verbatim |
| 4 | adopted | all four line-broken cases and `assessment.py:5615`, plus the two test comments |
| 5 | adopted | module and function summaries and the Returns entry state the sort by adjusted p-value |
| 6 | adopted | the evidence page sentence before "The [manifest]", and the parenthetical at `validation-methods.md:4380` |
| 7 | adopted | X104 row finished |
| release notes | adopted | the Upgrade-notes line goes in the PR body for the release thread (notes are written at release time) |
