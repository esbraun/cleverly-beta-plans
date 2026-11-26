# X119 part (d) plan: `schedules-and-intensity`

Thread "Review schedules and intensity notebook". Branch `claude/project-thread-drdaxe` in both repos.
Base: cleverly-tmle main `86e18339`. One docs PR (notebook, its callback, a probe, two link texts).
No study: the change adds no method or result-determining code.

## Re-check of the review (`reviews/ex-schedules-and-intensity.md`) on `86e18339`

X108 already re-executed the page on 0.2.8 (clean tree), moved method evidence, refutation and
sensitivity under "Go deeper", and trimmed the main path to **1,973 of 2,000** words
(`scripts/render_for_reader_review.py` PASS). Every number the review quotes still reproduces
(probes under the scratch dir, all fits under 2 s).

| id | state on main | plan |
| --- | --- | --- |
| SI-01 stamp | fixed by X108 (0.2.8, clean) | re-execute once at the end anyway, since cells change |
| SI-02 refusal reasons | still wrong in `sensitivity-reading` | reword from the two `CapabilityError`s (tilt: the tilt reads the treatment mechanism, which is part of the estimand, and the bound covers a functional of the outcome regression alone; dose: a continuous-dose shift reads a fitted density, for which no representer or nu^2 guarantee is derived, so the dose bound waits on theory). Link `validation-methods.md#sensitivity-to-untestable-assumptions` as the owner page |
| SI-03 link text | still "schedules and service doses example" in `docs/api/datasets.md:20`, `point-treatment-tmle.md:3052, 3137` | change the three link texts to "more contacts and more service time example" |
| SI-04 no figure | still none | three figures, all under Go deeper, each with its values printed in the same cell: forest of the levels (SI-06), forest of the odds-multiplier grid (SI-05), `plotting.overlap(tilt_result)` (SI-05). `overlap` refuses the dose fit, so no dose overlap figure |
| SI-05 0.17 gap never fitted | text no longer quotes 0.17 (X108 trim); `data-reading` still contrasts the tilt with "the gap between all-high and all-low" | new lesson: `ATE(reference="low")` (0.1765 vs truth 0.1739, `experimental`) beside a grid of multipliers on `high` (0.5 to 4, all `supported`), and the overlap figure as the reason the all-high contrast needs a chance of `high` for everyone while the tilt does not. Say the two estimate different quantities. `plotting.curve` cannot order a categorical family (`_curves.py:2075` returns None for a mapping delta) and falls back to a forest with a misleading subtitle, so call `plotting.forest(..., subtitle=False)` directly and report the curve gap (below) |
| SI-06 levels | still contrasts only | in the same new lesson pair: `IncrementalMean` (0.5572, 0.5718, 0.5781) and `ModifiedTreatmentPolicy(plans)` (0.4447 to 0.5194), each beside its truth, and a forest of the four success levels |
| SI-07 equations solved | not printed | `assessment` prints one line: `score_equations()` pass and rounded worst ratio for the tilt fit (spec: pass/fail plus rounded ratio, never a raw residual). One clause in `assessment-reading` |
| SI-08 promised refit not shown | still promised in the `estimate` bullet | Go deeper lesson: five-fold cross-fitted refit with an early-stopped `HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=150)` outcome learner and the logistic treatment learner (0.0148 and 0.0211, `supported` under `T35.cross_fitted`), plus the cross-fitted dose refit (`experimental`, no T33 row). Bullet points to the lesson |
| SI-09 plasmode | not run | add `plasmode` with `BoundedAdjustmentOutcome()` to the tilt `refute` call at the default R=20 (1.3 s, L1, descriptive). It tests the page's claim that a right treatment model carries a too-simple outcome model: the plasmode freezes the fitted treatment model as truth. Run R=400 once as a committed probe (`reviews/notebook-review/probes/schedules-and-intensity/plasmode.py` + log) and quote its band reading. Say in the reading that the dose fit has no generated-outcome test (a vector treatment has no arms) |
| SI-10 induced association | not printed | print the strongest cell's `induced_treatment_association` (tilt 0.005; doses 0.09, 0.08) and read it: the tilt swap is symmetric in the tail, so it measures mislabeled schedules, not confounding (spec rule). The surface is the only sensitivity output that reads these fits, so it qualifies |
| SI-11 strata | optional | **not done**: a third analysis on a two-analysis page, and the generator has no stratum truth to check a reading against. Recorded here |
| SI-12 tuned limit | not named | one clause in `dose-support-reading`: a limit tuned from the data, `DoseQuantile`, linking `api/interventions.md`. The "monthly-prices" example the review names does not exist and no notebook fits `DoseQuantile`, so no notebook link and no new cell |
| SI-13 budget | PASS 1,973/2,000 | every new lesson goes after "Go deeper"; main-path additions (SI-07, SI-12, SI-15, bullet) are paid for by trims in `title`, `interpret` and readings. Target <= 1,990 |
| SI-14 method evidence | link to "Validation issues special to this method" missing; gaps partly named | add the link (`point-treatment-tmle.md` heading, check the anchor) and gap clauses: two continuous doses at a point treatment (study holds a flag plus one dose), the polynomial outcome learner, n = 3,000 against 2,000, in-sample fits. Do not name study cells (spec: no cell names in the notebook) |
| SI-15 condition marks | dose list unmarked | mark positivity "the data can check this in part" (the weights check reads it) and the last two "no data needed: read the rule" |
| SI-16 notes | estimate-reading already names note [1] and no longer points at the bands | no change for the tilt. The dose summary is not printed, so its notes are not on the page; nothing to read |
| SI-17 estimands links | fixed (estimands.md:667, 713 link the page) | none |
| O1 truncation curve | fixed: the dose fit now refuses with a reason | none |

## Go deeper order after the change

1. How we know the method works (`method-evidence`, SI-14)
2. Average score and success under each plan (`levels`, SI-06, forest)
3. Bigger nudges, and everyone on the high schedule (`odds-grid`, `all-high`, SI-05, two figures)
4. Flexible learners with cross-fitting (`cross-fit`, SI-08)
5. Try to break both results (`refutation`, + plasmode, SI-09)
6. What if the records are wrong? (`sensitivity`, SI-02, SI-10)

New code cells are not refit cells except inside the existing `refutation` cell; fast-tier cells
stay well under 60 s (the added fits total under 5 s). The refit cells stay under the 5-minute budget.

## Callback (`tests/unit/tutorial_semantics/schedules_and_intensity.py`)

Assert each new seeded relation the readings narrate: levels cover truths and read `supported`;
grid rows `supported` and increasing in the multiplier; ATE `experimental`, covers truth, much larger
than the tilt; cross-fitted tilt `supported` on `T35.cross_fitted`, within one SE of the in-sample
estimate; cross-fitted dose `experimental`; score check passed; plasmode test present, `descriptive`,
and the R=400 probe numbers asserted against the committed log (UNPRINTED_DECIMALS with the source);
induced association near zero for the tilt cell. Update `check_refits` for four tilt tests. Remove
the stale "about an eighth of the true 0.17 gap" comment or keep the assertion only if a reading
still says it.

## Checks before the PR

`ruff format`/`ruff check` on the notebook, `scripts/execute_notebook.py`, `--check`,
`render_for_reader_review.py` (PASS), targeted `pytest tests/unit/test_documentation_runtime.py -k
schedules` (fast and `-m slow`), the link, narration and prose tests, `python -m tests.prose` and
`--update` with judged findings, `nox -s docs`, `python -m tests.docs_impact --worktree --body-file`.

## Reported elsewhere (code, not this PR)

- `plotting.curve` does not order a categorical incremental family whose policies multiply the same
  single level (`_curves.py:2075`): it falls back to a forest titled "No single parameter orders
  these policies". X123-type gap; tell the coordinator.

## Plan review (Opus, 2026-11-26): implement after fixes; remediation

- SI-09 blocker: dropped. `plasmode` defaults to 400 draws and fails the bias band (0.123 SD, CI
  [0.025, 0.221]) with SE ratio and coverage inside; its frozen treatment model is right by
  construction, so it cannot test this page's treatment model, and the page's 400-draw sweep on the
  true law is stronger evidence. One sentence in `refutation-reading` names it and links
  `point-treatment-tmle.ipynb`. The bias on a correct-mechanism plasmode goes to the coordinator as a
  possible code question.
- SI-08: the refit swaps the treatment learner (what the tilt leans on) for
  `HistGradientBoostingClassifier(max_depth=2, learning_rate=0.05, max_iter=200, early_stopping=True)`,
  five folds, outcome learner linear; read its calibration. Cell goes in `HARDWARE_SENSITIVE_CELLS`.
  The dose cross-fit gets one clause.
- SI-10: both readings rest on "the hidden variable never reaches the outcome"; tilt association near
  its null level (mislabeled schedules), doses mis-recorded doses.
- SI-07: print pass and "worst ratio below 0.001", not the raw ratio.
- SI-05: overlap reading names the in-sample logistic model and what it cannot see; it shows the
  condition holds for that model.
- SI-14: add the "page's own simulations" sentence.
- SI-03: the reviewer saw this branch's working-tree edit; the edit stays.
