# Round 2: persona (fresh reviewer) and accuracy review of round 1

Persona verdict: fail, fewer flags. Accuracy verdict on the round-1 rewrite: pass with three medium
findings. Quiz Q1-Q7 correct for the round-1 persona (accuracy reviewer's grading) and for the
round-2 persona; the round-2 persona answered Q7 fully (gap visible without the truth, `supported`
no warning, shared hidden confounding not caught) and noted it had to piece the last part together.

Fixes in cleverly-tmle (commit after 3c513f5c):

| source | cell | flag | fix |
| --- | --- | --- | --- |
| persona | gformula | offer models vs note's "natural-treatment model" | accuracy reviewer confirmed static plans read no offer model; kept, note [2] referenced plainly |
| persona | identify-reading | why the g-formula | page shows the two model-based methods; TMLE in weekly-outcomes needs fewer models right |
| persona, accuracy | compare-reading | why report the g-formula; rule of thumb unsupported | choose the method before looking; g-formula estimates the plan means directly; gap rule scoped to these data with 400-draw evidence in Details (0.43 max right gap; 0.96 min simple gap; 382/400 above half-width) |
| persona | compare-reading | LTMLE undefined; why q_bounds | plain definition; works on a 0-to-1 scale (OutcomeScaler) |
| persona | refutation-heading | why refute the blip model | refute needs the gain as one estimate; on the g-formula it checks one plan mean at a time (verified: g-formula contrast is not an estimand of the fit) |
| persona | plan | "confounder" undefined | defined |
| persona | snmm | loop hard-codes names | loop reads FEATURES; comment says it assumes one 0-or-1 feature |
| persona, accuracy | snmm-reading | why effects add up; order dependence | condition (effects depend on baseline only) and "earlier offers given, later off" |
| persona, accuracy | title | "blip model reveals the problem" | now: disagrees by 1.50 points, a warning that one is off; "simulated" moved to the start |
| accuracy | sensitivity-reading | "holds only if no cause nearly as strong" overstated | even a much weaker cause could move it outside its interval |
| accuracy | gformula Details | 371 to 389 | 371 to 388 (binomial quantiles) |
| accuracy | protocol-reading | rationale covers three conditions | said |
| persona | tells | narration ("The second table shows", "The note under the table") | removed; sensitivity numbers summarized as 6 to 11 SE; supported-label caveat said once in full |
| persona | heading | "Simulate each plan forward" | "The main answer: simulate each plan forward" |
| persona | interpret | interval dropped | added |

Retained: "a few percent" overlap threshold (same rule as weekly-outcomes); "What if a confounder is
missing?" heading (the reading says it drops recorded covariates as a benchmark).
