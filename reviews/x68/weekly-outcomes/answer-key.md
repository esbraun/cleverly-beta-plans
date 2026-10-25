# Answer key and claim ledger: `docs/examples/weekly-outcomes.ipynb` (X68 N5)

The page is new, so the ledger lists every scientific claim of the page with its source rather
than a fate against an earlier version. Every claim's fate is "kept" (new). Cell ids are the
notebook's. "Sweep" means `reviews/notebook-review/probes/weekly-outcomes/sweep.log` and
`sweep.csv` in cleverly-tmle (400 draws, seeds 3000 to 3399, `python sweep.py 3000 400 3`). The
callback is `tests/unit/tutorial_semantics/weekly_outcomes.py`.

## Q7

**Q7. Why do the separate fits for each week understate the effect of a code every week from week 2
on, and what does the weekly curve do differently?**

Correct answer: each separate fit leaves the earlier weeks' orders out of the record that the codes
are adjusted for, but the scoring system reads last week's order: customers who did not order last
week got more codes and order less this week anyway, so the code looks weaker than it is (0.051 and
0.008 against true 0.122 and 0.110). Week 1 agrees because the pre-campaign order `order_0` is a
baseline column in both. The weekly curve (`Repeated`) is the same separate fit for each week with
every earlier order added to the next week's record. Cells: `plan` ("Last week's order is the
trap"), `identify-reading`, `failure-mode-heading`, `failure-mode`, `failure-mode-reading`.

A partial answer that says only "confounding" without naming the earlier orders, or that says the
separate fits are wrong because they are fitted separately (rather than because of the missing
history), is wrong: the page says reading the curve week by week is fine.

## Quiz answers

**Q1. What decision or question does this analysis answer?** How the weekly share of customers who
order, over three weeks, would change if the retailer sent a free-shipping code every week
(`always`) or only after a week without an order (`win_back`), compared with never sending one, had
every customer stayed tracked; and what doubling each customer's odds of a code under the current
scoring system would do against the current scoring. Cells: `title`, `plan`.

**Q2. What is the answer, with its uncertainty, in words a manager understands?** A code every week
raises the share ordering by about 0.168 in week 1 (95% CI 0.151 to 0.185), fading to 0.076 by
week 3 (0.030 to 0.122); over the three weeks it adds 0.355 orders per customer (0.294 to 0.417).
Win-back raises week 1 by 0.098 and adds 0.228 orders per customer (0.183 to 0.274) with fewer
codes. Doubling the odds, against the current scoring (not against `never`), adds little: 0.0248 in
week 1, 0.0114 by week 3. Intervals cover sampling variation only. In this simulated sample
win-back's week-3 interval, and so its total interval (0.183 to 0.274 against a true 0.2804),
miss the truth; the page reads this as sampling variation. Cells: `title`, `ltmle-reading`, `total-reading`, `ipsi-reading`, `interpret`.
Mentioning that win-back's week-3 interval misses the truth in this simulated sample is not
required; saying the effects are certain or causal without the assumptions is wrong.

**Q3. Why is the simple comparison wrong here?** The scoring system sends codes mostly to customers
who did not order last week (0.668 against 0.337 in week 2), and those customers order less under
any policy. So customers who happened to get a code every week include more low orderers (on seed
3000, 0.67, 0.55 and 0.59 of the followers of `always` had no order the week before, against
0.50, 0.40 and 0.38 overall), and the simple comparison understates every effect; by week 3 it has the wrong sign (-0.084 against
0.110). Cells: `association-heading`, `association`, `association-reading`, `plan`.

**Q4. What must be true, and what can the data not check?** Each code is the one declared code
(consistency); one customer's codes do not change another's orders (no interference); each week,
given the record so far, nothing unrecorded drives both the code, or tracking loss, and the order
(no hidden confounding at each week); and overlap: every kind of customer had a real chance of each
policy's code and of staying tracked each week. The first three cannot be checked by the data
("need judgment"); overlap is read by the weight and model checks. For the doubled-odds policy, no
overlap is needed for the codes but staying tracked still needs it, and the offer and tracking
models must be right. Cells: `title`, `identify-reading`, `ipsi-heading`, `assessment-heading`,
`interpret`.

**Q5. Which lines would you change for your own data?** The data loading in `data` (load a wide
table instead of `make_weekly_orders`, drop every line using `truth`); the column names in
`weekly_design` and `WEEKS` in `identify`; the plan definitions (`plans`, the win-back rule); the
protocol fields (`StudyProtocol`, per the `protocol` comment); the learners in `ltmle` (and
`CrossFitting(n_folds=5)` with flexible learners); in `sensitivity`, the covariates to drop. The
cells marked as simulated-data only (`association`, `failure-mode`) can be skipped. Cells: `data`,
`protocol`, `identify`, `ltmle`, `association`, `failure-mode`, `sensitivity`.

**Q6. What should you not conclude?** Anything about real customers or how the methods perform in
general (one simulated sample with a known answer); that the result rules out a hidden cause (the
checks in "Try to break the result" cannot detect one, and the drop-one-covariate comparison is not
a bound); that SDR's agreement proves LTMLE right; that the bands or `descriptive` checks are
validated; that the weekly variances can be added as if the weeks were independent. Cells:
`interpret`, `refutation-heading`, `refutation-reading`, `sensitivity-reading`, `sdr-reading`,
`total-reading`, `ltmle-reading`.

## Accuracy reviewer's verdict on the key

KEY APPROVED WITH AMENDMENTS (Opus medium accuracy reviewer, 2026-10-25). The amendments to Q2
and Q3 are applied above, and the ledger rows and sources below include the added rows and the
corrected sources. The page was revised for the reviewer's findings B1 to B5 and M1 to M11
before persona round 1 (see `review-log.md`).

## Claim ledger

| cell | claim | source |
| --- | --- | --- |
| setup-heading | a rerun prints the same numbers | seeds in `ltmle` and `data`; `scripts/execute_notebook.py --check` |
| protocol-heading | the protocol does not change the estimate | `StudyProtocol` is recorded in provenance only; `_check_design` |
| association-reading | customers who got a code every week include more customers who were not ordering | accuracy reviewer's check on seed 3000: 0.67, 0.55, 0.59 against 0.50, 0.40, 0.38 |
| assessment-reading | win-back has light weights because the scoring already favours its codes; never and always go against the scoring | law: offer model -1.4 on last order; `assessment` output |
| total-reading | win-back's total interval falls just short of its truth, following its week-3 miss | `total` output (0.274 < 0.2804) |
| plan Details | `W` to `Y_0`, `L_{t-1}` to `L_t`, `A_{t-1}` to `A_t` | generator coefficients (0.4, 1.1, 0.2) |
| interpret | the answer also needs good enough models: outcome or offer and tracking models for the static plans, offer and tracking models for doubling the odds | technical reference double robustness and IPSI contract |
| plan, ltmle-heading | one regression on all codes and earlier orders would cut off part of the earlier codes' effect; LTMLE works backward, each week's model takes the next week's predictions as its outcome and leaves out the later orders, so routes through later orders stay in | technical reference "Repeated outcomes" (node order, Y_s enters node s + 1) and "End-of-study regimen means" (sequential regression = g-formula); accuracy reviewer N4 |
| ltmle-heading | the correction step removes the outcome models' bias when the offer and tracking models are right, weighting followers by one over their chance of following and staying tracked | technical reference "End-of-study regimen means" (targeting with the cumulative inverse weight) |
| ltmle-reading | "each plan keeps every unit observed" means each answer is the order share had nobody stopped being tracked | `src/cleverly/_summary/vocabulary.py` `CENSORING_FACT` comment |
| failure-mode-reading | the weekly curve is the same separate fit with every earlier order added to the record | technical reference "Repeated outcomes" (reduction to end-of-study fits of the truncated panel) |
| ipsi-reading | about 25 more customers per 1,000 in week 1; theory gives no interval guarantee here, report with that caveat | `ipsi` output (0.0248); technical reference IPSI band table; sweep |
| sensitivity-reading | even the largest move leaves every estimate positive | `sensitivity` and `ltmle` outputs; callback `_check_sensitivity` |
| protocol-reading | glosses of time zero, versions, intercurrent event, interference unit, sequential exchangeability, consistency | `protocol` output; ICH E9(R1) for intercurrent events |
| assessment-reading | effective sizes 55% to 60% of followers are healthy | `assessment` output (888/1623, 693/1150) |
| interpret | whether a policy pays depends on the cost of a code, absent from the data | the data hold no cost column |
| sdr-heading | SDR has different weak spots, so a large disagreement would show one is off | technical reference "Choices that differ from LTMLE" |
| title | always: +0.168 week 1 (0.151 to 0.185), 0.076 week 3 (0.030 to 0.122); win-back 0.098 week 1 | `ltmle` output; callback `_check_fits` |
| title | totals 0.355 (0.294 to 0.417) and 0.228 (0.183 to 0.274) | `total` output; callback `_check_total` |
| title | doubled odds: 0.0248 week 1, 0.0114 week 3 | `ipsi` output; `_check_ipsi` |
| title, interpret | the answer assumes the record holds every common cause of code or tracking loss and order; the data cannot check it | identification conditions in `identify` output; technical reference "Repeated outcomes" |
| title, data-reading | true always effects 0.178, 0.122, 0.110 | `data` output; `weekly_orders_truth()` exact enumeration, checked against a forward Monte Carlo in `tests/unit/test_datasets_weekly_orders.py` |
| plan | the scoring favours customers who did not order last week and customers who are not engaged | `src/cleverly/datasets/weekly_orders.py` offer model (-1.4 on last order, -0.4 on engagement); `association` output |
| plan | estimand: share ordering that week had all customers received the policy's codes and stayed tracked, minus the same under never | `ate_regimen[d vs never @ t=h]` definition, `ltmle` "What each row estimates"; technical reference "Repeated outcomes" |
| plan | the outcome can return to zero | law: order_t is drawn each week, not absorbing |
| plan (graph, Details) | each arrow and missing arrow of the law; C_t does not read Y_t; U absent | generator coefficients; tracking model reads tenure, engagement, offer only |
| plan | earlier codes change last week's order, which drives this week's code and order, so adjustment needs the earlier orders | law; `failure-mode` output |
| data-reading | tenure codes 0/1/2; columns per week; missing after tracking stops; keep those customers because the fit uses their early weeks | generator docstring; LTMLE uses rows uncensored through each node |
| data-reading | about half get a code each week | `data` output (offered shares); callback `_check_data` |
| association-reading | week-2 code twice as often after no week-1 order (0.668 vs 0.337) | `association` output; `_check_data` |
| association-reading | the simple comparison understates every effect; always 0.047 vs 0.178 in week 1, -0.084 vs 0.110 in week 3 | `association` output; `_check_data` asserts crude < truth in all six rows; sweep crude biases all negative |
| protocol-reading | follow-up starts before the first send; outcome recorded weekly; tracking withdrawal censors; hypothetical strategy | `protocol` output |
| identify-reading | week-2 code adjusted for order_1, week-3 for order_1 and order_2; Repeated adds each week's order to the next record | `identify` output last line; `_check_design`; technical reference "Repeated outcomes" |
| identify-reading | conditions: consistency, no interference, sequential no hidden confounding with tracking, overlap; first three need judgment | `identify` output (status column) |
| ltmle-heading | LTMLE works backward with one outcome model per week; correction step uses offer and tracking models | technical reference "End-of-study regimen means" and "Repeated outcomes" (reduction to end-of-study fits per horizon) |
| ltmle-heading | consistent if either outcome models or offer and tracking models are right; interval simplest to trust when both are reasonably accurate, with this page's case in Details | technical reference double robustness and rate conditions |
| ltmle-reading | effect fades 0.168, 0.111, 0.076, as customers get codes in a row | `ltmle` output; `_check_fits`; law term -0.7·A_t·A_{t-1} |
| ltmle-reading | win-back gains less and sends fewer codes | `ltmle` output; win-back assigns codes only after no order |
| ltmle-reading | plan table counts customers following each policy in all three weeks | `ltmle` output "who followed it to the end" |
| ltmle-reading | five of six intervals hold; win-back week 3, 0.012 to 0.080, misses 0.091 | `ltmle` output; `_check_fits` |
| ltmle-reading | each interval held its truth on 373 to 389 of 400 draws, so one miss is ordinary sampling variation | sweep coverage 0.932 to 0.973; `_check_prose_phrases` |
| ltmle-reading | simultaneous bands are built to cover all six rows together with 95% probability; win-back week-3 band 0.0000 to 0.0915 holds the truth; marked experimental because the support table does not list bands for this fit | `ltmle` output bands and note [1]; `_check_fits`. The repeated-outcome LTMLE study has a passing `simultaneous_coverage` cell (n = 8,000); support row G27 omits it, so the page names the support table, not the absence of a study (registry gap reported in the PR) |
| ltmle-reading Details | outcome models are main-term logistic and miss the two-codes interaction; earlier weeks' linear regressions approximate their targets | `ltmle` code; law has -0.7·A_t·A_{t-1} |
| ltmle-reading Details | offer and tracking models match the simulation's draws | law: both mechanisms are main-term logistic in the recorded history |
| ltmle-reading Details | wrong outcome model with correct parametric offer and tracking models: interval valid and can be conservative | projection argument in `longitudinal-tmle.md` "Known node mechanisms" and the band table of "SDR on a repeated outcome": maximum-likelihood mechanisms, no binding `g_bounds`, large samples; sweep SE ratios 0.956 to 1.050 |
| ltmle-reading Details | LTMLE mean bias within 0.0006 of zero, indistinguishable from zero | sweep (largest +0.0006, MC se 0.0011); `_check_probe_logs` |
| failure-mode-heading | separate fits adjust for tenure, week-0 order, engagement but leave earlier orders out though the scoring reads them | `failure-mode` code; law |
| failure-mode-reading | week 1 agrees (0.168 both) because order_0 is a baseline column in both | `failure-mode` output; `_check_failure_mode` |
| failure-mode-reading | separate fits 0.051 and 0.008 against 0.122 and 0.110; intervals miss | `failure-mode` output; `_check_failure_mode` refits them |
| failure-mode-reading | mechanism: no-order customers got more codes and order less anyway | law; `association` output |
| failure-mode-reading | separate fits below truth on all 400 draws in weeks 2 and 3, by 0.071 and 0.098 | sweep separate_2 -0.0713, separate_3 -0.0977, 400 of 400; `_check_probe_logs` |
| failure-mode-reading | the weekly curve is the same separate fit per week with every earlier order in the record | technical reference "Repeated outcomes" (reduction to end-of-study fits on the truncated panel) |
| total-heading | the total is the sum of three weekly gains; errors move together; contrast accounts for it; adding variances does not | `total` code; `contrast` uses the joint influence curve; `_check_total` |
| total-reading | totals and intervals; true totals 0.41 and 0.28 | `total` output |
| total-reading | contrast SE 0.031 vs 0.029 independent, because a customer who orders more than expected one week tends to the next | `total` output; sweep paired SE above unpaired on 400 of 400 and empirical SD 0.0320 equals paired SE mean |
| total-reading | coverage 378 of 400 (contrast) vs 367 (independent) | sweep 0.945 and 0.917; `_check_prose_phrases` |
| ipsi-heading | odds times 2: 50% to 67%, 20% to 33% | arithmetic: 2·0.5/(2·0.5+0.5)=0.667; 2·0.2/(2·0.2+0.8)=0.333 |
| ipsi-heading | natural course is the current scoring with every customer kept tracked | technical reference "The incremental estimand" (Q(δ) prevents dropout) |
| ipsi-heading | IPSI needs no overlap for codes, needs positivity for staying tracked, needs the offer and tracking models right | technical reference "IPSI on a repeated outcome", "The IPSI contract"; Kennedy (2019), Kim et al. (2021) |
| ipsi-reading | 0.0248, 0.0139, 0.0114; each interval holds | `ipsi` output; `_check_ipsi` |
| ipsi-reading | supported means a simulation study covers this fit, with outcome models right for its own data | support label G37.in_sample; `ipsi` output; repeated-outcome-ipsi.md (cell-mean regressions with a backoff) |
| ipsi-reading | gains smaller because the comparison is with the current scoring (about half already get a code) and the policy only raises each chance | `data` output offered shares; IPSI estimand |
| ipsi-reading | coverage 384 to 389 of 400 | sweep 0.960 to 0.973 |
| ipsi-reading Details | consistent when offer and tracking models are right, whatever the outcome models; outcome model cannot rescue wrong offer model; interval needs outcome models reasonably accurate; this page's outcome models miss the interaction, so the interval rests on the page's simulation | technical reference "IPSI on a repeated outcome" (band table: inconsistent m gives no interval claim); sweep IPSI coverage 384 to 389 of 400, SE ratio 1.026 to 1.057 |
| assessment-heading | weight = one over chance of following and staying tracked; heavy weight = few similar customers; cap at 100 | `assess()` support report; `g_bounds` (0.01, 1) bound the cumulative mechanism (`src/cleverly/longitudinal/data.py`, `validation/longitudinal.py` `share_truncated` docs), so the cumulative weight is at most 100; "Probability limits: [0.01, 1]" in the `ltmle` output |
| assessment-reading | nothing needs attention; win-back 3128 followers, largest weight 6.0; never and always 1623 and 1150, weights up to 45.1; none at cap | `assessment` output; `_check_assessment` |
| assessment-reading | offer AUC about 0.69, tracking about 0.61, slopes near 1; measured in sample so cannot show the models are right | `assessment` output; `_check_assessment` |
| refutation-heading | 20 refits each; placebo should be about zero; noise column should barely move; 70% subsets spread as the SE predicts; none detects a hidden cause | `refute` code and output; `cleverly.validation.refute` docs |
| refutation-reading | placebo -0.0004, t -0.10; noise 0.0762 vs 0.0761; rho 0.80; 20 refits cannot resolve it; descriptive = no study backs a verdict | `refute` output; `check_refits` |
| sensitivity-heading | no bound for a hidden confounder on a repeated outcome | refusals asserted in `_check_sensitivity` (F13, F16) |
| sensitivity-reading | dropping engagement moves every effect down, -0.69 to -2.28 SE; why; dropping tenure up by at most 0.83 | `sensitivity` output; `_check_sensitivity` |
| sensitivity-reading | the comparison gives no bound; a hidden cause as strong as engagement could move the estimates about as far | benchmarking logic: an observed-covariate comparison calibrates, does not bound |
| sensitivity-reading Details | simulated confounding refused for a repeated outcome (time-indexed process) and, for another reason, for the IPSI fit (no rule for how the latent enters the tilt); omitted-variable bound, robustness value, E-value refused for longitudinal fits | `_check_sensitivity` refusal messages (F13 both, F16) |
| interpret | conclusions in plain words; assumptions; one simulated sample | as above |
| method-evidence | three studies, three weeks, weekly binary outcome, tracking loss. LTMLE: main cells 3,000 rows with known mechanisms, further `interval_calibration/*__estimated_mechanisms` cells at 8,000 rows in sample with fitted mechanisms and quasibinomial GLM outcome regressions; `ltmle` comparison pending. SDR: cell-mean outcome models; five folds at 8,000 with fitted mechanisms for t = 3; `lmtp` pairing on the primary 12,000-row draws with known mechanisms. IPSI: 8,000 rows, correct mechanisms, cell-mean outcome regressions, no comparator | `docs/technical-reference/method-evidence/repeated-outcome-*.md` (cell tables and Limits); support rows G27, G38, G37 |
| method-evidence | none of the studies uses this page's data, whose outcome models miss the two-codes interaction and use linear regressions for earlier weeks; the page's sweep is not a validation study | study declarations; `ltmle` code |
| sdr-heading | SDR replaces the correction step with a transform of each week's target; consistent when at each week either that week's outcome model or that week's offer and tracking models are right; cross-fitted form checked at 8,000 rows; with cell-mean outcome models fitted on all rows the interval is too narrow in smaller samples, and the study checks that form at 32,000 rows | technical reference "The sequentially doubly robust estimator", "SDR on a repeated outcome"; repeated-outcome-sdr.md (small-sample note: the (k-1)/k residual-variance loss of cell means; GLM ratios 0.98 to 1.00) |
| sdr-reading | SDR matches LTMLE within a few thousandths; same five held, win-back week 3 missed; same models so same error; SDR is not a check of LTMLE | `sdr` output; `_check_sdr` |
| sdr-reading | SDR coverage 374 to 388 of 400 | sweep 0.935 to 0.970 |

## Deviations and choices to record

- **Budget 2,600 words.** The page carries three analyses (the weekly curve with its failure mode,
  the total over weeks, and the odds-doubling policy), the same reason the guide gives for
  `sequential-offers` and `sequential-pricing`. Main path: 2,409 words.
- **Sensitivity.** Every bound-type tool refuses this fit (F13 for simulated confounding on a
  repeated outcome and on IPSI, F16 for the omitted-variable bound, robustness value and E-value).
  The page drops one recorded covariate at a time and reports the move in standard errors, states
  that this gives no bound, and lists the refusals in a Details dropdown.
- **Outcome wording.** Plan 2.5 named the outcome a "full-price order"; the page and law use "an
  order" in each week, because a free-shipping code changes the price paid and "full-price" would
  make the outcome depend on the treatment's own definition.
- **"Scoring system".** The retailer's model that assigns codes is called the "scoring system"
  everywhere, because "targeting" is the library's word for the TMLE correction step.
- **Seed.** Seed 3000 was fixed before the page first ran; the sweep's first row is that draw.
  Win-back's week-3 interval misses at this seed, which the page narrates as sampling variation
  with the sweep's coverage and the simultaneous band.
