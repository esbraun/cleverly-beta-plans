# Tutorial review: docs/examples/longitudinal-survival.ipynb

Thread: "Review survival tutorial" (Eric's tutorial standard, 2026-10-15 19:59). Owner: this thread.

## Teaching objective

Estimate the effect of repeated navigation on 60-day readmission when death competes and
disenrollment censors, and show why the readmission incidence must be read with the death
incidence and event-free survival. Failure mode (index row): coding death as censoring answers a
hypothetical question about a world without death.

## Audit of the current page (main e61f196)

| # | finding | kind |
| --- | --- | --- |
| A1 | Two unrelated synthetic laws glued together. Part 1 (plan exit, death counted as exit, loss of tracking censors) and part 2 (readmission, death competes, disenrollment censors) contradict each other on what disenrollment is. The page admits it ("In a real plan, readmission does not end enrollment"). The competing law is the plan-exit law split by cause, so part 1 adds no identification lesson | narrative, realism |
| A2 | No DAG. Time-varying confounding (identified_needs caused by navigation_p1), informative censoring (enrollment depends on age, navigation, needs), and a competing event are the whole identification argument | missing |
| A3 | Repeated-sampling claims rest on a review probe (800 draws), not a registered study: interval misses per draw, probe coverage, "below on every draw", "800 of 800 draws" | unsupported under the project rule |
| A4 | API tours: protocol field-by-field table, summary-line table, support-column table, survival-scale curve walk-through, delta-method vs RegimeContrast note | scope |
| A5 | The question is stated after the data; no explicit estimand formula; no statement of which assumptions need judgment, except partially in step 5 | structure |
| A6 | Clustered in-sample survival fits get the RM42b experimental label (4 fits); clustering is not part of the lesson | incidental |
| A7 | Links into longitudinal-tmle.ipynb anchors, which X42 replaces | maintenance |

Correct and kept: the cause-specific recursion; incidence_total and event-free survival from the
summed influence curves; the death-as-censoring recoding K_k = C_k (1 - D_k) and its functional by
quadrature (exact, verified in the callback); its dependence on the within-period order; the
sensitivity benchmark; the registered-study citations.

## Revision plan

1. One law (make_longitudinal_competing, n = 4,000, seed 53), one question: readmission by 30 and
   60 days under "offer navigation at each decision" against "never", death competing,
   disenrollment censoring. Drop the plan-exit law, its clustered fit, and the survival-scale walk.
2. Open with the situation, a parent table DAG, the estimands F_R^a(t), F_D^a(t), S^a(t) with
   formulas, the reason a simpler estimand fails, and the assumptions split into checkable or not.
3. Method table: each feature tied to a feature of the problem.
4. Comparisons kept: naive follower shares (confounding; flips the 30-day readmission sign on this
   draw), death as censoring (a different estimand; truth computed exactly). Each states its
   estimand and mechanism first.
5. Validation: truth on this draw (labelled as one draw), score check, support report, covariate
   benchmark, registered competing-risk and survival studies with their limits. No probe numbers.
6. Interpretation section that returns to the program decision.

## Cross-cutting findings (for the coordinator to route)

| file | owner | change |
| --- | --- | --- |
| docs/examples/index.md row "Time-to-event outcomes" | quickstart/index thread | situation column says "plan exit, then readmission and death"; becomes "readmission, with death as a competing event and disenrollment as censoring" |
| docs/examples/index.md outcome table ("plan exit, readmission, or death") | quickstart/index thread | "readmission or death" |
| docs/examples/survey-nonresponse.ipynb where-next ("where plan exit is the outcome") | survey-nonresponse thread | plan exit is no longer the outcome; point at death as a competing event instead |
| reviews/notebook-review/probes/longitudinal-survival*/ | none (historical) | the page no longer cites these probes |
