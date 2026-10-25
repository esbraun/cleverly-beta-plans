# Answer key and claim ledger: `treatment-rules` (X68 N3)

Page: `docs/examples/treatment-rules.ipynb` on cleverly-tmle branch `claude/project-thread-mwx8ka`.
Cell ids below are the notebook's.

## Q7

**Q7. Why does the page not judge a rule by scoring it, with the model that chose it, on the same
patients, and what does it do instead?**

Answer: when the same patients choose the rule and score it, the score is too optimistic: the model
offers navigation to patients who happened to do well with it and withholds it from patients who
happened to do well without it, then counts that luck as the rule's success. On the page the random
forest rule scores 0.7746 against a true value of 0.6979 (the logistic one 0.7303 against 0.7175),
and across 400 samples the forest's score was too high by 0.0871 on average; the score even ranks
the worse rule first, and no standard error allows for the double use, so it has no honest
interval. Instead the page learns each fold's rule on the other nine folds and scores it on the
fold it never saw (`CrossFitting(n_folds=10, fold_evaluation=True)`), and reports the average of the
ten fold values. Grade on (a) optimism from using the same patients twice, with the forest example
or the probe number, and (b) the fold scheme that scores each rule on unseen patients. Cells:
`failure-heading`, `failure-mode`, `failure-reading`, `estimate-heading`.

## Answers to Q1 to Q6

- **Q1.** Who should be offered navigation, given that it helps high-need patients and does slightly
  worse than usual care for low-need ones; what share would stay home for 30 days under a rule
  learned from the program's records; and, if capacity is short, what a lottery among patients with
  a need score above 0 achieves against offering navigation to no one. Cells: `title`, `plan`,
  `lottery-heading`.
- **Q2.** Under the learned rule, 71.7 of every 100 patients would stay home for 30 days (95% CI
  69.1 to 74.4). That is the average value of ten rules, each learned on nine tenths of the patients
  and scored on the rest, not the value of one final rule or of the best rule. The lottery raises
  the share by 2.6 per 100 against no offers (95% CI 1.1 to 4.2). Both are causal only if need and
  living alone capture every common cause of the offer and of staying home. Cells: `title`, `rule`,
  `rule-reading`, `gains`, `gains-reading`, `interpret`.
- **Q3.** Staff offered navigation more often to patients with higher need and to those living
  alone, and both lower the chance of staying home, so the simple difference (-0.0328) says
  navigation hurts while offering it to everyone would in truth raise the share (0.0241). The offer
  also helps some patients and harms others (the halves point opposite ways), so one overall number
  cannot say who should get it. Cells: `plan`, `association`, `association-reading`.
- **Q4.** Well-defined treatment (an offer means the same contacts), no interference, no hidden
  confounding (need and living alone hold every common cause), overlap (every patient had a real
  chance of the option the rule assigns; the weight check partly checks it), and a clear best rule
  (the offer's effect is exactly zero for almost no patient; otherwise the interval can be too
  narrow). The data cannot check the first three. The interval also needs the outcome or treatment
  model to be good enough. Cells: `identify-reading`, `rule-reading` (Details), `assessment-reading`,
  `interpret`. Naming only "no confounding" is not enough.
- **Q5.** In `data`, load one row per patient with the characteristics, the offer and the outcome,
  and delete the "simulation only" lines; in `protocol`, build a `StudyProtocol`; in `identify`, the
  column names; in `estimate`, the outcome model's offer-by-characteristic terms (and the learners);
  in `lottery`, the `lottery_chances` function; in `sensitivity`, the recorded confounders to
  benchmark. Cells: comments in `data`, `protocol`, `identify`, `estimate`, `lottery`,
  `sensitivity`.
- **Q6.** Not the value of the best possible rule, and not the value of one rule refitted on all
  patients (though here they are close); not that the in-sample score of a rule is trustworthy; not
  that the rule's interval holds when the offer has no effect, or almost none, for a share of
  patients; not that a missing confounder could not move the rule's value (there is no bound for it);
  not that passing the refutation checks rules out a missing confounder; not a general property of
  the method from one simulated sample. Cells: `rule-reading`, `failure-reading`,
  `sensitivity-reading`, `refutation-heading`, `interpret`.

## Claim ledger

A new page has no "before" claims, so the ledger lists every scientific claim of the page and its
source. "probe" is `reviews/notebook-review/probes/treatment-rules/probe.log` in cleverly-tmle.

| # | cell | claim | source |
| ---: | --- | --- | --- |
| 1 | `title` | navigation helps high-need patients and does slightly worse than usual care for low-need ones | `treatment_rules.py` law: blip `0.1 + need`, negative below -0.1 |
| 2 | `title` | under the learned rule 71.7% stay home, 95% CI 69.1% to 74.4% | `rule` output |
| 3 | `title` | the number is the average of ten fold rules, each learned on nine tenths and scored on the other tenth, not one final rule | `estimands.md` "Learned rules"; `point-treatment-tmle.md` "Learned rules"; `estimate` summary full text |
| 4 | `title` | lottery +2.6 per 100 vs no offers, 95% CI 1.1 to 4.2 | `gains` output |
| 5 | `title` | causal only if need and living alone capture every common cause | `identify` output, "no hidden confounding" |
| 6 | `title` | each interval contains its true value (71.7 and 3.3 per 100) | `rule`, `gains` outputs; callback `covers` |
| 7 | `plan` | a rule's value is the share who would stay home had every patient been offered by the rule | `point-treatment-tmle.md` $\Psi_d$ |
| 8 | `plan` | staff offered more often to higher need and living alone; both change staying home | law: `offer_need` 0.5, `offer_alone` 0.3; `home_need` -0.6, `home_alone` -0.3 |
| 9 | `plan` | need changes how much the offer helps, so the best rule offers to some and not others | law blip; `truth["best_rule_cutoff"]` |
| 10 | `data-reading` | offering to everyone raises the share only from 0.6522 to 0.6763 because it helps some and harms others | `data` output; law |
| 11 | `data-reading` | the best rule, offering only where it helps, reaches 0.7197 | `data` output; `test_the_best_rule_beats_every_other_threshold` |
| 12 | `association-reading` | offered patients had higher need and lived alone more often | `association` output |
| 13 | `association-reading` | simple difference -0.0328 vs true 0.0241 | `association` output |
| 14 | `association-reading` | the halves point opposite ways, -0.1467 and 0.1066; each half still confounded | `association` output; need varies within each half and drives the offer |
| 15 | `protocol-reading` | readmission or death counts as not staying home, so an option cannot look better because its patients die first | `protocol` output (composite strategy) |
| 16 | `identify-reading` | three conditions, none checkable from the data | `identify` output |
| 17 | `identify-reading` | seven more conditions in the full summary; overlap and a clear best rule matter most; the simulation meets both | `identify` note [1]; full summary C2, C3; law: g in [0.35, 0.67], blip zero only at need = -0.1 |
| 18 | `identify-reading` | only TMLE answers this question | `identify` methods table and note [2] |
| 19 | `estimate-heading` | the fit learns each fold's rule on the other nine folds from the outcome model, offers when the model predicts a better chance with the offer, and estimates it on the held-out fold with a correction step; reports the average | `point-treatment-tmle.md` "Learned rules" step table |
| 20 | `estimate-heading` | the rule can only vary with need if the model lets the offer's effect change with need, so pairwise products | `estimands.md`: "give it the treatment-by-covariate terms that the rule can depend on" |
| 21 | `estimate-reading` | estimate 0.717 (0.691, 0.744); p-value tests only zero; treated share 0.530 is the share offered in the data | `estimate` output; `frame["offer"].mean()` = 1061/2000 |
| 22 | `estimate-reading` | probability limits chosen from the number of rows; no patient reached them | `g_bounds="auto"`, 5/(sqrt(n) ln n) = 0.0147; full summary "no row reached a limit" (callback) |
| 23 | `rule-reading` | rules offer to almost no one at or below 0 and everyone above 0.5 | `rule` output; callback |
| 24 | `rule-reading` | best rule offers above -0.1; learned rules miss some patients just below 0 where navigation helps only a little | `data` output; `rule` output band "-0.5 to 0" 0.002; law blip near 0 there |
| 25 | `rule-reading` | true value of fold rules 0.7174, just below best 0.7197; estimate lands on it in this sample | `rule` output |
| 26 | `rule-reading` | the value belongs to these ten rules, not to one refitted rule nor the best rule | `point-treatment-tmle.md` "Learned rules" |
| 27 | `rule-reading` | the rule fitted once on all patients has true value 0.7175 here, close | `failure-mode` output |
| 28 | `rule-reading` Details | interval valid in large samples under overlap, a good-enough model, and fold rules settling on one rule; fails when effect zero or near zero for a share | full summary C2 to C4; boundary study |
| 29 | `assessment-heading` | the correction step weights each patient whose offer matches the rule by one over their predicted chance of that offer | `point-treatment-tmle.md` clever covariate $H_i$ |
| 30 | `assessment-reading` | score equations passed; smallest chance 0.429, largest weight 2.33, effective size 1139 | `assessment` output |
| 31 | `assessment-reading` | a clean check reads the fitted model and cannot show it is right | `example-notebooks.md` overlap rule |
| 32 | `failure-reading` | both in-sample scores exceed the true values (0.7303 vs 0.7175, 0.7746 vs 0.6979) | `failure-mode` output |
| 33 | `failure-reading` | the forest fits noise and counts luck as success; ranks the worse rule first | output ordering; probe forest mean +0.0871, logistic +0.0036, forest positive in all draws |
| 34 | `failure-reading` | no standard error allows for the same patients choosing and scoring the rule, so no honest interval | plan 2.3 / review M6; van der Laan and Luedtke (2015) Section 7 motivation for CV-TMLE |
| 35 | `lottery-heading` | the program sets the lottery chances, so they are known; staff cover about a quarter | `lottery_chances`; callback mean chance in (0.2, 0.3) |
| 36 | `lottery-heading` | simple models that cannot memorize their training rows can use every patient for every model | `example-notebooks.md` and N7 practice; the fit's warning [1] |
| 37 | `lottery-reading` | 0.668 with no offers, 0.694 under lottery; bands wider and experimental | `lottery` output |
| 38 | `gains-reading` | +2.6 per 100 (1.1, 4.2); truth 3.3; contrast accounts for shared patients | `gains` output; `example-notebooks.md` contrast rule |
| 39 | `gains-reading` | the lottery gains more than offering to everyone would (0.0241 in truth) | `gains` true gain 0.0335 > `truth["ate"]`; callback |
| 40 | `gains-reading` | nothing needs attention; largest weight 3.19 | `gains` output |
| 41 | `sensitivity-reading` | two strengths; robustness value 0.076 is a floor; 0.039 pulls the interval end to zero; one-sided strength can erase with the other lower | `sensitivity` output; `writing-for-readers.md` robustness reading rule; `validation-methods.md` |
| 42 | `sensitivity-reading` | a confounder as strong as lives_alone shifts at most 0.0008; limits 0.0124 to 0.0400 | `sensitivity` output |
| 43 | `sensitivity-reading` Details | bound at the worst case of aligned effects; no study covers it for a lottery, so descriptive; cannot leave out need; no bound for the learned rule | `rho = 1` default; benchmark CapabilityError; `estimands.md` (as fixed) and `validation-methods.md:814` |
| 44 | `interpret` | the conclusions for the manager, their conditions, and the limits | rows 2 to 6, 26, 28, 43 |
| 45 | `method-evidence` | the gated study uses a law of the same form at n = 2,000, ten folds and this outcome model; coverages 0.9465 and 0.9413 | `learned-rule-cvtmle.md` (callback reads the page) |
| 46 | `method-evidence` | the boundary study covers 0.8938 and 0.8948 where the effect is zero or weak | `learned-rule-cvtmle-boundary.md` (callback) |
| 47 | `method-evidence` | the lottery study uses another law with one three-level characteristic, compared with `lmtp`, and gives the method the true treatment chances | `stochastic-point-treatment-regimes.md` Limits |
| 48 | `method-evidence` | the probe: learned rule coverage 0.9475, SE over SD 0.9918; lottery coverage 0.9375 | probe (callback) |
| 49 | `refutation-heading` | under random offers every rule is worth the plain share who stayed home, 0.6695 | `validation-methods.md:3156-3157`; `refute` output |
| 50 | `refutation-heading` | for the learned rule the noise and subset refits keep each patient's rule and the folds | `validation-methods.md:3152-3155` |
| 51 | `refute-reading` | placebo means 0.0013 and 0.6692; noise barely moves; scatter ratios 0.94 and 0.91; verdict descriptive because no study backs it | `refute` output |
| 52 | `refute-reading` | the generated tests have no simulated truth for a learned rule yet | `validation-methods.md:2659` |
| 53 | `refute-generated-reading` | each mean near its true gain; pass needs the interval inside -0.2 to 0.2; 20 refits too few; no study backs a verdict | `refute-generated` output |
