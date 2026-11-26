# X122 part (e): reader review of `docs/examples/learner-choice.ipynb`

New page, so the claim ledger records the page's claims with their evidence rather than the fate
of a previous page's claims.

## Answer key

Q7 (page-specific): The screen dropped two real confounders, yet the screened estimate stayed
near the unscreened one. Why, and what does the screened fit's validity then rest on?

- Answer: the screen is a straight-line lasso that drops `medication_burden` and `age` because
  they reach the score along curves and an interaction; the boosted outcome model still follows
  those curves, so the estimate barely moves (0.1708 vs 0.1732; over 200 draws the shift
  averages 0.0025 in either direction). Once a confounder is dropped from the treatment model,
  the estimate is right only if the outcome model is, and the interval loses its guarantee,
  because it would need the outcome model to be more accurate than a flexible model can promise.
  Screening also did not narrow the interval. Cells: screening-heading, screening-reading,
  interpret.

Q1. Would offering navigation to every eligible patient raise the 30-day transition score, and
which prediction models to use for that estimate. Cells: At a glance (text), plan.

Q2. About 0.17 on the 0-to-1 score, 95% interval 0.155 to 0.192, where patients not offered
averaged 0.398 (sampling variation only; needs both models reasonably accurate). Cells: text (At a glance), declared-fit-reading, interpret.

Q3. Staff offered navigation more often to patients who score higher anyway, so the naive gap
(0.192) exceeds the true effect (0.163). Cells: association-heading, association-reading.

Q4. No unrecorded common cause, one meaning of the offer, no interference, overlap; and for the
interval, both models reasonably accurate, large sample, independent patients. Only overlap can
be partly checked (Check the fit). Cells: identify-reading, declared-fit-reading,
assessment-reading, interpret.

Q5. The data-loading line and the `covariates` list (data), the outcome and treatment names
(identify), the candidate lists (declared-fit), `min_retain` (screening). Cells: data, identify,
declared-fit, screening comments.

Q6. Not general method performance (one simulated draw); not that screening is safe or narrows
the interval; a zero weight does not mean a candidate predicts badly; risks are not comparable
across the two models; the break-the-result checks cannot detect a missing confounder; the
`descriptive` verdicts are not passes. Cells: interpret, screening-reading, weights-reading,
refutation-reading.

## Claim ledger (evidence)

| cell | claim | evidence |
| --- | --- | --- |
| text | estimate 0.174, CI 0.155 to 0.192, truth 0.163; the headline does not screen | declared-fit output |
| plan | correction step nudges the outcome model with weights larger where the patient's actual option was unlikely | TMLE clever covariate A/g - (1-A)/(1-g) |
| screening-heading | a column that predicts only the offer makes weights more extreme without removing bias | point-treatment-tmle.md#covariate-screening (Brookhart; Shortreed and Ertefaie) |
| default-fit-reading | held-out scoring gave the default booster weight 0.09; use the default with no view of candidates | default-fit output |
| plan-fits / declared-fit comments | q_bounds is the outcome's range, dropped for a yes-or-no outcome; clip matches it | `Targeting` docstring (methods.py) |
| assessment-reading | both groups get probabilities over nearly the same range | overlap figure |
| data-reading | all four covariates affect offer and score along curves and interactions | `cleverly.datasets.navigation_data` generator |
| plan-fits-reading | 180 candidate fits (once per fold per model, 3 candidates on 5 inner folds plus a refit), a 5-fold search inside every lasso | plan-fits output; callback |
| plan-fits-reading | (removed in round 1: the 30 to 120 s figure is not in the user guide and described the 10-fold default) | accuracy-1 M1 |
| plan-fits-heading | Super Learner: weights zero or more summing to one, minimizing cross-validated risk | `SuperLearner` meta-learners `cc_ls` / `nnloglik` |
| declared-fit-heading | three candidates per model; 3 inner folds instead of 5 cut 180 to 120 candidate fits | declared-fit output; callback |
| association-reading | naive 0.192 above truth 0.163 because staff offered patients who score higher anyway | association output; generator |
| identify-reading | four conditions; only overlap partly checkable ("No choice of model repairs the other three" dropped in round 2, redundant with interpret) | identify output |
| interpret | 0.17, CI 0.155 to 0.192, untreated mean 0.398; conditions; screened interval has no guarantee | outputs; covariate-screening section |
| declared-fit-reading | interval covered truth in 190 of 200 repeats | probe summary.log; callback `_QUOTED` |
| declared-fit-reading | interval valid in large samples when both models reasonably accurate, independent patients | technical-reference/cv-tmle.md |
| weights-reading | outcome: boosting 0.74, splines 0.26, linear 0; treatment spread, splines 0.41 | weights output; callback |
| weights-reading | zero weight = adds nothing given the others; risks comparable only within a model | meta-learners `cc_ls` (outcome) and `nnloglik` (treatment) on the simplex; log loss vs MSE |
| weights-reading | outcome blend near the best mix in large samples; treatment (log loss) version unverified | nuisance-learners.md#what-the-oracle-result-covers |
| default-fit-reading | default booster worst treatment risk 0.7301; 15 leaves, 200 rounds, no early stopping | default-fit output; `default_library` source; callback |
| default-fit-reading | whole-sample risks differ from the full fit's fold-averaged ones | construction |
| screening-heading | screen = lasso of score on columns with the offer held fixed, per training set | `screen_by_outcome`, `_screening` in estimators |
| screening-reading | lasso keeps 2 columns; floor adds record_09, record_17 in lasso entry order; default floor 24 of 24 | screening output; callback |
| screening-reading | mean absolute shift 0.0025; validity rests on outcome model; interval loses its guarantee (needs o_P(n^-1/2) outcome error); interval did not narrow | probe summary.log; point-treatment-tmle.md#covariate-screening |
| screening dropdown | 147 / 162 drops; diff SD 0.0032; SE ratio 1.02; bias -0.0016 / -0.0018; coverage 192 / 193 | probe summary.log; callback `UNPRINTED_DECIMALS`, `_QUOTED` |
| assessment-reading | min probability 0.1488, slope 1.00, ESS 92% / 95% (R² print removed in round 2) | assessment output; callback (no attention) |
| sensitivity-reading | RV 0.451 / 0.417; weaker on both sides cannot erase | sensitivity output; point-treatment example |
| refutation-reading | placebo -0.0037, rcc 0.1741, subset 0.0055 vs 0.0061; descriptive because no calibrated cell uses these blended models | refutation output; `validation/_interpretation.py` `_POINT_CELLS`; refuter-calibration-point.md |
| method-evidence | no study covers these blends, the default library without teams, or the screened interval | method-evidence pages listed |
| discrete-reading | 0.1754; weights count folds: outcome boosting 5/5, treatment splines 4/5; all three treatment risks close | discrete output; callback multiples of 1/5 |
| sensitivity-heading/reading | RV as a share of remaining score variation and of weight variation; on the point-treatment page a confounder as strong as discharge_risk or medication_burden would not erase the effect | point-treatment-tmle.ipynb sensitivity-reading (shift at most 0.0474, lower limit 0.1098) |
| assessment-reading | warning signs: patients at the cap, effective sample sizes far below group sizes | point-treatment-tmle.ipynb assessment-reading |

## Rounds

### Round 1 (2026-11-26)

- Mechanical report: PASS (1,991 words).
- Persona: 13 blocking, 11 tells, minors. Quiz Q1 to Q7 answered with cited cells; Q2 lacked a
  baseline; Q5 lacked protocol and q_bounds hints.
- Accuracy (reader-review-e-accuracy-1.md): key changes; 1 blocker (refutation reason), 3 major
  (30 to 120 s source, 0.0003 mean shift, weakened screened-interval condition), 4 minor.
- Note: the persona round ran in parallel with the key approval; the key's Q7 was kept and its
  answer corrected to follow the fixed page, so round 2 tests the corrected key.

Fixes: TMLE spelled out; confounder defined in At a glance; the headline marked as unscreened;
correction step explained; `identify` defined; protocol and q_bounds comments; baseline 0.398
printed; default-fit next step; cap and warning signs; robustness value defined as shares, with
the point-treatment benchmark; narration and restated output trimmed; B1, M1 to M3, m1 to m4
fixed; probe prints the mean absolute shift (0.0025), quoted by the callback.

Retained persona flags with reasons: the protocol's own fields (Intercurrent events etc.) are
explained on the point-treatment page the cell links, which every navigation page shares; the
methods table in the identify output is library output the page does not use; the
shared heading skeleton is the house template (guide R2).


### Round 2 (2026-11-26)

- Mechanical report: PASS (1,994 words).
- Persona (fresh): quiz Q1 to Q7 correct with cited cells; At a glance gave the answer. Blocking
  flags fixed: figure reading, default-library advice, covariate rule (code comment), q_bounds for
  other outcomes, the unread R² print removed, narration in plan, baseline labelled "for scale".
- Accuracy (reader-review-e-accuracy-2.md): key approved; ledger fixed here; M1 (benchmark
  claim) and M2 (weights for the option a patient got) fixed; m1 "still works" replaced by the
  0.09 weight; n1 q_bounds comment covers a yes-or-no outcome.
- Retained persona flags, with reasons: the protocol fields, the identify methods table and the
  "estimating equations" line are library output shared by every navigation page and explained on
  the point-treatment page the cells link; CV-TMLE and clusters appear only in the Go deeper
  evidence table, as link names to the technical reference; when to screen: the page states the
  default floor keeps every column at this size and that screening did not help here, and the
  reference page holds the floor rule; the heading skeleton is the house template (guide R2).

### Round 3 (2026-11-26): stop after three rounds

- Mechanical report: PASS (1,983 words after the round-3 edits).
- Persona (fresh): quiz Q1 to Q7 correct with cited cells; At a glance gave the answer. Its one
  objection there, the screening sentence, is removed. Also fixed: the screening recommendation
  ("on data like these leave it off"), the plain reason the screened interval loses its guarantee,
  the "floor" wording, the interpret comma splice.
- Accuracy (reader-review-e-accuracy-3.md): 0 open findings; ledger nit fixed here. The round-3
  prose edits (screening recommendation, guarantee reason) follow the covariate-screening section
  (o_P(n^-1/2) outcome error, which a data-adaptive regression does not give) and the probe (no
  narrowing, SE ratio 1.02).
- Open after three rounds, reported to the maintainer with a recommendation to accept:
  1. Library output shared by every navigation tutorial (protocol fields, the identify methods
     table, the "estimating equation" line, "Targeting"): explained on the point-treatment page
     the cells link; a fix belongs to the output text or the shared template, not this page.
  2. The robustness-value benchmark lives on the point-treatment page (same program); repeating
     it would cost about 80 words the 2,000-word budget does not have.
  3. No default-library ATE: the full default fit takes about 40 s, over the fast-tier budget
     (plan review M1, accepted).
  4. CV-TMLE and clusters appear only as link names in the Go deeper evidence table.
  5. Template-skeleton and restated-number tells: the readings quote the numbers they interpret,
     at decision precision (R5, R6).
