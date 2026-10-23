# Reader review: interventions.ipynb (persona 3, data scientist new to causal inference)

## 1. Flags

### Blocking

| cell | quoted text | why |
| --- | --- | --- |
| why-not-ate | "the screen offers half the patients but keeps 0.648 of the gain" | 0.648 is a true value from the simulated data. The `data` cell prints it later, and At a glance says "two thirds" from the estimates. I can't tell where the number comes from, or whether I would have it on real data (I wouldn't). |
| identify-heading | "`study.identify(...)` turns these into the question the fit answers" | "Identify" is library vocabulary. "Turns these into the question" doesn't tell me what the call does or what can go wrong there. |
| protocol | `regime_protocol = replace(program, ...)`, with `program.treatment_versions[1], program.treatment_versions[0]` | I would have to build a protocol from scratch. The cell edits a ready-made one and swaps the order of two versions without saying why, so I can't tell whether the order of the entries matters. |
| regime-fit (output) / regime-fit-reading | "simultaneous 95% bands (multiplier bootstrap, critical value 2.212 ...)" / "The simultaneous bands hold for both comparisons at once." | Should I give my manager the pointwise interval or the simultaneous band? The reading says what the band is but not when to use it. |
| regime-fit (output) | "outcome family: gaussian; fluctuation: logistic", "P(A=1) = 0.4833", "Nearest row: T02.continuous (canonical-cvtmle), differing on family" | The reading puts these under "for a reviewer", but "gaussian" on a 0-to-1 score made me worry. "Nearest row ... differing on family" is library vocabulary with no plain meaning. |
| dose-fit-heading | "Each model trains on every row (`CrossFitting(enabled=False)`), because in a probe of these data out-of-fold estimates made the standard error far too large. A model that overfits those same rows makes it too small" | This reverses the cross-fitting advice from Proposal 1. For my own continuous treatment, I can't tell whether to cross-fit, or how to "keep it from overfitting" without held-out rows. |
| dose-fit-heading | "The outcome model matches how these scores were simulated; on real data, use a flexible one" | So this fit uses knowledge I won't have. I'm not told how much the result depends on that choice. |
| bound-heading (sensitivity-heading) | "`cf_d` ... how much it would change the weights that correct for who got an offer" | Too vague for me to judge a value of 0.206. `rho` is used in the code and output, and "worst case (`rho = 1`)" doesn't say what rho measures; only the Details does. |
| bound-reading | "a confounder weaker than that ... cannot erase the effect ... But one that explained all the remaining score variation would need an offer-side strength of only about 0.17 ... within the range of the recorded characteristics" | It gives two opposite signals and no plain verdict. Is the screen's result robust enough to tell my manager, or not? Is 0.394 a large robustness value? |
| generated-reading | "With 400 refits (`reviews/x86d/` in the project's plans repository) ... The screen and the nudge fail the bias band" | This is a material negative finding, buried in Go deeper, and it cites a repository I can't open. It never says whether I should trust the 0.115 and 0.025 less. "On this page's own simulated data, the first simulation found no clear bias" leaves me unsure. |
| generated (output) | "standardized bias 0.472 in (-0.15, 1.09), band (-0.2, 0.2)" | The reading explains the units, but "in" is ambiguous. I can't tell what to conclude when the point estimate is outside the band and the verdict says "descriptive". |
| sensitivity (output) / sensitivity-other (output) | "correlation of the hidden variable with the treatment +0.0415" | The code prints this column and no reading interprets it. Is 0.04 small, and why does flipping 10% give such a low correlation? |
| incremental-identify / incremental-identify-reading | "The standard offer, assigned at random with the doubled odds" / "a campaign that doubles each patient's true odds" | I can't explain to a manager what a real "nudge" campaign is, or how the office would actually double someone's odds. The answer is for an idealized policy, and the page doesn't say what a real campaign would get. |
| regime-support-reading | "though the fitted model behind the check can miss thin spots or invent them" | If the check can be wrong both ways, I'm not told what to do when it says "none". |

### Tell

| cell | quoted text | tells row |
| --- | --- | --- |
| data | "`law = nonlinear_bounded_dgp()  # simulated data only, like every use of truth and law`" | abstract vocabulary ("the law"); "dgp" is also never expanded |
| nudge-model | "116 of 120 intervals covered the true value, and the mean error was +0.00011 (Monte Carlo standard error ..., 0.00008) ... 110 of 120 covered, and the mean error was +0.00066 (0.00008) ... median calibration slopes were 0.93 and 0.94" | output restated digit by digit |
| bound-reading | "0.394 (0.365 ...) ... (0.290 and 0.206) ... 0.0439 ... about 0.17 ... 0.206" | output restated digit by digit; the conclusion gets lost |
| shift-support-reading | "67.6% ... 2 ... 3 ... 25.4% (36.8% ...)" | output restated digit by digit |
| regime-fit-reading, refute-regimes-reading, generated-reading, Details (sensitivity), method-evidence | "no validation study covers this exact setup", "none covers this one, so you judge the numbers", "every verdict here is `descriptive`", "No simulation study covers these limits", "no study checks these fits exactly as they run here" | repeated defensive caveats (the same "not validated" warning about five times) |
| regime-fit Details, interpret | "It covers sampling variation only." / "The intervals cover sampling variation only." | repeated caveat (minor) |
| interpret (paragraph 2) | "The screen and the raise also need overlap: the checks, which read the fitted models, flagged only the uncapped raises." | stacked qualifiers |
| regime-support-reading | "No fixed threshold marks trouble, but ... would mean ..., though the fitted model behind the check can miss thin spots or invent them." | stacked qualifiers |
| surface-intro | "This stress test shows how much each answer depends on ..." | mild narration of the page |
| title / At a glance | "## At a glance" | possibly the same template on every page; I can't judge that from one page |
| regime-fit-reading, identify-heading, bound-heading | backticked `psi`, `support`, `experimental`, `cf_y`, `cf_d`, `benchmark`, `rho = 1`, `rule_kind="known"` | heavy backticks on output tokens (moderate, not extreme) |

### Minor

| cell | quoted text | why |
| --- | --- | --- |
| title | "each against its own baseline" | The idea that the proposals can't be ranked is clear only after At a glance. |
| At a glance | "next year's standard for transition navigation" | "Standard" (the policy? the default?) slowed me down. |
| At a glance | "true answers 0.105, 0.024, and 0.776" vs "0.115 (0.105 to 0.124)" | The screen's truth sits exactly on the lower interval limit and nothing comments on it. |
| plan | "adjusting for completed calls or length of stay would remove part of the effect" | It doesn't say why (they happen after the offer, so they are part of the path). The word "mediator" appears only in a code comment in `identify`. |
| plan | "The office fixes every number in the proposals before it looks at the data." | The reason is given only later, in identify-reading and dose-identify-reading. |
| why-not-ate | "no rescaling of the ATE gives it" | "Rescaling" is unclear. |
| protocol (output) | "causal study protocol: schema 1; 3f91dfe6affe6445" | An unexplained hash. The heading's "each result carries its ID" helps only partly. |
| protocol (output) | "(composite strategy)" | Jargon. |
| identify | "Skip the conditions for missing outcomes and mediators" | "Mediators" is undefined, and the helper parses strings by `split(":")`, which looks fragile. |
| identify-heading | `rule_kind="known"` | It doesn't say what the alternative is. |
| regime-support Details | "smallest probability of an offer is 2.664e-06" | No visible output prints this. |
| dose-data-reading | "5.1% fall below zero, which on this index means little navigation" | A negative intensity is odd, and I'd want one more sentence. |
| dose-data-reading | "yet their values differ, 0.7761 against 0.8125" | "So what?" is answered only two cells later. |
| dose-identify (output) | "d is piecewise smooth invertible (Diaz, Williams, Hoffman & Schenck 2023, Assumption 4)" | The reading translates it adequately. |
| shift-support-heading | "exp(-δ²)" | δ appears without being declared as the raise size, though it can be inferred. |
| refute-regimes (output) | "scatter ratio rho = 0.8405" | `rho` now means something different from the sensitivity `rho`. |
| generated-heading | "plasmode", "a Beta draw", "log-odds scale" | Jargon in the main text. |
| surface-intro | "`cleverly` calls it `simulated_confounding`, but ... it mislabels offers only" | The API name contradicts what the code does. |
| interpret | "the raise would raise a separate score" | Awkward. |
| where-next | "Sequential pricing" | A jump to an unrelated domain. |

## 2. Quiz

**Q1. Which decision or question does this analysis answer?**
Which standard for transition navigation (a bedside plan plus two navigator calls after discharge) the regional health plan should adopt next year. It estimates the effect on the 30-day transition score of three proposals, each against its own baseline:
- the screen (offer only to patients above the average discharge risk) against offering to no one;
- the nudge (double each patient's odds of an offer) against current practice;
- the raise (add half a unit of intensity, capped at 5) against current practice.

Cells: title, At a glance, plan.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
- Offering navigation only to higher-risk patients raises the average 0-to-1 score by about 0.115, with a 95% interval of 0.105 to 0.124. That is about half a standard deviation, and it keeps two thirds of the gain from offering everyone (0.171) while making offers to only half the patients.
- Doubling everyone's odds of an offer raises the score by 0.025 (0.023 to 0.027) over current practice.
- The capped half-unit raise in intensity raises a different, separately simulated score by 0.777 (0.751 to 0.803). It can't be compared with the other two.

The intervals cover sampling noise only, and the data are simulated. Cells: At a glance, regime-fit-reading, incremental-fit-reading, dose-fit-reading, interpret.

**Q3. Why is the simple comparison wrong here?**
Teams already offer navigation more often to flagged higher-risk patients (0.581 against 0.383), and in this simulation those patients score higher even without navigation. The raw offered-minus-not-offered gap of 0.199 therefore overstates the true effect of 0.163. These characteristics are confounders. Cells: data-reading, plan.

The page also says the usual "offer everyone vs no one" effect (ATE) is the wrong question. The office can't staff it, gains differ by risk, and the nudge and the raise start from current practice. Cell: why-not-ate.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
The data can't check these:
- no unmeasured confounding: the recorded characteristics capture everything that drove both navigation and the score;
- consistency: navigation means the same plan for everyone who gets it;
- no interference: one patient's offer doesn't change another's score.

The data can partly check overlap (positivity): every patient had a real chance of what each plan assigns. It isn't needed for the nudge. For the raise, it means raised intensities fall where similar patients were observed.

Other conditions:
- The rule, cut-off, multiplier and cap are fixed in advance and not computed from the data.
- The nudge needs an accurate treatment model, and calibration can't confirm its form.
- The intervals need large samples and both models to be reasonably accurate.
- The flip test shows that the answers rely on correctly recorded offers.

Cells: At a glance, identify-reading, regime-fit-reading, incremental-identify-reading, dose-identify-reading, interpret, sensitivity-reading, nudge-model.

**Q5. Which lines would you change to run this on your own data?**
- `data`: replace `navigation_data(...)` with `pd.read_csv(...)` and drop every "simulated data only" line (`truth`, `law`, `effect_of_offer`, `screen_truth`, the true-value prints). Same for `dose-data` and `make_shift_dose`.
- `protocol`: build a `cleverly.StudyProtocol` with the ten listed fields, and set the outcome range for `q_bounds`.
- `identify`: change `outcome`, `treatment`, `adjustment` and the `Rule`'s cut-off, fixed as a number in advance.
- `regime-fit`: change the learners and `q_bounds`, and print `regime_result.to_frame()` instead of `against_truth`. The `OFFER_ALL`/`SCREEN` labels follow the plan names.
- `incremental-identify`: change the multiplier in `Incremental(2.0)` and the protocol text.
- `dose-identify`: change the column names, the raise and the cap, plus `treatment_kind="continuous"`.
- `dose-fit`: change the learners and `density_bins`. The page gives no clear advice on `CrossFitting(enabled=False)` for real data.
- `failure-mode`: change the line that counts rows held back by the cap.
- `bound`: change the benchmark covariates.
- `generated`: change `effect`.

Cells: data, protocol, identify, regime-fit, incremental-identify, dose-data, dose-identify, dose-fit, failure-mode, bound, generated.

**Q6. What should you not conclude from this page?**
- Don't rank the three proposals; they have different baselines.
- Don't compare the raise's 0.777 with the others (different data and scale).
- Don't treat the results as causal if an unrecorded factor drove both navigation and the score. No bound exists for the nudge or the raise, and a modest hidden confounder could erase the screen's lower limit.
- Don't read the raise as the value of setting everyone to one intensity.
- Don't carry an answer to a different cut-off, multiplier, raise or cap.
- Don't take the "experimental"/"descriptive" results as validated.
- Don't treat simulated results as real.

Cells: At a glance, interpret, regime-fit-reading, bound-reading, refute-regimes-reading.

**Q7. Why can't the office use 0.171 to judge the proposals, and what does each one need?**
0.171 compares offering everyone with offering no one. Higher-risk patients gain more, so the value of offering to only some patients depends on whom the rule picks, and no rescaling of 0.171 gives it. The nudge and the raise start from current practice, not from "no one". (why-not-ate)

- **The screen** needs its own comparison (`Rule` vs `Static(0)`) and overlap for the patients it assigns: flagged patients must sometimes have gone unoffered, and the reverse. (identify, regime-fit, regime-support-reading)
- **The nudge** needs each patient's current chance of an offer, so it needs an accurate treatment model, because the policy is built from those chances. It needs no overlap. (incremental-identify-reading, incremental-fit-reading, nudge-model)
- **The raise** needs a recorded continuous intensity, which the offer data lack. It also needs overlap at the raised intensities and a cap taken from the staffing plan. (dose-data-heading, dose-identify-reading, failure-reading)

To choose among them, the office needs all three against one baseline, one interval for their difference, and costs in navigator hours, which this page can't give. (interpret)

## 3. Structure from the headings

The headings read as: the question → At a glance → the three proposals → why the usual effect is the wrong question → the data → set up → Proposal 1 (with a support check) → Proposal 2 (fit and model check) → Proposal 3 (staffing-limit cost, support check) → missing-confounder sensitivity → what the results mean → Go deeper (method evidence, why the nudge needs a good model, refutation, known-effect tests, mislabeled offers) → where next. That order is clear and lets me skim.

These headings didn't predict their content:
- **"Set up the analysis"**: I expected imports or config. It holds the study protocol and the identify step, and the identify step (a key concept) has no heading of its own.
- **"The data"**: it covers only the offer data. The raise's separate data turn up unannounced under Proposal 3.
- **"What if a confounder is missing?"**: it reads as covering all three proposals, but it bounds only the screen; the nudge and the raise get one sentence saying no bound exists. It also sits after Proposal 3, as if it belonged to the raise.
- **"How we know the methods work"**: it overpromises. The content says no study checks these fits as they run here.
- **"Test the methods on outcomes with a known effect"**: nothing in the heading warns that it holds a material negative finding (the screen and the nudge fail the bias band at 400 refits). That finding belongs near "What the results mean".
- **"Simulate mislabeled offers"**: it fits the screen and the nudge, but the raise variant adds noise to intensity instead of mislabeling. The checks that probe trust ("Try to break...", "Simulate mislabeled offers") are split from the main sensitivity section.

**At a glance**: yes. It gave all three answers with 95% intervals in plain words before any code, said why they can't be ranked, and named the untestable assumption. I could almost paste it to my manager. It doesn't mention the bias-band failure from Go deeper, or that a modest hidden confounder could erase the screen's lower limit.
