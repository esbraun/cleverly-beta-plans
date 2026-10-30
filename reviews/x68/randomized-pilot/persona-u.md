# Persona review (u): randomized-pilot

Persona: data scientist, five years of Python/pandas/scikit-learn, knows regression, CV, CIs,
p-values; no formal causal inference; never used `cleverly`; must explain the result to a manager
tomorrow. Read only the reader render and the tells table.

## 1. Flags

### Blocking

| # | cell | quoted text | why |
| --- | --- | --- | --- |
| B1 | refutation (output) / refutation-reading | `scatter ~ 0.01358` in the `expectation` column | The reading explains the ratio 0.80 but never says what 0.01358 is (the standard error scaled to a 70% sample?) or how it relates to `refuted_sd` 0.0108. I cannot check the ratio myself from the table. |
| B2 | comparison (code comment) | "Two targets are signed, so they need regressors; this is the setup the simulation study checked." | Why three `reduced_*` learners exist, and why two are `LinearRegression` and one `LogisticRegression`, is given in library-internal terms ("outcome residual on the chance", "weighting error", "signed targets"). If I wanted to run DR-TMLE on my data I would not know whether to change these lines. |
| B3 | estimate-heading / estimate-reading | "`CrossFitting(enabled=False)`: each model is trained and used on all rows" ... "a flexible model trained and used on the same rows can overfit, which biases the estimate and makes the interval too narrow" | "Out-of-fold predictions" is used from the estimate-heading on but only explained by its failure mode two cells later. I know cross-validation, but the page never says that out-of-fold here means each row's prediction comes from a model fit without that row. The step's purpose (why turn it off here) is clear only after the reading. |
| B4 | estimate-reading | "A correctly specified fitted treatment model (unlike the one in the next section) can give a slightly less variable estimate, but its printed interval is no narrower, so you would not see the gain." | A surprising claim in the main text with no plain reason; the reason (its reported standard error is too large) is only in the Details block. As written it reads like a contradiction of "use the recorded chances". |
| B5 | assessment (code) | `assessment.report("nuisance_models")`, `nuisance.summary().reading` | "nuisance" is library vocabulary with no plain meaning on the page. The heading says "Check the fit"; I guess it means the outcome and treatment models, but the page never says so. |
| B6 | step-bound-heading | "adjusts the outcome model's predictions until the weighted average of their errors is zero ... `iterate=\"best\"` reports the step whose remaining error is smallest" | "Remaining error", "stopping rule", "line search" and `bounded.fluctuations["mean"]` are not defined. Purpose is stated (match `tmle3`), so this is blocking only for a reader who needs it, but the output `reached its stopping rule: True` has no reading of what the rule is. |

### Tells

| # | cell | quoted text | tells row |
| --- | --- | --- | --- |
| T1 | estimate-heading, estimate-reading, Details, failure-reading, interpret | "with recorded chances it does not need to be right"; "the interval is valid in large samples even though the outcome model is wrong"; "consistent for any limit of the outcome model"; "Recorded chances make the treatment model right by construction, so the outcome model can be wrong"; "its interval holds even though the outcome model is too simple" | repeated defensive caveats (the same point five times) |
| T2 | at-a-glance, data-heading, data comment, estimate-reading, comparison-reading | "the interval contains it"; "which contains the true 0.142"; "every interval contains the truth" | repeated caveats/restatement of the known-truth check |
| T3 | estimate-reading | "The estimate is 0.152, with a standard error of 0.021 and a 95% interval of 0.112 to 0.193" | output restated digit by digit (already in At a glance and the printed table) |
| T4 | refutation-reading | "The shuffled offer gives an estimate of 0.0002, far below one standard error, and the noise column moves it by 0.0037 standard errors. The 70% refits spread ... (a ratio of 0.80 ...)" | output restated; three numbers where one conclusion fits |
| T5 | assessment-reading | "The last line printed above is the library's reading of the model checks: it means they found no problem they can detect." | narration of the page / restated output; abstract vocabulary ("the library's reading") |
| T6 | refutation-reading | "All three readings look as they should." | abstract vocabulary ("readings"); generic signpost |
| T7 | estimate-reading | "With them, the interval is valid in large samples even though the outcome model is wrong. This needs a simple outcome model like this one, or out-of-fold predictions: ..." | stacked qualifiers in the main reading (large samples + fixed form or out of fold + no overfitting) |
| T8 | at-a-glance | "## At a glance" | same template on every page (heading mold); wording itself is fitted to the page, so mild |

### Minor

| # | cell | quoted text | note |
| --- | --- | --- | --- |
| M1 | title / at-a-glance | "navigation offer", "navigation program" | What navigation is (bedside plan plus two calls) only arrives in the plan cell. |
| M2 | at-a-glance | "the answer leans on the pilot having used the recorded chances; if staff overrode the draw, it fails" | "fails" is vague: biased? invalid? |
| M3 | plan | "the analysis adjusts for the risk score that defines it" | The graph's confounder is R (high_risk), but the code adjusts for `discharge_risk`, not `high_risk`. One sentence saying why the score is enough (R is a function of it) would help. |
| M4 | protocol-heading | "The description is optional and does not change the estimate" | Then why spend a long cell on it? A reader in a hurry will skip it; say what goes wrong later without it. |
| M5 | identify-heading | `study.identify(...)` "writes down what must be true for the answer to be causal" | Fine, but "identify" is library vocabulary; this cell also has no heading of its own, so the step sits under "Set up the analysis". |
| M6 | identify-reading | "need judgment, which the [shared study design](index.md#...) supports" | Sends me to another page for the judgment I must defend to my manager. |
| M7 | estimate (output) | `Treated share: 0.504`, `p-value <0.0001` | No reading; I assume p-value against zero effect. |
| M8 | Details (estimate) | "beyond its leading term", "consistent for any limit of the outcome model" | Statistician wording; acceptable in Details. |
| M9 | failure-mode (code) | `with thread_limit():` "One CPU thread ... as cleverly uses for its own" | Why this matters is unclear; it reads as noise in a teaching cell. |
| M10 | failure-reading | "and that is luck" | Fine, but the 61-of-200 figure is the real point; it is also in the Details. |
| M11 | comparison-heading | "DR-TMLE has been checked in sample and adaptive IPTW with out-of-fold predictions, so each is paired with a TMLE fit in the same form." | "checked" means validated by a simulation study; took two reads. |
| M12 | comparison-reading | "in every situation an analyst can name in advance, TMLE's interval is valid or too wide whenever DR-TMLE's is valid" | Hard to parse. |
| M13 | method-evidence | "The adaptive IPTW study uses ten folds where this page uses five." | Why I should care is not said. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Whether offering the navigation program (bedside plan plus two navigator calls) to every eligible
patient going home from hospital, rather than to no one, would change the share of patients with a
successful 30-day transition (score at least 0.7 of the maximum): the average treatment effect.
Cells: title, at-a-glance, plan.

**Q2. The answer, with uncertainty, for a manager.**
Offering navigation to everyone would raise successful 30-day transitions by about 15 percentage
points, with a 95% interval of roughly 11 to 19 points; the interval reflects sampling noise only.
Cells: at-a-glance, estimate (output), interpret.

**Q3. Why is the simple comparison wrong here?**
The pilot gave high-risk patients an 80% chance of the offer and others 20%, and high-risk
patients succeed less often (0.422 vs 0.588). So the offered group is mostly high-risk, and the raw
difference (-0.006) mixes the offer's effect with the groups' baseline difference (confounding),
even though the draw was random. Cells: at-a-glance, association-heading, association (output),
association-reading.

**Q4. What must be true, and which can the data not check?**
Four conditions: well-defined treatment (an offer always means the same plan and calls), no
interference (one patient's offer does not change another's success), no hidden confounding (given
the adjusted columns, who got the offer is unrelated to potential outcomes), and overlap (everyone
had some chance of each option). The data can check only overlap, and only partly; the other three
cannot be checked. No hidden confounding and overlap hold by design if staff followed the recorded
draw; the first two need judgment. The answer also assumes discharges are independent (no shared
navigator teams). Cells: identify (output), identify-reading, at-a-glance, interpret.

**Q5. Which lines to change for my own data?**
The data cell (replace `make_randomized_pilot` with `pd.read_csv(...)`, drop every line using
`truth`); the `covariates` list in the association cell; the protocol cell (build
`cleverly.StudyProtocol(...)` with the ten fields); the `PointTreatment` call in the identify cell
(outcome, treatment, adjustment, and the two `treatment_probabilities` columns); the outcome learner
in the estimate cell, with `CrossFitting(n_folds=5)` if it is flexible. The association cell's
`groupby("high_risk")` is specific to this data, and the page gives no hint for it. Cells: data,
association, protocol, identify, estimate (code comments).

**Q6. What should you not conclude?**
Not the effect of completing the calls (it is the effect of the offer); not the effect at other
hospitals; not a valid interval if staff overrode the draw or if navigator teams are shared; not
how the method performs in general from one simulated sample; and the page does not run a
sensitivity analysis for missing confounders. Cells: interpret, at-a-glance.

**Q7. What do recorded chances buy over a fitted model of who got the offer, and are they always the least variable?**
They make the treatment model right by construction, so the analysis needs no estimate of anyone's
chance of the offer and its estimate and interval stay valid in large samples even with a wrong
outcome model (provided it is fixed-form or fitted out of fold). A wrong fitted treatment model
plus a wrong outcome model gave a biased estimate (0.095; 61 of 200 intervals covered vs 186). They
do not always give the least variable estimate: a correctly specified fitted treatment model can
give a slightly smaller true spread, but its reported standard error is too large, so its interval
is conservative and no narrower. Cells: estimate-heading, estimate-reading, Details (estimate),
failure-mode, failure-reading, interpret.

## 3. Structure

From the headings alone: title (the question and the design) → At a glance → The question → The
data → Why a simple comparison misleads → Set up the analysis → Estimate the effect → What if you
fit the chances instead of using the recorded ones? → Check the fit → Try to break the result →
What we can and can't conclude → Go deeper (How we know the method works; Two other estimators that
use the recorded chances; A smaller correction step) → Where to go next.

Headings that did not predict their content:

- "The data" opens with a reproducibility note and the import cell before any data.
- "Set up the analysis" also holds the identification step (the conditions the answer rests on),
  which has no heading; I would not look there for the assumptions.
- "A smaller correction step" does not say it exists only to match `tmle3`; from the heading I
  expected a recommendation.

"At a glance" gave the answer (0.152, 95% CI 0.112 to 0.193, about 15 points), the reason the raw
comparison misleads, and the main caveat, all before any code. Yes.
