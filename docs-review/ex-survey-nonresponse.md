# Docs review: `docs/examples/survey-nonresponse.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (0.2.8). The notebook is 44 cells, last
stamped at 0.2.6 (commit 5366deb, 2026-11-18, `cleverly_worktree_clean: false`).
Kinds: STALE, MISSING-USE, MISSING-PAGE. Sizes: S (one cell or paragraph), M (a section plus its
callback), L (a new page). "Guess" marks a claim I did not verify against code or output.

## What I did

- Read `CLAUDE.md`, `writing-for-readers.md`, `example-notebooks.md` and the technical-reference
  index, then every cell and stored output, the callback
  `tests/unit/tutorial_semantics/survey_nonresponse.py`, and both probe logs
  (`reviews/notebook-review/probes/sn-bounded`, `sn-refute`).
- Ran in a fresh venv at main: `pytest tests/unit/test_documentation_runtime.py -k survey-nonresponse`
  (6 passed, so every non-refit cell reproduces its stored output and every narrated decimal
  matches) and `tests/unit/test_documentation_links.py -k survey-nonresponse` (2 passed).
- Did not run the three refit cells (`bound`, `refutation`, `generated-outcomes`). Main's `ci` run
  45255038253 (a5d13ce, #747) concluded success; I did not read its slow-tier job.
- Ran cheap probes of other tools on the notebook's own fit (cells up to `assessment`, same
  learners): plots, `covariate_balance`, `positivity_report`, `marginal_bounds`, `contour`, and
  three other methods with linear learners. Results are cited per finding.

## Methods and tools the notebook uses

`make_missing_outcome_bounded` / `missing_outcome_bounded_dgp`, `navigation_protocol` +
`StudyProtocol` (`replace`), `CausalStudy`, `PointTreatment(missingness=)`, `identify(ATE)`,
`TMLEMethod` (stacked arm-indexed missing-outcome CV-TMLE, 5 folds, `q_bounds=(0, 1)`, HGB outcome,
logistic treatment and response learners), `assess()` with `support`, `nuisance_models`,
`score_equations`, `missingness`, `tipping_gamma`; `missingness_tilt` (+ `MissingnessTilt.plot()`);
`sensitivity.robustness_value`, `benchmark`, `omitted_confounding`, `evalue`; `refute` with
`placebo`, `subset`, `random_common_cause`, then `dummy_outcome`, `simulated_outcome`, `plasmode`
with `BoundedAdjustmentOutcome`. One figure in total.

## Verified accurate (no finding)

Every API call in a non-refit cell runs (the fast tier executes them). The static signatures of
the refit cells match: `refute(..., n_replicates=10, dummy_outcome=/simulated_outcome=)`,
`BoundedAdjustmentOutcome(effect, adjustment_scale)`, `benchmark(covariates=)`,
`omitted_confounding(benchmark=|cf_y=,cf_d=)`. Claims checked against code or study pages:
the 10-draw floor of generated-outcome checks (`validation/refute.py:213`); the caps 0.009532 and
0.01 (callback asserts `support.bounds`, `nuisance_bound`); the three-arrow-absence claims of the
graph (callback witnesses each arrow on the law); the stacked-study description ("ten folds, tree
models, three-level characteristic", `method-evidence/stacked-arm-indexed-missing-outcome-cvtmle.md`);
"the bound and E-value studies cover binary outcomes" (`ovb-limit-coverage.md` O1 `response` cell is
binary, in sample; `rv["limit_sentence"]` says the outcome family differs); the F12 anchor exists
(`docs/roadmap.md:2034`); the Details numbers from the 500-draw sweep (callback recomputes them from
`sweep.csv`: 478, 0, 480, 0.00043, 0.00023, 358). The "tipping cf_d 0.17 is about half
discharge_risk's 0.361 and over five times age's 0.032" ratio checks (0.47 and 5.3).

## Findings

### STALE

**SN-S1 · STALE · cell `refutation-reading`, last paragraph · S**
Claim: "`cleverly` refuses the simulation unless the response depends on the characteristics alone
(declared with `observation_reads=`)". Only a cell that moves the treatment is refused. Outcome-axis
cells run with no declaration: `validation-methods.md:1622` and `:2246` ("Outcome-axis cells run"),
`src/cleverly/sensitivity/_simulated_confounding_request.py:169-178` (the refusal text says "keep
every treatment strength at zero for outcome-axis cells"), and `user-guide/results-assessment.md:1326`.
The callback's refusal witness uses a grid that moves the treatment (`treatment=(0.0, 0.1)`), so no
test pins the over-broad sentence. Fix: say that a grid that flips offers is refused (the response
reads the offer) and that a grid that moves only the score runs but cannot represent a factor that
also drives the offer; keep the F12 link.

**SN-S2 · STALE · cells `method-evidence`, `sensitivity-reading` · S**
The "How we know the method works" paragraph links studies for the stacked fit, the refutation
verdicts, the bound and the E-value, but not the targeted missingness tilt study
(`method-evidence/missingness-tilt.md`), which backs the intervals on the curve the page draws. The
sensitivity reading says "No simulation study yet checks these intervals for this kind of fit"; that
is true for this fit but reads as if none exists. The user guide words it correctly
(`results-assessment.md:931-936`: backed for a binary outcome, two arms, at least 1,000 rows,
correctly specified logistic nuisances; descriptive for every other fit, "a continuous outcome
included"). Fix: link the study from both places and state the gap in those terms (continuous
bounded outcome, boosted outcome model, cross-fitted). `python -m tests.prose` also flags an
unlinked "no study" claim.

**SN-S3 · STALE · cells after `interpret` · M**
`example-notebooks.md` (outline rows "Try to break the result", "What if a confounder is missing?";
the checks rule, "Every other tutorial runs the refutation checks and the sensitivity analysis that
its fit supports ... because its conclusion needs them"; the sensitivity table row "a fit with
missing outcomes" lists `evalue()`) puts the three standard refutation checks and `evalue()` on the
main path, before the conclusion. The notebook puts "Try to break the result" and the E-value under
"Go deeper", after "What we can and can't conclude", so the conclusion never cites them. The
generated-outcome check may stay in Go deeper: the checks rule names "a test on outcomes with a
known effect when outcomes are missing" as an allowed further check. Fix: move `refutation` before
the sensitivity sections, fold the E-value into "What if a confounder is missing?", let `interpret`
cite both, keep `generated-outcomes` and its Details under Go deeper. Moving code cells renumbers
the stamp, so re-execute; update `REFIT_CELLS` order only if the derived set changes.

**SN-S4 · STALE · Details of `generated-outcomes-reading` and `estimate-reading` · S (guess)**
The 400-refit numbers (bias -0.134, interval (-0.232, -0.03598), spread 0.004196, 0.00056) come from
`reviews/notebook-review/probes/sn-refute/summary.log`, whose run header prints `cleverly 0.1.5`.
Fifty-three commits touched `validation/`, `sensitivity/`, `estimators/`, `assessment.py` or the
navigation datasets between the stamp commit and main, and many more since 0.1.5. The callback
(`check_refits`) only searches the log for the literals, so it cannot notice drift. I did not rerun
the probe (about 25 minutes of CPU), so whether the numbers moved is a guess. Fix: rerun
`sn-refute/probe.py` and `sn-bounded/probe.py` on main, refresh the logs and the Details, and record
the version in each log; or drop the version-sensitive digits from the prose.

**SN-S5 · STALE · notebook stamp · S (guess)**
The stamp records `cleverly_version` 0.2.6 and `cleverly_worktree_clean: false`, and the page prints
`cleverly 0.2.6` while the deployed package is 0.2.8. The fast tier passes at main, so the
non-refit outputs hold; the refit outputs are checked only by the slow tier. Fix: fold a
re-execution into whichever finding next edits a code cell (SN-S3, SN-M1, SN-M2); no separate work.

### MISSING-USE

**SN-M1 · MISSING-USE · cell `assessment`, lines "Each respondent's weight ..." · S**
The cell rebuilds the respondents' weights by hand (`bounded_propensity`, `bounded_missingness`,
about ten lines) to print the largest weight (41.2) and the count above 20. The support report
already holds them: `support.group_score_load["mean"]` has `max_load` 41.19, `n_targeted` 3,051 and
`effective` 929.98 (ratio 0.305, top 5% of weight 0.249), and `support.summary()` prints the same
table ("Weight concentration in the estimating equation"). The notebook never says that the weighted
respondents carry the information of about 930 patients, which is the precision cost of the survey
weighting and the number a reader of a nonresponse page needs. Fix: read the report fields, state
the effective count, drop the hand loop (keep the "above 20" count only if the reading needs it),
and update the callback's `respondent_weight` assertions (the nonzero witness against
`clever_covariate_max` can stay).

**SN-M2 · MISSING-USE · whole notebook (one figure) · S each, M together**
Only `MissingnessTilt.plot()` is drawn. These run without error on the notebook's fit (I called
each; I did not inspect the images) and each reads a fitted object the page already prints:
(a) `plotting.forest(full, truth=...)` beside the complete-case fit in "What you get from
respondents only" (the page's lesson is a picture of two intervals against one true value);
(b) `SensitivityContour.plot()` via `sensitivity.contour()` with the three benchmark marks, for the
`cf_y`/`cf_d` narrative in "What if a confounder is missing?"; (c) `plotting.overlap(full)` and
`plotting.calibration(full)` in "Check the fit" (the calibration figure has a missingness-model
panel, `plotting/_diagnostics.py:220`). The guide does not require them (the checks rule limits
further checks to those that change a reading), so treat as judgment. Every figure needs printed
values beside it (`example-notebooks.md`, rule for code cells). `plotting.weights` refuses this fit
(it draws longitudinal weights), which is correct. `plotting.targeting` raised
`AttributeError: 'TMLEResult' object has no attribute 'score'` on this fit when called with the
result; I did not check whether that call is the intended one (guess: a different object feeds it).

**SN-M3 · MISSING-USE · section "What if a confounder is missing?" · S (judgment)**
`full.sensitivity.marginal_bounds()` runs on this fit and is built for missing outcomes
(`sensitivity/marginal.py:67-70`; `validation-methods.md:2705-2708`: the residual terms take
`Delta / P(Delta = 1 | A, W)`). It answers the offer-side question in odds ("how much could a hidden
factor shift each patient's odds of the offer"), which complements `cf_y`/`cf_d`. At gamma 1.5 it
printed [0.1042, 0.1897] and at 2, [0.0744, 0.2186], both descriptive (no study licenses it for this
fit). `example-notebooks.md` assigns it to `point-treatment-tmle`, and the missing-outcome row of the
sensitivity table does not list it, so omit unless the roadmap wants every sensitivity tool shown
once per family.

**SN-M4 · MISSING-USE · cell `estimate` · S (low)**
The fit reports the ATE only. The two counterfactual means (`ey1`, `ey0`) are admitted by the
stacked contract (`point-treatment-tmle.md:386`) and would give the manager the average score with
and without the offer for everyone, and a scale for the page's "0.722 predicted for non-responders
under navigation". I did not run it with `estimands=` here (guess that it needs no other change).

**SN-M5 · MISSING-USE · cell `identify` and its reading · S**
The printed Methods table lists TMLE, adaptive IPTW, C-TMLE and DR-TMLE as methods that fit, and
the reading never says why the page uses only TMLE. I tried the others with cheap linear/logistic
learners: DR-TMLE raises `CapabilityError` when cross-fitted (F21; `cross_fit=False` is the
remedy), C-TMLE raises one for the cross-fitted arm-indexed case (X51), and adaptive IPTW refuses
`q_bounds=` (it fits no outcome model). Do not add an estimator as a reference value
(`example-notebooks.md`, "Comparisons"). Fix: one sentence after the table, linking
`scope-and-refusals.md`, so a reader who tries the others is not surprised. Possible library
mismatch worth a look by the owner: the table says these "fit" while the default cross-fitted
request refuses.

### MISSING-PAGE

**SN-P1 · MISSING-PAGE · a survey with sampling weights or clusters · M**
The page is titled for survey nonresponse but never mentions survey design weights or clustered
sampling. The in-sample fit admits fixed analysis weights (`weights=`) and clusters (`id=`) with
missing outcomes; the stacked fit covers unweighted iid rows, and a stacked weighted or clustered
fit runs with the experimental label (`point-treatment-tmle.md:212-216`, `:354`). A "Go deeper" cell,
or a short subsection of "The data", could show `weights=`/`id=` on an in-sample fit and say what
the label means. This needs a decision on whether the page may show an experimental result; the
`weights=` in-sample row may be supported (check `_support_rows.py` rows `C06.missing_outcome`,
`C10.missing_outcome`; I did not).

**SN-P2 · MISSING-PAGE · a declared missing treatment · M**
No tutorial fits a missing treatment record (`treatment_missingness=`, composite TMLE or DR-TMLE),
and the family table in `example-notebooks.md` has no row for it. The only reader-level text is
`user-guide/data-design.md:190-240` (with one snippet) and the technical entry
(`point-treatment-tmle.md:245-272`). Natural home: a Go-deeper section on this page ("what if the
offer record is also missing for some patients"), or a separate tutorial. Evidence exists
(`observational-missing-data-dr-tmle.md`; the composite rows in the validation grid). In sample
only; the ATT, ATC and population-intervention targets are refused.

**SN-P3 · MISSING-PAGE · cell `where-next` · S**
`example-notebooks.md` (outline row "Where to go next") asks for the next tutorial and the related
reference entries. The cell links one tutorial and the examples index, and the notebook never links
the user guide. Add the reference entry for this fit
(`technical-reference/point-treatment-tmle.md`, section "Missing outcomes and controlled direct
effects"), the refusal list (`scope-and-refusals.md`, "Missing-outcome arm-indexed contract"),
`user-guide/data-design.md` (declaring the missingness role) and `user-guide/results-assessment.md`
(the tilt and the bounds). Link files, not anchors (rule R14).

## Not recommended (checked, left out on purpose)

- `simulated_confounding()` on outcome-axis cells: it runs here, but with the treatment strength at
  zero it cannot represent confounding with the offer, and the guide admits a further simulated
  surface only when it is the one sensitivity output that reads the fit (`example-notebooks.md`,
  "Which checks a page runs"). Only the SN-S1 wording needs to change.
- `negative_control_outcome`: the data hold no pre-offer score; the notebook says so, and the callback
  witnesses the refusal.
- `rr` and `or`: the outcome is continuous.

## Outside this notebook (unverified pointers)

- `docs/examples/plots.ipynb:290` says a fit with an estimated treatment model or a missingness
  model has no valid standard error and is experimental. This notebook's stacked fit has a studied
  contract with intervals. I did not check the plots fit's configuration; whoever reviews `plots`
  should compare the sentence with `point-treatment-tmle.md#stacked-cv-tmle-for-arm-indexed-targets`.
- The callback `survey_nonresponse.py` still labels its comments "Step 3", "Step 6", "Step 10"
  (leftovers from the pre-rewrite page). Pure comment style; fix with SN-S3.

## Counts

STALE 5 (S1 S, S2 S, S3 M, S4 S, S5 S), MISSING-USE 5 (M1 S, M2 S to M, M3 S, M4 S, M5 S),
MISSING-PAGE 3 (P1 M, P2 M, P3 S). Likely to matter most: SN-S1, SN-S2, SN-S3, SN-M1, SN-P3.
