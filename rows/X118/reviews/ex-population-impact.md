# Docs review: `docs/examples/population-impact.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` `d30703e` (package version 0.2.8). Nothing in the code or the
docs was edited, and no PR was opened.

Kinds: **STALE** (a call or claim that no longer matches the code), **MISSING-USE** (a shipped method, option,
plot, check, assessment, refutation or sensitivity tool the scenario calls for and the page does not use),
**MISSING-PAGE** (something `docs/development/example-notebooks.md` or `writing-for-readers.md` requires, or a
page that no tutorial provides). Sizes: S (a cell or a sentence), M (a new cell plus callback and prose), L (a new
notebook or a design decision).

Counts: **STALE 4, MISSING-USE 8, MISSING-PAGE 6. Total 18.**

## How this was checked

- Read `CLAUDE.md`, `writing-for-readers.md`, `technical-reference/index.md`, `example-notebooks.md`, the notebook,
  its callback `tests/unit/tutorial_semantics/population_impact.py`, the four study pages it links, the technical
  entry sections on PAR, PAF, missing outcomes and controlled direct effects, and the validation-methods sections on
  the omitted-variable bound, the E-value, the tilt and the simulated-confounder surface.
- Installed `cleverly` 0.2.8 from `origin/main` and ran the thirteen non-refit code cells (`setup` to `evalue`) with the
  notebook's own code. **Every stored output reproduces exactly**, except the version line (0.2.4 stored, 0.2.8
  now). No warnings were raised.
- Fast tier passes: `pytest tests/unit/test_documentation_runtime.py -k population-impact` gives 6 passed, and the
  link test for the notebook gives 2 passed. `python -m tests.prose --path` reports only the advisory
  long-sentence list.
- The two refit cells (`sensitivity`, `refutation`) were **not run as written** (and the slow tier was not run). I read their calls
  against the signatures and the callback. The exploration calls below ran on the notebook's own fitted objects
  with its own learners and seeds, at a small `R` (4 to 10), and they are marked with the numbers they gave. Anything
  not run is marked **guess**.

### Methods the page uses

`CausalStudy`, `PointTreatment(missingness="responded")`, `navigation_protocol()` (`StudyProtocol`),
`study.identify`, `PopulationAttributableRisk` and `PopulationAttributableFraction` (references 0 and 1),
`NaturalCourseMean`, `ATE(reference=0)`, `RiskRatio`, `OddsRatio`, `CounterfactualMean(treatment=1)`,
`ControlledDirectEffect(intermediate=1.0, contrast=ATE)` with `PointTreatment(intermediate=...)`, `TMLEMethod`
(`ModelSpec` with outcome, treatment, missingness and intermediate learners; `CrossFitting(n_folds=10)` and
`CrossFitting(enabled=False)`; `Runtime`), `assess()` (reads `attention`, and the `support`, `nuisance_models` and
`score_equations` reports), `missingness_tilt` and `tipping_gamma`, `sensitivity.benchmark` and
`omitted_confounding` (on the rate if everyone is offered, not on the PAR), `validation.refute` (`placebo`, `subset`,
`random_common_cause`, on the ATE fit), and `sensitivity.evalue` (on the risk-ratio fit). No figure.

### Claims checked and found accurate

At-a-glance numbers and every estimate against its stored output; the 967 missing outcomes; the caps (0.0095 and
0.01, pinned by the callback); the ATE split `0.0872 + 0.0956 = 0.1828` and the identity in the dropdown (the callback
pins the sum to 5e-5); the tilt table, the tipping gamma 1.912 and the "never erases the gain" claim for the offered
arm alone (the callback pins `offered_only is None`); the benchmark strengths; the refutation expectations (the
callback recomputes the 0.0126 reference); the E-value (2.09 and 1.89); the claim that a cross-fitted controlled
direct effect with missing outcomes refuses (probe: `CapabilityError`, "X53 in docs/roadmap.md tracks this", and
`roadmap.md` X53 part (d) names it); the refusal of a treatment-moving `simulated_confounding` cell and its F12 anchor;
the four method-evidence rows (ten folds for the first three, in sample for the controlled direct effect, one
three-level covariate in `tests/discrete_law_cde.py`); `supported` on every estimate (rows `T26.binary` and `T30`, pinned
by the callback); the dependence of the visit and response on the offer in the graph (the callback checks each
arrow of the generator); links and anchors (link test passes). Cells run in about 17 s, so the additions below fit
the 5-minute refit budget with room to spare (see the timings in each finding).

## Findings

### STALE

**EPI-S1. The refutation runs on the ATE fit, and the page says `cleverly` can only run it on a comparison of two
options. It runs on the gain.** Cells `refutation-heading`, `refutation`, `refutation-reading`.
The page says "They run on the ATE fit, because `cleverly` runs them on a comparison of the two options". The code
builds a point target for `par` and `paf` (`src/cleverly/validation/refute.py`: the `par`/`paf` branch of the point-target builder near `:3063`, and
`_POINT_TARGET_KINDS` near `:3110`), and `refute_refusal` returns `None` for them. Only `NaturalCourseMean` refuses the placebo (no null
value, `refute.py` near `:1738-1750`; `docs/user-guide/results-assessment.md:651-653` says `random_common_cause` and `subset` keep
their descriptive readings for it).
Probe on the page's fits: `refute(gain_fit, estimand="par", tests=("placebo","subset","random_common_cause"),
n_replicates=4)` ran in 1.3 s and gave placebo -0.0016 (SD 0.0137), subset SD 0.0063 against the reference 0.0072,
random common cause -0.0953 against -0.0956, all `descriptive`. `refute` also runs on `estimand="paf"`, on the risk-ratio
fit (`rr`) and on the controlled-direct-effect fit.
The page therefore refutes a number it calls the wrong one (the ATE) and does not refute the headline.
Fix: run the three tests on `gain_fit` with `estimand="par"`, reword the heading text, and keep the ATE only if a
sentence needs it. In the callback, `check_refits` reads `ate_fit` and pins 0.0126 (`population_impact.py:278-291`);
point both at the PAR fit and recompute the printed reference. Size S.

**EPI-S2. "`cleverly` refuses the hidden-confounder simulation" is true only for cells that move the offer.**
Cell `refutation-reading`, last paragraph. The capability table of the gain, ATE, risk-ratio and direct-effect fits
reads `simulated_confounding: available, refits the models`. Probe: with `treatment=(0.0,)` and `outcome=(0.0, 0.5)`
the call runs on the page's ATE fit and on the PAR fit (PAR estimate -0.096 to -0.019, 0.2 s). A cell with a nonzero
treatment strength raises `CapabilityError` naming F12 (`_simulated_confounding_request.py:170-190`); the callback
pins that. The page is right not to declare `observation_reads=` (its response reads the offer, so the declaration
would be false), but "refuses the simulation" overstates it.
Fix: say "refuses every cell that moves the offer, because the offer changes who answers (F12)". No new cell is needed.
Size S.

**EPI-S3. The printed version and the execution stamp are 0.2.4; main is 0.2.8.** Cell `setup` prints `cleverly 0.2.4`.
The stamp records commit `d91a8c51` and `cleverly_worktree_clean: false`; the file was last touched by `cde7e00`
("WIP"). No test gates that half of the stamp, and the thirteen cheap cells reproduce on 0.2.8, so no number has moved.
Fix: re-execute with `scripts/execute_notebook.py` when any other finding lands, so the stamp names a clean tree and
the current version. Do not open a row for this alone. Watch item: the roadmap says Fix-3 changes small-sample
intervals. The ATE and the direct effect already use `mover` on main, the natural-course mean `range_logit`, and the
PAR `identity` (probe of `interval_scale`). A later change to the PAR, PAF or natural-course interval would move the
stored numbers and the narrated decimals. Size S.

**EPI-S4. "A pass or fail only when a simulation study backs the check" is too narrow.** Cell `refutation-reading`.
`docs/user-guide/results-assessment.md:656-657` says a test prints `passed` or `failed` "only where a simulation study or
an exact reference backs it". The page copies the shorter wording of the library-words table in
`writing-for-readers.md`. For the three tests the page runs the conclusion is right (all `descriptive`, and no row
covers a missing-outcome fit). Fix: "a simulation study or an exact reference", here and in the library-words row.
Size S.

### MISSING-USE

**EPI-U1. The robustness value is not computed, and the page finds the tipping strength by hand.** Cells
`sensitivity`, `sensitivity-reading`. `example-notebooks.md:266` asks for `robustness_value()` on a point-treatment fit,
and `:245` asks the page to read it as a floor. The cell bisects for the weight-side strength at `cf_y = 1` instead.
`robustness_value(result, estimand, *, null_hypothesis=...)` takes the null (`omitted_variable.py:3606`). Probe:
`everyone_fit.sensitivity.robustness_value(estimand="ey1", null_hypothesis=today)` gives
`rv = 0.121` and `rva = 0.093` (descriptive: no registry row covers a cross-fitted fit). Left-out variables weaker than 0.121 on both
sides cannot move the rate if everyone is offered down to today's rate. The recorded covariates sit at 0.041
(`cf_y`) and 0.047 (`cf_d`), so the floor is a plain statement of how much stronger a hidden factor must be, and it is
consistent with the 0.016 tipping strength at `cf_y = 1` (one strong side can do it alone).
`everyone_fit.sensitivity.contour(estimand="ey1")` also runs, and `plotting.confounding` needs `null=today` for a level
(probe: the call without it raises a clear `CapabilityError`; **with `null=` not run**).
Fix: print `rv` and `rva` beside the three benchmark rows, read the floor in one sentence, keep the bisection as the
one-sided case, and add one contour figure with its values. Update `check_refits` (the tipping assertions stay).
Size S for the number, M with the figure.

**EPI-U2. The direct effect has no sensitivity analysis, though the page lists the assumption that needs one.** Cells
`direct-heading`, `direct-reading`, `interpret`. The page says the effect needs "no unrecorded factor drives both the
visit and the outcome" and then checks nothing. On `direct_fit` the capability table reads `available` for
`omitted_confounding`, `robustness_value`, `benchmark`, `contour`, `evalue` and `simulated_confounding`. Probe:
`evalue()` gives a risk ratio of 1.185, E-value 1.40 and limit 1.25 (the report states the four per-arm strengths and the
conditions; `validation-methods.md:2520-2548` derives the per-arm product, and the confidence-limit rule `cde` has no
registry row, `:2586`, so it prints descriptive). `robustness_value()` gives 0.118 and 0.075.
`simulated_confounding(grid=ConfounderStrengthGrid(treatment=(0.0,), outcome=(0.0, 0.5), intermediate=(0.0, 0.2)))`
runs (0.1 s; estimate 0.115, 0.156 at intermediate strength 0.2, 0.057 at outcome strength 0.5). A cell that moves the
offer is refused for a direct effect (`validation-methods.md:2248`, F15). The registry's `ovb_limit` row for the
`intermediate` rule (`_SG_OVB_CELLS` cell `O2` and `_sg_rows` in `src/cleverly/validation/_interpretation.py`) licenses limits only for in-sample TMLE with saturated logistic
nuisances at n of at least 2,000, so this page's fit prints numbers without a verdict.
Fix: one cell and a reading after `direct-reading`: the E-value of the direct risk ratio, `robustness_value()`, and,
if the page keeps the surface, the intermediate-axis row with its limit (F15) named once. Add the call to the callback
(`check_refits`) and name the refused cell once. Size M.
Note: `example-notebooks.md` has no row for a controlled direct effect in its sensitivity table, which is why
no page runs these. See the notes below.

**EPI-U3. The truncation curve is not run, and the page makes a claim about extreme weights that it could measure.**
Cells `assessment-heading`, `assessment-reading`. The reading says the direct-effect fit is "thinner" (smallest joint
chance 0.0045) and that a few respondents "carry large weights, which widens its interval". That claim is not measured.
`diagnostics.truncation_curve()` is `available` on every fit of the page and runs (0.1 s). On the direct fit the estimate
is 0.1153 at the fitted bound 0.0095, 0.1160 at 0.10 (0.3% of units capped) and 0.1189 at 0.20 (6.6% capped), with the
standard error 0.0289 to 0.0281. On the gain, -0.0956 moves to -0.0983 at 0.20. So the answer barely depends on the cap
across 0.001 to 0.2, which is the number the reading needs, and which lets it drop "widens its interval" or show
it. `truncation_curve().plot()` runs on both. Fix: one cell printing the curve at four bounds for the gain and the
direct effect, with the figure, and two sentences in `assessment-reading`. Size S to M.

**EPI-U4. No figure anywhere, though four natural ones run on the page's fits.** `plotting.overlap(gain_fit)`,
`covariate_balance(gain_fit)` with `.plot()`, `plotting.forest({"gain": gain_fit, "achieved": achieved_fit})`, and
`missingness_tilt(...).plot()` all run (probe). Sibling pages draw them (`point-treatment-tmle` and
`collaborative-tmle` draw `overlap`; `plots.ipynb` draws balance, forest and the tilt curve). Here:
`assessment` prints the overlap numbers as text (smallest chance 0.025, none at the caps) and the
`association` cell prints raw covariate means by offer (discharge risk 0.302 against -0.233). The weighted balance of the
gain fit is the direct answer to that table: the absolute standardized difference of discharge risk is 0.573 before
weighting and 0.017 after (age 0.243 to 0.015, prior utilization 0.231 to 0.005). The sign of the printed frame
differs between the ATE fit (offered minus not offered) and the gain fit (reversed), so **check the sign convention
when writing the reading**. Every figure needs its printed values beside it (`example-notebooks.md:218`; `test_every_published_figure_has_a_non_image_companion`).
Fix: add the overlap figure to `assessment`, the balance table and figure after `association` or in `assessment`, and the
tilt curve figure in `tilt`. Add the plotting import to `setup` and PRELUDES if a doc fence needs it. Size M.

**EPI-U5. The identity behind the page's lesson is never fitted: no ATT or ATC.** Cells `failure-mode`,
`failure-reading` (the dropdown). The gain is `P(A=0)` times the ATC and what current practice achieves is `P(A=1)` times
the ATT. The cell prints the true ATT and ATC only. Probe with the page's own method: `ATT(reference=0)` gives
0.1999 (0.1565, 0.2432) against the true 0.1957, and `ATC(reference=0)` 0.1698 (0.1316, 0.2081) against 0.1412. The
products are 0.0873 and 0.0956, equal to the PAR fits (0.0872 and 0.0956) to three digits. Both fits are labelled
**experimental** on this configuration (cross-fitted, missing outcomes): X53 part (b) tracks the ATT and ATC on the
arm-indexed stacked fit. `example-notebooks.md:333` records that no tutorial fits `ATC`.
Fix: two fits and one printed line each in `failure-mode`, a sentence that the label is `experimental` and why, and the
two products beside the PAR values. Alternatively wait for X53 (b). Judgement call (**guess**: the page already
carries a long failure-mode section, so a table of four rows is the right size). Size M.

**EPI-U6. The controlled direct effect is fitted at one visit level, and the page says another level "could give
another answer".** Cells `direct-effect`, `direct-reading`. Probe: `ControlledDirectEffect(intermediate=0.0, contrast=ATE(reference=0))`
gives 0.1400 (0.0722, 0.2064) against the true 0.1142 (`truth["cde_ate[visit=0]"]`; the label is `supported`, and
the study covers both levels, `controlled-direct-effect-tmle.md`). At level one the page's 0.1153 (true 0.1160). The truth dict also holds `cde_rr` at both
levels, and `RiskRatio` and `OddsRatio` contrasts are supported (probe: the CDE risk ratio at level one is 1.185
(1.086, 1.292)). Fix: fit level zero beside level one in `direct-effect`, print both with their truths, and replace
"could give another answer" with the two numbers. Add the second fit to `check` (the in-sample method is already
built). Size S.

**EPI-U7. The generated-outcome checks run on this binary fit and are not run.** Cells `refutation-reading`,
`where-next`. `example-notebooks.md:283` lists `dummy_outcome`, `simulated_outcome` and `plasmode` at a small `R`. The page
sends the reader to `survey-nonresponse.ipynb`, whose outcome is a continuous score. With a Gaussian process the call
is refused for this fit (`implementation_gap`: "declare the process of the fit's family ... Bernoulli for a binary one").
With `BernoulliAdjustmentOutcome` it runs: `refute(gain_fit, estimand="par", tests=("dummy_outcome",
"simulated_outcome","plasmode"), dummy_outcome=BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0),
simulated_outcome=BernoulliAdjustmentOutcome(effect=0.4), n_replicates=10)` took 3.8 s and gave rung L1, `descriptive`:
dummy -0.0037, simulated -0.0477 against the declared -0.0453, plasmode -0.0438 against -0.0453. `plasmode` refuses the
direct-effect fit with missing outcomes (`implementation_gap`, "each frozen observation model reads (W, A) alone"), so run
it on the gain fit only. The minimum is 10 refits and the calibrated minimum 400 (`CapabilityError`), so the cell reads
at L1 and the 400-refit version is a review probe outside the notebook (`example-notebooks.md:283`).
Fix: a short "Go deeper" cell on the gain fit and one sentence naming what it can and cannot show, keeping the link to
`survey-nonresponse.ipynb` for the continuous score. Size M.

**EPI-U8. The tilt reports a tipping point for the point estimate only.** Cells `tilt`, `tilt-reading`. The tilt frame
carries `std_err`, `ci_lower` and `ci_upper` for every gamma, and `tipping_gamma(..., use_ci=True)` exists
(`missingness.py:1216`). Probe: `gain_fit.sensitivity.tipping_gamma("par", arm_gamma=direction, use_ci=True)` gives 1.375
(odds factor 3.96, against 1.912 and 6.77 for the point estimate), in 7.9 s; the summary warns that no study licenses the
interval off gamma 0 for a cross-fitted `par`. The page's "odds factor of 6.77" is the point-estimate tip, so the interval
tip is the safer number to quote in `interpret`. Fix: one more line in `tilt` and one sentence of reading, with the label
that the interval is descriptive. Size S.

### MISSING-PAGE

**EPI-P1. The overlap and model-check reading does not name the fitted models or what they cannot see.** Cell
`assessment-reading`. `example-notebooks.md:242` requires that an overlap or calibration reading "names the fitted model that
it comes from" and says "what that model cannot see". The reading says "the smallest chances are above the caps and the
calibration slopes sit near 1" and nothing more. The identify output does say a clean overlap result "does not prove
overlap" (note [2]), but the reading after the assessment does not. Fix: add one sentence: the chances come from the
page's logistic models, out of fold, so they describe those models and not the population, and a slope near 1 does
not show a model is right. Size S.

**EPI-P2. The score check prints `PASS` only.** Cell `assessment`. `example-notebooks.md:211` asks for pass or fail and the rounded
ratio to its threshold. `assessment.report("score_equations").to_frame()` has `score`, `threshold` and `ratio` columns (the
ratios are 0.0 here, so print them with `round`, and never a raw residual below 1e-8). Fix: add the ratio to the print.
Size S.

**EPI-P3. A library word is printed and never read: the methods table.** Cell `identify` prints `Methods: tmle, adaptive_iptw`
and "10 other methods cannot estimate this question". `example-notebooks.md:222` says every printed library word needs a plain
meaning. The reading ignores the table. Fix: in `identify-reading`, one sentence ("two methods can answer this question;
the page uses the first, the second weights without an outcome model"). Size S.

**EPI-P4. The sources of the page's limits, and the siblings for the checks it does not run, are not linked.**
Cells `direct-heading`, `refutation-reading`, `where-next`. (a) The cross-fit limit of the direct effect says
"`cleverly` does not cross-fit this fit with missing outcomes" without naming X53 part (d), which the refusal quotes
(`roadmap.md` X53). (b) `example-notebooks.md:300` says to name a check that the page does not run in one sentence and
link `point-treatment-tmle.ipynb`; the page does not link it, though it skips the marginal bounds and the full
simulated-confounder surface, and `where-next` does not link `plots.ipynb`. Fix: add the roadmap anchor and the two
links in one sentence each. Size S.

**EPI-P5. No user-guide page links to the example.** `docs/user-guide/estimands.md:37` (the population impact row) and the
PAR and PAF paragraph at `:82-110` document the estimands with a continuous-outcome example and no pointer to the page
that fits them with missing outcomes, cross-fitted, and with a controlled direct effect. The example is linked from
`docs/README.md:25`, `docs/examples/index.md`, `docs/api/datasets.md:68` and `technical-reference/point-treatment-tmle.md:102`
only. Fix: one sentence and link in `estimands.md`. Owned by the user-guide review; listed here so the link is not lost.
Size S.

**EPI-P6. The page never says that its intervals have different forms.** Cells `estimate-reading`, `estimates-reading`,
`failure-reading`. Probe of `interval_scale` on the page's estimates: `ey_obs` `range_logit`, `par` `identity`, `ate` `mover`
(an interval built from the arms' logit intervals), `rr` `log`, direct ATE `mover`. The failure-mode cell puts a `mover`
ATE interval (0.1448 to 0.2199, 0.0380 below and 0.0371 above) beside an `identity` gain interval, and `summary()`
adds a note about the scale only for the one fit the page prints. `technical-reference/inference.md` (section
"Small-sample scale") owns the facts; the writing guide says a reader page borrows them from there. Fix: one plain sentence
in `estimates-reading` ("the rate and ATE intervals are built on a scale that keeps them inside their range, so they
need not be symmetric") and a link. Size S.

## Notes outside this notebook (for the coordinator)

- `example-notebooks.md` (the sensitivity table, `:264-276`) has **no row for a controlled direct effect** (a point fit
  with `intermediate=`), though `evalue()`, `robustness_value()`, `omitted_confounding()` and the intermediate axis of
  `simulated_confounding()` run on it (EPI-U2) and `validation-methods.md:2520-2548` derives the E-value. No page therefore
  shows them. A row is a guide change for the guide owner.
- The table at `example-notebooks.md:330-366` still says "No tutorial fits `ATC`". EPI-U5 would close that gap, and the
  row for "Natural-course mean, PAR, and PAF" would then name the ATT and ATC fits as well.
- The same table has no row for a PAR or PAF refutation or a missing-outcome tilt of a PAR. Both run (EPI-S1, and the tilt
  of the page). A row would tell the next author that these exist.
- The notebook puts "Try to break the result" under "Go deeper", as `survey-nonresponse` and `interventions` do, while
  the outline (`example-notebooks.md:89`) lists it as a main-path landmark and `point-treatment-tmle` follows the outline. I
  did not count this: the siblings and the outline disagree, and the guide owner should pick one.
- `refute`'s `simulated_outcome` annotation omits `BernoulliAdjustmentOutcome` (it works). Code nit, noted by the
  collaborative-tmle review as well.
- Roadmap overlap: X60 part (d) (`intermediate=` beside a natural-course target) would give the gain over current practice
  with every visit guaranteed. The page's own question ("does the offer still help when every patient sees a doctor") is
  answered by the direct effect today, and `PopulationAttributableRisk` on an `intermediate=` design refuses with
  "a design with intermediate= must identify ControlledDirectEffect explicitly" (probe). That is shipped behavior and
  tracked, not a docs finding.

## Considered and not proposed

- **`marginal_bounds(estimand="ate", gamma=...)`** runs with missing outcomes (probe: gamma 1.5 gives [0.030, 0.305]).
  The gain (PAR) is not among its estimands (`ey[0]`, `ey[1]`, `ey1`, `ey0`, `ate`, `att`, `atc`, `rr`, `or`), and the
  ATE is the page's "wrong number", so it adds nothing here. `example-notebooks.md:288-300` also keeps it on
  `point-treatment-tmle`.
- **AdaptiveIPTW beside TMLE.** The identify table lists it, but `example-notebooks.md:129` says not to add an estimator
  only as a reference value.
- **Baseline strata** (`PointTreatment(strata=...)`, PAR within a stratum). The page's remark that the offer helps
  high-risk patients more is true, but a stratified fit is another lesson (the `conditional-effects` page).
- **`result.contrast(...)`.** The page compares estimates from different fits, and says so. The rule applies to two
  estimates of one fit.

## Suggested groups for the roadmap

1. **Population-impact checks on the headline quantity (M):** EPI-S1, EPI-S2, EPI-U1, EPI-U2, EPI-U7, EPI-U8. They share
   the `check_refits` edits and `REFIT_CELLS`. All the added refits ran in 0.1 to 8 s here, so the refit budget holds.
2. **Population-impact figures and weight checks (M):** EPI-U3, EPI-U4, EPI-P1, EPI-P2. EPI-U4 carries the sign
   convention to check.
3. **Population-impact estimands (M):** EPI-U5, EPI-U6. Both extend the failure-mode and direct-effect sections; EPI-U5
   waits on a decision about the `experimental` label (or on X53 part (b)).
4. **Page conformance (S):** EPI-S3, EPI-S4, EPI-P3, EPI-P4, EPI-P6, and EPI-P5 (the user-guide link). Do these in the same
   change as groups 1 to 3 so the notebook is re-executed once.
5. **Guide edits (S, outside the notebook):** a controlled-direct-effect row in the sensitivity table, the exact-reference
   wording of EPI-S4, and the refreshed worked-examples rows.
