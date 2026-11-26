# X118 part (f): `survey-nonresponse` notebook

Review: `reviews/ex-survey-nonresponse.md` (13 findings, at cleverly-tmle `d30703e`). Re-checked
against cleverly-tmle main `3f6dea23` (0.2.8) on 2026-11-26. One cleverly-tmle PR, docs and
callback only; no code change, no registered study.

Current state: 44 cells, stamp 0.2.8, worktree clean, main path 1,970 of 2,000 words
(`scripts/render_for_reader_review.py`). Every change below must leave the main path at or under
2,000; trims are listed in step 9.

## Findings and decisions

| id | re-check at `3f6dea23` | decision |
| --- | --- | --- |
| SN-S1 | holds. `_simulated_confounding_request.py:166-180` refuses only a cell that moves the treatment without `observation_reads=`; `validation-methods.md:1690`, `:2321` say outcome-axis cells run. Here the offer drives answering, so declaring `observation_reads=` (covariates only) would be false | rewrite the sentence in `refutation-reading` (step 5) |
| SN-S2 | holds. `method-evidence/missingness-tilt.md` exists: stacked CV-TMLE (10 folds), in-sample and weighted scenarios, binary outcome MAR, correctly specified GLMs, n = 1,000; targets `ey1`, `ey0`, `ate`, `att`, `rr` at gamma -1, 1, 2 | link it from `sensitivity-reading` and `method-evidence`, and state the gap in those terms (step 4, step 6) |
| SN-S3 | partly superseded. The current outline (`example-notebooks.md:116-117, 129-135`) lets "Try to break the result" open Go deeper as a lesson, and lets the confounder analysis move there when `interpret` says what it found. The refutation layout already conforms (`interpret` cites it). The E-value is the one named sensitivity output under Go deeper that `interpret` does not mention | keep the layout. Add one clause to `interpret` that reports the E-value reading (step 7), with a `NARRATION_SOURCES` entry if it quotes 2.80. Moving the E-value and refutation onto the main path would cost about 400 words over a page at 1,970 of 2,000; the guide allows the cheaper conforming layout, and the omitted-variable bound, the stronger check, stays on the main path |
| SN-S4 | holds: `sn-refute/summary.log` was run at 0.1.5; `sn-bounded/summary.log` records no version, and its sweep predates the skew-widened interval (X108), so the 478 / 480 coverage counts may move | rerun both probes on this branch (started 2026-11-26 09:40Z, 4 cores, ~1-2 h). `sn-bounded/probe.py` gains one line that writes `cleverly <version>` into its log. Refresh every quoted number and the callback's literals from the new logs. Probes are review scripts, not registered studies, so no declaration or design review |
| SN-S5 | stamp is now 0.2.8, clean | re-execute once after all edits (step 10) |
| SN-M1 | holds. `support.group_score_load["mean"]`: `max_load` 41.19, `n_targeted` 3,051, `effective` 929.98, `top_5pct` 0.249; `support.summary()` prints them under "Weight concentration in the estimating equation". The summary's own note [2] says the effective count "is not the estimator's sample size, its precision or a test of overlap", so the review's "precision cost" wording is wrong | replace the hand-built weight loop in `assessment` with the report fields: print the largest weight and the effective count (930 of 3,051). Reading: the weights are uneven, the 3,051 respondents count like about 930 equally weighted ones; this describes concentration, not the interval's width. Drop the "above 20" count. Update the callback (step 8) |
| SN-M2 | (a) `plotting.forest(full, complete_case, truth=...)` runs; (b) `SensitivityContour.plot(benchmarks=...)` runs; (c) overlap and calibration figures would repeat printed numbers | add (a) in `failure-mode` (the page's lesson is two intervals against one truth; `show()` already prints the values beside it) and (b) in `bound` (the printed benchmark rows are its companion). Skip (c): the printed minimum chances and slopes already carry the reading, and the checks rule admits nothing new there |
| SN-M3 | `marginal_bounds` runs, descriptive; the guide assigns it to `point-treatment-tmle`, and the missing-outcome row of the sensitivity table does not list it | omit |
| SN-M4 | the fit reports only the requested `ate`; arm means need a second estimand and refit | omit: it adds main-path words and a refit, and no reading needs it (the tilt reading already gives the 0.722 scale) |
| SN-M5 | holds: the Methods table lists four methods that "fit"; DR-TMLE and C-TMLE refuse the cross-fitted request, adaptive IPTW refuses `q_bounds=`. The table's note says it lists methods that fit some configuration, which is true (in-sample fits run), so no X124 message defect | one sentence in `identify-reading`: the page uses TMLE; the other listed methods run with other settings, and [the refusal list](scope-and-refusals.md) gives each limit (file link) |
| SN-P1 | the simulated survey goes to every discharged patient, so there is no sampling design; inventing design weights would change the population and need a new truth | out of this part: a sampled-survey analysis is a new tutorial. Note it in `progress.md` for the row owner (X122 candidates) |
| SN-P2 | a missing treatment record is a different data situation with its own estimands and refusals | out of this part, same note |
| SN-P3 | holds | extend `where-next` with file links: `technical-reference/point-treatment-tmle.md` (missing outcomes), `technical-reference/scope-and-refusals.md`, `user-guide/data-design.md`, `user-guide/sensitivity.md` (the tilt). After Go deeper, so no budget cost |
| callback "Step" comments | hold | rename to section names (step 8) |
| `plots.ipynb:290` pointer | outside this notebook | leave to part (h) |

## Steps

1. Branch `claude/project-thread-yqapvk` from main (done). Probe reruns running (SN-S4).
2. `failure-mode`: after the `show(...)` lines, draw
   `plotting.forest(complete_case, full, labels=[...], truth=truth["ate"])`, both against the
   population ATE. One clause in `failure-reading` points at the figure.
3. `assessment`: replace the loop with
   `concentration = support.group_score_load["mean"]` and print `max_load` (1 dp) and `effective`
   (0 dp) of `n_targeted`. Keep `chance_of_option`-free code. Rewrite the weight sentences of
   `assessment-reading` per SN-M1.
4. `sensitivity-reading`: replace "No simulation study yet checks these intervals for this kind of
   fit" with: a [simulation study](../technical-reference/method-evidence/missingness-tilt.md)
   checks these intervals for a binary outcome with correctly specified logistic models; it does
   not cover this page's continuous score or boosted outcome model, so the figure and summary call
   them descriptive.
5. `refutation-reading`: rewrite the `simulated_confounding` sentence per SN-S1 in at most two
   sentences, keeping the F12 link.
6. `method-evidence`: add the tilt study link with its gap (continuous score, boosted outcome
   model) in the same paragraph style.
7. `interpret`: add the E-value finding in one clause (2.80, not a bound), and replace nothing
   else; keep the refutation sentence.
8. Callback `tests/unit/tutorial_semantics/survey_nonresponse.py`: replace the
   `respondent_weight` assertions with ones on `support.group_score_load["mean"]` (largest load
   equals the clever-covariate maximum witness already used; effective < n_targeted; the printed
   values match); add the forest and contour figure checks the module's existing figure helper
   uses (`figure_title`); add `NARRATION_SOURCES` for the `interpret` E-value literal; refresh
   probe literals from the new logs; rename "Step N" comments; keep `REFIT_CELLS` unless the
   derived set changes (the contour sits in the `bound` refit cell already).
9. Word budget: measure after steps 2-7. Trims if needed, in this order: the second paragraph of
   `assessment-reading` (cap advice duplicated by the guide), the "prior_utilization" sentence of
   `bound-reading`, the redundant "The last line means..." sentence. No claim dropped without a
   Details or link home.
10. `ruff format`/`ruff check` on the notebook, re-execute with `scripts/execute_notebook.py`,
    fix readings to the new numbers, run `pytest tests/unit/test_documentation_runtime.py -k
    survey-nonresponse`, the refit-cell test by name, the slow refit test for the stem, the link
    test, `python -m tests.prose` (judge, `--update`, ledger reasons), `nox -s docs`,
    `python -m tests.docs_impact --worktree --body-file <body>`.
11. Implementation review (Opus medium) on the branch, remediate, PR, admin merge on green CI,
    tell the coordinator, dated lines in `rows/X118/progress.md` via a plans PR.

## Risks

- The probe reruns may move coverage counts or the 400-refit readings enough to change a reading
  (for example, `simulated_outcome` bias back inside its band). The readings follow the new logs;
  if a count falls below the guide's sweep rule (an interval called sampling variation needs
  near-nominal coverage), the reading names the shortfall.
- The refit cells must stay under 5 minutes total; the contour adds a grid of bound evaluations
  without refits (cheap), measured at re-execution.

## Plan review (2026-11-26) and remediation

Verdict: implement after fixes. Applied:

1. SN-M1: `group_score_load["mean"]` is the most concentrated score column (here `h0`, the
   usual-support arm), not all respondents: 1,531 navigation respondents have zero load in it, so
   1,520 respondents carry it, Kish count 930 (`sensitivity/positivity.py:261-285`). The cell
   prints `n_targeted - zero_load` beside `effective`, and the reading says "in the usual-support
   equation, the more uneven of the two, its 1,520 respondents count like about 930 equally
   weighted ones; this describes unevenness, not the interval's width". The summary note [2]
   ("930.0 effective rows of 3,051") divides by the other arm's structural zeros: reported to the
   coordinator for X124, not changed here.
2. Callback: recompute the respondent weight maximum in the callback and assert `max_load` equals
   it; keep the `clever_covariate_max > 1.5x` witness; assert `equation == "h0"` and
   `zero_load == 1531`; drop the `heavy` assertion.
3. SN-S2 gap: the tilt study also leaves out a tilt of one arm only (`arm_gamma`), gamma above 2,
   and five folds. `sensitivity-reading` names the continuous score, the boosted outcome model and
   the one-arm tilt; `method-evidence` adds five folds and gamma above 2.
4. Budget: the trims of step 9 are mandatory. The SN-M5 sentence stays near 25 words and the
   E-value clause near 20; the cap-advice claim keeps a home if cut.
5. `interpret` clause says the E-value is approximate and descriptive;
   `NARRATION_SOURCES["interpret"] = {"2.80": "evalue"}`.
6. SN-S1 wording: "refuses to flip recorded offers unless you declare that answering depends on
   the characteristics alone (`observation_reads=`), which is false here because the offer changes
   who answers. Left to move only the score, it runs, but then it cannot mimic a factor that also
   drives the offer." F12 link kept.
7. Wall time "6 to 9.4 minutes" leaves the Details (load-dependent); probe counts and 400-refit
   values come from the new logs.
8. Figures: `figure_title` asserts for `comparison_fig` and `confounding_fig`; the forest clause
   says the cross marks the all-patient effect, not the respondents' own target.
