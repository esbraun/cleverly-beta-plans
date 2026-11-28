# X122 part (b) plan: "Effects by group, with intervals" (CE-P1), rev 1

Base: cleverly-tmle `origin/main` f1b5596c (0.2.8), read in a detached worktree. Findings: CE-P1
(`reviews/ug-effects.md`), EC-50's remainder and the EC-03 table rows (`reviews/ex-coverage.md`),
and the overlap decision recorded in `progress.md` (2026-11-26) and `rows/X121/plan-c.md` (archived; at plans commit `f3802104`)
decision 6. Probe scripts: the session scratch dir `x122b/` (`gen.py`, `p1.py` to `p8.py`,
`sweep.py`, `timing.py`); the implementer commits `gen.py`'s law as the new generator and the sweep
under `reviews/notebook-review/probes/subgroup-effects/`.

## 0. What is already shipped, and what this part adds

X121 (c) merged as cleverly-tmle #842 (5220bcb3). `conditional-effects.ipynb` now runs, under its
"Go deeper": the TMLE projection on `Cosine(["age"], 3)` with coefficients, intervals, the
heterogeneity test, the band and `predict(interval=True)`; `Additive(Cosine, Linear(["spend"]))`
with the spend coefficient's interval and `modifier_stability`; the omitted-variable bound on a
projection coefficient; `assess_score` and the paired `compare=` targeting curve on held-out rows;
`LearnedRuleContrast`; and a log-CRR `Linear(["severity"])` projection on a trial. Its main path is
the EP curve, which has no interval.

So CE-P1's literal gap ("no worked example") is closed for cosine, linear, the test, the band and
the score checks. What no tutorial shows, re-checked by `grep` over `docs/examples/*.ipynb` on
f1b5596c:

| item | state |
| --- | --- |
| a tutorial whose **main path** is the projection fit with intervals (the user guide's own main path) | none: both pages that fit it put it under "Go deeper" |
| `Indicators` (a categorical modifier) | no notebook |
| `Additive` of a categorical and a continuous modifier | no notebook |
| `ControlledDirectEffect` with a `ConditionalContrast` contrast | no notebook (`population-impact` fits it with `ATE`) |
| `strata=` on a conditional contrast | no notebook |
| a logit link for a conditional contrast | **does not exist**: `ConditionalContrast.scale` is `"difference"` or `"log_ratio"` (`src/cleverly/study.py:3151`, `__post_init__` refuses anything else). The logit link belongs to `MSMProjection`, which `msm-projections` shows. The `log_ratio` lesson below takes its place |

### Decision: a new notebook, not an extension

1. **New page.** `conditional-effects.ipynb` has eight Go deeper lessons and a main path at the
   budget (1,977 words before #842; X121 (c) re-gated it). A ninth to eleventh lesson there would
   bury the indicator and direct-effect fits, and its coupon law has no categorical column and no
   intermediate, so both would need a second simulated dataset on that page, as its trial lesson
   already does. A new page can make the projection with intervals its main path, which is what
   CE-P1 asks for and what neither existing page can do without breaking its own story.
2. **Different question, same family.** The coupon page asks "how does the effect change along a
   continuous characteristic, and whom do we target?" (EP curve, no interval). The new page asks
   "is the effect different between groups of patients, by how much, and how sure are we?"
   (TMLE projection on group indicators, intervals, a test, a joint band). The two link each other:
   the new page's `where-next` sends ranking and score checks to `conditional-effects.ipynb`; that
   page's `where-next` and the user guide's Go deeper send group effects here.
3. **Scope taken from part (b) by X121 (c) decision 6, not redone here:** cosine waves,
   `assess_score`, the paired targeting curve, `modifier_stability`, the learned rule. The new
   page names them once in `where-next` and links `conditional-effects.ipynb`.

## 1. File names

| file | content |
| --- | --- |
| `docs/examples/subgroup-effects.ipynb` | the notebook. Title: "Does navigation help patients who live alone more? Effects by group, with intervals" |
| `tests/unit/tutorial_semantics/subgroup_effects.py` | the callback |
| `src/cleverly/datasets/home_support.py` | the new generator and its truth |
| `tests/unit/test_datasets_home_support.py` | the generator test |
| `reviews/notebook-review/probes/subgroup-effects/` | the seed sweep and its log |

Stem `subgroup-effects`: "subgroup" is the word a data scientist searches for; the scope title
"conditional effects with intervals" collides with the existing stem. Open question Q1.

## 2. Data: a new generator with an exact truth

No shipped generator fits. `make_heterogeneous` has no categorical column and reports only
`att`/`ate`/`atc`; `make_cde` has no categorical column; `make_treatment_rules` has a binary
`lives_alone` (two levels, so the test has one degree of freedom) and no intermediate;
`make_population_impact` has the 7-day visit but no categorical column, missing outcomes (which,
with cross-fitting, a direct-effect projection refuses: support-row limit text of `T49`, F33), and a
logit-scale effect whose group truths need quadrature.

**`make_home_support(n=8000, *, seed=None, backend=None) -> (frame, truth)`** and
**`home_support_truth() -> dict`** in `src/cleverly/datasets/home_support.py`, in the navigation
program (patients with a discharge-home order; outcome as in `treatment-rules`, staying home 30
days with no unplanned readmission). The law, as probed (`gen.py`):

| column | law |
| --- | --- |
| `age` | Uniform(50, 90) |
| `discharge_risk` | Uniform(0, 1) |
| `home_support` | categorical, levels `("family", "alone", "paid carer")`, shares 0.5 / 0.3 / 0.2, independent of age and risk |
| `navigation` | Bernoulli, $\operatorname{logit} g = -1.2 + 2.5\,\text{risk} + 0.6\,[\text{alone}] - 0.4\,[\text{carer}] + 0.03\,(\text{age} - 70)$; probed range 0.10 to 0.92 |
| `pcp_visit_7d` | Bernoulli, $0.35 + 0.30\,A - 0.15\,\text{risk}$ (the 7-day primary-care visit; it reads the offer and risk, not the group) |
| `home_30` | Bernoulli, $0.50 - 0.08\,[\text{alone}] - 0.30\,\text{risk} - 0.002\,(\text{age} - 70) + 0.10\,Z + A\{\tau(V) + 0.04\,Z\}$, with $\tau = 0.02, 0.14, 0.06$ for family, alone, paid carer, plus $0.003\,(\text{age} - 70)$ |

A linear-probability outcome law, checked to stay inside (0.09, 0.88) at every corner of the
covariate box (probe assertion). It makes every truth closed form:

- the direct effect with the visit held at $z$: $\tau(V) + 0.04 z$;
- the total conditional effect: $\tau(V) + 0.10 \times 0.30 + 0.04 \times 0.575 = \tau(V) + 0.053$
  ($E[Z(1)] = 0.575$, $E[Z(1) - Z(0)] = 0.30$ over risk; the visit does not read the group, so the
  indirect part is the same in every group);
- group effects (the `Indicators` projection, which is saturated in the group, so it is the group's
  average effect, not an approximation): 0.073, 0.193, 0.113; coefficients 0.073, 0.120, 0.040;
- the `Additive(Indicators, Linear(["age"]))` projection contains the truth exactly: intercept
  $0.073 - 0.003 \times 70 = -0.137$, group terms 0.120 and 0.040, age 0.003 per year;
- log risk ratios by group: $E[Y(0) \mid \text{group}] = 0.3775$ (family, carer) and 0.2975
  (alone), so ratios 1.193, 1.649, 1.299 (log 0.177; differences 0.323 and 0.085);
- a nonzero witness for the direct-effect block: the $0.04\,AZ$ term makes the direct effect at
  visit 1 differ from visit 0 by 0.04 in every group, and the $0.10\,Z$ term makes the total
  effect differ from both.

The binary outcome and logistic learners keep the notebook fast. The per-arm logistic outcome
model cannot match the linear-probability law, and the logistic treatment model contains the true
$g$ (with one-hot groups), so the reading can say truthfully that the correction leans on the
treatment model; the probes below show the intervals still cover.

`truth` keys: `group_effect[<level>]`, `projection[indicators][<term>]`,
`projection[additive][<term>]`, `direct_effect[visit=<z>][<level>]`,
`direct_projection[visit=<z>][<term>]`, `risk_ratio[<level>]`, `log_crr_projection[<term>]`,
`navigation_share`. Plus `home_support_effect(level, age, visit=None)`, the true effect at any row
(total when `visit is None`), which the notebook uses for its truth columns. Term names match the
fit's `estimand` strings (`cate_projection[home_support[alone]]`), so the callback joins on them.
A `home_support_protocol()` helper is not needed: the page derives its protocol from
`navigation_protocol()` (below).

**Generator test** `tests/unit/test_datasets_home_support.py` (fast tier, under 2 s):

1. Columns, dtypes, the three levels, and probabilities inside (0, 1) on the covariate-box corners.
2. Monte Carlo at n = 400,000, seeded, using each row's exact potential-outcome chances (no Bernoulli
   noise in the comparison): each group effect, each direct effect, each risk ratio, and the
   `Additive` coefficients by least squares of the row-level total effect on the basis
   (`Additive(...).evaluate`) match `truth` within 3 Monte Carlo SEs.
3. Deliberate-wrong controls (CLAUDE.md, nonzero witness): the direct effect at visit 1 with the
   $0.04\,AZ$ term dropped, the total effect with the indirect part dropped, and the group effects
   with "alone" and "paid carer" swapped each fail the same check.
4. A doctest in each public function's docstring (columns, one rounded truth).

Exports: `cleverly.datasets.__all__` gains `make_home_support`, `home_support_truth`,
`home_support_effect`; not in `GENERATORS` (like `make_population_impact`).

## 3. The page, cell by cell

Main path, gated at 2,000 words. Budget per section in brackets (prose only).

| cell | landmark | purpose, what it prints, the label it reads |
| --- | --- | --- |
| `title` [180] | At a glance | The question; the answer: navigation raises the chance of staying home by about X points for patients who live alone against Y for those living with family (each with its interval), the difference with its interval, and the test's p-value; the caveat: it rests on the recorded columns explaining who got the offer. `supported` in plain words |
| `plan` [120] | The question | The program, the offer, the three living situations; teams offered navigation more to high-risk patients and to those living alone. The quantity in one sentence: the average effect of the offer within each group, and how it changes with age. No graph (it would add nothing) |
| `setup` [20] | The data | imports, `cleverly` version |
| `data` [70] | | `frame, truth = make_home_support(n=8000, seed=<pinned>)`; prints columns, group shares, the three true group effects |
| `association` [70] | Why a simple comparison misleads | Naive treated-minus-untreated difference within each group beside the truth. Probe (seed 2): family understated, alone 0.140 vs 0.193, carer 0.037 vs 0.113, because high-risk patients got the offer more and stay home less |
| `protocol` [60] | Set up the analysis | `replace(navigation_protocol(), outcome=..., intercurrent_event_handling=...)` as `treatment-rules` does; `"\n".join(protocol.summary_lines())`. `changed_fields == {"outcome", "intercurrent_event_handling"}` |
| `identify` [200] | | `CausalStudy`, `Modifiers(["home_support"], levels={"home_support": LEVELS})`, `ConditionalContrast(by_group, model=Indicators("home_support"))`; `effect.summary()`. Reading: the conditions (no hidden confounding: judgment; overlap: data can check; the group column must be an adjustment column, or the design refuses); one term per group fixed before the fit, so the coefficients carry ordinary intervals; the first level is the reference |
| `estimate` [230] | Estimate the effect in each group | Indicators fit (`outcome_by_arm=True`, logistic learners, `random_state`). Prints the coefficient table with `support`; then a per-group table from `effect_curve(grid={"home_support": LEVELS})` with `predict(interval=True)`, the band, and the true group effect; the heterogeneity test. Reads `to_frame()["support"]` (`supported`, row `T49`) and the band's note (`supported`, `band.support.label`). `plotting.forest(fit)` as the figure, values already printed. Reading: intercept = family's effect, each other term = the difference from family; the band holds for all three groups at once; what a large p-value would not say |
| `by-age` [200] | Does the effect change with age? | `Additive(Indicators("home_support"), Linear(["age"]))`: prints the age slope per 10 years with its interval and label, the test on all three non-constant terms, and the curve at ages 60, 75, 90 in each group with intervals, the nine-point band and the truth. Figure: `curve.plot(modifier="age", at={"home_support": "alone"})`. Reading: the intercept is the effect at age 0 and is not read; the group differences barely move once age is in the shape; the straight line is the closest line, and here the truth is one |
| `assessment` [150] | Check the fit | `fit.diagnostics.support()`: range and 1%/99% quantiles of the fitted chance of an offer and the effective sample size per arm; `plotting.overlap(fit)`; `score_equations()` printed as pass/fail and ratio. Reading names the logistic treatment model and what it cannot see. One sentence: the held-out curve checks are not shown, because no study measures them for a projection and they fail today on a group column stored as text (defect D1) |
| `sensitivity` [150] | What if a confounder is missing? | `robustness_value(estimand="cate_projection[home_support[alone]]")` and `omitted_confounding(..., cf_y=0.03, cf_d=0.03)` on the alone-minus-family difference, and on the intercept (family's effect). Reading per the guide's omitted-variable rules (each side; the value as a floor). The bound's limits for a coefficient are descriptive (user guide "Check the curve" dropdown). `evalue`, `simulated_confounding` and `marginal_bounds` refuse on a coefficient: one sentence |
| `interpret` [250] | What we can and can't conclude | For the manager; conditions; one simulated draw; refutation found (from the Go deeper lesson, named in `NARRATION_SOURCES`) |

Main-path total about 1,700 words planned, leaving 300 for the reader review's fixes. If the gate
is crossed, `sensitivity` moves under Go deeper with `interpret` stating its finding, as the
outline allows.

"Go deeper" (ungated), lessons at level three:

| lesson | cells | content |
| --- | --- | --- |
| Try to break the result | `refute`, `refute-reading` | `fit.diagnostics.refute(estimand="cate_projection[home_support[alone]]", random_state=0)`: placebo, subset, random common cause, each `descriptive` (no `VERDICT_EVIDENCE` row). Refit cell (28 s probed under load) |
| How we know the method works | `method-evidence` | table below |
| Does navigation help beyond the 7-day visit? | `direct`, `direct-reading` | `CausalStudy(frame, design=replace(design, intermediate="pcp_visit_7d"))` (a design with `intermediate=` identifies only `ControlledDirectEffect`, so it is its own study); `ControlledDirectEffect(intermediate=z, contrast=ConditionalContrast(by_group, model=Indicators(...)))` at z = 0 and 1 with `intermediate_learner=LogisticRegression`. Prints per-group direct effects with intervals and truth, beside the total effects. Coefficients `supported` (row `T49.intermediate`); the band reads `experimental` (no band cell measures a direct effect), and the reading says so. Reading: the group differences are all direct here (the visit adds the same 0.053 in every group); two added conditions (no unrecorded cause of the visit and staying home; some patients with and without a visit in every arm and group); the score checks and held-out curve checks refuse on a direct effect (one sentence, from the refusal text) |
| Does the age trend differ between groups? | `strata`, `strata-reading` | `replace(design, strata=["home_support"])` with `ConditionalContrast(by_age, model=Linear(["age"]))`: each group's own slope and intercept, `supported` (row `T49.strata`, study `projection-compositions`). One sentence and a printed check that `Tensor(Indicators, Linear)` gives the same numbers (probe: identical to 4 decimals). Truth: all three slopes 0.003 |
| The same groups as risk ratios | `ratio`, `ratio-reading` | `scale="log_ratio"`, `coefficients(scale="ratio")`, ratios per group with intervals and truth (1.19, 1.65, 1.30); `supported` (row `T50`). Lesson: living alone has a lower chance of staying home without the offer, so on the ratio scale its gain looks larger still; whether groups "differ" depends on the scale. Every sensitivity entry refuses a log-ratio coefficient; `refute` runs (one sentence) |

`where-next`: `conditional-effects.ipynb` (a continuous characteristic, an effect curve without a
shape, ranking patients and checking a score), `population-impact.ipynb` (the direct effect on the
whole population), the user guide and reference pages.

### Method-evidence rows

| section | fit | study | law |
| --- | --- | --- | --- |
| Estimate the effect in each group; age | CATE projection coefficients, band, test | [conditional-projection](../technical-reference/method-evidence/conditional-projection.md) (coefficients, test size and power); [projection-evidence](../technical-reference/method-evidence/projection-evidence.md) (band) | other laws (`Linear(["W1","W3"])`, continuous modifiers; the basis is not in the support key, so `Indicators` rests on the theory) |
| What if a confounder is missing? | bound on a coefficient | none: descriptive limits ([ovb-limit-coverage](../technical-reference/method-evidence/ovb-limit-coverage.md) covers an ATE only) | gap sentence |
| Try to break the result | `refute` | nearest: [refuter-calibration-point](../technical-reference/method-evidence/refuter-calibration-point.md) | other laws |
| Beyond the 7-day visit | direct-effect projection | [projection-evidence](../technical-reference/method-evidence/projection-evidence.md) (`cde_4k`, `cde_dr_4k`) | other laws |
| Age trend by group | `strata=` | [projection-compositions](../technical-reference/method-evidence/projection-compositions.md) (`strata_4k`) | other laws |
| Ratios | log-CRR projection | [conditional-projection](../technical-reference/method-evidence/conditional-projection.md) (`crr_1k`, `crr_4k`) | other laws |

Gap sentences: no study uses a categorical modifier, a linear-probability law or a per-arm logistic
outcome model (the studies fit spline GLMs per arm), and the band on a direct effect is not
measured. The page's sweep checks a reading, not the method. Link
`../technical-reference/conditional-effects.md#status-and-evidence` (the reference has no
"Validation issues special to this method" heading; Status and evidence plays that role, as on
`conditional-effects.ipynb`).

## 4. Probes on compact data (f1b5596c, 4 cores, logistic learners)

Seed 2, n = 8,000 unless stated. The single-draw rows ran while the law was tuned; the
heterogeneity-test, bound and direct-effect rows ran on a variant with weaker confounding (offer
risk coefficient 1.5, outcome risk coefficient -0.20, no baseline shift for living alone: the same
effects). The sweep, the timing and the naive-comparison and ratio rows used the final law of
section 2. The implementer re-pins every quoted number from the execution.

| probe | result |
| --- | --- |
| Indicators fit | 0.7 to 0.8 s; family 0.084 (0.048, 0.120) at seed 7 n=6,000; all rows `supported` |
| `effect_curve(grid=levels)` | 0.02 s; band critical value 2.31, `supported` (row T49) |
| heterogeneity test, n = 8,000 | p = 0.0017, 1.2e-5, 0.0017 at seeds 1 to 3 (2 df) |
| Additive fit + nine-point band | 0.8 s; band `supported`; age slope 0.0008 to 0.004 across seeds |
| log-ratio Indicators | 0.8 to 1.2 s; `supported`; ratio test p = 2.4e-8 |
| direct effect at z = 0 / 1 | 2.1 to 2.2 s each; coefficients `supported` (T49.intermediate), band `experimental`; z = 0 alone term 0.140 (0.071, 0.209), truth 0.12 |
| `strata=["home_support"]` + `Linear(["age"])` | 1.2 s, all rows `supported`; family rows equal the `Tensor` fit's to 4 decimals |
| `robustness_value`, `omitted_confounding` on `home_support[alone]` | under 0.1 s; rv 0.054 (rva 0.035); range 0.054 to 0.186 at strength 0.03 |
| `refute(estimand=...)` | 28 s under a concurrent sweep; three tests, `descriptive` |
| `evalue`, `simulated_confounding`, `marginal_bounds` on a coefficient | `CapabilityError`, each naming the reason |
| `curve.plot(modifier="home_support")` | `ValueError`: a categorical-only curve has no plot; `plotting.forest(fit)` works; `curve.plot(modifier="age", at={...})` works |
| held-out curve checks on a text-valued group | **fail**, defect D1 |
| seed sweep | see section 5 |

Runtime estimate (probe `timing.py`, section 5): the non-refit cells about 7 s of fitting (Indicators fit, curve and test 0.9 s; Additive and band 0.9 s; overlap, score check and bound under 0.1 s; two direct-effect fits 3.0 s; strata 0.8 s; ratio 0.9 s), about 12 s with imports and figures; the refit
cell (`refute`) 28 s; both well inside the 60 s and 5 min limits.

## 5. Seed sweep

`sweep.py`: 100 draws (seeds 100 to 199) at n = 8,000 of the probed law, the page's exact
configuration (logistic learners, `outcome_by_arm=True`, default cross-fitting, `random_state=0`).
Coverage of the 95% intervals of the true terms (Monte Carlo SE about 0.022):

| fit | terms | coverage |
| --- | --- | --- |
| Indicators | intercept, alone, paid carer | 0.98, 0.97, 0.96 |
| Indicators band over 3 groups | joint | 0.96 |
| Additive | intercept, alone, paid carer, age | 0.95, 0.96, 0.96, 0.95 |
| Additive band over 9 points | joint | 0.98 |
| log-ratio Indicators | intercept, alone, paid carer | 0.98, 0.96, 0.97 |
| direct effect, visit held at 0 | intercept, alone, paid carer | 1.00, 0.99, 0.93 |

Heterogeneity test (Indicators, 2 df): p < 0.01 on 93 draws, p < 0.05 on 99. Mean error of the
Indicators coefficients -0.0005, 0.0014, 0.0039 against SDs 0.015, 0.026, 0.030 (no visible bias,
although the per-arm logistic outcome model is wrong for this law). About 5.8 s per draw for all
four fits. The configuration covers near the nominal level, so a single miss on the chosen draw may
be read as sampling variation (example-notebooks rule); the reading quotes these rates only through
`UNPRINTED_DECIMALS` and the committed log. The test's power claim ("on most draws") is safe; a
claim that the age slope's interval excludes 0 must be checked against the sweep before it is
written (the slope 0.003 per year is about 2.5 to 3 SEs, so it excludes 0 on most but not all
draws: add that rate to the sweep at implementation).

## 6. Callback (`tests/unit/tutorial_semantics/subgroup_effects.py`)

`REFIT_CELLS = ("refute",)`. `NARRATION_SOURCES` for any `interpret` or `title` number quoted from
`refute`. `UNPRINTED_DECIMALS` for each sweep number a reading quotes, sourced to the committed
sweep log, and asserted against it in `check`.

Assertions in `check(namespace)`:

1. Data: `frame.shape == (8000, 6)`, the three levels, and `truth` group effects equal
   `home_support_effect` averaged (an independent recomputation, not a copy).
2. Naive comparison: each group's naive difference is below its truth (the reading's claim), with
   the alone and paid-carer gaps above 0.03.
3. Protocol: `assert_protocol_recorded(NOTEBOOK, "protocol", protocol, fit, by_age_fit, ...)`;
   `changed_fields(protocol, program) == {"outcome", "intercurrent_event_handling"}`.
4. Indicators fit: every row `supported`; every coefficient interval `covers` its truth term
   (join on the estimand name); the per-group intervals and the band cover the true group
   effects; the band is wider than each pointwise interval; `band.support.label == "supported"`;
   heterogeneity p below 0.01 (state the printed value in the reading).
5. Additive fit: the age slope's interval covers 0.003 and excludes 0 if the reading says so;
   the nine-point band covers every truth; label `supported`.
6. Overlap: the fitted offer chances lie in the printed range, and the score check passed.
7. Sensitivity: 0 < rva < rv < 1; the bound's range brackets the estimate; a cause at strength
   0.03 does not cross zero if the reading says it does not.
8. Direct effect: each coefficient covers its visit-held truth; the visit-1 minus visit-0
   intercepts differ in the direction of the 0.04 witness only if the reading claims it (the
   intervals overlap, so the reading should not claim a measured difference); band label
   `experimental`.
9. Strata: each group's slope covers 0.003; the strata and `Tensor` rows agree to 1e-8.
10. Ratio: each ratio's interval covers 1.193, 1.649, 1.299.
11. `check_refits`: the placebo mean is within 2 refuted SDs of 0; subset and common-cause means
    within 0.01 of the original; every verdict `descriptive`.

Each relation is a claim about this draw; the sweep supplies the rate at which it holds, and a
relation that holds on fewer than 90% of swept draws is worded "in this sample" in the reading.

## 7. Pages that link the new notebook

| page | change |
| --- | --- |
| `docs/examples/index.md` | question-table row ("an effect that may differ between groups of patients, such as those who live alone, and you need an interval for each group and for their difference"); the health-program paragraph (staying home is already a listed variant; counts "Twenty-one ... twenty-second" become twenty-two / twenty-third); the methods table row (TMLE projection on group indicators and age with intervals, a joint band and a test; direct effects by group; risk ratios by group; reference conditional effects); the "Policies and treatment levels" toctree after `conditional-effects`. The index's conditional-effects row text stays |
| `docs/user-guide/conditional-effects.md` | "Choose a basis" or "Read the result": one sentence linking the page for `Indicators`; "Hold a later variable fixed": one sentence linking its direct-effect lesson; "Other settings" strata bullet: a link; Go deeper: name the page |
| `docs/user-guide/estimands.md` | the conditional-effects paragraph near line 832 and the controlled-direct-effect paragraph near line 879: one link each |
| `docs/technical-reference/conditional-effects.md` | it links no tutorial today; add one sentence under "What this solves" linking both tutorials (the examples contract asks for links both ways) |
| `docs/README.md` | the examples contract: "twenty tutorials" becomes twenty-two (it is stale at twenty-one already); add the missing row `conditional effects | conditional-effects, subgroup-effects`; "Fourteen follow one health program" count +1 |
| `docs/development/example-notebooks.md` | Worked-examples rows: "Conditional effects on a declared basis" (add subgroup-effects: `Indicators`, `Additive` with `Linear`, `strata=`, log-CRR), "Missing outcomes and controlled direct effects" (add subgroup-effects: a direct-effect projection by group) |
| `docs/examples/conditional-effects.ipynb` | `where-next` markdown cell: one sentence linking the new page (markdown only: no re-execution; X121 (c) is merged, so no ownership clash) |
| `docs/api/datasets.md` | a "functions serve the subgroup-effects tutorial" table for the three new functions |
| `tests/docs_map.py` | the "conditional effects and the EP learner" area's `see=` gains `EX + "subgroup-effects.ipynb"`; a new area `_area("home-support data", (S + "datasets/home_support.py",), see=(EX + "subgroup-effects.ipynb",))` |

`tests/PRELUDES`: none. A tutorial takes no `PRELUDES` entry (`tests/unit/test_documentation_runtime.py:374`
asserts it); discovery through `TUTORIALS` registers the notebook, and the callback module must
exist with `check` and `REFIT_CELLS`.

### docs_impact routing

`python -m tests.docs_impact --worktree --body-file <body>` will list, from the code change:
`docs/api/datasets.md` (area "datasets", gating: edited); the new area's notebook (see-also);
`src/cleverly/datasets/__init__.py` routes to "subpackage exports" (see-also `docs/api/index.md`)
and "datasets"; the three new public names must be mentioned somewhere (they are, in
`docs/api/datasets.md` and the notebook). `tests/docs_map.py` is infrastructure. Waive nothing
expected; record the run in the PR body.

## 8. Checks

`ruff format`/`ruff check` on the notebook and the generator; `execute_notebook.py` then `--check`;
`pytest -q tests/unit/test_documentation_runtime.py -k subgroup-effects` and `-m slow`;
`test_the_derived_refit_cells_are_the_reviewed_ones` by name;
`tests/unit/test_documentation_links.py -k subgroup-effects`;
`tests/unit/test_datasets_home_support.py`; `tests/unit/test_docs_map.py`;
`tests/unit/test_documentation_api.py` (new exports); `python -m tests.prose` and `--update`;
`render_for_reader_review.py` (main path at most 2,000); the full reader review (new page);
`nox -s docs`. No study: docs and a dataset only; nothing under `src/cleverly` outside `datasets/`
changes.

## 9. Code defects found

| id | defect | evidence | route |
| --- | --- | --- | --- |
| D1 | Every held-out curve check fails on a categorical modifier stored as text: `calibration()`, `risk_comparison()`, `stability()`, `modifier_stability()`, `targeting_curve()` and `assess(include_refits=True)` raise `DataError: the modifier column 'home_support' is not in the rows given`. `_CurveDiagnostics._frame` (`src/cleverly/_curve_assessment.py:678`) rebuilds the rows from the encoded covariate matrix (`data.covariate_names` = `age, discharge_risk, home_support__family, home_support__paid carer`), so the modifier's own column is gone. Integer-coded levels work (probe `p5.py`: calibration slope 0.75) | `p5.py`, `p7.py` | **X123** (a public call the API does not reach); add a regression test with a string-level `Indicators` curve. Not in-row: it changes `src/` and needs its own review |
| D2 | `curve.plot()` and `plotting.curve()` refuse a curve whose only modifier is categorical ("not a continuous modifier"), so a group-effects curve has no figure of its own (a forest of the coefficients is the stand-in) | `p8.py` | **X123**, low priority: a by-level dot-and-interval plot with the band. The page uses `plotting.forest(fit)` meanwhile |
| D3 | The examples contract in `docs/README.md` has no row for the conditional-effects reference, and the reference links no tutorial | `docs/README.md:22-36`, `grep examples/ docs/technical-reference/conditional-effects.md` | in-row (docs), section 7 |

## 10. Open questions

| # | question | recommendation |
| --- | --- | --- |
| Q1 | Stem: `subgroup-effects` or `effects-by-group`? | `subgroup-effects`: the reader's own word |
| Q2 | Keep `assess_score` and `targeting_curve` out, as X121 (c) decision 6 recorded? | Yes; link `conditional-effects.ipynb`. With text levels they would also hit D1 |
| Q3 | Wait for D1's fix before writing the page? | No. The page does not need the held-out checks (experimental for a projection); add a calibration line in a later pass once X123 fixes D1 |
| Q4 | Sensitivity on the main path or under Go deeper? | Main path while the budget allows; move only under the outline's condition |
| Q5 | Include the `strata=` lesson? | Yes: `strata=` has its own study rows and no tutorial, and the lesson is one cell |
| Q6 | Seed and n | n = 8,000 (the test has power on most draws; fits under 1 s); pick the seed by the rule "the first seed from 1 whose draw shows the sweep's typical story", stated in the probe log, not by a favourable miss |
