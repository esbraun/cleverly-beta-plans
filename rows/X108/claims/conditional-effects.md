# Claim ledger: conditional-effects

Main-path words: 2,144 before, 1,977 after (after the accuracy-review fixes) (budget 2,000). No cell moved; no code cell changed.
One new Details dropdown in `estimate-heading` holds the exact construction of the correction term.

| cell | claim (short) | fate |
| --- | --- | --- |
| plan | a second analysis under Go deeper asks whether a drug's effect on risk changes with severity, in a trial | dropped (narration of the page; the Go deeper heading `trial-heading` states it) |
| plan | conditions behind confounding (spend drives coupons; big spenders buy more anyway); CATE definition | kept |
| data-reading | row layout: one row is one customer; age, spend, visits, coupon, bought | reworded ("Each row is one customer" restored after accuracy review; kept spend is last year's on 0 to 1, visits are last month; the purchase timing stays in `plan`) |
| data-reading | true effect falls from about 24 points to under 2 after 65 and does not depend on spend or visits | kept |
| association-reading | big spenders buy more with or without a coupon | dropped (repeats `plan` "Big spenders also buy more anyway") |
| association-reading | coupon customers spent more (0.579 vs 0.389); simple difference overstates in each band (0.350 vs 0.224; 0.082 vs 0.009) | kept |
| identify-heading | what `CausalStudy`, `PointTreatment`, `Modifiers`, `ConditionalContrast` and `study.identify` do | reworded (shorter, same content) |
| identify-reading | with no shape declared only `ep` fits; TMLE fits a fixed shape such as a line | reworded ("only the `ep` method fits"); the TMLE alternative is stated, with its definition, in `estimate-reading` |
| identify-reading | the two method conditions are not in the printed table because they belong to the method | reworded (kept "adds two conditions that the printed table does not list"; dropped the reason clause, not needed) |
| identify-reading | either the treatment or the outcome model must be right (double robustness) | reworded (dropped the label "double robustness"; the condition stays) |
| identify-reading | all three identification bullets; data cannot confirm models; logistic treatment model is right here; effect must be smooth in age | kept |
| estimate-heading | outcome model alone gives a per-customer effect that is wrong if the model is wrong | reworded |
| estimate-heading | correction refits the outcome model with an extra term in smooth functions of age, removing on average what the outcome model missed, if the treatment model is right; curve is the refitted model's effect smoothed over age | kept |
| estimate-heading | the term is added to the log-odds with a coupon and subtracted without; chosen so prediction errors balance along each function of age, weighted by 1/P(coupon) plus or 1/P(no coupon) minus | moved to Details (new dropdown "how the correction term is fitted" in the same cell) |
| assessment-heading | the stand-in is the outcome model's predicted effect plus/minus the weighted prediction error | reworded (now defines the weighting itself: error divided by the chance of a coupon if they got one, or minus the error divided by the chance of no coupon) |
| assessment-reading | the curve is somewhat too steep, drop about 20% larger than the truth | kept ("in fact" removed) |
| estimate-reading | experimental because theory does not cover CV-chosen waves; studies checked a rule-chosen number with one outcome model per arm, which reads supported | kept |
| estimate-reading | the curve has no confidence interval either way; report it with both caveats | reworded |
| estimate-reading | for an interval fit a line with TMLE (default); interval is for the closest straight line; a study checked it for one outcome model per arm | reworded (dropped "a simple shape such as" and "which gives intervals for a fixed shape", both implied by "fit a line ... the interval is then for the straight line") |
| score-reading | cutoff 54, close to 56 from all customers | reworded ("54 (56 from all customers)") |
| score-reading | experimental: no validation study covers this rule fit, so its interval is unchecked by simulation | reworded |
| interpret | before rollout, test the rule on a random holdout, which needs none of the conditions | reworded |
