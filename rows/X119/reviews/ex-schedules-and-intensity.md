# Docs review: `docs/examples/schedules-and-intensity.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (package version 0.2.8). Read-only review: no
docs, code or PR changed.

**How this was checked.** I installed the package at d30703e and ran the 14 non-refit code cells in
order, then diffed each printed output against the stored one. I read the callback
(`tests/unit/tutorial_semantics/schedules_and_intensity.py`), the sweep probe log, the two study
pages the notebook cites, and the code behind each API call. I probed what the page does not use by
calling the APIs on the page's own fits (fits take under 2 s). I did **not** execute the two refit
cells (`refutation`, `sensitivity`) or the slow-tier callback; I checked their signatures only. Tags:
**[verified]** I ran it or read the line cited; **[guess]** an inference I did not confirm.

Kinds: **STALE** a claim, output or name that no longer matches code or sources. **MISSING-USE** a
shipped method, plot or check that this page's scenario calls for and the page does not use.
**MISSING-PAGE** a section, sentence or link that `docs/development/example-notebooks.md` or the
writing guide requires and the page lacks. Sizes: S under half a day, M about a day, L more.

## Counts

| kind | count |
| --- | --- |
| STALE | 3 |
| MISSING-USE | 9 |
| MISSING-PAGE | 5 |

## Methods the notebook uses

Point-treatment `TMLEMethod` (in sample, `CrossFitting(enabled=False)`, `Targeting(q_bounds=(0,1))`):
`IncrementalEffect` of three odds changes on a three-level treatment (T35 support rows) and
`ModifiedTreatmentPolicyEffect` of capped `Shift`s in a `JointPolicy` on two continuous doses with
`ratio="classifier"` (T33.classifier). Also `CausalStudy`, `PointTreatment`, `StudyProtocol` and
`navigation_protocol`, `identify`, `summary`, `assess().report("support"/"nuisance_models")`,
`diagnostics.support()`, `result.contrast`, `refute` (`placebo`, `random_common_cause`, `subset`),
`sensitivity.simulated_confounding` with `ConfounderStrengthGrid` (tilt: `arm_pair`; doses: per-dose
strengths).

## What checked out [verified]

- All 14 non-refit cells reproduce their stored outputs on d30703e. The one difference is the printed
  version line (`cleverly 0.2.4` stored, 0.2.8 now).
- Arithmetic of the odds change (20% to 33%; odds 0.4 to 0.8) and the weight range 0.5 to 2 follow
  from the tilt definition. `Incremental({"high": 2.0})` means the odds of `high` against every other
  level times 2 (`docs/user-guide/estimands.md:560`), as the page says.
- The page's 89 to 91% coverage with a constant outcome model matches the `single_robustness` cells
  of `categorical-incremental.md` (0.8940 at n = 8,000, 0.9070 at n = 16,000). The study's
  `n` = 8,000 and "four kinds of patient" match `tests/canonical/categorical_incremental/manifest.json`.
- The vector table row matches the study: the T33.classifier row rests on
  `point_vector_classifier__correctly_specified` (flag plus one dose, n = 2,000, classifier on the
  true log ratio), `_support_rows.py:1785-1800`.
- Sensitivity comments: a swap of the top 10% by hidden value touches about 6.8% of rows (share of
  `high` and `low` is 68%); the dose strengths 0.1 h and 1 min are about a tenth of the generator's
  conditional spreads (1.0 h and 10 min, `datasets/schedules.py`).
- `refute`'s default `n_replicates` is 20, matching the "20 refits" in the reading; `random_state`
  is a real keyword; `ConfounderStrengthGrid` accepts the per-component form.
- The callback's sweep numbers match `reviews/notebook-review/probes/schedules-and-intensity/sweep.log`
  (log read, probe not rerun).

## Findings

### STALE

**SI-01 · STALE · cell `setup` and the execution stamp · S**
Evidence: stamp records `cleverly_version` 0.2.4, commit d91a8c51, `cleverly_worktree_clean: false`;
the repo is at 0.2.8. The stored output prints `cleverly 0.2.4`. I found no numeric drift (see
above), so only the stamp and that one line are stale. 21 of the 22 notebooks carry a dirty-tree
stamp, with versions 0.2.3 to 0.2.6 [verified].
Fix: re-execute once, as the last step of whatever change lands on this page, with
`scripts/execute_notebook.py`. Group it with one "re-stamp the examples" item rather than a row per
notebook. Two pending changes could move this page's numbers, so re-run after them [guess]: Fix-3
PR 3 (interval construction) and Fix-9 (MTP tail weighting; this page uses the classifier route, so
I expect no movement there).

**SI-02 · STALE · cell `sensitivity-reading` · S**
Evidence: the page says the bound is unavailable because "an odds change is defined by the team's
current chances, which a missing confounder would also change, and dose raises have no bound yet".
The code's refusals say something different. Tilt: the bound covers a linear functional of the outcome
regression alone, and the treatment mechanism is part of the incremental estimand, not a nuisance
(`CapabilityError` from `tilt_result.sensitivity.omitted_confounding`). Doses: "a policy on a
continuous dose reads a fitted conditional density, and the bound has no derived Riesz representer or
nu^2 guarantee for it; declare dose_atoms that hold every observed and shifted dose. X82 in
docs/roadmap.md tracks this". The roadmap names the missing theory (`docs/roadmap.md:1643`, "a shift
on a continuous dose: a representer for a fitted dose density, and a guarantee that nu^2 is
positive") [verified by calling both].
Fix: reword both reasons from the refusal text, say the dose bound waits on theory, and link the
technical reference or roadmap row so `tests.prose` finds a source for the claim. Optional, one
clause: the E-value and the marginal-sensitivity bounds also refuse both fits (capability rows read
`does not apply` and `not available`).

**SI-03 · STALE (naming) · other pages · S**
Evidence: `docs/api/datasets.md:20` and `docs/technical-reference/point-treatment-tmle.md:2880`,
`:2965` call it the "schedules and service doses example". The notebook title and
`docs/examples/index.md:33,190` say "More contacts and more service time" [verified].
Fix: one name in every link text. Technical-reference pages are statistician-facing, so this is a
link-text change only.

### MISSING-USE

**SI-04 · MISSING-USE · whole page, no figure · M**
The page draws nothing (`plots.ipynb` is the only example with figures; Eric's 11-14 priority is
plots in the examples). Calls I ran on the page's fits [verified]: `plotting.forest` (both fits),
`plotting.influence` and `plotting.calibration` (both), `plotting.overlap(tilt_result)` (three
panels, one per schedule), and `plotting.curve`. `plotting.weights` refuses (longitudinal only),
`balance` refuses (no arms under an incremental target), and `overlap` and `balance` refuse the dose
fit (a vector with a dose has no arms).
Fix: add a forest of the five estimates, the three-schedule overlap figure beside the weights check,
and the curve of SI-05. Every figure needs printed values beside it (spec). Keep the callback's
`REFIT_CELLS` unchanged: plots are not refit cells.

**SI-05 · MISSING-USE · tilt estimate and "At a glance" · S to M**
The page quotes "the true 0.17 gap between every patient on the high schedule and every patient on
the low one" but never estimates it. Two things I ran [verified]:
- `ATE(reference="low")` with the same method gives `ate[high vs low]` 0.1765 (truth 0.1739) and
  `ate[medium vs low]` 0.0697, both labelled `experimental` (nearest row T08 differs on outcome).
- A grid of odds multipliers for `high` (0.5, 1.5, 2, 3, 4) fits in 0.3 s and every row reads
  `supported`: -0.0178, +0.0120, +0.0209, +0.0334, +0.0418; `plotting.curve` draws it.
Fix: under Go deeper, fit the all-high against all-low contrast beside the tilts (an honest
overlap lesson: it needs every patient to have a chance of `high`, the tilt does not), and show the
multiplier curve so the owner sees "double" is one point on a line. The guide says compare only
methods that estimate the same quantity; say that the two answer different questions.

**SI-06 · MISSING-USE · cells `estimate`, `dose-estimate` · S**
Only contrasts are reported. `IncrementalMean` gives the average score under each odds change (0.5572
current, 0.5718, 0.5781; `supported`) and `ModifiedTreatmentPolicy(plans)` gives the success share
under each plan (0.4447, 0.4730, 0.4735, 0.5194; `supported`) [verified]. The generators' truths
already hold `ey_ipsi[...]` and `ey_policy[...]` keys.
Fix: print the levels beside the changes (for the manager: "success rises from about 44% to about
52%"). Cheap and the reading needs no new theory.

**SI-07 · MISSING-USE · cells `assessment`, `dose-support` · S**
`assess().summary()` reports `Checks run: 3`, including "equations solved: passed" (the correction
step solved all 4 estimating equations, worst ratio 8.4e-05 on the tilt fit) and a "Not run" table
that gives the reason for each skipped check (weights cap, omitted-variable bound, E-value). The page
prints neither and reads only `attention`. `diagnostics.score_equations()` runs on both fits
[verified].
Fix: print the combined summary once for the tilt fit (guide R12) and say in a sentence which lines
matter, or print `score_equations()` for both and read it in one sentence.

**SI-08 · MISSING-USE · cell `estimate-reading` · M**
The page tells readers to refit with `CrossFitting(n_folds=5)` and a flexible learner and compare,
and shows no such fit. I ran one: early-stopped `HistGradientBoostingRegressor(max_depth=3,
learning_rate=0.05, max_iter=150)` for the outcome, logistic treatment learner, five folds. It takes
1.3 s and gives 0.0148 and 0.0211 (in sample 0.0146 and 0.0209), `supported` under row
`T35.cross_fitted`. The cross-fitted dose fit (same method with `CrossFitting(n_folds=5)`) fits in
0.4 s but reads `experimental`: no T33 row covers it [verified]. The spec bars a bare
`HistGradientBoostingClassifier` below 10,000 rows, so keep the treatment model logistic or use a
regularized booster.
Fix: add the cross-fitted refit as the "flexible learners agree" check the reading already promises,
and say the dose version is `experimental`. Update the callback and re-stamp (SI-01).

**SI-09 · MISSING-USE · section `refutation` · M**
The page runs only the three stability checks. For the tilt fit, `plasmode` is available: it draws a
treatment from the frozen fitted model and an outcome from a declared process with an exact truth.
`refute_refusal(...)` returns `None` with `simulated_outcome=BoundedAdjustmentOutcome()` and
`diagnostics.planned_refits` counts at most 41 learner fits at R = 20; `simulated_outcome` itself
redirects to `plasmode` for an incremental tilt, and `dummy_outcome` refuses unless the process has no
effect. For the dose fit every generated-outcome test refuses (a vector treatment has no arms)
[verified]. The roadmap lists the incremental and modified-policy truths as shipped (E3, part E of
X82).
Fix: add `plasmode` at a small R for the tilt fit (a level-1 reading; the level-2 bands need R = 400,
run once as a review probe outside the notebook), and say once, inside the reading, that the dose fit
has no generated-outcome check. Whether this changes the conclusion is a judgment call [guess]; the
spec only adds such a check when it does.

**SI-10 · MISSING-USE · cell `sensitivity` · S**
The guide says to read a treatment-only surface through its induced treatment association, because a
cell whose association stays near zero measures mislabeled treatments, not confounding. The cell
prints only the movement in standard errors. Each cell holds `induced_treatment_association`
(`sensitivity/simulated_confounding.py:334-337`) [verified in the docs of the result class]. I did
not run the refit, so I do not know the values.
Fix: print the association of the strongest cell beside the movement and read it in one sentence. A
wider grid (for example 0, 0.05, 0.1, 0.2) shows whether the movement grows steadily [guess; it adds
refits, so check the refit-cell budget of 5 minutes].

**SI-11 · MISSING-USE (optional) · "who gains" · M**
The scenario says the team gives more to higher-risk patients, so the owner will ask who the nudge
helps most. `PointTreatment(strata=("risk_band",))` (the band must also be in `adjustment`) gives
stratum effects. On a median split of `discharge_risk` [verified]: high doubled 0.0217 (higher risk)
against 0.0201 (lower); medium and high doubled 0.0113 against 0.0179. In sample it reads
`experimental`; cross-fitted it reads `supported` (`T35.strata`).
Fix: optional section after the main estimate, cross-fitted. No stratum truth exists in the
generator [guess: confirm `contact_schedules_truth` has no stratum key], so the section would
need a truth helper or would compare only with the overall truth.

**SI-12 · MISSING-USE (optional) · cell `dose-support-reading` · S**
The reading advises "try smaller raises or tighter limits" if the effective sample size is low. A
data-tuned limit also runs on this vector fit: `Shift(0.5, cap=DoseQuantile(0.95), target="population")`
on both doses gives +0.0673 (interval 0.0555 to 0.0791), `experimental` [verified].
Fix: one sentence naming `DoseQuantile` as the data-driven alternative, with the `experimental` label,
and a link to the monthly-prices example, which shows tuned and declared limits. No new cell needed.

### MISSING-PAGE (spec requirements)

**SI-13 · MISSING-PAGE · main-path length · S to M**
`scripts/render_for_reader_review.py` reports 2,618 main-path words against the gated 2,000. Its
`BUDGETS` raise the limit to 2,600 for four notebooks only, and this one is over even that. The same
report lists one table under three rows (`method-evidence`, which the spec itself prescribes) and 30
sentences over 30 words (advisory) [verified: the script printed `FAIL: main-path words`].
Fix: cut about 620 words from the main path (the two simple-comparison readings and the
"What we can and can't conclude" paragraph repeat caveats), or ask the orchestrator to add this
two-analysis page to `BUDGETS` with a reason: that file is shared infrastructure. Any added figure or
fit (SI-04 to SI-08) makes the budget harder, so decide the budget first.

**SI-14 · MISSING-PAGE · cell `method-evidence` · S**
The spec asks for (a) a link to the technical entry's "Validation issues special to this method"
section (`point-treatment-tmle.md:3039`); the cell links the two method sections only. (b) One gap
sentence per part no registered study covers. The cell names the classifier input; it does not name
two continuous doses at a point treatment (the study's point laws hold a flag plus one dose, and its
two-dose law is the longitudinal ordered one, `vector-modified-treatment-policies.md:37-39`), the
polynomial outcome learner, n = 3,000 against 2,000, or the in-sample fit. (c) The first dropdown
says "the validation study" without naming it; name `categorical-incremental` (cells
`mechanism_correct__n_8000` and `__n_16000`).
Fix: add the link and three gap clauses. Whether `supported` should reach a two-dose point fit is a
question for the method owners [guess]: the T33 row keys on `treatment=("vector",)` only.

**SI-15 · MISSING-PAGE · cells `identify-reading`, `dose-identify-reading` · S**
The spec says to mark each condition "the data can check this" or "this needs judgment". The tilt page
marks conditions 1 to 3. The dose page marks none of its own: "positivity for the assigned dose" is
partly checkable (the weights check that follows reads it), and the last two conditions are checked by
reading the rule, which the text says in passing.
Fix: add the marks in the one sentence each list already gets.

**SI-16 · MISSING-PAGE · cell `estimate-reading` · S**
The printed summary ends with Notes the reading never mentions: note 1 says the interval is widened
on the side where a skewed outcome makes misses likely, so it need not be centred on the estimate;
note 2 says the simultaneous bands are `experimental`, while the reading points the reader to the
bands. The dose summary is never printed, so its notes (interval built from log-odds intervals;
warning that models were fitted and evaluated on the same rows) are not read either [verified by
printing both summaries].
Fix: one sentence naming the two lines that matter (guide R12), and state the label of the bands where
they are mentioned.

**SI-17 · MISSING-PAGE · `docs/user-guide/estimands.md` · S**
The incremental section (line 547) and the `JointPolicy` row (line 515) link no worked example; the
page links only `treatment-rules` and `sequential-pricing`. The technical reference does link this
notebook (`point-treatment-tmle.md:2880`, `:2965`) [verified].
Fix: one link in each place. This belongs with the user-guide review.

## Observations for code owners (not doc findings)

**O1 [guess].** `result.diagnostics.truncation_curve()` on the dose fit is advertised as `available,
re-estimates`, but every bound from 0.001 to 0.2 returns the fitted estimate (change 0.0000) and
`truncated_fraction` is NaN. The weight cap `g(W)` has nothing to cap on a classifier-ratio vector
fit. Either the capability row should read `does not apply` or the sweep should act on the ratio.
Repro: build the dose fit of the notebook, call `dose_result.diagnostics.truncation_curve().to_frame()`.
The notebook rightly does not use it; adding it from the capability list would print a flat curve.

## Suggested roadmap groups

| group | findings | size |
| --- | --- | --- |
| A. Figures and absolute levels | SI-04, SI-05, SI-06 | M |
| B. Checks and their readings | SI-07, SI-09, SI-10, SI-16 | M |
| C. Fit options the page recommends | SI-08, SI-11, SI-12 | M |
| D. Spec compliance | SI-13, SI-14, SI-15 | S to M |
| E. Housekeeping across pages | SI-01 (grouped re-stamp), SI-02, SI-03, SI-17 | S |

Decide SI-13 (the word budget) before A and C, because each of them adds main-path words. Do A to D
in one notebook change and one re-stamp.
