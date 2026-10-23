# Reader review: twins-causal-inference.ipynb

Persona: data scientist, five years of Python, pandas and scikit-learn, knows regression, CV,
CIs and p-values, no formal causal inference, never used cleverly. Has to explain a program
effect to a manager by tomorrow. Read only page.md and tells.md.

## 1. Flags

### Blocking

| cell | quoted text | why it blocks me |
| --- | --- | --- |
| title | "A missing factor as strong as the strongest recorded fact on each side would still leave the interval below zero." | "On each side" and "as strong as" have no meaning yet. The sides (birth weight, smoking) and the strength measure only arrive in sensitivity-heading. The interval was also just given as "156 to 191 g", positive, and now it is "below zero". I can't pass this sentence to my manager. |
| protocol-heading | "It records what the estimate means and does not change it." | If it doesn't change the estimate, why must I fill in ten fields? The page never says what I lose by skipping it, or whether the library requires it. |
| protocol (output) | "time zero", "horizon", "intercurrent-event handling", "interference unit", "Exchangeability", "Consistency", "Positivity" | Library and trial vocabulary with no plain meaning at this point. The reading explains two lines and leaves the rest. "Exchangeability" is never defined anywhere. I only guess it is the same as "no unmeasured confounding" later. |
| att-fit (code) | `scaled = np.concatenate(list(result.nuisance.outcome.arms.values()))` … `print(f"initial outcome predictions: ...")` | I can't tell why this is in the main code. The reading skips it, and the Details only repeats the range (1,286 to 3,152 g) without saying what it should tell me. |
| att-fit (output) | "n = 51874; covariates = 60" | The page has said 18 adjustment variables everywhere. Where do 60 come from? Probably category dummies, but the page doesn't say, so I'd worry something went wrong. |
| att-fit (output) | "fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "targeting: pooled", "propensity truncated to [0.002022, 0.998]; ATT/ATC to [0.025, 0.975]", "data 38b89c10733cb0a8 \| folds 2e17bcad9ec0a91b" | A block of header lines with no reading. "The answer is in the bottom table" helps, but I don't know if anything up here needs checking. The truncation numbers only make sense two sections later. |
| gestation-reading | "A fit within weeks would estimate neither the total effect nor the part that bypasses gestation." | "Total effect" and "the part that bypasses gestation" are not defined. The reading also never says plainly what the reversal before 32 weeks means: does it show that smoking helps early twins? The heading cell gives the mechanism (troubled non-smoking pregnancies), but the reading doesn't connect the reversal to it. |
| assessment-reading | "asks for a review of the treatment model, but it does not show that the estimate is wrong" | What review? What do I do next? Refit with different learners, ignore it, report it? There is no next step. |
| assessment-reading | "The outcome model explains a share of 0.085 of the variation in birth weight, which is expected without gestational age." | att-fit-reading says the interval is valid "when both models are reasonably accurate". Is an R² of 0.085 reasonably accurate? The page leaves that tension open. |
| assessment-heading / assessment-reading | "above 1 means too moderate" / "The overlap check flags the lower limit, which 6,686 pairs are raised to." | "Too moderate" is unclear (not extreme enough?). The heading says the upper limit keeps look-alike controls from dominating, then the reading says the lower limit is what got flagged, and I don't learn whether that's a problem until overlap-reading. |
| sensitivity-heading | "`cf_d`, the share of the variation in the estimate's weights that only it adds" | "The estimate's weights" means nothing to me. The Details mentions a "Riesz representer", which doesn't help. I can't explain cf_d to anyone. |
| simulated-confounding-heading / -reading | "adds a simulated hidden variable that flips some recorded smoking (the treatment strength)" / "Flipping smoking alone moves it toward zero … because flipped records mislabel who smoked" | A confounder causes smoking. It doesn't relabel records. As described, this looks like a misclassification test, and I can't tell what question it answers about confounding. |
| simulated-confounding-reading | "When the hidden variable raises both smoking and the weights … at the strengths 0.02 and -0.1" / "between the grid's 0 and ±0.1 by the `induced_outcome_association` column" | I have to remember that a positive outcome strength *lowers* weights to follow this. The calibration compares benchmark values in outcome SD (0.138, 0.171) with a column whose units aren't given (0.2352 at ±0.1). I can't check the claim that they sit "between 0 and ±0.1". |
| over-adjustment-reading | "a biased path that they open" | Not explained. It is the key reason the prior-birth items might be wrong to adjust for. |
| over-adjustment (code), simulated-confounding (code), gestational-age (code), plausibility (code) | `refits = {...}`, `benchmark_covariates=("mother_education", "married")`, `GESTATION = {...}`, `assert pairs_kept == len(pairs)` | No hint which lines to change for my own data. The other cells have "For your own data" comments. The plausibility `assert` and the TWINS column names would fail on my data. |

### Tells

| cell | quoted text | tells-table row |
| --- | --- | --- |
| plan | "The graph shows what we assume causes what." / "The section "Why not adjust for gestational age?" shows why." | narration of the page |
| association-heading | "The code compares the two groups' mean weights, then shows four facts …" | narration of the page |
| plausibility-heading | "Before any estimate, the page fixes one rule" | narration of the page |
| sensitivity-reading | "The table gives each recorded covariate's strengths." | narration of the page |
| assessment-heading, overlap-reading, refute-heading | "they cannot detect a missing confounder" / "The check describes the fitted model, not the population." / "None can detect a missing confounder" | repeated defensive caveats (said three times in three consecutive sections) |
| gestation-heading, overlap-reading, assessment-reading, refute-generated Details | "compares mean weights by week, not effects" / "describes the fitted model, not the population" / "but it does not show that the estimate is wrong" / "It does not show that the real birth weights follow that simulated law" | the "X, not Y" contrast as a habit (four or more instances; the gestation one earns its place) |
| overlap-reading | "the estimate moves only from -173.3809 g to -173.0626 g" | output restated digit by digit ("moves by less than 0.4 g" would do) |
| refute-reading | "The 70% refits spread by 7.7493 g, against 5.808 g predicted (ratio 1.3342, p = 0.0386)" | output restated digit by digit |
| simulated-confounding-reading | "by at most 2.0528 g … by 20.934 g at 0.02 and 44.98 g at 0.05 … -120.52 g … 0.0260 and 0.0219" | output restated digit by digit |
| att-fit-reading | "-173.27 g, with a standard error of 8.872 g and a 95% interval of -190.66 to -155.88 g" | output restated (it is the answer, but four-to-five significant figures add nothing) |
| gestation-reading | "The 115 pairs with no stated gestation leave this table only." | restated output (already in the code comment and the output line) |
| refute-generated Details | "the real birth weights follow that simulated law" | abstract vocabulary ("law") |
| refute-reading, refute-generated-reading, simulated-confounding-reading | `verdict`, `descriptive`, `L1`, `L2`, `induced_outcome_association` | backticks on output tokens (moderate, not extreme) |
| title | "## At a glance" | possibly the same template on every page. I can't judge from one page, but the heading looks like a fixed mold. |

No em dashes, bold lead-ins, or "does not support" checklists found.

### Minor

| cell | quoted text | note |
| --- | --- | --- |
| title / att-fit | "lowered … by 173 g … 156 to 191 g" vs "-173.27 … [-190.66, -155.88]" | The sign flips between prose and output. I can work it out, but it slows me down. |
| plan | "or for prenatal care, which smoking can change" | Prenatal care isn't in the graph or in C, so it comes out of nowhere. |
| data-heading / plausibility | "NCHS", "TWINS files of Louizos et al. (2017)" | The acronym is never expanded. |
| load-data (output) | "pairs with smoking recorded: 0.1628" | The label says "pairs" but the value is a share. |
| plausibility Details | "Those 28 are probably recording errors, but the rule keeps them" | Keeping known errors needs one more sentence of comfort, for example whether 28 pairs could move the answer. |
| protocol (code) | "Pass the outcome range to the fit as q_bounds." | q_bounds isn't explained until fit-heading. |
| protocol (output) | "schema 1; 2ca4fc1d3e961ddb" | Unexplained hash. |
| identify (output) | "Y = Y^a when A = a", "E_{W \| smoked=a}", "comparison arm" | Notation (W, Y^a) is never introduced. The page uses C for covariates. The reading translates most of it, but not "the conditioning event has positive probability". |
| fit-heading | `learner_folds=3`, `Runtime`, boosting hyperparameters | Should I change these? There's no hint. |
| att-fit-reading | "a little less than the 2,427.2 g of the non-smoking pairs" | So what? I'd like one clause on what that gap means (non-smokers' background is more favourable). |
| gestational-age (output) | "share born before 37 weeks: non-smoking 0.4873, smoking 0.5024" | The page says "smoking shortens pregnancies", but the evidence shown is a 1.5-point gap, and the reading doesn't say whether that's meaningful. |
| gestational-age, overlap | `[figure]` | Neither figure gets a reading. |
| assessment (output) | "AUC: 0.799" | No reading. I don't know if high AUC is good or bad for overlap here. |
| assessment-reading | "5% of smoking mothers lie above 0.745, against 1% of non-smoking mothers above 0.563" | Comparing different percentiles at different thresholds is hard to parse. |
| assessment (output) | "checks that need attention: ('support', 'nuisance_models')" | Library names. The mapping to "calibration" and "overlap" is implicit. |
| assessment (output) | "solved the estimated efficient score equation" | Jargon, though the reading rescues it. |
| overlap-reading | "non-smoking pairs, which weigh little in the ATT" | Why they weigh little is only in a Details block of another section. |
| refute-heading / refute (output) | "refit 20 times" / "scatter ~ 5.808" | How the 20 split across the three tests isn't said. I also don't see why the predicted scatter (5.8) is smaller than the SE (8.9). |
| sensitivity (output) | "one-sided 95% limits: [-302.0, -44.4]" / `rho=1.0` / "move (g)" column | "One-sided" is confusing for a two-number range. rho is only in Details. The move column gets no reading. |
| sensitivity Details | "a missing confounder unrelated to them could be stronger than any single benchmark" | This qualifies the main sensitivity conclusion but sits in a collapsed block. |
| method-evidence | "stacked point-treatment CV-TMLE" | CV-TMLE is never defined. |
| refute-generated | `test.rung`, "level `L1`" | Library vocabulary in code and output. |
| refute-generated Details | `reviews/notebook-review/probes/twins-birth-weight/generated_outcome_400.py` | An internal path I can't open. "probes" is internal vocabulary. |
| evalue (output) | "Chinn's log(OR) / 1.81 step" | Jargon. The reading summarises it, but the risk ratio of 0.7798 for a weight still feels unexplained. |
| simulated-confounding (output) | "mother_education outcome 86.7914" | Units are not stated (grams?). |
| interpret | "smoking lowered each twin's birth weight" | The outcome is the pair mean. "Each twin, on average" is fine, but it took me a second. |

## 2. Quiz answers

**Q1. What decision or question does this analysis answer?**
How much would a smoking-cessation program raise twin birth weights? Put precisely: among twin
pairs whose mother smoked, how much heavier would the twins have been, on average, had she not
smoked (the ATT)? Cells: title, plan, interpret.

**Q2. The answer with uncertainty, for a manager.**
Among twin pairs born 1989–1991 to smoking mothers, in the states that asked about tobacco,
smoking made each twin about 173 g lighter on average. The plausible range is roughly 156 to
191 g. That range only reflects sampling noise and may be a little too narrow. It holds only if
the 18 recorded background facts capture everything that drove both smoking and birth weight.
Cells: title, att-fit-reading, refute-reading, interpret.

**Q3. Why is the simple comparison wrong here?**
Smoking mothers differed from non-smoking mothers in other ways that also affect birth weight.
They were more often unmarried (0.41 vs 0.22) and in the lowest education levels (0.32 vs 0.15),
and among non-smokers those traits go with lighter twins. So part of the raw 196 g gap would
appear without any smoking. A high birth order pushes the other way. Cells: association,
association-reading, title.

**Q4. What must be true, and which conditions can the data not check?**
- No unmeasured confounding: the 18 facts capture every common cause of smoking and birth weight. The data can't check this.
- Smoking is recorded correctly on the certificates. The data can't check this.
- Smoking doesn't change the chance of two live births with unequal weights (selection). The data can't check this.
- Dropping the pairs with unstated smoking doesn't bias the effect. Not checked.
- "No smoking" works the same whether the mother never smoked or quit (consistency), and one mother's smoking doesn't affect another pair. These need judgment.
- Overlap: each smoking mother has non-smoking counterparts with a similar background. The data can partly check this.
- Large-sample validity with reasonably accurate models.

Cells: load-data-reading, protocol-reading, identify-reading, att-fit-reading, assessment-heading,
interpret.

**Q5. Which lines would you change for your own data?**
- load-data: build `pairs`, one row per unit with treatment, outcome and covariates, and define `ADJUSTMENT`.
- association: the `factors` dict.
- protocol: the ten `StudyProtocol` fields.
- identify: the `outcome=` and `treatment=` names and `ADJUSTMENT`.
- att-fit: the learners and `q_bounds` (here `NCHS_RANGE`, defined in the plausibility cell) set to my outcome's range.
- sensitivity: the benchmark loop over my confounders.
- refute-generated: `intercept`, `effect`, `adjustment_scale`.

The page gives no hint for the plausibility cell (TWINS columns, the `assert`), the gestational-age
cell, `benchmark_covariates` in simulated-confounding, or the `refits` dict in over-adjustment. I
would have to guess that those need changing too.

**Q6. What should you not conclude?**
- The result says nothing about infant survival or fetal death, singletons, or other years and states.
- It doesn't split the effect into the part through shorter pregnancy and the part through slower growth.
- It is not causal if a strong confounder is missing. No check on the page can detect one.
- The interval may be a little optimistic.
- The E-value and the simulated-confounding surface are not bounds on the bias. The reportable bound is the one in "What if a confounder is missing?".
- The 400-refit pass doesn't show that the real birth weights follow the simulated model.
- The within-week table compares mean weights, not effects.

Cells: title, interpret, assessment-heading, refute-heading, refute-reading, evalue-reading,
simulated-confounding-reading, refute-generated Details, gestation-heading.

**Q7. Does the pre-32-week reversal show that smoking doesn't lower early twins' weight? What would
a gestation-adjusted model estimate?**
No. Within the same week, a non-smoking pregnancy that ended early more often had another cause,
such as a placental disorder, that also slows growth. So the within-week comparison sets smoking
pairs against unusually troubled non-smoking pairs. And because smoking shortens pregnancies,
adjusting for gestational age removes the part of the effect that acts through it. A
gestation-adjusted model would estimate neither the total effect nor the part that bypasses
gestation. It is biased for both. Cells: plan (graph with U → M, U → Y), gestation-heading,
gestation-reading.

I had to assemble this from the heading cell. The reading itself doesn't spell out "the reversal
does not mean smoking helps".

## 3. Structure from headings alone

From the headings, the page goes: question and summary (At a glance, The question), then data and
data checks (The data, Are the birth weights plausible?). Next come the naive comparison (Why a
simple comparison misleads), setup (Set up the analysis), the estimate (Estimate the effect), and a
side argument (Why not adjust for gestational age?). Then diagnostics (Check the fit, Try to break
the result), sensitivity to hidden confounding (What if a confounder is missing?), and conclusions
(What we can and can't conclude). An appendix of extra checks follows (Go deeper: How we know the
method works, Test the method on birth weights with a known effect, How strong would a confounder
be on a risk-ratio scale?, Simulate a hidden confounder, Could some covariates be effects of
smoking?), then Where to go next. It's a sensible order. "Why not adjust for gestational age?"
breaks the flow between the estimate and the fit checks, and would sit better near The question or
before Estimate the effect.

Headings that did not predict their content:
- **Set up the analysis**: it holds the protocol *and* the list of identifying assumptions (identify cell). The page's most important assumption ("no unmeasured confounding") hides under a heading that sounds like plumbing, and the identify part has no heading of its own.
- **How we know the method works**: the section mostly says that no study checks this page's models, folds, or sample size. The heading promises more assurance than the content gives.
- **Simulate a hidden confounder**: the treatment strength flips recorded smoking, which reads as misclassification rather than a confounder. The content doesn't match my picture of a confounder.
- **Check the fit**: it predicts model diagnostics, but half the section is about probability limits and overlap, which I would not have expected under "fit".

All other headings predicted their content.

**Did "At a glance" give the answer before any code?** Yes. It gives the question, the data, the
estimate (173 g lighter, 95% CI 156 to 191 g), the comparison with the 196 g simple difference,
the main caveat (unmeasured confounding cannot be checked), and the fetal-death limitation, all
before the first code cell. Two weaknesses:
- The sensitivity sentences ("as strong as the strongest recorded fact on each side", "twice as strong as birth order") can't be understood at that point. The sign switch from "156 to 191 g" to "below zero" is jarring.
- It doesn't mention that the interval may be a little narrow, which the conclusion does.
