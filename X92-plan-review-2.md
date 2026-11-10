# X92 plan review 2 (revision 2)

Reviewer: Opus, medium effort, 2026-11-07. Plan: `X92-plan.md` rev 2. Rev-1 review:
`X92-plan-review.md`. Code: cleverly-tmle main fd2bfb5e. Library sources re-read under the
planning scratchpad (`grf/r-package/grf/R/{plot,rank_average_treatment}.R`,
`py/x/econml/econml/validate/{results,utils}.py`). Section 5.1 judged as a draft (framing and safe
defaults), as asked.

## Verdict: APPROVE WITH CHANGES

Rev 2 fixes all three blockers and most of the majors. The new code references are mostly
right: `RepeatFit.psi` (`estimators/_nuisance.py:942`), `nuisance.propensity` (`:561-568`),
`LongitudinalStageRow.n_followed` (`validation/longitudinal.py:127`), `CTMLESelection.cv_risk`,
`ParameterEstimate.influence_curve` (`inference/influence.py:644`), the MTP and IPSI requests
(`study.py:2307-2320`, `2371-2412`), the repeated-band refusal (`estimators/tmle.py:548-553`), the
`minimal-install` job (`.github/workflows/ci.yml:177-190`, `extra: pandas|polars`, no `plot`), and
the image-cell rule (`tests/unit/test_documentation_runtime.py:530-537`). The sizing rule is now
cited and exists (`AGENT-BRIEF.md:119-125`).

Nothing here is a blocker. Six majors remain. Four are wrong facts about what an object holds
(V13, V19, V1 refutations, and the user-guide notebook's test coverage). One is a drawing rule that
contradicts honesty rule 2 (the V2/V3 step ribbon). One is the 5.1 draft's default band, which no
source supplies. Each fix is a local text change. Fix them in rev 3, which needs no further
review if it changes only what is listed here. PR-5's own amendment and review still stand.

## Rev-1 findings

| # | rev-1 finding | status | note |
| --- | --- | --- | --- |
| 1 | Qini reference | resolved | one convention, G(q) against q·ATE (5.1, V7); reference test and mutation control (6) |
| 2 | ensemble risk | resolved | V15 draws no ensemble line; rule 8; 3.3 row |
| 3 | simulated confounding on partial-R² axes | resolved | split into V14 on its own axes; new gaps in V14 are in N11 |
| 4 | V13 contour kind | partly | rev 2 states the wrong fact; see N2 |
| 5 | data sources | partly | V1 (show_initial dropped), V2, V9, V16, V17 and V18 are resolved. V10 (N8), V4 (N10) and V5 (N9) are partly resolved |
| 6 | V8 intervals | resolved | descriptive in PR-3; intervals only for held-out-score group effects |
| 7 | in-sample curve | resolved | route 2 split; cross-fitted route only with a source (one open question in N3) |
| 8 | quantile term | partly | IF term, estimand and grid rule written; the default band has no source (N3) |
| 9 | ties | resolved | random tie-breaking estimand, cell D |
| 10 | study controls | resolved | cells H, P, U, N, D, S; sizing cited. "Smallest multiple of 400" comes from X11 practice, and X22 uses 200, so cite the plan it comes from or let the design test choose |
| 11 | method checklist | resolved | in 5.1 |
| 12 | figures in the user guide | partly | notebook chosen, but its refit test does not exist (N4) |
| 13 | `<Axes` companions | resolved | |
| 14 | twin test | resolved | |
| 15 | style | partly | resolved except that the three-colour cap now conflicts with "colour follows the entity" (N7) |
| 16 | V6 modifiers | resolved | |
| 17 | E-value plot | resolved | |
| 18 | PR gaps | resolved | `calibration` in PR-3, dependency check in PR-1, `plot()` owners in 4.1 |
| 19 | influence plot | partly | V19 added, but it mixes in a quantity that is not influence (N1) |

## New findings

### N1. MAJOR: V19 draws `group_score_load` as influence, and its variance share is wrong on clustered and repeated fits

Evidence: V19 (`X92-plan.md:114`) reads `ParameterEstimate.influence_curve` "and
`PositivityReport.group_score_load` where present". The second is a different quantity. Its own
docstring says it is the concentration of `abs(w_i * h_ij)` in one score equation, and "is not the
estimator's information, actual influence, or the sample size used for its standard error"
(`sensitivity/positivity.py:259-276`). It holds only `top_1pct`, `top_5pct` and summary scalars,
not a curve. For the IC itself, "share of the estimate's variance carried by the top k% of rows"
(sorted squared per-row values) equals a variance share only for an unclustered, single-draw fit.
The variance divides by `n_clusters` at the cluster unit (`influence.py:650-651`). The covariance
"can differ from `variance` on a fold-evaluated or repeated fit" (`:662-664`), and a repeated fit
reports a median over draws.

Fix: V19 reads `influence_curve` only, and drops `group_score_load`, which stays a printed
diagnostic. Sum the IC within clusters before squaring and rank clusters, labelled "share of
clusters". Label the y axis "Share of the sum of squared influence values". On a repeated or
fold-evaluated fit, say in the note that this is not the reported variance. Refuse, or mark with the
rule-1 note, an estimate whose `inference` is not `"influence_curve"`. Test: an exact check on a
hand IC, plus a mutation control that ranks rows instead of clusters on a clustered fit, which must
fail.

### N2. MAJOR: V13's cells never include sampling error, so the "matching" RV is always the point RV

Evidence: `contour_data` fills every cell with `_edge(draws, ±strength)`, "the median over draws of
`psi + signed_strength * max_bias`" (`sensitivity/omitted_variable.py:2746-2749`, `3504-3514`). It
holds no standard error under either setting of `assume_consistent_mechanism`. The confidence-limit
version is `_limit` (`:2752-2768`), which is private and not on the grid. Rev 2 says the cells
include sampling error except "under `assume_consistent_mechanism=True`", and that V13 marks "point
RV, or RV at level α" (`X92-plan.md:108`). Both are wrong. (Rev-1 finding 4 cited the docstring and
did not catch this.)

Fix: the colour-bar label reads "Bias-adjusted <lower|upper> bound (no sampling error)". V13 marks
`RobustnessValue["rv"]` only, and states ρ and the bound side in the subtitle. If a confidence-limit
contour is wanted, add it to the 5.3 table as a derived accessor in `omitted_variable.py` (a public
`contour_data(..., limit=True)` over `_limit`, with an exact test against `robustness_value`'s limit
key), owned by PR-4. Otherwise strike the limit option. Correct rule 9's wording to match.

### N3. MAJOR (5.1 draft): the default band has no source

Evidence: 5.1 makes "the source's route: grf's half-sample bootstrap" the default for "the pointwise
intervals, the band over the declared grid ... and the two areas" (`X92-plan.md:280-282`). grf gives
bootstrap standard errors per q and per RATE only (`rank_average_treatment.R:235-251`). Its plot
draws `estimate ± 1.96·se` as pointwise dashed lines (`plot.R:162-163`, `sub = "(95 % confidence bars
in dashed lines)"`). No band exists there. EconML's `ucb2`/`ucb1` is a Gaussian multiplier bootstrap
on its fixed-threshold IF (`utils.py:105-112`), which is a different estimand from 5.1's
evaluation-quantile TOC.

Fix: the safe default is pointwise intervals and the two areas from the bootstrap, and no band.
A uniform band ships only if `X92-sources.md` licenses one, for example sup-t from the same
bootstrap draws with a theorem for the evaluation-quantile estimand. Add these questions to the
list the source read must answer, because each changes what V7 can claim:

- Is the band one-sided? "Targeting beats random" is a one-sided claim, and EconML ships `ucb1` for it.
- The q = 1 anchor has zero variance, so it is excluded from any studentized sup.
- How are weights and clusters handled? `score_assessment` reads `data.weights` and `data.cluster`
  (`effect_curves.py:747-750`), and grf bootstraps by cluster (`rank_average_treatment.R:157-160`).
- Is the TOC on the difference scale only, with ratio-scale refusal, and which arm pair is used on
  a multi-arm fit?
- Route 2 assesses the curve fitted on the training part, not the user's full-data curve. The
  summary must say so.
- Is there a paired comparison of two scores? See N12.

### N4. MAJOR: the user-guide notebook is not covered by the refit test

Evidence: `X92-plan.md:382` says "The slow-marker refit test covers it like the other notebooks".
That test parametrizes over `TUTORIALS` (`test_documentation_runtime.py:748-753`), which are
`docs/examples/*` only (`tests/unit/tutorial_semantics/__init__.py:93-101`). Each also needs a
callback module in `tests/unit/tutorial_semantics/`. A notebook at `docs/user-guide/plots.ipynb`
gets the image-cell rule (it is in `NOTEBOOKS`) but no refit, so its stored figures can drift from
the code without anything failing.

Fix: put the page under `docs/examples/` as a tutorial with a `check(namespace)` callback that
asserts the printed values. Alternatively, extend `tutorials()` to name it, and link the page from
the user guide. Either way, state it in section 7, and run
`pytest -q tests/unit/test_documentation_runtime.py -k plots -m slow` in PR-6.

### N5. MAJOR: the V2/V3 step-ribbon rule contradicts honesty rule 2 and is wrong for RMST and for declared horizons

Evidence: section 4.2 (`X92-plan.md:195-196`) draws the V2/V3 band as a step ribbon because the curve
"is constant between horizons". Rule 2 (`:215-218`) says "never draw a band between the grid points
it covers". Three problems follow.

- A fit can report a declared subset of horizons (`LongitudinalResult.horizons`,
  `longitudinal/estimator.py:1398-1399`). A step from horizon 3 to 6 then claims that F(4) and F(5)
  equal F(3), which the fit never estimated.
- RMST(τ) is defined at integer τ and is not constant between them (`estimator.py:2280-2291`).
  `rmst` refuses a fit that does not report every node (`:2265`). No fit computes a band for RMST
  over τ, so V3 has no band to draw.
- Isotonic fits carry no simultaneous band (`estimator.py:332`).

Fix: write the exception into rule 2. A step ribbon is allowed only on a fit that reports every
node, with the x axis in node units (or Δ × node with `time_label`). Otherwise the fit draws points
and bracket marks at the reported horizons. V3 draws points joined by a thin line at integer τ,
with pointwise intervals only, and no band. Test: a fit with horizons (3, 6) must draw no step
artist between 3 and 6.

### N6. MAJOR: V1's refutation rows have no interval and no numeric reference

Evidence: V1 lists "`RefutationResult` tests with their expectation (holds)" drawn as "point and
interval" (`X92-plan.md:96`). A `RefutationTest` holds `original`, `values` (a tuple of estimates),
`expectation` as a *string*, `passed` (which may be `None`, descriptive), and `standard_errors`
from empirical refits only (`validation/refute.py:430-460`). There is no interval and no numeric
reference to draw a marker at.

Fix: either drop refutations from V1 (the printed report already states each verdict), or give them
their own row form: a strip of `values` against `original`, the reference taken from a numeric field
that the refute module adds as a derived accessor (5.3, with a test per test kind), no interval, and
the rule-4 "descriptive" note when `passed is None`. I recommend dropping them and recording why in
3.3.

### N7. MINOR: the three-colour cap cannot keep "colour follows the entity" for a fourth entity, and "series" is undefined for the test

Evidence: 4.2 caps every axes at three series and folds a fourth regimen, arm or score into small
multiples "that keep each entity's colour" (`X92-plan.md:183-189`). The palette has three slots, so
a fourth entity has no colour of its own. Section 6's "no axes holds more than three series" does
not say what counts. A forest (V1), the V15 candidate bars and V11's two markers are one or two
encodings over many rows. V2's difference panel holds k−1 contrasts. 4.2 also asks for both a legend
and a direct end label on every series, which doubles the labels.

Fix: define a series as one coloured entity. Rows of a forest, bars of one encoding, ribbons and
markers of the same entity, and grey references do not count. In small multiples beyond three
entities, each panel draws its own entity in slot 1 and the others as grey context, or the plan
validates three more slots that also differ by marker. The test counts entities, not artists. Use
direct labels when there are three entities or fewer, and a legend only for interval kinds and
references.

### N8. MINOR: V10's accessor recomputes what the fit holds, and names the wrong weights

Evidence: each `RegimenFit` already holds `cumulative_unbounded` and `cumulative`
(`longitudinal/sequential.py:814`, `825`) and `leverage` (`:930`). The diagnostics read the
weights the fit used, `fit.obs_weights * node.clever` on `node.trained_on`
(`validation/longitudinal.py:776`, `810-813`). That is `numerator / cumulative` at a policy node,
and `w / prod g` on a weighted fit (`:208-213`, `744-750`). A curve fit has one `RegimenFit` per
regimen and horizon, and repeats sit in `result.repeats[r].fits` (`:833`). Rev 2's accessor would
recompute through `cumulative()`, which is an inverse probability, not the weight drawn.

Fix: the 5.3 accessor is a thin public read of these fields. It returns per row and node the used
weight (`obs_weights * clever` on `trained_on`) and the raw and bounded cumulative probabilities. It
names the horizon (the largest by default on a curve fit) and the draw (the first, with a note). The
test asserts that Kish(n) of the returned weights equals `LongitudinalStageRow.effective_n`. An IPSI
tilt node's factor is never bounded (`sequential.py:433-435`), so that node draws no bound line.

### N9. MINOR: V5 has no rule for its x coordinate

Evidence: a `ModifiedTreatmentPolicyEffect` holds any `Policy` sequence: `Shift`, `Scale`,
`Piecewise`, `Randomizer` and so on (`interventions/policy.py:270-686`). `Incremental.delta` may be
a per-level mapping (`interventions/incremental.py:166-176`).

Fix: V5 draws an axis only when every policy is one family with one scalar parameter (all `Shift`
deltas with one cap, all `Scale` factors, or scalar δ). Otherwise it falls back to V1. A shift axis
states the cap in the subtitle.

### N10. MINOR: V4's accessor test assumes the identity link

Evidence: MSMs take registered links, where the mean is `link⁻¹(βᵀφ)` (`msm.py:41-50`, `139`), and
`cleverly.longitudinal.msm` also exists. Rev 2's test states "φ(a)ᵀβ̂" and "φᵀΣφ" (`X92-plan.md:340`).

Fix: compute the interval on the link scale and map both limits through `link⁻¹`. Label it on the
outcome scale, and test a logit MSM as well as an identity one. Name which `msm` module (point,
longitudinal, or both). An MSM with baseline-modifier terms draws one line per declared modifier
value, or refuses.

### N11. MINOR: V14 is underspecified for the grids the object holds

Evidence: `SimulatedConfoundingResult` is "a qualitative stress surface" with no bound, test or
interval (`sensitivity/simulated_confounding.py:1-6`). A vector treatment's grid has one axis per
component, and a controlled-direct-effect fit has a third `intermediate` axis (`:46-62`). Cells
can be retained failures (`failure`, `estimate=None`, `:161-210`). Calibration strengths are on a
"source-style scale" (prediction-change fraction or standardized coefficient, `:140`), which need
not match the grid's flip probabilities.

Fix: V14 draws two axes only. More than two refuses or uses small multiples over the extra axis at
declared values. Failed cells are hatched and counted in the note. The note says "qualitative: not a
bound or an interval". The movement is on `movement_scale`. Calibrations are marked on the axis
only when their scale matches it, and listed in the note otherwise. Retitle it as a question ("How
far does the estimate move under a simulated common cause?").

### N12. MINOR: one plot worth adding for CATE, the paired comparison of two scores

Evidence: grf estimates the difference between two priority rules in one paired bootstrap
(`rank_average_treatment.R:237`, `251`; the documented use compares CATE-based and risk-based
priorities, `:121-127`). V7's "up to three scores on one axes" overlays curves but cannot say whether
one score beats another, because overlapping pointwise intervals are not a test of the difference.
This answers a common marketing and clinical question (model score against a simple risk score)
that no kept plot answers.

Fix: in 5.1, add `TOC_A(q) − TOC_B(q)` and the difference of areas from the same paired draws, as
an option of `TargetingCurve` drawn as a second panel. Gate it on the same source read and study
(add a cell with two scores of known TOC difference).

### N13. MINOR: honesty rules 4, 6, 7 and 8 have no named test, and rule 3 omits band support

Evidence: 4.3 says "each one has a test, section 6" (`X92-plan.md:211`). Section 6 names tests for
rules 1, 2, 3, 5 and 9 only (`:351-361`). `SimultaneousBands.support` can be narrower than the
estimates' support (`inference/multiplier.py:217-219`), and `BootstrapBand` carries its own support
(`longitudinal/estimator.py:1710-1712`).

Fix: add one test per rule, each with a mutation control. Rule 4: a descriptive plot without its
note fails. Rule 6: binding isotonic draws without hollow markers fail. Rule 7: a refused view
raises the fit's reason. Rule 8: an ensemble-risk artist fails. Extend rule 3 to a band whose
`support` is experimental.

### N14. MINOR: titles break rule 1

Evidence: rule 1 says the title states the question (`X92-plan.md:81-82`), but V1 "Estimated
effects", V2 "Risk over time" and V3 "Restricted mean survival up to each horizon" are labels.

Fix: either rephrase them as questions, or relax rule 1 to "the title states the question or the
quantity, and the subtitle the estimand". I prefer the relaxation: a forest titled as a question
reads oddly.

### N15. MINOR: the V8 and V16 slopes are different statistics

Evidence: V16's slope is a logistic recalibration of the label on logit(p) with fold intercepts
(`validation/nuisance.py:25-31`). V8's slope is the linear projection on (1, s)
(`_curve_assessment.py:63-66`). Both are drawn over a 45-degree chart.

Fix: subtitle V16 as "Logistic calibration slope (1 = calibrated)". Label V8's slope as the linear
slope. Neither is the slope of the drawn bins.

## Against the ask

The survey is broad and first-hand, and the drop list is reasoned. Coverage of estimators,
validation, sensitivity and results is complete for what cleverly ships, apart from N12. Two
things should be recorded rather than added. Longitudinal covariate balance per node (cobalt
supports it) is out of scope until a point-treatment V11 exists. A point-treatment weight histogram
is covered by V9's truncation lines and the summary's ESS. Continuous dose-response stays with the
decision card. The labels and aesthetics are at the level the ask wants once N7 and N14 are settled.
