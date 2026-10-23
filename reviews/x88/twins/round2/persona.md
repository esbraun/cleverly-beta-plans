# Reader review: twins-causal-inference (persona: data scientist, no causal-inference training)

## 1. Flags

### Blocking

| cell | quoted text | why |
| --- | --- | --- |
| title | "A missing factor as tied to birth weight as birth order and as tied to smoking as alcohol use, the strongest recorded facts on each count, would still leave a clear loss. One twice as tied to birth weight could stretch the interval to no loss." | This is the caveat I would have to repeat to my manager, and I cannot parse it on first read. "Tied" has no measure here, and I don't yet know why birth order and alcohol are the yardsticks. It only makes sense after reading "What if a confounder is missing?". |
| protocol | `time_zero=`, `intercurrent_event_handling=`, `interference_unit=`, "exchangeability", "Consistency", "Positivity" | I am told to "fill in the same ten fields in your own words", but three field names are library or epidemiology vocabulary that the page never explains in plain words. I would not know what to write for "intercurrent event" or "interference unit" for my own program. |
| protocol | "It is optional and does not change the estimate, but each result carries an ID that ties it to this description." | The step costs 35 lines and changes nothing in the estimate. Apart from the ID, the page does not say why I should do it. |
| att-fit | output lines "fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "propensity truncated to [0.002022, 0.998]; ATT/ATC to [0.025, 0.975]", "data 38b89c10733cb0a8 \| folds 2e17bcad9ec0a91b" | The reading points me to the bottom table, which helps, but more than ten lines of the header get no reading at all. "Truncated" first appears here and is explained only two sections later. |
| att-fit-reading | "The answer is in the bottom table: -173.27 g, with a 95% interval of -190.66 to -155.88 g." | Here the result is a negative number, while "At a glance" and the conclusion say "lowered by 173 g (156 to 191)". The reading never says in words "smoking made each twin about 173 g lighter". `std_err` and `p_value` get no reading. |
| att-fit-reading | "without smoking they would have weighed an estimated 2,405.0 g, a little less than the 2,427.2 g of the non-smoking pairs" | I can't tell why this matters. I guessed that the 22 g gap is the part of the crude difference due to background, but the page doesn't say so. |
| assessment-reading | "asks for a review of the treatment model, such as trying a richer learner, but it does not show that the estimate is wrong" | The page flags a problem and then doesn't act on it. I can't tell whether I should try a richer learner before reporting, or whether the result stands as it is. |
| assessment / assessment-reading | "checks that need attention: ('support', 'nuisance_models')" | The output uses library names. The reading says "Two checks need attention" but never maps `support` to overlap or `nuisance_models` to calibration. I had to infer both. |
| assessment-heading / overlap-reading | "the upper limit keeps a few non-smoking pairs that look like smokers from dominating" vs. "The overlap check flags the lower limit, which 6,686 pairs are raised to" | The intro explains why the upper limit matters, but the flag is about the lower limit. The page never says why raising 6,686 pairs to 0.025 is worth a flag. I only learn that it doesn't matter. |
| overlap | histogram figure "Predicted probability of smoking, by observed smoking" | No text tells me what to look for in the plot, such as where the two curves stop overlapping. The gestational-age figure also gets no reading of its own (the reading uses the table). |
| refute-reading | "so the interval may be a little narrow" | The page doesn't say how much narrower, or whether I should widen it or report it as it is. The same point comes back in "At a glance" and the conclusion with no action attached. |
| sensitivity-heading | "measured on the weights the estimate gives each pair" | "Weights" here is not birth weight. The page doesn't say what these weights are, except in the collapsed Details ("Riesz representer"). |
| sensitivity | output column `move (g)` | This column gets no reading. Only the code (`psi_short - psi_long`) shows that it is the change when the covariate is dropped. "one-sided 95% limits" is not explained. |
| simulated-confounding-heading / -reading | "flips some recorded smoking (the treatment strength) … Flipping smoking alone, which is not confounding, moves it toward zero" | I don't understand why flipping smoking records simulates a confounder. Three outcome scales appear in one paragraph (log-odds coefficient, "correlation-like scale", outcome SD). The section's conclusion is "the surface is not a bound, so the number to report stays the bound", so I can't tell what this 10-minute step adds. Its purpose is unclear. |
| refute-generated | "level `L1`", "level `L2`", `test.rung` | This is library vocabulary. The page explains it only as "shows the numbers without a pass or fail". |
| refute-generated | "bias: 0.2523, 95% interval (-0.3675, 0.8721) … tolerance band: (-0.2, 0.2)" | The printed bias lies outside the band. The reading never says plainly that, with 10 draws, this does not count as a failure. |
| refute-generated Details | "`reviews/notebook-review/probes/twins-birth-weight/generated_outcome_400.py`" | The evidence for "the check passes" is a repository path I can't reach from the docs. "Probes" is internal vocabulary. |
| evalue-reading | "risk ratio 0.7798" | Birth weight has no "risk". The page doesn't say a risk of what, so I couldn't explain the E-value to my manager. |

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| plan | "The graph shows what we assume causes what." | narration of the page |
| gestation-heading | "The table compares mean weights by week, not effects." | narration of the page; "X, not Y" contrast |
| att-fit-reading | "The answer is in the bottom table" | narration of the page (borderline, since it does point me to the right place) |
| association-reading | "-195.5 g … (95% interval -209.7 to -181.2 g) … (a share of 0.4053, against 0.2165) … (0.3216, against 0.1460)" | output restated digit by digit |
| att-fit-reading | "2,231.7 g … 2,405.0 g … 2,427.2 g" | output restated digit by digit |
| refute-reading | "Shuffled smoking gives 0.5423 g on average … (ratio 1.3342, p = 0.0386)" | output restated digit by digit |
| simulated-confounding-reading | "0.0260 and 0.0219 … 0.138 and 0.171 … 0.0018, -0.23, and 0.24" | output restated digit by digit |
| gestation-reading / assessment-reading | "a share of 0.5024 against 0.4873"; "a share of 0.085 of the variation" | output restated with four-decimal shares where a percentage would do |
| assessment-heading, refute-heading | "they cannot detect a missing confounder"; "None can detect a missing confounder" | repeated defensive caveats |
| title, refute-reading, interpret | "The interval may also be a little narrow" / "may be a little narrow" (3 times) | repeated defensive caveats |
| evalue-reading, simulated-confounding-reading | "the E-value is not a bound on the bias"; "The surface is not a bound" | repeated defensive caveats / "X, not Y" habit |
| gestation-reading, assessment-reading, refute-generated Details | "does not show that smoking helps"; "does not show that the estimate is wrong"; "It does not show that the real birth weights follow…" | "X, not Y" contrast as a habit |
| simulated-confounding-reading | "The calibration puts the two benchmark covariates…" | abstract vocabulary ("calibration" also means the calibration slope two sections earlier); "the surface" |
| title | "The interval may also be a little narrow. The records also hold only pregnancies…" | run of one-idea sentences, with "also" twice |

### Minor

| cell | quoted text | why |
| --- | --- | --- |
| title | "A program that helps pregnant smokers quit" | It isn't clear whether this is a real program or a framing device. |
| plan | ASCII graph with U, M and arrows | The arrow notation isn't explained. U's role (why it matters for not adjusting for M) is explained only later, in "Why not adjust for gestational age?". |
| plan | "or for prenatal care, which smoking can change" | Prenatal care isn't in the data anyway, so this is a distraction. |
| load-data | "Keep the state-years that did: in those, at most half of the pairs lack the item." | No reason is given for the 50% threshold. |
| plausibility-heading | "the page fixes one rule" | The step removes nothing. Its purpose (committing to the rule before seeing results) is only implied. |
| association | "# For your own data, list the covariates you expect to differ between the two groups." | The comment doesn't name the `factors` dict as the lines to change. |
| association-reading | "A high birth order works the other way." | The comment is too terse to follow: I had to work out from the table that birth order makes the crude gap smaller, not bigger. |
| identify | "explicit-adjustment", "Y^a", "the conditioning event has positive probability" | This notation and the last assumption get no reading. The reading's plain versions of consistency and no interference are not mapped to their names. |
| att-fit | `learner_folds=3`, `Inference(alpha=0.05)`, `Runtime(...)` | These settings are not explained. alpha is guessable. |
| att-fit | "initial outcome predictions" print | The line's purpose is explained only in a collapsed Details block. |
| gestation-reading | "the part that bypasses gestation" | This is dense. I took it to mean the direct effect, but the page doesn't say so. |
| assessment | "AUC: 0.799"; "PASS: the targeting step solved the estimated efficient score equation." | The page doesn't say what AUC is good or bad for a propensity model. "Efficient score equation" is jargon, though the reading glosses it as "the correction step did its job". |
| refute | "expectation … scatter ~ 5.808" | 5.808 is not explained. |
| refute-heading, sensitivity-heading, simulated-confounding-heading | "about 45 minutes", "about 15 minutes", "about 10 minutes" | These are useful warnings, but by the end the page has cost over an hour of compute, which matters for "by tomorrow". |
| refute-generated | "`effect=-0.1` is on the log-odds scale of that range" | I can't translate this into grams without the output. |
| refute-generated Details | "The standard-error and coverage readings are withheld for this outcome" | No reason is given. |
| over-adjustment-reading | "a bias that adjusting for them creates, through unrecorded causes they share with this birth's weight" | This is a hard mechanism to follow without a name or an example. |
| interpret | "that the certificates record smoking correctly" | This assumption appears for the first time in the conclusion. |

## 2. Quiz

**Q1. What decision or question?** A program that helps pregnant smokers quit needs to know how much lighter smoking makes twins. The precise question is: among twin pairs whose mother smoked, how much heavier would the twins have been on average had she not smoked (the ATT)? Cells: title, plan.

**Q2. The answer with uncertainty, for a manager.** Among twins of mothers who smoked, smoking made each twin about 173 g lighter on average. The plausible range from sampling is roughly 156 to 191 g lighter, and that range may be slightly too narrow. This holds for same-sex twins born alive in 1989 to 1991 in states that asked about tobacco. The simple gap of about 196 g overstates the effect. Cells: title, att-fit-reading, refute-reading, interpret.

**Q3. Why is the simple comparison wrong?** Smoking mothers differed in background: they were more often unmarried and less educated, and among non-smokers those traits go with lighter twins. So part of the 196 g gap would appear without any smoking. Birth order pushes the other way. Cells: association-reading, title.

**Q4. What must hold, and what can't be checked?**
- The 18 recorded facts capture every common cause of smoking and birth weight. The data can't check this; it is the main assumption. Cells: identify-reading, interpret, title.
- Certificates record smoking correctly. This can't be checked. Cell: interpret.
- Smoking did not change the 18 facts. This can't be checked; the over-adjustment refits only probe it. Cells: interpret, over-adjustment-reading.
- Smoking does not change the chance of two live births with unequal weights. This can't be checked. Cells: protocol-reading, interpret.
- Dropping the pairs with unstated smoking does not bias the result. This is stated as an assumption and not checked. Cell: load-data-reading.
- Overlap (positivity): each smoking mother has non-smoking counterparts with a similar background. The data can partly check this. Cells: identify-reading, assessment-reading, overlap-reading.
- Consistency and no interference need judgment. Cell: identify-reading.
- Large samples, with both models reasonably accurate. The fit checks probe this partly. Cells: att-fit-reading, assessment-reading.

**Q5. Lines to change for my own data.**
- load-data: build `pairs` (treatment, outcome, covariates) and `ADJUSTMENT`. The rest of that cell is TWINS-specific.
- plausibility: `NCHS_RANGE` and the TWINS column names.
- association: the `factors` dict (my inference; the comment doesn't name it).
- protocol: all ten fields.
- identify: `outcome=`, `treatment=`, `ADJUSTMENT`.
- att-fit: the learners and `q_bounds`.
- gestational-age: use the pattern for any variable the treatment can change.
- sensitivity: benchmark my own confounders.
- simulated-confounding: `benchmark_covariates`.
- over-adjustment: the `refits` groups.
- refute-generated: the `intercept`, `effect` and `adjustment_scale` of `BoundedAdjustmentOutcome`.

Cells: load-data, plausibility, association, protocol, identify, att-fit, gestational-age, sensitivity, simulated-confounding, over-adjustment, refute-generated.

**Q6. What not to conclude.**
- That this is an effect on infant survival or fetal death, on singletons, or on other years and states.
- How much of the effect runs through shorter pregnancies and how much through slower growth.
- An effect of quitting partway through, since those mothers count as smokers.
- That causation is proven: the no-missing-confounder assumption can't be checked.
- That smoking helps early-born twins.
- That the refutation checks, E-value or simulated surface detect or bound confounding.
- That the 400-refit pass says anything about the interval.

Cells: interpret, title, gestation-reading, refute-heading, evalue-reading, simulated-confounding-reading, refute-generated Details.

**Q7. Early-born twins.** No. The heavier early twins of smoking mothers are being compared with non-smoking pregnancies that ended early for another reason, such as a placental disorder, that also slows growth. Adjusting for gestational age would also remove the part of the effect that works through shorter pregnancies. A model that adjusts for gestational age would estimate "neither the whole effect of smoking nor the part that bypasses gestation", a biased quantity that answers neither question. The page gives no number for it. Cells: gestation-heading, gestation-reading, plan (the U and M nodes).

## 3. Structure

**From the headings alone:** a question title, then:
1. At a glance
2. The question
3. The data, including "Are the birth weights plausible?"
4. Why a simple comparison misleads
5. Set up the analysis
6. Estimate the effect
7. Why not adjust for gestational age?
8. Check the fit
9. Try to break the result
10. What if a confounder is missing?
11. What we can and can't conclude
12. Go deeper:
    - How we know the method works
    - Test the method on birth weights with a known effect
    - How strong would a confounder be on a risk-ratio scale?
    - Simulate a hidden confounder
    - Could some covariates be effects of smoking?
13. Where to go next

This reads as a sensible story: question, data, naive answer, adjusted answer, checks, conclusion, extras.

**Headings that did not predict their content:**
- **"Set up the analysis"**: I expected model configuration. It is mostly an optional study description plus the list of causal assumptions (the identify step has no heading of its own). The most important material, what must be true, is hidden under a setup-sounding heading.
- **"Check the fit"**: I expected goodness of fit. Half of the section is about overlap and probability limits.
- **"Why not adjust for gestational age?"**: the content matches the heading, but the section sits between "Estimate the effect" and "Check the fit". I expected it next to the covariate choice in "The question".
- **"Go deeper"**: this suggests optional extras. "Could some covariates be effects of smoking?" tests an assumption that the conclusion relies on, so it belongs in the main path. "Simulate a hidden confounder" concludes that its own output is not the number to report, which the heading does not prepare me for.

**Did "At a glance" give the answer before any code?** Yes. It gives 173 g lighter, the 95% interval of 156 to 191 g, the fact that the crude 196 g overstates it, the main untestable assumption, and the scope limit (live twin births only). The weak spot is the caveat sentence about birth order and alcohol, which I couldn't parse or repeat until I had read the sensitivity section.
