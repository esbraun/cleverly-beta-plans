# Claim ledger: weekly-outcomes

Main-path words: 2,735 before, 1,972 after the first pass, 1,975 after review fixes (budget 2,000).

Structural change: `interpret` and `method-evidence` (which holds `## Go deeper`) moved up to sit
directly after `assessment-reading`. So the sections "Try to break the result"
(`refutation-heading`, code `refute`, `refutation-reading`) and "What if a confounder is missing?"
(`sensitivity-heading`, code `sensitivity`, `sensitivity-reading`) now come after "Go deeper", with
their headings demoted to level three. No code cell moved: the code-cell order is unchanged, and
only markdown cells changed position.

| cell | claim (short) | fate |
| --- | --- | --- |
| title | retailer decides weekly for three weeks whether to send a code, records orders | reworded |
| title | questions: always, win-back vs never; doubling odds under current choosing | reworded |
| title | "codes raise ordering, and the effect fades" lead sentence | dropped (repeats the numbers that follow, and `interpret`) |
| title | always: week 1 0.168 (0.151 to 0.185), week 3 0.076 (0.030 to 0.121) | kept |
| title | totals: always 0.355 (0.294 to 0.417), win-back 0.228 (0.183 to 0.274) | kept |
| title | doubling odds: 0.0248 (0.0223 to 0.0273) week 1, 0.0114 (0.0060 to 0.0166) week 3, against current choosing | reworded (comparison now stated in the question sentence) |
| title | doubling-odds intervals carry no theoretical guarantee with this page's rough outcome models | added (review: persona; repeats `ipsi-reading`) |
| title | assumes records hold everything driving code, tracking loss, and order; data cannot check | reworded |
| title | simulated; always's true 0.178, 0.122, 0.110 each covered | reworded |
| title | win-back week 3 and total miss (0.091, 0.28); a few misses expected by chance | reworded |
| plan | scoring favors last week's non-orderers and non-engaged; engagement recorded before send | kept |
| plan | three policies never, always, win_back | kept |
| plan | estimand: share ordering under policy with everyone tracked, minus never | reworded |
| plan | "a customer who orders in week 1 may not order in week 2" | dropped (not a claim the reader needs; the graph shows order persistence) |
| plan | graph symbol definitions | kept |
| plan | last week's order confounds this week's code; compare among same earlier orders | kept |
| plan | earlier codes changed earlier orders; one regression holding them fixed cuts off part of the effect | reworded |
| setup-heading | seeds make reruns reproducible; other versions may differ; needs cleverly[all] | kept |
| data-heading | 12,000 simulated customers with true values; seed 3000 fixed in advance | kept ("which real data never give you" dropped) |
| data-reading | column definitions; missing after tracking stops; keep those rows | reworded |
| data-reading | about half get a code each week | dropped (repeats `ipsi-reading`, "about half of the customers already get a code") |
| data-reading | how to read `ate_regimen[...]` names | kept |
| association-heading | the quick comparison among those still tracked | reworded |
| association-reading | non-orderers got week-2 codes twice as often (0.668 vs 0.337) | kept |
| association-reading | so code-every-week followers order less anyway; crude understates every effect, wrong sign by week 3 | reworded |
| protocol-heading | what StudyProtocol records; CausalStudy stores it with every result | kept |
| protocol-heading | the protocol is optional | dropped (not a claim the reader needs for this page) |
| protocol-heading | `CausalStudy` stores the protocol with every result | dropped (review-fix room; not needed for this page's analysis) |
| protocol-reading | follow-up starts before first send; interference unit | kept |
| protocol-reading | "versions" say exactly what each code is | dropped (restates the printed field) |
| protocol-reading | tracking withdrawal is an intercurrent event that censors; hypothetical strategy | reworded |
| protocol-reading | rationale terms: sequential exchangeability, consistency | dropped (review fix, as the accuracy review suggested, to make room; glossary of printed words, and the conditions themselves stay in `identify-reading`) |
| protocol-reading | "(the interference unit)" label | dropped (glossary; the claim that each customer's codes affect only their own orders stays) |
| identify-heading | LongitudinalTreatment, Repeated, tuple or DynamicRegimen policies, identify lists conditions | reworded |
| identify-reading | week-2 code adjusted for order_1, week-3 for order_1 and order_2; Repeated adds them | kept |
| identify-reading | conditions: one declared code, no interference, no unrecorded cause each week | reworded |
| identify-reading | overlap definition; first three need judgment; overlap measured in the checks section | reworded |
| identify-reading | the methods table lists three methods | dropped (restates output) |
| ltmle-heading | LTMLE works backward; week-3 model with code set; week-2 model averages over plan-caused orders | reworded |
| ltmle-heading | each earlier order adjusts only later codes; no code's effect is cut off | reworded |
| ltmle-heading | correction step weights followers by one over chance of following and staying tracked | reworded |
| ltmle-heading | correction "removes the bias the outcome models leave when the offer and tracking models are right" | dropped (repeats the next sentence's double-robustness statement) |
| ltmle-heading | on target if either model set is right; interval simplest to trust when both accurate | kept |
| ltmle-reading | row reading; "keeps every unit observed" means each answer is the order share had nobody stopped being tracked; weight cap 100 | kept (review W1: old wording restored) |
| ltmle-reading | always's effect fades with codes in a row; win-back gains less | dropped (repeats `title` and `interpret`; the mechanism is the graph's "two codes in a row work less well") |
| ltmle-reading | figure: crosses are truths, shading intervals and bands, widening toward week 3 | reworded |
| ltmle-reading | figure widening is due to fewer customers on plan and tracked "(the counts under the figure)" | reworded (parenthesis dropped) |
| ltmle-reading | note [1]: difference interval built on the log-odds scale, can be off-centre | moved to Details (same cell's dropdown) |
| ltmle-reading | five of six cover; win-back week 3 (0.012 to 0.080) misses 0.091, ordinary variation | reworded |
| ltmle-reading | simultaneous bands cover all six with 95%; win-back band 0.0004 to 0.0910 holds truth; experimental | reworded |
| failure-mode-heading | separate per-week fits adjusting for tenure, week-0 order, engagement but not earlier orders, which the scoring reads | reworded (the per-week formula list is in the code comment) |
| failure-mode-reading | week 1 agrees (0.168), because order_0 is baseline in both | kept |
| failure-mode-reading | from week 2 separate fits fall short, intervals miss; mechanism | kept |
| failure-mode-reading | the weekly curve is the same fit with earlier orders added, each adjusting only later codes | dropped (repeats `ltmle-heading`) |
| failure-mode-reading | a single regression would cut off part of the effect | dropped (repeats `plan`) |
| total-heading | total = sum of weekly gains; errors related because the gains share customers; contrast accounts, adding variances does not | reworded |
| total-reading | win-back total misses via week-3 miss; contrast SE larger because errors move together; report contrast | reworded |
| ipsi-heading | incremental policy multiplies odds by 2 (50% to 67%); natural course reference | reworded |
| ipsi-heading | needs no code overlap; still needs tracking overlap and correct offer and tracking models | reworded |
| ipsi-heading | expansion of IPSI and definition of propensity score | dropped (review-fix room; the term is not used again on the main path) |
| ipsi-reading | about 25 per 1,000 more in week 1; intervals cover | kept |
| ipsi-reading | smaller gains because about half already get a code | reworded ("only raises each customer's chance" dropped, repeats the definition in `ipsi-heading`) |
| ipsi-reading | supported label from a study with right outcome models; no interval guarantee here; page simulation supports the intervals | reworded ("report with that caveat" now carried by At a glance) |
| assessment-reading | nothing needs attention; win-back most followers, lightest weights | kept |
| assessment-reading | never/always weights reach about 45, none at cap; ESS 55% to 60%, healthy | reworded |
| assessment-reading | AUC 0.69 and 0.61, slopes near 1; in-sample so cannot show models right | reworded |
| assessment-reading | on your own data, watch for many at the cap or ESS of a few percent | dropped (review-fix room; advice, not a claim about this fit) |
| refutation-heading | the three refutation checks and their expectations; none detects a hidden cause | moved after Go deeper (### Try to break the result), reworded |
| refutation-reading | no concern; placebo t -0.10; noise barely moves; rho 0.80; descriptive verdict | moved after Go deeper (### Try to break the result), reworded |
| sensitivity-heading | no bound for a repeated outcome; drop-one-covariate comparison in SEs | moved after Go deeper (### What if a confounder is missing?), reworded |
| sensitivity-reading | engagement moves -0.69 to -2.28; tenure up to 0.83; all stay positive; no bound; judgment needed | moved after Go deeper (### What if a confounder is missing?), reworded |
| interpret | always raises most, fading, about a third of an order over three weeks; win-back less; doubling little; cost not in data | kept |
| interpret | intervals cover sampling variation only; three conditions no check on the page can test | reworded |
| interpret | no bound on a missing confounder for a repeated outcome; dropping engagement moves every `always` and `win_back` effect down, largest over two SEs; a hidden cause that strong could move them as far | added (review W2/Q7; summarizes `sensitivity-reading` under Go deeper) |
| interpret | refutation checks behaved as expected: placebo near zero, noise barely moves, 70% subsamples spread about as predicted | added (review W2/Q7; summarizes `refutation-reading` under Go deeper) |
| interpret | overlap and model conditions for always/win_back and for doubling; checks only partly test them | reworded (own paragraph) |
| interpret | one simulated sample, says nothing general | kept |
