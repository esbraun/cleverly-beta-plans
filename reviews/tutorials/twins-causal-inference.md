# TWINS tutorial review (Eric's tutorial standard, 2026-10-15)

Thread: "Review TWINS tutorial". Notebook: `docs/examples/twins-causal-inference.ipynb` in
esbraun/cleverly-tmle. Branch `claude/project-thread-ek4gbk` in both repos.

## 1. Intended lesson (before)

"From association to TMLE with the TWINS data": take a real data set, ask the effect of low birth
weight (< 2,500 g) on first-year mortality, build g-computation / IPW / TMLE by hand, check the hand
TMLE against the package, run CV-TMLE with a Super Learner, assess, run omitted-confounding
sensitivity, report RD and RR, then add a semi-synthetic two-time-point LTMLE with known truth.

## 2. Audit against the standard

| standard item | finding | severity |
| --- | --- | --- |
| realistic causal question | The notebook states its own question is not a credible causal question: low birth weight has no well-defined intervention (consistency fails), gestational age is an omitted common cause (exchangeability fails), and co-twin interference is doubtful. Every estimate is "illustrative". The page therefore teaches method mechanics on a question the reader is told not to believe. | blocking |
| DAG | None. The roles of gestational age, pregnancy complications and birth order are argued in prose only. | major |
| estimand before software | Estimand is stated in section 5 after the protocol code; no reason given why the ATE (rather than an effect among the exposed) answers the scientific question. | major |
| method justification | "Why this method" is a generic TMLE paragraph plus a 10-row glossary. Cross-fitting, Super Learner and clustering are not tied to features of the problem. | major |
| comparisons | (a) g-comp / IPW / hand TMLE / package TMLE / SL CV-TMLE on real data: no known truth, no designed reason for them to differ; they agree to 0.001 and the page itself says the agreement shows nothing. (b) Hand TMLE vs package: an implementation check, not a lesson about the question. (c) Within-pair discordant contrast: different estimand and population; the page says so and then plots it beside the ATE. (d) LTMLE vs naive on a semi-synthetic law: the page's own probe shows the law cannot separate them (interval contains both on 55-56 of 60 draws). All four fail "include a comparison only when it teaches a real distinction". | blocking |
| scope | Section 11 (semi-synthetic LTMLE) is unrelated to the real-data question; it is a feature tour. Long output narration tables in every section; RM15 history; probe references to `reviews/notebook-review/...`. | major |
| validation | Correctly avoids claiming causal validity; but the "How far to trust this" table cites studies whose laws differ (clusters of ten, exact propensity) and says so. Acceptable shape, but it covers the wrong question. | minor |
| interpretation | Section 10 RD/RR is sound. Takeaways are generic statements about TMLE. | minor |
| data source | Pinned CEVAE commit, README quoted correctly. The CEVAE repository has no LICENSE file; the underlying NBER/NCHS linked file is public-use (to be confirmed by research session). | minor |

Correctness checks of the current code: no defects found in the hand TMLE, the bounds or the
clustering. The defects are in the choice of question and the comparisons, not in the arithmetic.

## 3. Deliverable (cleverly-tmle PR #334)

**Teaching objective.** Show how to go from a real perinatal question to an ATT, why the crude
difference is confounded, why the adjustment set stops before birth weight, and what the data can
and cannot establish about the answer.

**Principal problems found.** See section 2: the old question was not causal by the page's own
account; its comparisons had no designed mechanism; a semi-synthetic LTMLE section was a feature
tour; no DAG; the estimand came after the software.

**Revisions.** New question: the effect of maternal smoking during pregnancy on twins' first-year
mortality among smoking mothers (ATT = E[Y | A=1] − E[Y⁰ | A=1]). Unit = pair, outcome = share of
twins who die (so mean = per-child risk; no cluster). Text DAG with C, A, M, U, Y and a row per
arrow or absent arrow (incl. no U → A, no A → C, the two selections). Cohort: state-years that
collected the tobacco item per the NCHS guides (1989 p.9, 1990 p.12, 1991 p.9), then stated status
only: 51,874 pairs. Removed: hand-built estimator ladder, hand-vs-package check, within-pair
contrast, semi-synthetic LTMLE, 10-row glossary, probe references.

**Why the method.** Stacked CV-TMLE for the ATT. Super Learner (quasi-binomial GLM + Poisson
booster; logistic + booster) because 18 mostly categorical covariates have unknown interactions;
3-fold cross-fitting because the booster is data-adaptive (rate condition stated); logistic
fluctuation with q_bounds (0, 1) for a bounded share; the ATT needs overlap only where smokers are.

**Comparisons retained.**
1. Crude (0.0078) vs ATT (0.0014): different estimands by design; both share E[Y|A=1], so the gap
   is the change in the comparison risk (0.0348 → 0.0412). Mechanism named first (marital status,
   education: both confounder conditions shown; birth order biases the other way). One data set:
   no general claim.
2. Birth-weight-stratified risks (descriptive, child-level, no inference): the sign reversal
   motivates excluding M; collider bias is "one explanation" (Hernández-Díaz et al. 2006).
3. Over-adjustment refit without alcohol, diabetes, lung/heart/kidney disease: 0.0014 → 0.0022,
   about a third of an SE; direction cannot separate over-adjustment from confounding.

**Validation evidence used.** Score equation passed; overlap table, histogram and truncation curve
(estimate 0.00144–0.00150 over five bounds); nuisance diagnostics (propensity calibration slope
1.07 flagged and discussed); omitted-variable bound with a benchmark (education + marital status:
cf_y 0.0003, cf_d 0.0848; at those strengths with ρ = 1 the 95% bound admits the crude
difference); registered study: stacked point-treatment CV-TMLE, bounded continuous law, att row,
coverage 0.9425, SE ratio 0.9956 (n = 1,000, ten folds, GLM nuisances). No study covers the Super
Learner, three folds, a rare outcome, or n = 51,874; the page says so.

**Unresolved assumptions and limitations.** No unmeasured confounding (the bound shows a confounder
as strong as the benchmark could hide an ATT as large as the crude difference); smoking record
accuracy; consistency across versions of "no smoking"; no A → C for three items; selection on
live birth and on unequal birth weight (the source dropped equal-weight pairs; cannot be measured);
pairs with unstated status. Propensity calibration slope 1.07 remains flagged.

**Files changed.** docs/examples/twins-causal-inference.ipynb; docs/references.md (TWINS section);
tests/unit/tutorial_semantics/twins_causal_inference.py.

**Checks.** ruff check/format on the tree; mypy on the changed test module; documentation suites
(runtime, prose, links, api, execute_notebook): 2,721 passed; prose gate advisory-only and ledger
unchanged; nox -s docs: only the offline intersphinx warnings (same as #319). Full fast suite: CI.

## 4. Cross-cutting findings (routed to the quickstart/index thread)

1. `docs/examples/index.md` "Real data" paragraph still describes the old notebook. Proposed text:
   "The TWINS analysis is the only real-data example. It estimates the effect of maternal smoking
   on twins' first-year mortality among smoking mothers, and it shows why the crude difference is
   confounded and why the adjustment set stops before birth weight."
2. The CEVAE repository has no LICENSE file. Pages that use its TWINS extraction should cite the
   NCHS linked files and the NCHS data-use rules as the primary source.
3. `cleverly` prints `outcome family: gaussian` for a bounded share fitted with q_bounds (0, 1).
   The label is correct but reads as a modelling choice; a summary line naming the bounded scale
   would help tutorial readers.
