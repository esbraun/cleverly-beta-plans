# X118 part (d): `cross-fitting` notebook

Plan for part (d) of X118, written 2026-11-26 against cleverly-tmle main `3f6dea23`. Source review:
`reviews/ex-cross-fitting.md` (14 findings, at `d30703e`) and the coverage map rows EC-23, EC-24 and
EC-27 (`rows/X122/reviews/ex-coverage.md`). Docs only: no library code, no study. Branch
`claude/project-thread-ueb5el` in both repos.

## What moved since the review

Re-checked on `3f6dea23`:

- XF-S1 is done: X108 re-executed the page (stamp `cleverly_version` 0.2.8, clean worktree, commit
  `12d2f15a`).
- Main path: 1,804 of 2,000 words (`scripts/render_for_reader_review.py`). The page has no budget
  exception. The 2026-11-25 decision (plans `guide/decisions.md`) keeps the limit: new checks go
  after "Go deeper".
- The stored numbers moved since the review (for example the in-sample probe now reads 47 misses of
  200 and the out-of-fold 12); the review's own quotes are not reused.
- Probes on the team fit (`make_clustered(n=3000, seed=34, cluster_size=15, family="binomial")`,
  logistic models, five grouped folds), run 2026-11-26 on `3f6dea23`:
  - `Inference(n_bootstrap=200, bootstrap_resampling="cluster")`: 6.2 s, bootstrap SE 0.0281,
    percentile interval 0.0754 to 0.1815, against the influence-curve SE 0.0301 and interval
    0.0667 to 0.1845. `bootstrap_support` is `experimental`, and the summary's note says no
    validation study covers it. `estimate(...)` with `n_bootstrap` is not a refit cell under
    `refit_cells()` (it calls neither `refute`, `simulated_confounding`, `benchmark` nor
    `stability`), so it runs in the fast tier; 6 s is inside the 60 s cell rule.
  - `plotting.influence(clustered)`: subtitle "the top 1% of clusters (2 of 200) carry 4.1% of the
    squared influence"; `clustered.diagnostics.influence()` prints `kish` 110.9 of 200 clusters.
  - `clustered.sensitivity.robustness_value()`: rv 0.115, rva 0.072. `clustered.assess()` has no
    attention row; effective sample sizes 0.83 (treated) and 0.88 (control).
  - `teams_effect.planned_fits(method=simple)` prints 10 fits; the repeated fit's count is read at
    implementation.
- The bound on a clustered fit (technical reference `validation-methods.md`, "Standard error of the
  omitted-variable bound" and "Reference distribution"): the point bound and robustness value read
  population moments and are derived as on an unclustered fit; the confidence limits sum the curve
  within clusters, and "the registered study does not measure their coverage". So on the team fit
  `rv` is a bound and `rva` is descriptive.

## Changes (one cleverly-tmle PR)

Notebook `docs/examples/cross-fitting.ipynb`, callback `tests/unit/tutorial_semantics/cross_fitting.py`,
one sentence of `docs/technical-reference/cv-tmle.md`, and one new row of the sensitivity table in
`docs/development/example-notebooks.md`.

### Main path (budget 2,000; target at most about 1,900)

1. **XF-P2 association.** Split the naive comparison out of `data`: `data` keeps the draw, the
   column list (`print(list(frame.columns))`, per "The data step") and `head()`; a new level-two
   landmark "Why a simple comparison misleads" (`association-heading`), a code cell `association`
   with the by-arm means, the unadjusted difference and the population ATE, and
   `association-reading` taking the confounding sentences of today's `data-reading`. `data-reading`
   keeps what one row is. Same printed numbers, so no reading number moves.
2. **XF-U4 defaults** (code comment only, no prose words). In `estimate`, one comment: with no
   learners `CrossFitting()` uses 10 outer folds and a Super Learner with 5 inner folds, which costs
   30 to 120 s per fit (`methods-learners.md` "Two fold layers"); this page passes cheap explicit
   learners.
3. **XF-U3 overlap figure.** In `assessment`, draw `plotting.overlap` for the out-of-fold fit and
   for the in-sample fit (two figures; the printed companions already exist: smallest probability,
   tail share, effective sample sizes). One sentence in `assessment-reading`: the in-sample
   probabilities sit closer to each patient's actual offer, the overfit the reading names. The
   calibration figure is not added: the slope and its SE are printed, and `plots.ipynb` owns the
   figure tour (checks rule: a further output only when it changes the reading).
4. **XF-P5 break-even strength.** In `sensitivity`, compute and print the weight-side strength at
   which a confounder that explains all of the score's remaining variation erases the estimate:
   a `scipy.optimize.brentq` root of `sensitivity.omitted_confounding(cf_y=1.0, cf_d=x).lower` on
   `[0.01, robustness["rv"]]`. Drop the `UNPRINTED_DECIMALS` entry `"0.23"`; the callback keeps its
   bracketing sign-change check and adds that the printed root lies in it.
5. **XF-P4 study numbers.** `team-clusters-reading`: replace "contained the truth 84% of the time,
   against 95%" with a sentence that the linked clustered study measured the shortfall of the
   independent-patients interval with teams of 10, without copying its numbers. Drop "0.84125 and
   0.9475" from the dropdown (keep its point that teams of 15 differ from 10). Drop the matching
   `UNPRINTED_DECIMALS` rows; keep the `_assert_unprinted_sources` assertions for the cells that
   still have quoted numbers, and remove those that no longer back a quote.
6. **XF-P1 one draw.** `interpret` says once that the page shows one simulated draw, and that the
   registered studies, not this draw, show how the method behaves (wording adapted from
   `point-treatment-tmle.ipynb` `interpret`).
7. **XF-P3 refutation placement.** Keep "Try to break the result" under "Go deeper" (allowed by
   "The page outline" and the 2026-11-25 budget decision; moving it costs about 220 words and new
   checks add more). Move it to be the first lesson after the "Go deeper" heading, so it follows
   the conclusion directly, ahead of "How we know the method works". `interpret` gets no new
   refutation sentence: the refutation readings are descriptive (no verdict covers the boosted
   fit), so they add nothing to the conclusion.

### Go deeper

8. **XF-U1 placebo.** `fold-check` runs `tests=("placebo", "random_common_cause", "subset")` at
   `n_replicates=5`. One sentence of reading (the shuffled offer should leave about zero effect).
   Drop the sentence that sends the reader to `point-treatment-tmle.ipynb` for the shuffled offer;
   keep the one that names that page for the known-effect score. `check_refits`: the placebo test,
   descriptive, five values, mean near zero relative to the original. Measure the refit total
   (must stay under 5 minutes; today about 75 s for `fold-check` and 28 s for `team-plasmode`).
9. **XF-S2, XF-P4 method evidence.** Rewrite `method-evidence` as the table "How we know the method
   works" asks: one row per fit (out-of-fold boosted fit; in-sample fit; team fits; repeated
   splits; team bootstrap; team robustness value; refutation checks), each with its study page
   link and whether that study uses this page's law, or "no study" for the bootstrap (labelled
   experimental by `cleverly`) and the team bound's limit. Add the few-cluster floor study for the
   team-count rule. Gap sentences name what is really uncovered: boosted learners, 3,000 rows,
   teams of 15. One sentence on the page's own simulations (`reviews/notebook-review/probes/`
   scripts check readings, they do not validate the method). Link the technical entry. No study
   numbers in the cell. The study-law facts are checked against each study page at
   implementation.
10. **EC-24, EC-27, EC-23 team uncertainty.** New lesson after the plasmode lesson,
    "### Does a handful of teams carry the team interval?" with:
    - `team-influence`: `plotting.influence(clustered)` and its printed companion (the share the
      top 1% of teams carry, and the `kish` count of the influence report).
    - `team-bootstrap`: the team fit refitted with
      `Inference(n_bootstrap=200, bootstrap_resampling="cluster")`, printing the influence-curve and
      bootstrap SEs and intervals and the bootstrap support label, and `plotting.bootstrap(...)`.
      Reading: the two standard errors agree closely in this sample; `cleverly` marks the bootstrap
      interval experimental because no study covers it; the bootstrap redraws whole teams, so it
      keeps teammates together.
    The bootstrap fit reuses `simple` with `replace(simple, inference=...)` and the same seeds, so
    its point estimate equals `clustered`'s (callback asserts equality).
11. **Clustered-fit sensitivity row.** New lesson "### What if a confounder is missing from the team
    data?" with `team-sensitivity`: `clustered.sensitivity.robustness_value()` and the overlap rows
    of `clustered.assess()` (attention rows and effective sample sizes). Reading: rv is a bound as
    for the first fit; the limit at the interval uses team sums and no study measures its coverage,
    so it is descriptive. In `docs/development/example-notebooks.md` "Sensitivity analysis for each
    kind of fit", add a row "a point-treatment fit with declared clusters (`cluster=`)":
    `robustness_value()` on the clustered fit; read the point value as a bound, and the
    confidence-limit value as descriptive (cluster-summed curve, no coverage study), linking the
    validation-methods section. The point-treatment row's other analyses apply unchanged.
12. **XF-U4 planned fits.** In `repeated-folds`, build the method first and print
    `effect.planned_fits(method=...)` before fitting, with the comment that `diagnostics.planned_refits`
    does the same for `refute`. One clause in the reading.
13. **XF-U6 variations.** `where-next`: one sentence linking `cv-tmle.md#variations` for the
    fold-evaluated and fold-targeted shapes.
14. **XF-U5** is item 10.

### Elsewhere

15. **XF-S3.** Widen `docs/technical-reference/cv-tmle.md:34-35` to say the tutorial also covers
    shared teams, repeated splits and the team checks. The link texts in `point-treatment-tmle`,
    `collaborative-tmle` and `randomized-pilot` belong to those notebooks' owners (X118 parts a, b, e;
    "Own one notebook" allows only link retargets after a heading rename). Left to those parts and
    noted in `progress.md`.

## Callback

`tests/unit/tutorial_semantics/cross_fitting.py`:

- `REFIT_CELLS` unchanged (`fold-check`, `team-plasmode`) unless the derivation says otherwise
  (`team-bootstrap` binds no refit name; verify with the test).
- New relations: association numbers unchanged; the break-even root brackets; the team bootstrap's
  point equals `clustered`'s, its SE within 25% of the influence-curve SE, its label
  `experimental`; the influence figure title and the top-share printed text; `kish` below 200;
  team rv between 0.10 and 0.13 and `rva < rv`; no attention row on the team fit; placebo in
  `check_refits`.
- `UNPRINTED_DECIMALS`: drop `0.23`, `0.9475`, `0.84125`, and `94.5` if no reading still quotes it
  (the plasmode reading quotes 94.5% from its own print, which the narration test reads directly);
  prune the matching study assertions only where no quote remains.
- `NARRATION_SOURCES` updated if a moved reading quotes a cell outside its new section (the
  refutation move keeps its cell with it).

## Checks

`ruff format`/`ruff check` on the notebook; commit, then `scripts/execute_notebook.py` from the clean
checkout; `--check`; `pytest tests/unit/test_documentation_runtime.py -k cross-fitting` (fast) and
`-m slow`; `test_the_derived_refit_cells_are_the_reviewed_ones` by name; link test `-k cross-fitting`
and the cv-tmle page; `python -m tests.prose` on changed files and `--update`; `nox -s docs`;
`python -m tests.docs_impact --worktree --body-file <body>`; reader review of the main path only if
the edits amount to a rewrite (they do not: targeted edits). Line-feed check.

## Out of scope

No library change. A finding that turns out to need code goes to X124 or X123 per the row scope.

## Remediation of the plan review (`plan-d-review.md`)

- D-R1: draw only the out-of-fold overlap figure. The in-sample overfit stays carried by the printed
  effective sample sizes, as today; the new sentence reads the out-of-fold figure only.
- D-R2: move the `## Go deeper` heading out of `method-evidence` into its own markdown cell
  (`go-deeper`) above "Try to break the result".
- D-R3: `DERIVED_DECIMALS["plasmode-reading: 94.5"] = ("team-plasmode", "0.9450", "percent")`, drop
  `94.5` from `UNPRINTED_DECIMALS`, and prune the four registered-study coverage assertions once no
  reading quotes them.
- D-R4: the team `rva` (and the table row) is descriptive because the theorem behind the limit
  assumes independent rows and neither a proof nor a study covers the team-summed limit
  (`validation-methods.md` "Standard error of the omitted-variable bound", the paragraph on the
  cluster sum). Cite that paragraph, not "Reference distribution".
- D-R5: add the XF-S3 link-text item to the part (a) and (b) lines of `scope.md`, and point part (e)
  at its own ECT-S3; note it in `progress.md`.
- D-R6: no shuffled-offer refit on the team fit. The team lesson is about the interval; the placebo
  on the first fit already shows the estimator's null behaviour, and a team placebo would add a
  refit cell without changing the conclusion (checks rule). Nothing refuses it, so the page does
  not mention it; the decision is recorded here.
- D-R7: the method-evidence table gets a section column; a row for the first fit's robustness value
  (the omitted-variable coverage study, if one covers the point fit, otherwise the nearest one,
  checked at implementation); a bootstrap row naming `full-refit-bootstrap-and-derived-contrasts`
  as the nearest study and what differs; the placebo row naming refuter-calibration cell T3 and
  what differs.
- D-R8: new team cells bind fresh names and never read `label`, `value`, `columns`, `test` or
  `reading` before binding; `assessment` imports `plotting`. Verified by
  `test_the_derived_refit_cells_are_the_reviewed_ones`.
- D-R9: `rho=1.0` in the root. D-R10: the comment says the fold counts come from `CrossFitting()`
  and the Super Learner from omitting the learners in `ModelSpec()`.
- Placebo probe (2026-11-26): adding `placebo` moves the RNG of the other two tests, so their
  readings are rewritten from the new stored output. Placebo mean -0.0038 against 0.1573,
  descriptive; refute total 43 s.
