# Accuracy review 1: sequential-pricing.ipynb (first draft, cleverly-tmle 5db70813)

Reviewer: a fresh accuracy reviewer with full repository access. Verdict: REVISE (key: APPROVE WITH
CHANGES). Three blocking findings, eleven minor.

## Key and Q7

Q1, Q2, Q3, Q5, Q6 correct and supported. Q4: add the condition that the engine prices across the
whole band (finding 6). Q7 is page-specific and not easy; grade it correct only when both halves are
answered; note that the both-held value is the regression's limit (probe limit -0.0801 at
n = 400,000); drop "interval about three times as wide" from the required elements.

## Findings and fixes (second draft)

| # | class | cell | finding | fix |
| --- | --- | --- | --- | --- |
| 1 | blocking | ltmle-reading | "does not cover these exact models or plans" contradicts method-evidence: the G39 primary cell measures both plans on this law | "The label does not look at the models or the plan, so it says nothing about this exact fit", pointing to How we know the method works |
| 2 | blocking | assessment-reading | "score_equations ... did its job" reads as no bias | "means the correction step converged at each month, which does not show that the estimate is unbiased" |
| 3 | blocking | plan | the refusal was given a data reason; it reads the declared band | "A plain 12% rise would assign prices above the band's top, so the fit refuses it" |
| 4 | minor | plan | the page's plans never said to meet the one-to-one condition | added "This page's plans keep the engine's price instead, so each piece is one-to-one" |
| 5 | minor | ltmle-heading | "the same on every computer" overstated | "lets the fit converge, so the largest weights barely change between computers" (now a code comment) |
| 6 | minor | identify-reading | positivity guaranteed by declaration alone | "As long as the engine prices across the whole declared band" |
| 7 | minor | title | the understating regression includes engagement | "on the prices and engagement scores ... holds later engagement and the engine's later prices fixed" |
| 8 | minor | refute-heading | subset reference is sampling 7,000 of these 10,000 | reworded |
| 9 | minor | method-evidence | learned ratio also in the revenue cell; fragile count | "means under the rise (renewal and revenue)"; count dropped |
| 10 | minor | interpret | sequential randomization narrowed | "every common cause of a price, the later engagement and prices, and the renewal" |
| 11 | minor | sensitivity | an unlogged input matters only if it also affects renewal | "that also affects renewal" |
| 12 | minor | title | "Nobody randomized" beside "draws a price" | "No experiment set the prices: the engine's draw depends on what it knows about each subscriber" |
| 13 | minor | failure-mode-reading | causal link inverted | "Even correctly specified, the regression converges to that value, so more data cannot close the gap" |
| 14 | minor | support-heading | the plan never sends a price past the top | "would push more prices past the top of the band, and there the plan keeps the engine's price" |
| - | optional | refute-reading Details | donor nearness is by position in the band | "previous-month position" |

Dropdowns: no main-path explanation in a dropdown. The other-estimators table and the placebo donor
description are accurate.
