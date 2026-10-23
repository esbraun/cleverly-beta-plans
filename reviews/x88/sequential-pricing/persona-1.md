# Persona review 1: sequential-pricing.ipynb (second draft, after accuracy review 1)

A fresh data-scientist persona read only the reader view and the tells table.

## Result

- Quiz: Q1, Q2, Q3, Q6, Q7 correct and cited. Q4 correct. Q5 partly: the page did not show how to
  write a band or a plan for one's own data, and the hard-coded band limits in later cells had no hint.
- At a glance gave the answer before any code; it lacked the revenue unit and a definition of "range".
- Headings: the structure read as answer, setup, naive pitfall, method, results, regression pitfall,
  extension, diagnostics, limits, conclusion. Four headings did not predict their content: "Why a
  simple comparison misleads" (no naive estimate), "Set up the analysis", "Effect on renewals" (also
  the method), "Check the fit" (expected goodness of fit).

## Blocking flags and fixes (third draft)

| flag | fix |
| --- | --- |
| title: "range" undefined; revenue unit | "band of prices the engine allows"; "in price units" |
| plan: "price gap" undefined | the band's middle and the price gap defined in the plan text |
| plan: why the one-to-one condition matters | "which the method cannot weight: it needs each piece of a rule to be one-to-one" |
| association: "confounder" undefined | "a variable that changes both the price and the renewal" |
| protocol: why fill it; which lines | "The fit runs without one, but then a result cannot say what it estimates"; the ID line read |
| identify code: how to write a band and a plan | a commented month-1 band and rule, which the slow tier executes and fits against the page's estimate |
| identify output: nuisances and the rest | `required nuisances` read as the helper models; the rest named as the formal assumptions |
| ltmle: TMLE unexpanded | "longitudinal targeted maximum likelihood estimation (LTMLE)" |
| ltmle: cross-fitting undefined, the cost of turning it off | code comment: all rows suit few-parameter models; flexible learners need CrossFitting(n_folds=5), out-of-fold predictions |
| ltmle output: max weight, g_bounds unread | read in ltmle-reading |
| revenue: "supported" contradicts the reading | "The study behind `supported` measures revenue only for the rise's mean, with a correct outcome model" |
| revenue: why a wrong model; is -0.31 trustworthy | "to show what a wrong outcome model costs"; bias about a sixth of the spread, on the main path |
| weights: no rule of thumb | "Compare the effective sample size with the sample: a small share means the answer rests on a few subscribers" |
| other-estimators: SDR, "regular" | expanded and glossed |

## Tells and minor flags

- Narration ("The graph shows ...", "The code fits ..."): partly kept where it names what the code does;
  "The tables compare ..." replaces the association narration.
- The support-reading table restated the output: replaced by one sentence of the moves.
- Defensive caveats: the score-equation caveat moved to Details; "One simulated sample" kept once in the
  conclusion (R10).
- Headings: "Why engagement makes the comparison hard"; "Check the weights and the models".
- Minor: `kish_ratio` renamed `ess_ratio`; `ey_`/`ate_` keys read; "about 10.5 points"; "the same
  subscription retailer" in where-next. Retained: roadmap codes in links (the roadmap names them).
