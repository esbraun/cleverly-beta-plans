# Reader review: sequential-offers.ipynb (persona 2: data scientist, no causal inference)

## 1. Flags

### Blocking

**B1. Printed output does not match the code that supposedly produced it (output; many cells, grouped).**
I read the code, then the output, and they disagree in several cells. That makes me think the outputs are stale and I cannot trust that the numbers in the readings came from this code.
- `data`: code prints `"true values of the simulated data:"`; output shows `known values of the synthetic law:`.
- `association`: code prints `"share engaged in week 2, by the week-1 offer:"`, `"share of each week-1 offer, by week-1 engagement (1 = engaged):"`, `"share still tracked after the week-1 send..."`, `"customers still tracked after week 3"`; output shows `arrow A_1 -> L_2, share engaged...`, `arrow L_1 -> A_1, ...` (no "(1 = engaged)"), `arrow L_1 -> C_1, share still consenting...`, `customers still consenting after week 3`.
- `identify`: output begins with three `history_names(1): ...` lines that no print statement in the cell produces (looks like debug output).
- `assessment`: code prints `"checks that need attention: ..."`, a relabelled table ("followers", "largest weight", "effective sample size", "share at the cap") filtered to week 3, `"smallest effective sample size, as a share of followers, in any week: ..."`, and `"  week 1: AUC ..., calibration slope ..."` lines. The output instead shows a `surface / check / status` table, the raw unrenamed support table for all weeks, `minimum effective-sample-size ratio: 86.4%`, and a raw `role time n evaluation auc calibration_slope` table. Nothing in the output matches the code's print strings.
- `refute`: code selects columns `test, original, refuted_mean, refuted_sd, expectation, verdict` with `index=False`; output shows a formatted report with `refuted (mean)`, `sd`, `expected`, `rung`, `ok` columns. The `refutation-reading` then says "The `verdict` column reads `descriptive`", but the output has no `verdict` column and the `ok` column shows `-`.
- `deployment`: code prints `estimated win-back share:`, `difference, estimate minus pilot:`, `true win-back share:`; output shows `fitted win-back level:`, `difference, fit minus pilot:`, `population win-back level:`.

**B2. `refutation-reading`: "The `verdict` column reads `descriptive`"** (prose). There is no such column or value in the output I see; I cannot find where to look.

**B3. `refute` output: "rung", "L0", "ok -"** (output). Library vocabulary with no plain meaning; the reading never says what a rung is or what `-` in `ok` means.

**B4. `refute` output: placebo/bootstrap paragraphs** (output), e.g. "first-order Markov kernel of the observed treatments and masked by the observed at-risk pattern", "Copy-fold resampling trains on fewer distinct units", "Covered: methods ['LTMLE']; ... outcome families ['survival']". Dense library text with no reading beyond one sentence on the verdict. I do not know which of these lines I am meant to read.

**B5. `interpret`: "the data cannot check the first or the last two"** (prose). The four conditions listed are (1) no unrecorded cause of withdrawal and order, (2) consent model right, (3) each offer means its declared code, (4) no interference. So the page implies the consent model *can* be checked by the data, yet `assessment-reading` says the in-sample AUC and calibration "cannot show it is right". I cannot tell my manager whether the consent model is checkable.

**B6. `identify-reading` / `identify` output: "sequential g-formula", "explicit-adjustment", "required nuisances", "sequential exchangeability", "potential history", "realized regimen"** (output plus prose). The reading gives plain meanings for most of these, which helps, but "sequential g-formula" is only named, never said in plain words beyond "adjusting week by week", and "potential history" in the output is not explained.

**B7. `ltmle` output: "simultaneous 95% bands (multiplier bootstrap, critical value 2.411 vs 1.960 pointwise) [experimental]"** (output). The reading says what bands are for, good, but not what "critical value 2.411" or "[experimental]" on the bands means, or whether I should trust them.

**B8. Code I would change, no hint (code).**
- `association`: the crude comparison uses `OFFER_PLANS` from the simulator and the `engaged`/`consent` columns; no comment says what to replace for my data.
- `deployment`: the pilot comes from `make_sequential_offers(..., policy="win_back")`; no comment says what a real pilot table would look like or which lines to drop.
- `blind-outcome`: uses `truth` and `crude` without the "drop every line that uses truth" reminder (only given once in `data`).

**B9. Details blocks: "negative-control outcome", "future-treatment check", "plasmode check", "generated-outcome checks", "E-value", "simulated hidden-confounder replay", "Monte Carlo standard error", "influence-curve interval"** (prose, inside Details). Named without plain meaning. Lower priority since collapsed, but they are still unexplained terms.

### Tells

**T1. Narration of the page** (prose): `plan` "The graph shows what we assume causes what"; `association-heading` "The code checks three arrows of the graph, then makes the comparison a quick analysis would"; `ltmle-heading` "The code comments say what each model setting does."; `protocol-heading` "the comment in the cell shows the call for your own study"; `ltmle-reading` "The other lines record settings for reproducing the fit." (5 instances.)

**T2. Repeated defensive caveat about the 100 draws** (prose, Details): "A simulation we ran for this page ... the later Details blocks quote it too", then "Over the 100 draws of the simulation", "In the simulation of 100 draws", "In the simulation of 100 draws, ... on average over 100 draws" (the last says 100 draws twice in one sentence).

**T3. Stacked qualifiers in main text** (prose): `identify-reading` second paragraph defines four assumptions in one block with nested clauses ("nothing unrecorded drove both the offer, or the consent loss, and the order; randomization covers the offers, but the consent half needs judgment"). `interpret` first paragraph strings four assumptions in one sentence.

**T4. "X, not Y" contrast** (prose): "not estimated from these data" (`identify` comment), "the move is a comparison, not a bound" (`sensitivity-reading`), "It does not change the estimate; it records what the estimate means" (`protocol-heading`). Three; the last two earn their place, the first is fine in a comment. Light.

**T5. Abstract vocabulary** (prose/output): "the synthetic law" (`data` output), "this configuration" (`ltmle` output and `refute` output). Output-side, but the reading does not translate "configuration".

**T6. Backticks on output tokens** (prose): `ltmle-reading`, `assessment-reading`, `refutation-reading` backtick nearly every column name (`support`, `experimental`, `regimens`, `d`, `g_bounds`, `move_in_se`, `rho`, `t`, `verdict`, `descriptive`). Moderate.

**T7. Fixed-mold "At a glance"** (prose): opens with setup, answer paragraph, "The main caveat:", "The data are simulated". Works here, but reads like a template.

**T8. Generic signpost** (prose): `at-a-glance` "so the page names no best policy among these three" (narrates the page instead of saying "no best policy can be named").

### Minor

**M1. `plan`: "$D$ the number of discounts sent to engaged customers so far"** (prose). `D` is not a column in the data; I wondered whether I had to build it. The text later implies it is part of the simulation only; say so.

**M2. `plan`: the Details table** (prose). Useful, but "a mediator after the last send" and "positivity" appear without plain words.

**M3. `ltmle-heading`: long paragraph** describing LTMLE (6 sentences, heavy). "correction step that weights each customer by one over their chance" is clear; "stays on target in large samples if either..." is fine. Slows me down but readable.

**M4. `ltmle` output: "g_bounds: fixed [0.01, 1] ... R ltmle-compatible heuristic -- inspect truncation diagnostics"** (output). Reading explains the cap but not "R ltmle-compatible"; spaced double hyphen in output.

**M5. `assessment` code: variable `kish_ratio`** (code). "Kish" is never explained; the print text explains it, so rename the variable.

**M6. `assessment-reading`: "a never-engaged customer with low tenure"** (prose). Not visible in any output; I must take it on faith.

**M7. `setup-reading`: "Another version of `cleverly` can print different numbers."** One-sentence cell; could join the heading paragraph.

**M8. `at-a-glance`: win-back-then-ship's own effect (0.082) is not given**, though it is one of the three that cannot be separated. Minor gap.

**M9. Headings "Describe the study" and "Name the columns and the policies"** are imperative step names; the second also contains the assumptions reading, which the heading does not predict.

## 2. Quiz

**Q1.** Which three-week weekly offer plan (nothing, 15% discount, free shipping, or engagement-based rules) leaves the most customers placing a full-price order in week 4, compared with sending nothing. Cells: `at-a-glance`, `plan`.

**Q2.** Sending win-back (a discount only to customers who aren't engaged that week) instead of nothing raises the share of customers placing a full-price order in week 4 by about 7.5 percentage points, plausibly between 3.5 and 11.5 points (95% interval), i.e. 7 or 8 more such customers per 100. A discount every week lowers it by about 9 points (1.5 to 15 points), and win-back beats the weekly discount by 16 points (11 to 22). We cannot tell win-back apart from free shipping every week or from win-back-then-ship. The numbers assume tracked-out customers don't differ in unrecorded ways. Cells: `at-a-glance`, `ltmle-reading`, `failure-mode-reading`, `interpret`.

**Q3.** Two reasons. (a) The customers who happened to get no offer all three weeks were more engaged in week 1 (0.646 vs 0.562 among all tracked), and engaged customers order more, so the no-offer baseline looks too good; the crude comparison puts win-back at 0.049 vs a true 0.072. (b) Engagement is both a confounder of later offers and is changed by earlier offers, so one regression of the order on the three offers is wrong whether you adjust for later engagement or not; plus customers still tracked in week 4 are a selected (more engaged) group. Cells: `plan`, `association`, `association-reading`.

**Q4.** Conditions: consistency (each offer is exactly its declared code), no interference (one customer's offers don't change another's order), sequential exchangeability (each week, given the record, nothing unrecorded drives both the offer or consent loss and the order; randomization covers offers, consent needs judgment), positivity/overlap (a real chance of each policy's offer and of staying tracked; logged probabilities ≥ 0.25, weights checked), and a correct consent model (outcome models are known to be wrong here). Not checkable by the data: no unrecorded cause of withdrawal and order, consistency, no interference (per `interpret`). The page is ambiguous on whether the consent model is checkable (see B5). Cells: `at-a-glance`, `identify-reading`, `ltmle-heading`, `assessment-heading`, `assessment-reading`, `interpret`.

**Q5.** `data`: replace `make_sequential_offers` with loading my long table and drop every `truth` line. `protocol`: fill the ten `StudyProtocol` fields as the comment shows. `identify`: `LOGGED` dict (or drop it and pass a `treatment_learner`), the column names in `offers_design`, the rules/`plans`. `ltmle`: swap the learners and use `CrossFitting(n_folds=5)` for flexible learners. `sensitivity`: drop each recorded cause of consent loss in turn. No guidance for `association` or `deployment` (B8). Cells: `data`, `protocol`, `identify`, `ltmle`, `sensitivity`.

**Q6.** Don't conclude anything about real customers or the method's general performance (one simulated sample). Don't name a best policy among win-back, free shipping, and win-back-then-ship. Don't read the intervals as covering anything beyond sampling variation, and don't read the sensitivity refit as a bound on hidden withdrawal causes; the refutation checks can't detect a hidden cause of withdrawal; free shipping's gain is the least certain (its simultaneous band includes zero). Cells: `interpret`, `at-a-glance`, `sensitivity-reading`, `refutation-heading`, `ltmle-reading`.

**Q7.** No. The page says to compute the difference with `result.contrast(...)`, which accounts for both effects sharing the same customers and the same no-offer group (like a paired t-test). It finds win-back minus shipping = 0.018, paired SE 0.026, interval -0.032 to 0.069, which includes zero, so the data cannot rank them. Treating the two as independent (unpaired SE `sqrt(0.020² + 0.028²)` ≈ 0.035) makes you too cautious: the unpaired SE is larger in every row because the shared noise partly cancels when you subtract, so the unpaired interval is too wide. Cells: `failure-mode-heading`, `failure-mode`, `failure-mode-reading`.

## 3. Structure from the headings

Headings: At a glance → The question → The data → Why a simple comparison misleads → Describe the study → Name the columns and the policies → Estimate and compare the five policies → Comparing two policies on the same customers → Check the weights and the consent model → Try to break the result → What if customers who withdraw consent differ? → What we can and can't conclude → Go deeper (How we know the method works; What the logged offer probabilities buy you; A dry run on fresh simulated customers) → Where to go next.

From headings alone I'd describe it as: answer first, set up the question and data, show why the naive comparison fails, declare the study and policies, estimate, compare pairs, check diagnostics, stress-test, sensitivity, conclusion, then extras. That's a sensible path.

Headings that did not predict their content:
- "Name the columns and the policies": also holds the list of causal assumptions and their plain-language meanings (a key part of Q4), which the heading hides.
- "Describe the study": a step instruction; I couldn't tell it was a metadata record that doesn't change the estimate until I read the paragraph.
- "The data": its first text cell is about seeds and versions, not the data.
- "What the logged offer probabilities buy you": actually a deliberately-wrong-model comparison of LTMLE against g-computation; the heading undersells that.

Did "At a glance" give the answer before any code? **Yes.** It states the question, the win-back effect with its 95% interval and a per-100 translation, the weekly discount's effect, the win-back vs discount gap, that the top three cannot be separated, the main untestable assumption, and that the data are simulated. Only gap: win-back-then-ship's own effect is not given.
