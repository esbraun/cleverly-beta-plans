# Persona review 3: sequential-pricing.ipynb (draft at 88861850)

A fresh data-scientist persona read only the reader view and the tells table.

## 1. Flags

**Blocking**

- **plan**: "The theory asks each piece of a rule to be one-to-one (Assumption 4 of Díaz…)". The ceiling-cap argument is understandable, but I can't tell why "one-to-one" is the rule I must follow when I write my own plan. The paper citation does that job instead of a plain reason. "declared band" is also library vocabulary at this point.
- **identify (code comment)**: "The inverse and the slope let the method turn the engine's price density into the plan's." For my own data I have to write `Piece(...)` with a new price, an inverse and a slope. I'm not told what happens if I get the inverse or slope wrong, or how to check them. `PRICE_BANDS` and `PRICE_PLANS` are opaque imports, so the code that actually runs hides the part I would have to write.
- **identify (output)**: "identified by explicit-adjustment: sequential g-formula". The reading says I can skip it, but "g-formula" and "explicit-adjustment" never get a plain meaning. A manager-facing reader would want one line.
- **revenue-heading**: "use one that can, such as the quadratic model in the Details". The Details block gives numbers for the quadratic model but no code. I don't know how to build it: PolynomialFeatures on which columns, and as the outcome learner or the pseudo learner?
- **support-heading**: "Near the top, the plan's price can be a held or a raised one, so those subscribers carry the largest weights." I can't see why that causes large weights, or why a zero weight matters for me.
- **support (code)**: `price_rise(factor)` comes from `cleverly.datasets`. No hint says how to build a 6% or 25% plan for my own data, apart from going back to the identify comment.
- **assessment-reading**: the minimum effective-sample-size ratio is 15.5%, but the page never says whether that is acceptable or what share would worry me. The reading describes the number and gives no verdict.
- **assessment-reading**: "To probe it, refit with another classifier and compare the estimates." It gives no code and doesn't say how big a change would worry me.
- **revenue (code)**: `against_truth(...)` uses `truth`. The data cell says to drop lines that use truth, but this helper also builds my only results table, so I need a version that works without truth.

**Tell**

- **ltmle-reading**: "-0.1025 (95% interval -0.1152 to -0.0899), which contains the true -0.1003. … 0.1050 (0.0896 to 0.1203), which contains the true 0.1149". This restates the table digit by digit; one number per plan would carry it.
- **Details, linear outcome model's bias**: "biases of 0.0099 and 0.0094 … (0.0039 and 0.0038) … (standard deviations 0.0557 and 0.0537)". Output restated digit by digit, even for a Details block.
- **association-heading**: "Start with the raw data, before any adjustment." This narrates the page.
- **protocol-heading**: "The cell's comment lists the ten fields to fill in for your own study." Mild narration.
- **Details, second meaning**: "draws each month's price from the law of the plan's price". Abstract vocabulary ("law"). Output line "covers this configuration" is the same kind of word.
- **support-reading**: "As before, `supported` describes the kind of fit, not these rise sizes." The caveat repeats the one in ltmle-reading. There is also a repeated "on this draw" pattern in Details ("this draw raised none", "though not on this draw").
- **protocol-reading**: "Follow-up starts at the first monthly price." A one-idea line standing alone.
- "X, not Y" contrasts: "a check on the arithmetic, not on bias"; "the kind of fit, not these rise sizes"; "not an elasticity". There are few, so this is borderline.

**Minor**

- **title / At a glance**: "in price units". The question cell uses $4 to $8, so why not dollars?
- **At a glance**: "holds later engagement and the engine's later prices fixed". I don't yet know why that is wrong. It pays off later.
- **protocol (output)**: "consistency", "no interference", "sequential randomization", "support of the engine's price" appear before identify-reading defines them. "schema 1; 682ab…" is noise.
- **protocol-reading**: "so no later event decides who counts". Unclear to me.
- **ltmle (output)**: "effective n" is not defined until the support section, three sections later.
- **ltmle (code)**: `pseudo_learner`, `C=1e6`, `ratio="classifier"`. The comments mostly cover these, but `C=1e6` (no regularization) is unexplained.
- **revenue-reading**: "the linear outcome model causes most of the rise's share of it". I had to reread this.
- **failure-mode**: `thread_limit()`. I don't see why I'd need it.
- **assessment (output)**: `surface`, `score_equations`, `nuisance_models`. These are library vocabulary, partly explained.
- **Details, placebo**, and **skipped-checks**: "roadmap item X82, part J", "X63, part (c)", "F16", "F13", `plasmode`, E-value. This is contributor vocabulary on a tutorial page.
- **method-evidence**: "screened quadratic classifier with indicators for the pieces of the plan". Heavy jargon, but at least it is in Go deeper.

## 2. Quiz

**Q1.** It answers the pricing lead's question. Among subscribers starting a three-month term, what would month-3 renewal share and mean month-3 revenue be if each monthly price were 12% higher (only where the raised price stays inside the band), compared with the engine's own prices? A 15% cut is the second plan. *(title, plan)*

**Q2.** A 12% rise would cut month-3 renewals by about 10 percentage points; we're 95% confident the drop is between 9 and 11.5 points. It would lower month-3 revenue by about 0.31 per subscriber (between 0.20 and 0.42), because the lost renewers cost more than the higher price brings in. A 15% cut raises renewals by about 10.5 points (9 to 12), but we can't tell whether it raises revenue. The intervals cover sampling noise only, not a wrong assumption. *(title "At a glance", ltmle-reading, revenue-reading, interpret)*

**Q3.** Engaged subscribers get higher prices (about 2 more) and also renew more, so a raw comparison mixes engagement into the price effect. Leaving engagement out gives -0.02 instead of -0.10, and high prices look harmless. Engagement is also moved by price: a price above the band's middle lowers next month's engagement, 0.696 to 0.619. So engagement both confounds the price and carries part of its effect. *(association-reading, failure-mode-reading)*

**Q4.**
- **No unrecorded common cause of price and renewal.** The engine has to log every input it uses, and nothing like a competitor price or a manual override can be missing. The data can't check this, refute can't detect it, and no sensitivity bound exists yet.
- **Positivity.** Plan prices must fall where the engine actually prices. The band and the weight diagnostics partly check this.
- **Consistency and no interference.** These need judgment and the data can't check them.
- **Models reasonably accurate.** The interval needs this. The weight classifier is not scored at all.

*(plan, identify-reading, ltmle-reading, assessment-reading, sensitivity, interpret)*

**Q5.** These are the lines I would change:
- **data**: replace `make_sequential_pricing` with my own load, and drop the truth lines.
- **identify**: the column names in `pricing_design`, plus bands and plans written per the comment in place of `PRICE_BANDS`/`PRICE_PLANS`.
- **protocol**: the ten fields.
- **ltmle**: the learners, and `CrossFitting(n_folds=5)` if I use flexible learners.
- **revenue**: `q_bounds`.
- Every hard-coded band limit (`4 + 2e`, `8 + 2e`) in association, failure-mode `planned_prices`, and support `ceiling`/`lowest`. The association comment flags these.
- **support**: the rise factors.

Gaps: `against_truth` and `price_rise` have no own-data replacement. *(data, association, protocol, identify, ltmle, revenue, support comments)*

**Q6.** Don't conclude any of these:
- that it is an elasticity, or the effect of prices outside the band or of one fixed price;
- that the cut raises revenue;
- that one simulated sample shows the method works in general;
- that "supported" validates the 6% or 25% rise or this page's exact models;
- that passing the refutation checks rules out a missing confounder;
- that about a fifth of prices actually changed: each plan leaves them at the engine's value.

*(interpret, refute-heading, support-reading, other-estimators, method-evidence)*

**Q7.** A month-1 price changes month-2 engagement and the engine's month-2 price, and both change renewal. A single regression holds them at their observed values. It therefore estimates the "both held" quantity (-0.080) rather than the full effect (-0.100), even when correctly specified and even with more data. Leaving engagement out confounds it instead (-0.02).

On a bigger rise, the data still give an answer for 25%: the estimate is -0.122 against a truth of -0.128, and the interval covers it. But it rests on far fewer subscribers. The effective sample size falls to about 1,977, the interval is three times as wide, 45% of month-3 prices stay unchanged and 30% of subscribers get zero weight. No registered simulation study covers the 25% rise. *(failure-mode-reading, Details on the regressions, support-reading, method-evidence)*

## 3. Structure

From the headings alone, the page runs in this order:
1. At a glance
2. The question
3. The data
4. Why engagement makes the comparison hard
5. Set up the analysis, with the subsection Describe the prices and the plans
6. Effect on renewals
7. Effect on revenue
8. Why one regression cannot answer a month-by-month question
9. Is there enough data for a bigger price rise?
10. Check the weights and the models
11. Try to break the result
12. What this analysis cannot check
13. What we can and can't conclude
14. Go deeper: How we know the method works; Other estimators; Checks this page does not run
15. Where to go next

That order makes sense: question, then data, then the problem, then the answer, then checks, then limits.

Headings that did not predict their content:
- **Set up the analysis** sounded like data prep. It holds an optional protocol that "does not change" the estimate. Its subsection, "Describe the prices and the plans", is also where the key assumptions are defined, and the conclusion later points back to it for them. I would not have looked for the assumptions under either heading.
- **The data** opens with a seeds and imports cell before any data appears.
- **Effect on renewals** opens with an explanation of how the method works, which is fine but not what I expected first.

"At a glance" did give me the answer before any code: the renewal and revenue effects with intervals, why the simple regression is off (by about a fifth), the one assumption the data can't check, and that the data are simulated with known truth. I could brief my manager from it, apart from "price units" and the missing revenue result for the cut.

## Response (final draft)

Quiz: Q1–Q7 all answered correctly with supporting cells. Applied: code comments for the quadratic revenue model, for running without `truth`, and for `price_rise`; dropped the narration in association-heading and protocol-heading and the one-idea protocol line. Left open (main path is at its 2,600-word budget, or the item is library output): why one-to-one matters in plain words, what a wrong inverse or slope does, a plain meaning of "g-formula" in the output, an acceptable effective-sample-size share, code for the alternative-classifier refit, why near-top subscribers carry the largest weights, digit restatements bound by the tests, "price units", and roadmap codes in Go deeper and Details.
