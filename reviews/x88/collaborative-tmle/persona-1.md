# Persona review 1 (isolated Opus medium reviewer, verbatim)

Page: branch claude/project-thread-06dmg9 at e0fa46d.

# Reader review: collaborative-tmle.ipynb (persona: data scientist, new to causal inference and cleverly)

## 1. Flags

### Blocking

| # | cell | where | quoted text | problem |
| --- | --- | --- | --- | --- |
| B1 | title, `title` (At a glance) | prose | "Collaborative TMLE: when staffing strongly predicts…"; "That gives standard TMLE a few patients with very large weights. Collaborative TMLE models the offer from the predicted chance of success instead" | The first screen depends on "standard TMLE", "collaborative TMLE", "weights" and "its outcome model / one of its two models", and none of them is defined until `tmle-heading`. I can copy the number, but I can't tell my manager why there are two methods or why weights matter. |
| B2 | `title`, `sensitivity-reading`, `interpret` | prose | "a missing confounder a little stronger than the strongest recorded one could pull the interval to zero"; "One as strong as readiness, the strongest recorded confounder"; "a hidden factor a little stronger than readiness could overturn the result" | The `sensitivity` output shows that "a confounder as strong as navigator_staffing" already gives one-sided limits "[-0.2033, 0.5267]", so the interval crosses zero. The page calls readiness "the strongest" without saying by which measure, even though the plan treats staffing as a possible confounder. The reading mentions staffing only through the 0.0005 tipping value and never says plainly that a staffing-strength confounder overturns the result. That changes what I would tell my manager, so this is the most serious flag. |
| B3 | `sensitivity-heading`, `sensitivity-reading` | prose | "`cleverly` computes the bound only for standard TMLE … and the two fits share the outcome model."; "thinner for the collaborative estimate" | The headline estimate is the collaborative one, but its sensitivity is inferred from the standard fit with no reasoning I can follow. "Thinner for the collaborative estimate" is asserted with no number behind it. |
| B4 | `sensitivity` output / `sensitivity-reading` | output | "nu^2, an input to the bound:       8.042" | The main reading never interprets this line. Only a collapsed Details block does, using "second moment of the Riesz representer". I can't tell whether I should look at it. |
| B5 | `sensitivity-heading` | prose | "the share of the variation in the patients' weights that only the confounder adds"; "The bound then treats a missing confounder as strong as each recorded characteristic (`benchmark`, `omitted_confounding`), in the worst case, and the code searches for the strengths…" | I can't picture what `cf_d` measures. The second sentence packs three steps and two API names into one line. I couldn't rerun this reasoning on my own data. |
| B6 | `stress-intro`, `stress-reading` | prose | "Simulate a hidden confounder"; "So no cell here is a confounding scenario: each moves the estimate by mislabeling offers, outcomes, or both."; "on a scale that does not match the grid's" | The step's purpose falls apart in its own reading: it doesn't simulate confounding, and its benchmark can't be compared with its grid. I can't tell why it is on the page or what I would learn from running it on my data. |
| B7 | `collaborative-heading` | prose | "it predicts the offer from the predicted chance of success, separately for each option (`strategy="oat"`, outcome-adaptive, with `oat_design="per_arm"`)" | I can't tell what "predicts the offer from the predicted chance of success, separately for each option" means mechanically, or why that is still a valid adjustment for confounding. "Outcome-adaptive" and "per_arm" are library terms with no plain meaning given. |
| B8 | `collaborative-reading`, `assessment-reading` | prose | "a large gap warns of a wrong one; in a simulation we ran with data like these, the gap stayed below 0.038 on 95% of draws"; "so on your own data watch the gap between the two estimates" | This is the only check offered for the assumption collaborative TMLE adds, but the page gives no threshold that applies to my own data. The 0.038 is specific to this simulation. |
| B9 | `assessment` output / reading | output | "checks that need attention: none" | The page doesn't say which checks ran, so "Nothing needs attention" tells me nothing. The same reading says no check tests the outcome model's form. |
| B10 | `tmle-heading` | prose | "Models this small can be fitted and used on the same rows (`CrossFitting(enabled=False)`)." | Cross-fitting is never defined, and the page doesn't say when I must turn it back on. With my own data and flexible learners, I wouldn't know whether this line has to change. |
| B11 | `tmle` output / `tmle-reading` | output | "fluctuation: logistic (iterative)"; "ATT/ATC to [0.025, 0.975]"; "The other lines repeat the setup and record the data and version." | ATT and ATC are undefined, and "fluctuation" is not a setup line. The reading waves these lines away. |
| B12 | `protocol-heading`, `protocol` | prose and code | "The description does not change the estimate: it records what the estimate means."; ten-field comment; `navigation_protocol()` | I can't tell whether I need this step to get an answer on my own data. The ten fields are listed, but the page doesn't say which are required or what goes wrong if I leave them vague. The output's "schema 1; d6ac004f4e42dc00" and "(composite strategy)" are never explained. |
| B13 | `interpret` | prose | "so real standard errors should be grouped by day" | This names a real flaw in the reported interval and then gives no way to fix it. I would need it for my own data, which likely has the same structure. |
| B14 | `interpret` vs `identify-reading` | prose | "The data check none of these" vs "the data can partly check it [positivity]" and the AUC/gap checks | The two cells contradict each other about what the data can check, which is my Q4. |
| B15 | `identify` output | output | "Y^a", "E_W[E(… )]", "explicit-adjustment", "almost surely" | The reading translates the formula's idea, but the notation `Y^a` and the label "explicit-adjustment" stay undefined. It is readable, just barely. |
| B16 | `where-next` | prose | "read the [DR-TMLE case table]" | DR-TMLE is never defined. |

### Tells

| # | cell | where | quoted text | tells-table row |
| --- | --- | --- | --- | --- |
| T1 | `failure-reading` | prose | "0.0680 of the patients have a predicted offer probability below 0.1 and 0.0687 above 0.9. Its largest weight is 29.8, and the weighted offered group is worth only 0.45 … effective sizes of 0.98 and 1.00. Its standard error is 0.815 times" | output restated digit by digit |
| T2 | `refutation-reading` | prose | "The shuffled offers average about -0.002, the noise column moves each estimate by 0.013 standard errors or less, and the 70% refits spread by 0.021 and 0.016 against 0.023 and 0.019 predicted" | output restated digit by digit |
| T3 | `evalue-reading`, `generated-reading` | prose | "1.397 and collaborative TMLE at 1.361, with E-values of 2.14 and 2.06, and 1.74 and 1.71"; "(`se_ratio`, 0.9735 and 1.023) … (`coverage`, 0.94 and 0.95)" | output restated digit by digit |
| T4 | `failure-heading`, `assessment-heading` | prose | "The table compares the two fits' predicted offer probabilities and weights."; "The overlap check is the table above." | narration of the page |
| T5 | `title`, `collaborative-heading`, `collaborative-reading`, `assessment-reading`, `interpret`, `generated-reading` | prose | "collaborative TMLE is right only if its outcome model is right"; "The price is one more assumption: the outcome model must be right"; "valid … when the outcome model is right"; "No check tests whether the outcome model has the right form"; "It assumes a right outcome model"; "It does not show that the outcome model is right" | repeated defensive caveats: the same caveat appears six times |
| T6 | `collaborative-reading`, `refutation` Details, `sensitivity` Details, `method-evidence` | prose | "in a simulation we ran with data like these"; "A simulation we ran for this page" (×2), "A probe of the simulated population" | repeated caveat-style framing |
| T7 | `protocol-heading`, `generated-reading`, `evalue-reading`, `stress-reading` | prose | "does not change the estimate: it records what the estimate means"; "This shows … It does not show"; "The E-value is not a bound on the bias"; "no cell here is a confounding scenario: each moves…" | the "X, not Y" contrast. It is borderline as a habit, but it recurs. |
| T8 | `evalue` output | output | "No calibration covers this configuration, so the numbers are descriptive" | abstract vocabulary ("configuration") |
| T9 | `sensitivity-heading`, `collaborative-heading`, `tmle-heading` | prose | "(`benchmark`, `omitted_confounding`)", "(`strategy="oat"`, …, `oat_design="per_arm"`)", "(`CrossFitting(enabled=False)`)" | backticked API names stuffed into the prose instead of saying what the code does |
| T10 | `refutation-heading` | prose | "- `placebo` shuffles…; - `random_common_cause` adds…; - `subset` refits…" | close to bold lead-in labels: the bullets open with a token label |

### Minor

| # | cell | where | quoted text | problem |
| --- | --- | --- | --- | --- |
| M1 | `failure-mode` | code | `"predicted offer probability above 0.9": support.tail_mass[0.1]["above"]` | The key `0.1` produces the "above 0.9" row, which confused me. |
| M2 | `failure-mode` | code | `support.clever_covariate_max["mean"]` labelled "largest weight" | "Clever covariate" is library vocabulary with no gloss, and `"mean"` under "max" is odd. |
| M3 | `failure-reading` | prose/output | "share at the cap 0.0100" | Shown in the output but never read. Also, the page doesn't say what effective sample size share counts as bad. |
| M4 | `tmle` | code | `LogisticRegression(C=np.inf, …)` | The reason for turning off the penalty isn't given. |
| M5 | `tmle-reading` | prose | "propensity truncated to [0.01765, 0.9823]" | The page doesn't say how the cap was chosen. The p-value column is also never read. |
| M6 | `data` | code | `offer = (rng.random(n) > 1.0 - offer_probability)` | A roundabout way of writing `<`. |
| M7 | `interpret` | prose | "about 15 percentage points (95% interval 0.093 to 0.204)" | Mixes percentage points with proportions in one sentence for the manager. |
| M8 | `method-evidence` | prose (table) | "draws whose interval contains the truth | 1,857 | 1,881" | Counts rather than coverage percentages; I had to divide by 2,000 myself. |
| M9 | `refutation` Details, `sensitivity` Details, `method-evidence` | prose | "`reviews/notebook-review/probes/…/probe.log`" | Paths I can't open as a reader. |
| M10 | `generated-intro` | prose | "a pull of strength 0.3 from the characteristics" | `adjustment_scale` is not explained. |
| M11 | `generated` | code/output | `test.rung`, "level L2", "band" | "Rung" vocabulary in code. The reading glosses L2, but not what L1 or L3 would mean. |
| M12 | `evalue` output | output | "limit:" line appears only for collaborative TMLE | The page doesn't say why standard TMLE has no such line. |
| M13 | `sensitivity` output | output | "one-sided 95% limits [0.0130, 0.3120]" | I can't tell why a pair of limits is "one-sided". |

## 2. Quiz

**Q1. What question does it answer?** Whether offering the navigation program to every eligible patient going home from hospital would raise the share of successful 30-day transitions, compared with offering it to no one. This is the average treatment effect (ATE), measured as a difference in success rates. Sources: `title`, `plan`.

**Q2. The answer, with uncertainty, for a manager.** Offering navigation to everyone would raise successful transitions by about 15 percentage points. The 95% interval runs from about 9 to 20 points. Standard TMLE gives 16 points (9.5 to 23). This interval covers sampling noise only. It assumes the outcome model is right and that no hidden common cause exists. It may also be too narrow because patients discharged on the same day share staffing. (Here the data are simulated, and the true value is 12 points.) Sources: `title`, `collaborative` output, `collaborative-reading`, `interpret`.

**Q3. Why the simple comparison is wrong.** Offered patients were readier at baseline (0.217 against -0.171), and readier patients succeed more anyway. The raw 18.3-point gap therefore mixes the program's effect with readiness and overstates it, against a true 11.9. Sources: `association` output, `association-reading`, `plan`.

**Q4. What must hold, and what the data can't check.**
- The outcome model must be right for collaborative TMLE (`collaborative-heading`).
- No unmeasured common cause of offer and success may exist (`plan`, `identify-reading`).
- Consistency: the offer means the same for everyone (`identify-reading`).
- No interference: one patient's offer doesn't change another's success (`identify-reading`).
- Positivity/overlap: every kind of patient had a real chance of either option (`identify-reading`).
- Patients must be independent, which day-level staffing violates (`interpret`).

The data can't check no unmeasured confounding (`identify-reading`). Consistency and no interference rest on judgment. Positivity can be partly checked (`identify-reading`, `failure-mode`). No check tests the outcome model's form; only the gap between estimates hints at it (`assessment-reading`). `interpret` says "the data check none of these", which conflicts with `identify-reading` (flag B14). The sensitivity analysis puts a size on the confounding risk but cannot rule it out (`sensitivity-reading`).

**Q5. Lines to change for my own data.**
- `data`: replace `frame = draw_discharges(...)` with my own load, and drop every `truth` line. The comment says so. This includes the `truth` prints in `association` and `collaborative`, which the page doesn't point out.
- `association`: the `covariates` list.
- `protocol`: build a `cleverly.StudyProtocol(...)` with the ten fields the comment lists.
- `identify`: the outcome and treatment names (per its comment).
- `tmle`: `outcome_model`, "choose an outcome model you trust". `CrossFitting(enabled=False)` probably changes with flexible models, but the page doesn't say so (B10).
- `sensitivity`: benchmark every recorded confounder (per its comment).
- `generated`: set `intercept` and `effect` to plausible values (per its comment).

The page gives no hint on whether `ParametricMechanism(degree=3)` or `oat_design` need changing. It says an interval requires the `ParametricOutcome` + `ParametricMechanism` pair (`collaborative-heading`).

**Q6. What not to conclude.**
- Don't treat the estimate as causal if a hidden factor drove both offer and success. One a little stronger than readiness could overturn it (`interpret`, `sensitivity-reading`).
- Don't trust the interval as reported, because day-level staffing makes the patients dependent (`interpret`).
- Nothing here tests whether staffing affects success (`interpret`).
- One simulated sample doesn't show how the methods perform in general (`interpret`).
- The refutation checks can't detect a missing confounder (`refutation-heading`).
- The known-effect test doesn't show the outcome model is right for the real outcome (`generated-reading`).
- The stress grid isn't a confounding scenario (`stress-reading`).
- The E-value isn't a bias bound (`evalue-reading`).

**Q7. Staffing, standard TMLE, and when to choose collaborative TMLE.**

*Why staffing stays in the adjustment.* Low staffing may mean rushed discharges, so a path from staffing to success can't be ruled out. If that path exists, staffing is a confounder and leaving it out would bias the estimate. If it doesn't, adjusting is still valid and only costs precision (`plan`, `protocol` assumption_rationale).

*What it does to standard TMLE.* Standard TMLE's treatment model uses staffing, which strongly predicts the offer (AUC 0.81, `assessment` output). About 7% of patients get predicted probabilities below 0.1 and 7% above 0.9. The largest weight is 29.8, and the offered group's effective size falls to 0.45. The standard error ends up about 1/0.815 times the collaborative one, so the interval is wider (`failure-mode` output, `failure-reading`). In the page's 2,000-draw simulation, standard TMLE's interval also covered the truth less often than 95% (1,857/2,000), because extreme weights make its standard error understate the spread (`method-evidence`, `where-next`).

*When to choose collaborative TMLE.* Choose it when a variable strongly predicts the treatment but barely predicts the outcome, so standard TMLE's weights blow up. You must also trust the outcome model, and use the `ParametricOutcome` + `ParametricMechanism` pair to get an interval (`collaborative-heading`, `method-evidence`). If the outcome model is the part you trust least, use standard TMLE with flexible models (`where-next`). The page gives no concrete rule for "strongly predicts". The signs I could use on my own data are extreme probabilities, a low effective sample size, and a high treatment-model AUC (`failure-mode`, `assessment`), plus a small gap between the two estimates (`collaborative-reading`).

## 3. Structure from the headings

From the headings alone, the page runs as follows:
1. Collaborative TMLE when staffing predicts the offer
2. At a glance
3. The question
4. The data
5. Why a simple comparison misleads
6. Set up the analysis
7. Estimate with standard TMLE
8. Estimate with collaborative TMLE
9. What staffing does to each treatment model
10. Check the fit
11. Try to break the result
12. What if a confounder is missing?
13. What we can and can't conclude
14. Go deeper, with four subsections: how we know the method works; test on a known effect; confounder strength on a risk-ratio scale; simulate a hidden confounder
15. Where to go next

This is a sensible arc.

Headings that did not predict their content:
- **Title**: it names a method I don't know yet. It doesn't say the page estimates a program's effect.
- **"Set up the analysis"**: it also holds the identification step and the list of causal assumptions, which has no heading of its own (`identify-heading` is unheaded prose).
- **"Check the fit"**: it opens by pointing back to the table above for overlap. Its own content is AUC values plus an opaque "checks that need attention: none", and it admits it doesn't check the outcome model's form.
- **"What staffing does to each treatment model"**: this is really the overlap and weights diagnosis. The heading is acceptable but didn't tell me that.
- **"Simulate a hidden confounder"**: the reading says no cell is a confounding scenario, so the heading promises something the section disclaims.

**At a glance**: yes, it gave the answer before any code: 0.148 (0.093 to 0.204), the standard TMLE comparison, the naive 0.183, the true 0.119, and the main caveats. It leans on undefined terms (standard and collaborative TMLE, weights, outcome model) (B1). Its sensitivity sentence understates what the output shows for a staffing-strength confounder (B2).
