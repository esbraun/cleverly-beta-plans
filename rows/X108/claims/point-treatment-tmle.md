# Claim ledger: point-treatment-tmle

Main-path words: 2,122 before, 1,973 after (budget 2,000). No cell moved.

| cell | claim (short) | fate |
| --- | --- | --- |
| plan | sponsor decides whether to offer to every eligible patient; question is the ATE | reworded (dropped "so the question is") |
| plan | graph: W four characteristics, A offer, Y score | dropped (repeats the graph's own legend, which defines W, A, Y and U) |
| plan | each characteristic is a confounder; U assumed absent; post-offer events excluded | kept |
| protocol-reading | a death before day 30 counts as the worst score; each patient separate; fields give design rationale | reworded |
| identify-reading | effect = average predicted difference with and without offer | kept |
| identify-reading | "that needs two helper models, one for the score and one for the offer" | dropped (repeats `estimate-heading`, which defines both models) |
| identify-reading | consistency, no interference, no hidden confounding, overlap, and which need judgment | kept |
| failure-reading | real analysis cannot tell which model is right, so the main fit uses flexible models | reworded |
| failure-reading | with only one right model the interval may lose 95% coverage | reworded |
| assessment-reading | most extreme 0.070, effective sizes 0.87 and 0.90, slope 0.96, R2 0.67 | kept |
| assessment-reading | model line: checks found no problem they can detect | dropped (repeats the cell's opening "Nothing needs attention") |
| assessment-reading | correction step solved its equations; needed for, but does not prove, the SE | reworded |
| assessment-reading | figure: groups overlap, none near cap; model cannot show unrecorded-factor groups | kept |
| assessment-reading | warning signs: patients at the cap, effective sizes far below group sizes | reworded ("probabilities near 0 or 1" dropped as it repeats `assessment-heading`, which says such patients get extreme weights and are capped) |
| assessment-reading | fitted model can smooth thin edges | kept |
| assessment-reading | fitted 0.0027 below 0.1 vs about 1.9% truly (truth.py) | moved to Details (new dropdown "fitted against true probabilities"; probe numbers) |
| assessment-reading | matters little here, because even the true probabilities stay above 0.05 | reworded, kept on the main path (restored after the accuracy review) |
| sensitivity-heading | sensitivity analysis gives a missing confounder two strengths, each a share 0 to 1 | reworded (opening question dropped; the heading asks it) |
| sensitivity-reading | `discharge_risk` score-side strength capped at 1 | dropped (repeats the cell's Details: "A share cannot exceed 1, so the benchmark clips cf_y to 1.0000") |
| sensitivity-reading | bold line ignores sampling error, crosses a little right of 0.24 at the top edge | reworded, kept on the main path (restored after the accuracy review) |
| sensitivity-reading | RV 0.445/0.425; shifts 0.0474 and 0.0233; lower limit 0.1098; 0.24 weight strength, three times any recorded characteristic | kept |
| association-reading | offered-like patients would have scored higher without navigation and gain more | reworded |
| assessment-reading | figure: offered and other patients overlap across most of the range | reworded ("the figure draws the shallow boosted treatment model's predictions" shortened; `estimate-heading` describes that model) |
| data-heading | generator returns the true effects | reworded |
| refutation-reading | "All three behave as expected" | dropped (the readings that follow say so for each check) |
| failure-heading | regression coefficient equals the ATE when the linear model is right | reworded (rhetorical question dropped) |
| estimate-heading | below about 10,000 rows a default HistGradientBoostingClassifier does not stop early and gives too-extreme probabilities | reworded |
