# Persona review 2: sequential-pricing.ipynb (draft at 046eebfc)

A fresh data-scientist persona read only the reader view and the tells table.

## Reader review: sequential-pricing (persona: data scientist, 5 yrs, new to causal inference and cleverly)

### 1. Flags

**Blocking**

- **plan**: "which the method cannot weight: it needs each piece of a rule to be one-to-one (Assumption 4 …)". Weights and density ratios haven't been introduced yet, so I can't tell why a capped rule breaks anything. "the fit refuses it" also refers to a fit I haven't seen.
- **data / data-reading**: `ey_regimen[...]`, `ate_regimen[...]`. The reading explains `ey_` and `ate_` but never says what "regimen" means, and the word appears in every key that follows.
- **protocol-reading**: "The fit runs without one, but then a result cannot say what it estimates." The page also says the protocol "records what the estimate means without changing it". So is it optional? I can't tell what I lose by skipping ten fields.
- **identify (code comment)**: `Piece(-np.inf, knee, <new price>, <the price it came from>, <its slope>)`. I would have to write this for my own plan, but nothing says why the method needs the inverse and the slope. The comment shows only the month-1 rise. The cut rule and months 2–3 are hidden in `PRICE_BANDS`/`PRICE_PLANS`.
- **identify output**: "X40 part (e)", "LMTP-SI", "d(a_t, h_t)", "strong exchangeability of Williams & Díaz 2025, A_t independent of Y(a_t, d_{t+1}(…))". The reading summarizes this in plain words, which helps, but it never says that the rest can be skipped. "X40 part (e)" is internal vocabulary with no meaning given.
- **identify-reading**: "the check of the weights shows how thin the data get". Weights are first defined in the next section.
- **ltmle output**: "assigned arms, price_up: ed3314cb33273f4d", "a 'd' is a rule…", "a 'q' is a known policy…". The reading doesn't cover these, so I can't tell whether they matter.
- **revenue / revenue-reading**: "The page keeps it to show what a wrong outcome model costs." At a glance then reports revenue from this knowingly wrong model. The main text never says which model I should use for my own data; only a Details block hints that a quadratic one does better. Also: "The study behind `supported` measures revenue only for the rise's mean, with a correct outcome model." The output says `supported` for both contrasts with a linear model, so I no longer know what the label is worth.
- **revenue**: "the fit refuses a continuous outcome under this kind of plan without that known range". No reason is given.
- **support (intro)**: "the exact ratio there is one plus the ratio from the raised prices, and those subscribers carry the largest ratios". This is dense, and it doesn't connect to what I should conclude.
- **support output**: the `zero_weight_share` column gets no reading at all (0.056 / 0.123 / 0.304).
- **support-reading vs support output**: "No simulation study checks the 6% or 25% plans", yet the output prints `supported` for `up_6` and `up_25`. ltmle-reading says the label ignores the plan, but this contradiction is exactly where a manager would push back.
- **assessment-reading**: "The weights come from the classifier, which nothing here scores… so the table cannot see an error in it." This doesn't say what to do about it.
- **method-evidence**: "a screened quadratic classifier with indicators for the pieces of the plan, which this page's classifier lacks". Should I add those indicators? No hint is given.
- **other-estimators**: "`IPWMethod` refuses it, because `SequentialIPW` estimates no density ratio". These are library class names with no plain meaning. "no regular estimator of its mean exists" uses "regular" as a term of art.

**Tell**

- Narration of the page: "The graph shows what we assume causes what." (plan); "The tables compare prices, engagement, and renewals in the raw data." (association-heading); "The comment in the cell shows the call for your own study." (protocol-heading); "The comments in the cell explain each setting." (ltmle-heading); "The rest states, formally, the assumptions below." (identify-reading); "The code fits it … and prints exact effects" (failure-mode-heading); "The cell fits 6%, 12%, and 25% rises" (support).
- Abstract vocabulary: "known values of the synthetic law" (data code/output); "draws each month's price from the law of the plan's price" (identify Details).
- Output restated digit by digit: support-reading lists all three estimates and all three truths; assessment-reading gives "4.646 … 13.093 … 31.240"; the revenue and ltmle Details blocks are walls of Monte Carlo SEs.
- Repeated defensive caveats about what the simulation study does not cover: ltmle-reading, revenue-reading, support-reading, method-evidence. Say it once.
- Stacked qualifiers repeated: "every common cause of a price, the later engagement and prices, and the renewal is recorded" appears nearly verbatim in identify-reading and interpret.
- "X, not Y": "The seed was fixed before the page ran, not chosen for its results." (data-heading). This one is isolated and acceptable.

**Minor**

- At a glance: "in price units", and is that dollars? The plan cell uses "$4", so probably yes.
- plan: the 15% cut appears as "A second plan" with no reason given for including it.
- setup-reading: "Another version of `cleverly` can print slightly different numbers." This is fine but goes before the reader cares.
- identify-heading has no `##` heading of its own, so the identification step hides under "Set up the analysis".
- ltmle-reading: "the page skips the `[experimental]` bands". I don't know what simultaneous bands are or why they're skipped.
- ltmle Details: `SparseInfluenceWarning` appears on 36/200 fits, and I'm not told what it means or what to do if it fires on my data.
- assessment Details: `LTMLE(ratio_trim=q)`, but the code uses `TMLEMethod`, so the class names don't match.
- failure-mode: `thread_limit()` is a distraction in the one cell I'd copy for a baseline.
- sensitivity: "roadmap item X82, part G" is internal bookkeeping.

### 2. Quiz

**Q1.** Among subscribers who start a three-month term, would raising each monthly price by 12% (only where the raised price stays inside the engine's band, otherwise keeping the engine's price) change the month-3 renewal share and month-3 revenue, compared with the engine's own prices? A 15% cut is a secondary plan. Cells: title, At a glance, plan.

**Q2.** The rise would cut month-3 renewals by about 10 percentage points (95% interval 9.0 to 11.5 points) and lower month-3 revenue by about 0.31 per subscriber (interval 0.20 to 0.42). The lost renewals cost more than the higher price brings in. The cut would raise renewals by about 10.5 points, but the analysis can't tell whether it raises revenue. The intervals cover sampling noise only, and these data are simulated. Cells: At a glance, ltmle-reading, revenue-reading, interpret.

**Q3.** Engaged subscribers get higher prices and also renew more, so a raw comparison makes high prices look harmless: the regression without engagement shows only −0.02. A price also lowers next month's engagement and moves the engine's next price. So engagement is both a confounder and part of the effect, and one regression can't both adjust for it and let it carry the effect. Cells: association-reading, failure-mode-reading.

**Q4.** Four conditions matter.
- **No unrecorded common cause:** the engine log must record every input that affects both a price and the renewal, such as a competitor price or a manual override. The data cannot check this, and no sensitivity bound exists.
- **Overlap:** the plan's prices must fall where the engine actually prices similar subscribers. The band guarantees this only if the engine prices across the whole band. The weights check shows how thin the data get, but that check is partial.
- **Consistency and no interference:** a price means the quoted price, and one subscriber's price doesn't change another's renewal. Both are judgment calls the data can't check.
- **Model accuracy:** the outcome models and density ratios must be reasonably accurate for the interval to hold. This is only partly checked: the outcome model is scored on its training rows, and the classifier isn't scored at all.

Cells: plan, identify-reading, ltmle-reading, assessment-reading, sensitivity, interpret.

**Q5.** These are the places to edit:
- data: replace `make_sequential_pricing` with my own load, and drop every `truth` line.
- association, failure-mode `planned_prices`, and support `ceiling`/`lowest`: the hand-written band limits 4 + 2e and 8 + 2e.
- protocol: the ten `StudyProtocol` fields.
- identify: the column names in `pricing_design`, plus my own `Support` bands and `ModifiedPolicy`/`DynamicRegimen` rules in place of `PRICE_BANDS`/`PRICE_PLANS`.
- ltmle: the learners and possibly `CrossFitting`.
- revenue: `q_bounds`.
- support: the factors.

Gaps: the page shows no cut rule and no months 2–3 rules, and it doesn't say which outcome model to use for revenue. Cells: data, association, protocol, identify, ltmle, revenue, failure-mode, support.

**Q6.** The page warns against these conclusions:
- That the result is a price elasticity, or the effect of prices outside the band.
- That the cut raises revenue.
- That the intervals protect against a missing confounder. They don't, and neither do the refutation checks.
- That one simulated sample shows the method works in general.
- That `supported` vouches for this page's models or plan.

Also, about a fifth of prices stay at the engine's value under each plan. Cells: interpret, refute-heading, sensitivity, ltmle-reading.

**Q7.** A price changes next month's engagement and the engine's next price, and both of those change renewal. A single regression holds them fixed, so it estimates the "both held" effect (−0.080) rather than the full effect (−0.100). More data won't close that gap. Dropping engagement is worse, because then the estimate is confounded.

For a larger rise, the data still give an estimate at 25% that lands near the truth. But the effective sample shrinks to about 1,977 of 10,000, the interval triples in width, and 45% of month-3 prices aren't raised at all, so it's largely a different plan. No simulation study checks 25%. So the data support it, but weakly. Cells: failure-mode-reading, support-reading.

### 3. Structure

The headings read like this: title question → At a glance → The question → The data → Why engagement makes the comparison hard → Set up the analysis → Effect on renewals → Effect on revenue → Why one regression cannot answer a month-by-month question → Is there enough data for a bigger price rise? → Check the weights and the models → Try to break the result → What this analysis cannot check → What we can and can't conclude → Go deeper (How we know the method works / Other estimators / Checks this page does not run) → Where to go next. It's a sensible arc: answer, problem, method, results, robustness, limits.

Headings that did not predict their content:
- **"The question"** also holds the refusal of a plain 12% rise, the Assumption 4 discussion, the causal graph and the key assumption.
- **"The data"** opens with imports and a version note.
- **"Set up the analysis"** also holds the whole identification step and the long assumption dump. That step deserves its own heading.
- **"Effect on revenue"** turns out to be a deliberate demonstration of a wrong model, which the heading doesn't hint at.
- **"Effect on renewals"** opens with a method explainer and ends with a discussion of the `supported` label.

At a glance gave me the full answer before any code: the effect size with its interval, revenue, the regression's bias, the key untestable assumption, and the note that the data are simulated. I could brief my manager from it alone. The only gap is that it doesn't say plainly that the rise loses month-3 revenue as a business conclusion; that line comes later, in revenue-reading.

## Response (round 3 draft)

- plan: the cap sentence now names the data's obstacle (no recorded price at the ceiling) before Assumption 4; the cut is "for the opposite direction"; "The graph shows" is gone.
- data-reading defines `regimen`; the data cell prints "true values from the simulation".
- protocol-heading says the protocol is optional; protocol-reading says what a fit without one loses.
- identify gets its own heading ("Describe the prices and the plans"). Its comment says why the inverse and slope are needed and how months 2 and 3 and the cut follow. identify-reading says the rest of the summary can be skipped and points to "a later section" for the weight check.
- ltmle-reading says which summary lines can be skipped; the SparseInfluenceWarning gets a plain meaning; the `g_bounds` explanation lives in one Details block.
- revenue-heading gives the reason for `q_bounds` and says which outcome model to use for one's own data; revenue-reading no longer repeats the coverage caveat.
- support-heading is rewritten around the two regions and names `zero_weight_share`; support-reading reads it, drops the restated estimates and truths, and reconciles `supported` with the unmeasured rise sizes.
- assessment-reading says what to do about the unscored classifier and rounds the weight tail; the `ratio_trim` option is named by its real class (`Targeting`).
- method-evidence says whether to add piece indicators; other-estimators glosses IPW and drops "regular".
- interpret refers to the assumptions instead of repeating the stacked list; sensitivity drops the roadmap item code.
- Kept: "in price units" (the `$` in the plan is math, not dollars), `thread_limit` (its comment says why), the seed sentence was dropped for budget.
