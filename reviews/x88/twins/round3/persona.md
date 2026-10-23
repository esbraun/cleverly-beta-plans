# Reader review: twins-causal-inference (persona: data scientist, new to causal inference)

## 1. Flags

### Blocking

| cell | quoted text | why |
| --- | --- | --- |
| title (At a glance) | "Even a missing factor that predicts birth weight as well as birth order and smoking as well as alcohol use, the strongest recorded facts, would leave a clear loss. One twice as predictive of birth weight ... could stretch the interval to no loss." | I can't tell what "predicts ... as well as" measures yet, and "stretch the interval to no loss" is hard to parse. Is that good news or bad news? I couldn't repeat this to my manager without the sensitivity section, and even that section uses `cf_y`/`cf_d`, which I don't understand. |
| title | "The interval may be a little narrow." | No reason is given here. The reason only shows up in refute-reading. |
| plan | the ASCII diagram (C, A, M, U, Y with arrows) | Nothing says what an arrow means (causes?) or how to read the diagram. U → M and U → Y matter later for the gestation argument, but the diagram is never tied to that argument. |
| plan | "or for prenatal care, which smoking can change" | Prenatal care is not in the diagram or in C, and nothing says whether it is in the data. |
| identify | output: "E_{W \| smoked=a}[...] for a in [1]", "Y^a", "comparison arm", "explicit-adjustment", "the conditioning event has positive probability" | W is never said to be the covariates (the page calls them C). Y^a, "comparison arm", and the last assumption are not explained. The reading covers only some of the lines. |
| identify | "`required nuisances` names the two helper models" | Fine as a gloss, but the reading never says what a "nuisance" is or why the library calls the models that. |
| fit-heading | `CrossFitting(n_folds=3)`: "each pair's predictions come from models trained without it." | It says what cross-fitting does but not why it is needed here. `learner_folds=3`, `Inference`, `Runtime` are not explained. |
| att-fit output | "fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "propensity truncated to [0.002022, 0.998]; ATT/ATC to [0.025, 0.975]", the two hashes | The header is mostly unread. ATC, "stacked", "fluctuation", and the 0.002022 limit aren't defined in the main text. The Details explains only some of it. |
| att-fit output | "p_value <1e-4" | The reading never interprets it. |
| assessment-reading | "suggests refitting with a richer treatment learner before you report" | The page then reports without refitting. Should I refit? With which learner? Does the 173 g still stand? I don't know what to do next. |
| assessment-reading | "The overlap check flags the lower limit, which 6,686 pairs are raised to." | Why raising pairs to a lower limit is a problem isn't said. assessment says the *upper* limit is the protective one, so this reads as a contradiction until the overlap cell. |
| overlap | the histogram figure; code comment "Look for the range where only smoking pairs appear" | The reading never says what the figure shows. Is there such a range? Where? |
| overlap-reading | "which weigh only their small odds of smoking in the ATT" | I can't follow this. Why does a pair's odds set its weight? The g/(1-g) weighting is only in an earlier Details. |
| refute output | "scatter ~ 5.808" | Where does 5.808 come from? The standard error is 8.872. The reading gives no explanation. |
| sensitivity-heading | "`cf_d`, how much it adds to the prediction of who smoked, measured on how much the estimate counts each pair" | I couldn't understand this definition, and the conclusion depends on it. The Details ("second moment of the Riesz representer") doesn't help me. |
| sensitivity-reading | "a confounder weaker than that on both sides cannot erase the effect, although one that is strong on a single side still can" | So what does the robustness value give me? It isn't clear whether 0.08 is reassuring. |
| sensitivity output | "one-sided 95% limits: [-302.0, -44.4] g" | "One-sided" for a two-ended pair of limits is confusing. Only the comment in the code explains it. |
| evalue-reading | "The E-value is 1.88 for the estimate and 1.81 for the interval limit nearest zero." | The reading doesn't say whether 1.88 is large or small, or what I should conclude from it. |
| evalue-reading | "risk ratio, 0.7798, for twins weighing above a cutoff" | Which cutoff? It isn't given. |
| simulated-confounding-reading | "On the outcome side they sit at 0.138 and 0.171 on a correlation-like scale (see Details), between the grid's 0 and ±0.1, whose correlations with the weights ... are 0.0018, -0.23, and 0.24." | I can't parse this. 0.138 > 0.1, so they are not "between 0 and ±0.1" unless you convert scales, and the sentence leaves that step to me. The output also shows 86.79 and 107.67 with no unit given. |
| simulated-confounding | `induced_treatment_association` column; treatment strength 0.05 gives -64 g | The reading never says how plausible a strength of 0.05 is, beyond "near 0.02", or how to read the treatment-association column. |
| refute-generated | "level `L1`", "level `L2`", `test.rung` | This is library vocabulary with no plain meaning beyond "shows numbers without pass/fail". |
| refute-generated | "`effect=-0.1` is on the log-odds scale of that range"; "bias ... in units of the spread of the refit estimates" | I wouldn't know how to choose `intercept`/`effect` for my own outcome. "Log-odds scale of a range" isn't explained. |
| method-evidence | "stacked point-treatment CV-TMLE" | CV-TMLE is never defined. I can't connect it to "TMLE with cross-fitting" without guessing. |

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| plausibility-heading | "Before any estimate, the page fixes one rule" | narration of the page |
| protocol-reading | "Two lines matter." | narration / generic signpost |
| att-fit-reading | "The bottom table gives -173.27 g" | narration of the page |
| (Details) att-fit | "The header lines record the method's settings" | narration |
| association-reading | "(a share of 0.4053, against 0.2165) ... (0.3216, against 0.1460)" | output restated digit by digit |
| refute-reading | "Shuffled smoking gives 0.5423 g on average ... (ratio 1.3342, p = 0.0386)" | output restated digit by digit |
| overlap-reading | "from -173.38 g to -173.06 g" | output restated digit by digit |
| gestation-reading | "a share of 0.5024 against 0.4873"; "-135.9 g to -255.8 g" | output restated digit by digit |
| sensitivity-reading | "0.0827 (0.0757 for the interval)", "0.0145", "0.1822" | output restated digit by digit |
| simulated-confounding-reading | "0.0260 and 0.0219 ... 0.0018, -0.23, and 0.24" | output restated digit by digit |
| refute-generated-reading | "-148.93 g, against a true effect of -152.35 g ... (-0.37 to 0.87)" | output restated digit by digit |
| title, refute-reading, interpret | "The interval may be a little narrow" (3 times) | repeated defensive caveats |
| title, plan, identify-reading, interpret, over-adjustment-reading | "which the data cannot check" / "the data cannot tell" | repeated defensive caveats |
| assessment-heading, refute-heading | "they cannot detect a missing confounder" / "None can detect a missing confounder" | repeated defensive caveats |
| evalue-reading, simulated-confounding-reading | "the E-value is not a bound" / "The surface is not a bound" | repeated defensive caveats |
| refute-reading, evalue-reading | "no simulation study backs ..." / "No simulation study checks ..." | repeated defensive caveats |
| title | "Even a missing factor that predicts birth weight as well as birth order and smoking as well as alcohol use, the strongest recorded facts, would leave a clear loss." | stacked qualifiers |
| gestation-heading | "The table compares mean weights by week, not effects." | "X, not Y" contrast |
| assessment-reading | "it does not show that the estimate is wrong" | "X, not Y" contrast |
| gestation-reading | "A fit within weeks would estimate neither the whole effect of smoking nor the part that bypasses gestation." | "X, not Y" contrast (neither/nor form) |
| protocol-heading | "It is optional and does not change the estimate, but ..." | "X, not Y" contrast |
| simulated-confounding-reading, sensitivity | "the bound", "the surface", "The calibration puts ..." | abstract vocabulary |
| assessment-reading | "The last line confirms that the correction step did its job." | generic summary closer |
| title | "At a glance" heading | same template on every page (I can't confirm from this page alone) |
| assessment-reading, refute-reading, refute-generated | `nuisance_models`, `support`, `verdict`, `descriptive`, `L1`, `L2` | backticks on output tokens (moderate) |

### Minor

| cell | quoted text | why |
| --- | --- | --- |
| load-data output | "pairs with smoking recorded: 0.1628" | The label reads like a count of recorded pairs, but the number is the share who smoked. The reading never says "16% smoked". |
| plausibility (Details) | "Those 28 are probably recording errors, but the rule keeps them, because NCHS already checked each weight" | It sounds self-contradictory. If NCHS checked them, why are they probably errors? |
| plausibility output | "pairs over 40% discordant" | "Discordant" is only defined in the Details. |
| association-reading | "A fair comparison matches mothers with the same recorded background." | The method doesn't match. It models. That surprised me when I got to TMLE. |
| association-reading | the alcohol row | It is never mentioned, though alcohol comes back as the strongest smoking-side factor. |
| protocol | comment "Pass the outcome range to the fit as q_bounds" | q_bounds isn't introduced until the fit cell. |
| protocol | `horizon="Birth"` | "horizon" isn't explained. The comment explains three fields but not this one. |
| identify | `summary(protocol="fingerprint")` | What does the argument do? |
| att-fit-reading | "background explains 22 g of the 196 g simple gap" | Useful, but it's buried after a note about indicator columns. |
| att-fit (Details) | "Wald interval", "influence curve", "rate condition", "logistic fluctuation" | Too dense for me, though acceptable in a Details block. |
| refute-heading | "the cell takes about 45 minutes" | This is useful, but it should say whether I can skip the cell. |
| sensitivity-reading | "1.9 times birth order's" vs title "twice as predictive" | The same number is phrased two ways. |
| over-adjustment-reading | "a bias that adjusting for them creates, through unrecorded causes they share with this birth's weight" | This needs the collider idea from the gestation section, and it isn't linked back. |
| refute-generated (Details) | "The standard-error and coverage readings are withheld for this outcome" | No reason is given. |

## 2. Quiz answers

**Q1. What decision or question?** A program that helps pregnant smokers quit needs to know how much lighter smoking makes twins. The question is: among twin pairs whose mother smoked, how much heavier would the twins have been, on average, had she not smoked? That is the ATT. (title, plan)

**Q2. The answer, with uncertainty, for a manager.** Among twins of mothers who smoked (US, 1989–1991, states that recorded smoking), smoking made each twin about 173 g lighter on average. The 95% interval is about 156 to 191 g, and it may be a little too narrow. Without smoking, those twins would have averaged about 2,405 g instead of 2,232 g. (title, att-fit-reading, att-fit output, refute-reading, interpret)

**Q3. Why the simple comparison is wrong.** Smoking mothers differ in other ways. They were more often unmarried and less educated, and those traits go with lighter twins even among non-smokers. So part of the 196 g raw gap would appear without any smoking. Birth order pushes the other way. Adjusting removes about 22 g of the raw gap. (association-reading, att-fit-reading, title)

**Q4. What must be true, and what can't the data check?** The 18 recorded facts must capture every common cause of smoking and birth weight (no unmeasured confounding). The certificates must record smoking correctly. Smoking must not have changed the 18 facts. Smoking must not change the chance of two live births with unequal weights. "Not smoking" must mean the same thing however a mother came not to smoke. One mother's smoking must not affect another pair. Each smoking mother needs comparable non-smoking mothers (overlap). The interval is valid in large samples when both models are reasonably accurate. The page says the data cannot check no unmeasured confounding, correct recording, unchanged covariates, or the live-birth selection (interpret, title, identify-reading). Overlap can be partly checked (identify-reading), and it was flagged (assessment-reading). The interval also depends on the treatment model, whose calibration was flagged (assessment-reading). Consistency and no interference "need judgment" (identify-reading).

**Q5. Lines to change for my own data.**
- load-data: build `pairs` with treatment, outcome, and covariates, and `ADJUSTMENT`.
- plausibility: `NCHS_RANGE` and the TWINS columns.
- association: the `factors` dict.
- protocol: the ten `StudyProtocol` fields.
- identify: the outcome and treatment names and `ADJUSTMENT`.
- att-fit: the learners and `q_bounds`.
- sensitivity: benchmark my own confounders.
- simulated-confounding: `benchmark_covariates`.
- over-adjustment: the `refits` groups.
- refute-generated: `intercept`, `effect`, `adjustment_scale`.
- gestational-age: reuse the pattern for any variable the treatment can change.

Each of these cells has a "For your own data" comment. I would still not know how to pick the `refute-generated` parameters (see flags).

**Q6. What not to conclude.**
- It is not an effect on infant survival or fetal death, on singletons, or on other years or states (interpret, title).
- It doesn't split the effect into a shorter-pregnancy part and a slower-growth part (interpret).
- It is the gain from no tobacco at any time in the pregnancy. It is not the gain from quitting partway (interpret).
- Don't conclude that smoking helps early-born twins (gestation-reading).
- The fit checks and refutation tests can't detect a missing confounder (assessment-heading, refute-heading).
- The E-value and the simulated surface are not bounds (evalue-reading, simulated-confounding-reading).
- The method-validation study does not cover this page's models or sample (method-evidence).
- The 400-refit check says nothing about the interval, and it doesn't show that real weights follow the simulated outcome (refute-generated Details).

**Q7. Gestation reversal.** No. Before 32 weeks, comparing within the same week pits smoking pregnancies against non-smoking pregnancies that ended early for some other reason, such as a placental disorder, that also slows growth. The non-smoking comparison group is unusually troubled, and that produces the reversal (gestation-heading, gestation-reading, plan diagram U). A model that adjusts for gestational age would also remove the part of the effect that works through shorter pregnancies. It "would estimate neither the whole effect of smoking nor the part that bypasses gestation" (gestation-reading, gestation-heading). The page doesn't say which way or how far that estimate would be off, so I can only say it estimates neither quantity of interest.

## 3. Structure from headings

From the headings alone, the page goes:
1. **At a glance**: the answer.
2. **The question**: the estimand and the diagram.
3. **The data**: loading and filtering, plus a sub-check, "Are the birth weights plausible?"
4. **Why a simple comparison misleads**: the confounding.
5. **Set up the analysis**: the protocol and the estimand.
6. **Estimate the effect**: TMLE.
7. **Why not adjust for gestational age?**
8. **Check the fit**: diagnostics.
9. **Try to break the result**: refutation tests.
10. **What if a confounder is missing?**: sensitivity.
11. **What we can and can't conclude**
12. **Go deeper**: method evidence, a known-effect simulation, the E-value, a simulated hidden confounder, over-adjustment.
13. **Where to go next**

Headings that did not predict their content:
- **Set up the analysis.** It covers two separate steps, the protocol and `identify` (the assumptions list), and the second has no heading of its own. I would not guess that the list of assumptions lives here.
- **Try to break the result.** It promises a stress test of the conclusion. The cell itself says none of these checks can detect a missing confounder, which is the main threat.
- **How we know the method works.** It promises evidence, but the content says no study checks this page's models, folds, or sample size.
- **Check the fit.** It also holds the overlap and truncation analysis, plus a recommendation to refit that is never acted on. I expected model-fit metrics only.
- **Go deeper.** It implies optional extras, but "Could some covariates be effects of smoking?" bears directly on whether the 18 adjustment variables are right, and the conclusion doesn't mention it.
- **The data.** This one predicts its content (loading, filtering, plausibility).

**Did "At a glance" give the answer before any code?** Yes. The second paragraph gives the number (about 173 g lighter, 95% CI 156–191 g), the population (smoking mothers' twins), and the raw-gap comparison (196 g) before any code. The caveat paragraph names the main assumption and the live-birth limit. Its sensitivity sentences ("predicts birth weight as well as birth order...", "stretch the interval to no loss") are too compressed to use before reading the sensitivity section.
