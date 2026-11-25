# treatment-rules: claim ledger

Main-path words: 2,866 before, 1,974 after (budget 2,000), after the first trim and after each review-fix round (round 2 included). No code cell moved; only markdown
`source` changed. Callback module unchanged (no declared number was cut).

| cell | claim (short) | fate |
| --- | --- | --- |
| title | offer not randomized; helps high need, harms low need | reworded |
| title | learned rule offers mainly above need 0; 71.7% (69.0 to 74.3) stay home | kept |
| title | 71.7% is the average over ten versions of the rule, each learned on nine tenths of the patients | kept (restored after review T1) |
| title | the average is the guide to the deployed rule | dropped (rule-reading's deploy paragraph says it, with its condition) |
| title | current practice 67.0%; gap has no interval in `cleverly` | reworded |
| title | question: who should get it, and what a random offer achieves under limited capacity | reworded |
| title | random offer +2.6 per 100 vs none (1.1 to 4.2) | kept |
| title | causal only under no unrecorded common cause; data cannot check | kept |
| title | simulated; each interval contains its truth | dropped in round 2 (rule-reading: the estimate lands on its truth; gains-reading: true gain 3.3 inside 1.1 to 4.2) |
| plan | navigation = transition plan + two contacts; helps with medicines, appointments, warning signs | reworded (dropped the list of what the contacts help with: detail the reader does not need) |
| plan | outcome = home 30 days without unplanned readmission | kept |
| plan | treatment rule and its value defined | reworded |
| plan | need and lives_alone are confounders (defined) | kept |
| plan | need modifies the effect, so best rule offers to some only | reworded |
| data-reading | need -1..1, 0 is mid-scale; lives_alone | reworded ("not a clinical cut-off" dropped: an X-not-Y tell; "middle of the scale" carries it) |
| data-reading | offer to all 0.6522 to 0.6763 because it helps some and harms others | reworded (the "helps some, harms others" reason repeats title and plan) |
| data-reading | best rule reaches 0.7197 | kept |
| association-reading | offered had higher need, lived alone more; both lower staying home | kept |
| association-reading | naive -0.0328 vs true +0.0241 | kept |
| association-reading | split at 0: -0.1467 and 0.1066, first sign of heterogeneity; halves still confounded | reworded |
| protocol-heading | StudyProtocol records population, time zero, options, outcome | kept |
| protocol-heading | each result keeps a copy of the description | reworded |
| protocol-heading | the description does not change the estimate | dropped (not a claim the reader needs to run or read the analysis) |
| protocol-heading | you can skip it if you need only the estimate | dropped (not a claim the reader needs) |
| protocol-reading | adds learned rule and random offer to the shared two options | kept |
| protocol-reading | changes outcome and intercurrent-event handling; readmission or death counts as not home, so dying first cannot help | reworded |
| protocol-reading | this is called a composite strategy | dropped (term of art the page never uses again) |
| identify-heading | PointTreatment names columns; LearnedRuleValue asks for learned-rule value; identify lists conditions | reworded |
| identify-reading | target = average value of rules learned with each tenth held out ("outer folds") | reworded |
| identify-reading | three conditions (consistency, no interference, no hidden confounding), none checkable | kept |
| identify-reading | clear best rule (offer helps or harms almost every patient at least a little) is needed and cannot be checked | kept on the main path in plain words (review round 1); exact form stays in Details |
| identify-reading | seven more conditions in summary(detail="full"); overlap partly checked by the weight check; simulation meets both; learned rules flip at random without a clear best rule | moved to Details |
| identify-reading | only TMLE answers this question | moved to Details |
| estimate-heading | ten folds of 200; outcome model on nine; rule offers where model predicts gain; TMLE defined; average over folds | reworded |
| estimate-heading | outcome_learner products let effect change with need | reworded |
| estimate-heading | treatment_learner predicts offer | kept |
| estimate-heading | CrossFitting(fold_evaluation=True) scores each fold's rule only on its fold | kept |
| estimate-heading | so no patient helps choose the rule scored on them | dropped (repeats failure-reading's last sentence) |
| estimate-reading | value 0.717, 72 per 100, CI 0.690 to 0.743 | kept |
| estimate-reading | p-value tests share = 0; treated share 0.530 | moved to Details |
| estimate-reading | probability limits from n, no patient reached them | moved to Details |
| estimate-reading | interval on log-odds scale, stays in 0..1, can be off-centre | moved to Details |
| rule-reading | rules offer to almost none below -0.1 and almost all above 0.2; miss many in -0.1..0.2 | kept |
| rule-reading | fold rules' offered share varies with fold and line inside the band | moved to Details |
| rule-reading | true value 0.7174 just below best 0.7197; estimate lands on it | kept |
| rule-reading | deploy by fitting once on all patients; the estimate is the ten fold rules' value, not that rule's; when the ten draw nearly the same line the deployed rule is worth about the same | reworded (rewritten plainly after persona review) |
| rule-reading | here the fold rules offer 0.345 to 0.545 of patients but differ only between -0.1 and 0.2; deployed rule's true value 0.7175 | reworded in round 2 (no longer implies the fold lines agree) |
| rule-reading | CrossFitting(enabled=False) gives that one rule's value with an interval for a fixed-term model; estimands guide link | moved to Details |
| rule-reading | Details: validity conditions and narrow-interval cases | kept |
| assessment-heading | weights = 1 / predicted chance of the offer the rule assigns; need real chance | reworded |
| assessment-reading | nothing needs attention; score_equations passed means the correction step finished | reworded |
| assessment-reading | nuisance_models lists the two helper models | dropped (restates the output row) |
| assessment-reading | min chance 0.429, max weight 2.33; 1152 matched worth 1139 (ESS) | reworded |
| assessment-reading | warning signs | kept |
| assessment-reading | clean check cannot show the treatment model is right | reworded |
| assessment-reading | omitted_confounding..contour rows belong to the confounder section | dropped in round 2 (a signpost to output rows, not a claim) |
| failure-heading | common mistake: fit and score on same patients; done by hand with logistic and forest | reworded ("outside cleverly" and "simulation gives true value" dropped: the code comments and output table show both) |
| failure-reading | both rules score above their true values; forest 0.7746 vs 0.6979 | reworded |
| failure-reading | forest counts luck as success; in-sample score ranks worse rule first | reworded |
| failure-reading | 400 samples: forest +0.0871, logistic +0.0036 | kept (pointer "see Go deeper" dropped; the probe is described there) |
| failure-reading | no standard interval for a flexible model chosen and scored on same patients; fit above avoids it | reworded |
| lottery-heading | capacity about a quarter; chance 1/2 above need 0, none below | reworded |
| lottery-heading | the random offer is fixed before anyone looks at an outcome | dropped (the density_kind sentence says the program set the chances in advance) |
| lottery-heading | so no patient's luck helps choose it | dropped (implied by "fixed before anyone looks at an outcome") |
| lottery-heading | density_kind="known" makes interval treat chances as exact | kept |
| lottery-heading | Static(0) is the baseline (reference=) because, unlike current practice, it means the same in any hospital; RegimeMean | reworded |
| lottery-heading | CrossFitting(enabled=False) suits simple models that cannot memorize | reworded |
| lottery-reading | rows are counterfactual means: 0.668 and 0.694 | kept |
| lottery-reading | simultaneous bands cover both rows, wider, experimental; read intervals | reworded ("wider than the intervals" dropped: visible in output) |
| lottery-reading | Warning [1] is about flexible models, not this fit | reworded |
| gains-reading | +2.6 per 100 (1.1 to 4.2); truth 3.3 | kept |
| gains-reading | contrast SE allows for shared patients | dropped (how the code computes the SE, not a claim the reader acts on) |
| gains-reading | random offer beats offer-to-all (0.0241) because it reaches only need > 0, where the offer always helps in this simulation | reworded |
| gains-reading | weight check clean, largest weight 3.19 | reworded |
| sensitivity-heading | robustness value = strength needed to erase gain; refit with RegimeContrast so gain is a row; benchmark defined | reworded |
| sensitivity-reading | two strengths defined (outcome, offer side) | reworded |
| sensitivity-reading | offer side measured through the weights | moved to Details |
| sensitivity-reading | RV 0.076 is a floor; one strong side can erase it; 0.040 both sides moves lower limit to zero | reworded |
| sensitivity-reading | lives_alone 0.003 / 0.002; shift 0.0008 | kept |
| sensitivity-reading | one-sided limits 0.0128 and 0.0404, inside the two-sided interval because shift is tiny | moved to Details (persona found the inline limits ambiguous) |
| sensitivity-reading | judgment about support at home | kept |
| rule-sensitivity-reading | holds the ten rules fixed | reworded |
| rule-sensitivity-reading | asks about their value, not how they were learned | moved to Details |
| rule-sensitivity-reading | RV 0.079 for a 0.05 drop; one strong side can do it | reworded |
| rule-sensitivity-reading | both at 0.03: shift 0.0185, no 95% limits | reworded (the range 0.6989 to 0.7359 dropped: restates the printed output) |
| rule-sensitivity-reading | no uncertainty formula is worked out for a learned rule | moved to Details |
| rule-sensitivity-reading | no benchmark because leaving out a variable changes the rules | reworded |
| interpret | who to offer: the learned rules offer to almost everyone above 0.2 and almost no one below 0; the best rule here also covers everyone from -0.1 to 0.2, where navigation helps a little | added (persona review), reworded in round 2 so it does not contradict the best rule's -0.1 cut-off |
| interpret | rule value 71.7% (69.0 to 74.3), average over ten versions | reworded |
| interpret | random offer +2.6 per 100 vs none (1.1 to 4.2) | reworded ("if staff can cover a quarter" dropped: repeats title and lottery-heading) |
| interpret | holds for adults sent home from participating hospital, if the three listed conditions hold, every patient had a real chance of either option (overlap), and the models are good enough | reworded in round 2 (overlap named) |
| interpret | refutation checks (shuffle, noise, subset, under Go deeper) behaved as expected and cannot detect a missing confounder | added in round 2 |
| interpret | interval needs a clear best rule (the "no effect for a share of patients" case) and can be too narrow at this size if the effect is weak for everyone | reworded in round 2 (uses the clear-best-rule term the main path now defines) |
| interpret | neither answer says what the best possible rule achieves | reworded in round 2 (replaced by the specific statement of where the best rule differs) |
| interpret | confounder weaker than 0.079 both sides cannot lower value by 5 per 100 | kept |
| interpret | that bound holds the ten rules fixed | kept (restored after review T2) |
| interpret | the bound has no 95% limits | dropped (stated in rule-sensitivity-reading) |
