# Blind reader review: interventions.ipynb (persona 2)

Persona: data scientist, five years of Python, pandas, scikit-learn and regression. No formal causal inference, never used `cleverly`. I need to tell my manager tomorrow whether a program worked.

## 1. Flags

### Blocking

| cell | quoted text | why it blocks me |
| --- | --- | --- |
| title / At a glance | "Three proposals, each against its own baseline" … "The answers start from different baselines, so they do not rank the proposals." | My manager will ask "which one should we do?" The page says it can't answer that, but it doesn't say what I *can* tell them in its place, for example "the screen gets two thirds of the benefit for about half the offers". That line only turns up later, in regime-fit-reading ("sparing offers to 1479 patients"). |
| At a glance | "raises a different score by 0.777 (0.751 to 0.803), on separate simulated data" | The 0.777 sits in a list next to 0.115 and 0.025, so I read it as the biggest effect. Only in dose-data-heading do I learn that it's a different score "with no fixed range, on another scale". The summary should say outright that 0.777 can't be compared with the other two numbers. |
| At a glance | "half a unit more navigation intensity … staffing limit of 5 units" | A unit of what? Navigator hours, calls? dose-data-heading only calls it "a continuous index", and dose-data-reading says negative values mean "little navigation". I can't explain a half-unit raise to anyone. |
| At a glance | "Doubling each patient's odds of an offer" | Odds aren't the same as probability, and most managers hear "double the chance". The 20% to 33% example in incremental-identify-heading should come here, or the word should be explained where it first appears. |
| data | `law = nonlinear_bounded_dgp()` / `law.outcome_mean(latent, 1.0, None)` / `law.expectation(...)` | "dgp", "law" and "latent" are never explained. The comment says "simulated data only", so I can drop them, but I can't follow how `screen_truth` is built and have to take it on trust. |
| protocol-heading | "No estimate depends on it, but it tells a reviewer what each number means" | Then why must I fill in ten fields before I can fit anything? It also isn't clear whether `StudyProtocol` is required by `CausalStudy` or optional. |
| protocol code | `intercurrent_event_handling`, `interference_unit`, `assumption_rationale` | The comments help, but "interference unit: the unit whose treatment can affect only its own outcome" is hard to parse. "consistency" in `assumption_rationale` isn't defined until identify-reading, two cells later. |
| protocol-reading | "Check that the rule in the code matches the one written here." | Which rule, and in which code? Nothing in the code handles death or readmission. I don't know what to check or how. |
| protocol output | "causal study protocol: schema 1; 3f91dfe6affe6445" | The hash is never explained here. "study description ID" in a later cell suggests it's a fingerprint. |
| identify-heading | "`study.identify(...)` lists the conditions the answers rest on" | "identify" is library vocabulary. The code shows that `identify` returns the object I later call `.estimate()` on, so it does more than list conditions. Its role in the workflow is never stated. |
| identify code | `conditions()` helper that splits strings on ":" and drops names starting with "with " | Do I need this helper? It parses library text, and its comment ("missing outcomes and mediators, which no fit here declares") brings in two ideas the page never covers. |
| regime-fit-heading | "the treatment model a nearly unpenalized logistic regression with squared and pairwise terms" | The page says what was chosen but not why: why not boosting, like the outcome model, and why `C=1000`? So I don't know what to pick for my own data. |
| regime-fit output | "required nuisances", "Y^a", "g(a \| W)", "plug-in functional", "fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "propensity truncated", "ATT/ATC", "outcome family: gaussian" | The reading waves these away as "for a reviewer", which is fair. But "outcome family: gaussian" for a 0-to-1 score looks like a mistake to me, and nothing says it isn't. |
| regime-fit output | "experimental: No registered study covers this configuration. Nearest row: T02.continuous (canonical-cvtmle), differing on family." | The reading explains `experimental`, but "T02.continuous", "canonical-cvtmle" and "differing on family" mean nothing to me. |
| regime-fit-reading | "valid in large samples when both models are reasonably accurate" vs nudge-model "the estimate stays on target in large samples if either the outcome model or the treatment model is right" | Both or either? I can't tell whether these contradict each other or describe two different things (interval vs point estimate). |
| regime-fit-reading | "The simultaneous bands hold for both comparisons at once." | Should I report the bands or the 95% CI? The page doesn't say when to use which. |
| regime-support-heading | "A patient who got the plan's option despite a low predicted chance gets a heavy weight" | Weights appear here for the first time. regime-fit-heading described a "correction step" but never said it reweights patients. |
| regime-support code | `regime_result.assess()`, "checks that need attention" | Which checks does `assess()` run? "none" reassures me, but I don't know what passed. |
| regime-support-reading | "a measure of how unevenly the weights spread rather than of precision" / "No fixed threshold marks trouble; compare the largest weight with the cap of about 88 in the Details." | This is the reading for the output, yet it sends me into a collapsed Details block for the comparison, says there's no threshold, and then says the check "can miss thin spots or invent them". I don't learn what number would worry me or what to do about it. |
| incremental-identify output | "the intervention is a functional of the observed-data law" | Jargon. The reading translates part of it ("built from today's chances"), but "functional" and "law" never get a plain meaning. |
| incremental-identify-reading | "The answer assumes the campaign doubles each patient's true odds; a campaign that must first estimate them is a different policy, which this page does not cover." | A real campaign can't know anyone's true odds, so does this answer apply to anything the office could actually run? This is the condition I most need explained, and it gets one sentence. |
| incremental-fit code | `incremental_assessment.report("nuisance_models")` | "nuisance" is never given a plain meaning. From context it seems to cover the outcome and treatment models. |
| dose-identify output / reading | "the policy is a known function of (A, W), and of a randomizer of known law when it is randomized" | The reading explains the first and third new conditions but not this one. |
| dose-identify-reading | "a limit computed from these data would make the policy depend on the sample, a harder question" | "A harder question" is vague. Is it wrong, unsupported, or just a different estimand? |
| dose-fit-heading | "Each model trains on every row (`CrossFitting(enabled=False)`), because in a probe of these data out-of-fold estimates made the standard error far too large." | Earlier the page presented cross-fitting as the sensible default. Should I turn it off on my own data? The Details block is technical, and the page gives me no rule for deciding. |
| dose-fit-heading | "The outcome model matches how these scores were simulated, which real data never let you know." | So what should I use on real data? This is a line I would have to change, and the page gives no hint of what to put there. |
| dose-fit-heading | "slices them into 40 bins (`density_bins=40`) and a booster predicts the bin" | Why 40, and how do I choose for my data? "Booster" is jargon too (gradient-boosting classifier). |
| shift-support-reading | "which is why the check needs attention" | The check flags the uncapped raises. The page never says plainly whether the capped raise, the one it reports, is fine. |
| bound output | "one-sided 95% limits" next to "largest shift" | What are the two numbers in brackets? The reading only uses the lower one, and "one-sided" for a pair of limits confuses me. |
| bound-reading | "one that explained all the remaining score variation would need an offer-side strength of only about 0.17" | Is 0.17 a lot or a little? I don't know what an offer-side strength of 0.17 means for a real factor. The benchmarks are 0.206 and 0.104, so it seems to be in the range of recorded characteristics, but the reading doesn't say so. |
| generated-heading | "plasmode", "Beta draw", "log-odds scale", `BoundedAdjustmentOutcome` | Heavy vocabulary with no plain meaning. I can't tell why a 0.5 effect on log-odds becomes a true value of 0.0498. |
| generated-reading (2nd para) | "probe record `reviews/x86d/` in the project's plans repository", "triage", "correctly specified fractional-logit outcome model", "standard-error ratio and coverage are inside their bands", "two other candidates" | I can't open these records. "Candidates" for what, causes of the bias? The paragraph assumes I already know about the probe. |
| surface-intro / sensitivity | "the test measures mislabeled offers, not a confounder" while the call is `simulated_confounding` | The API name says confounding, and the text says it isn't confounding. |
| sensitivity-reading | "The hidden variable barely correlates with the resulting treatment (+0.0415)." | Why does that matter? Is a low correlation good or bad for how I read the 6.1 SE movement? Nothing tells me what to look at. |
| interpret | "To choose, the office needs the proposals against one baseline … this page cannot give that." | Honest, but the page leaves me without a next step. Do I fit each proposal against current practice? Is that possible for the screen? |

### Tell

| cell | quoted text | tells row |
| --- | --- | --- |
| data | `law = nonlinear_bounded_dgp()` and later "observed-data law" | abstract vocabulary ("the law") |
| regime-fit output | "No registered study covers this configuration" | abstract vocabulary ("the configuration") |
| generated-reading | "so the reading is inconclusive at 400 refits" | abstract vocabulary ("the reading") |
| regime-support-reading | "a measure of how unevenly the weights spread rather than of precision" | "X, not Y" contrast |
| surface-intro | "the test measures mislabeled offers, not a confounder" | "X, not Y" contrast |
| nudge-model | "so it is close but not exact" | "X, not Y" contrast |
| interpret | "the raise's answer is not the value of setting every patient to one intensity"; "one simulated sample, not how the methods perform in general" | "X, not Y" contrast (about 6 on the page, so it reads like a habit) |
| setup-heading | "The first cell loads the tools and fixes the random seeds" | narration of the page |
| protocol-heading | "The code edits the program's description for the screen, and the comment shows the call for your own study." | narration of the page |
| shift-support-heading | "which the code prints as a reference" | narration of the page |
| refute-regimes-reading | "The shuffled offers average 0.0009 against the original 0.1147, and the 70% refits spread by 0.0026 against 0.0031 predicted (… 0.84 …)" | output restated digit by digit |
| generated-reading | "standardized biases of 0.495 and 0.2136" | output restated digit by digit (and four decimals next to three) |
| regime-support-reading | restates 35.7, 948 of 3000, 1459 | output restated |
| sensitivity-reading | "from 0.1147 to 0.0857, 6.1 standard errors" | output restated |
| regime-support-reading, interpret | "The check reads the fitted model, which can miss thin spots or invent them" / "the checks, which read the fitted models" | repeated defensive caveat |
| regime-fit Details, interpret | "It covers sampling variation only." / "The intervals cover sampling variation only." | repeated caveat (mild) |
| regime-fit output | "-- a weaker requirement than positivity for every arm" | spaced double hyphen (library output, not page prose) |

I can't judge the "same template on every page" row from one page. "At a glance" does follow a fixed mold: three bullets plus a caveat paragraph.

### Minor

| cell | quoted text | note |
| --- | --- | --- |
| plan | "The office fixes every number in the proposals before it looks at the data." | The reason (`rule_kind="known"`, and a cut-off computed from data being a different question) comes only two sections later. |
| why-not-ate | "Higher-risk patients gain more from navigation here" | The page never shows this. I accept it on faith. |
| data-reading | "in this simulation such patients score higher even without navigation" | This is also not shown in an output. |
| data | `frame["discharge_risk"] > 0` with the comment "0 on this standardized scale" | On my raw data, 0 isn't the average. The cut-off line needs a "change this" hint at the point where it's used in identify, not only in data. |
| regime-fit code | `OFFER_ALL = "ate_regime[offer to all vs offer to none]"` | These string keys depend on the `name=` I pass. That's easy to break, and the page doesn't say they are built from those names. |
| regime-fit Details | `reviews/notebook-review/probes/interventions-final/sweep_binary.py` | A path I can't open. |
| regime-support-reading | "The screen's is the largest, 1459." | "is" refers back to effective sample size, so I had to reread. |
| incremental-fit-reading | "0.9 standard errors above the true 0.024" | Fine for simulated data, but it reads as if this check is part of the workflow. |
| dose-data-reading | "5.1% fall below zero, which on this index means little navigation" | Negative intensity is odd. Why not zero? |
| failure-mode | `np.mean(dose + 0.5 > 5.0)` | The 0.5 and 5.0 are hard-coded again. If I change the raise, I have to change them here too, and nothing says so. |
| shift-support | "exp(-δ²)" | A formula and a Greek letter in the main text. It's marked simulated only, but it slows me down. |
| refute-regimes-reading | "scatter ratio `rho`" | `rho` already meant the confounder alignment in the sensitivity section. Same name, two meanings. |
| sensitivity-other-reading | "the test adds 0.1 times the hidden value to each intensity instead of flipping" | A different stress test, so "matter less" compares apples with oranges. |
| where-next | "Sequential pricing moves a continuous price" | A jump to an unrelated domain. Fine, but jarring. |

## 2. Quiz answers

**Q1. What decision or question does this analysis answer?**
A regional health plan must choose next year's standard for transition navigation (a bedside plan plus two navigator calls after discharge). For each of three proposals, the analysis asks how much it would change the average 30-day transition score against that proposal's own baseline: the risk screen against offering no one, the doubled-odds nudge against current practice, and the half-unit intensity raise against current practice. It does not answer which proposal to choose, because the baselines differ. (cells: title, At a glance, plan, interpret)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
- Offering navigation only to patients with above-average discharge risk would raise the average score (0 to 1 scale) by about 0.115, plausibly 0.105 to 0.124, compared with offering it to nobody. That's about half a standard deviation of the score, and about two thirds of the 0.171 gain from offering it to everyone. The screen gives up 0.056 (0.048 to 0.065) of that gain but spares offers to 1,479 of 3,000 patients. (At a glance, regime-fit-reading)
- Raising everyone's odds of an offer (a 20% chance becomes 33%) would raise the score by about 0.025 (0.023 to 0.027) over today. (At a glance, incremental-identify-heading, incremental-fit-reading)
- Raising navigation intensity by half a unit, capped at 5, raises a different score, on separate simulated data, by 0.777 (0.751 to 0.803). This number can't be compared with the other two. (At a glance, dose-data-heading, dose-fit-reading)
- The ranges cover only sampling noise. The numbers are causal only if the recorded patient characteristics capture everything that drove both who got navigation and the score. All the data here are simulated. (At a glance, interpret)

I could not turn "0.777 index units" into manager words. The page never says what an intensity unit is.

**Q3. Why is the simple comparison wrong here?**
Discharge teams already offered navigation more often to flagged higher-risk patients (58.1% against 38.3%), and in this simulation those patients score higher even without navigation. So offered patients score 0.199 higher, while the true effect of offering everyone is 0.163. Separately, even a correct "everyone vs no one" number answers a question the office can't staff. (cells: data output, data-reading, why-not-ate)

**Q4. What must be true for the answer to be trusted, and which of those conditions can the data not check?**
- All proposals: consistency (navigation is the same plan for everyone who gets it), no interference (one patient's offer doesn't change another's score), and no unmeasured confounding (no unrecorded cause U of both navigation and the score). **The data cannot check these three.** (identify-reading, plan, interpret)
- Screen: overlap, or "positivity for the regime" (every patient had a real chance of what the plan assigns), which the data can only partly check. The rule must also be fixed in advance. (identify-reading, regime-support-reading)
- Nudge: no overlap needed, but an accurate treatment model, and the campaign must double each patient's true odds. (incremental-identify-reading, incremental-fit-reading, nudge-model)
- Raise: overlap at the raised intensities, a cap taken from the staffing plan rather than the data, and a raise that doesn't collapse a range of intensities onto one value. (dose-identify-reading)
- The intervals need large samples and both models reasonably accurate. (regime-fit-reading)
- Offers must be recorded correctly: flipping 10% moves the screen and nudge estimates by about 6 SE. (sensitivity-reading, sensitivity-other-reading)
- The confounding bound covers only the screen. It also can't test a hidden factor as strong as `discharge_risk`, which the staff have to judge. (bound-reading)

**Q5. Which lines would you change to run this on your own data?**
- data: replace `navigation_data(...)` with `pd.read_csv(...)`. Drop `law`, `effect_of_offer`, `screen_truth` and the "true values" prints. (data comments, data-heading)
- protocol: write `cleverly.StudyProtocol(...)` with the ten listed fields instead of `replace(navigation_protocol(), ...)`. (protocol comments)
- identify: column names in `PointTreatment`, the `adjustment` tuple, and the rule's cut-off (`> 0`), fixed as a number in advance. (identify comment)
- regime-fit: the learners and `q_bounds`. Print `regime_result.to_frame()` instead of `against_truth`, drop `regime_truth`, and drop the true value in the `given_up` print. (regime-fit comments)
- incremental: the protocol text. Drop `incremental_truth`, `double_odds` and the distance line. (incremental-identify, incremental-fit comments)
- dose: the frame and rename, the column names, the `Shift` sizes and cap, and the protocol text. (dose-data, dose-identify comments)
- dose-fit: the learners and `density_bins`. (dose-fit comment)
- failure-mode: the hard-coded `0.5` and `5.0`. Drop the population-value line. (failure-mode comment)
- shift-support: drop the `exp(-δ²)` loop. (shift-support comment)
- bound: the benchmark covariate list. (bound comment)
- generated: `effect=`. (generated comment)

Gaps the page leaves me with:
- I don't know whether to keep `CrossFitting(enabled=False)` for my own continuous treatment, or which outcome learner to use in place of the one that "matches how these scores were simulated" (dose-fit-heading).
- The failure-mode constants have no "change this" hint.
- The `OFFER_ALL`, `SCREEN` and `NUDGE` key strings must match the names I choose, and the page doesn't say so.

**Q6. What should you not conclude from this page?**
- Don't rank the three proposals or compare their numbers. They have different baselines, and the raise uses a different score on different data. (At a glance, interpret)
- Don't treat the estimates as causal if an unrecorded factor drove both navigation and the score. The refutation checks can't detect a missing confounder either. (At a glance, refute-heading)
- Don't stretch the answers to other cut-offs, multipliers, raises or limits. Don't read the raise as the value of setting everyone to one intensity. (interpret)
- Don't take the intervals as covering anything beyond sampling noise. (interpret)
- Don't read one simulated sample as how the methods perform in general. (interpret)
- Don't get the screen's value by rescaling the "offer everyone" number. (why-not-ate)
- Don't read "experimental" results as validated. (regime-fit-reading)

**Q7. Offering navigation to everyone raises the average score by 0.171. Why can't the office use that number to judge the screen, the nudge, or the raise, and what does each proposal need from the data instead?**
The 0.171 compares offering everyone with offering no one, and the office can't staff "everyone". Higher-risk patients gain more, so the screen's value depends on whom it picks, and no rescaling of 0.171 gives it. The nudge and the raise start from what each patient gets today, not from "no one". (why-not-ate)

What each proposal needs instead:
- **Screen:** its own estimate, the rule against offering no one (0.115). The rule must be fixed in advance, and there must be overlap: flagged and unflagged patients both had real chances of an offer or of usual support. (identify-heading, identify-reading, regime-support)
- **Nudge:** an accurate model of each patient's current chance of an offer, since the policy is built from those chances. It needs no overlap, because its weights stay between 0.5 and 2. (incremental-identify-reading, incremental-fit-reading, nudge-model)
- **Raise:** data on navigation intensity as a continuous measure rather than offer yes/no, because the offer data can't support it. It also needs overlap at the raised intensities and a cap taken from the staffing plan. (dose-data-heading, dose-identify-reading)

## 3. Structure from the headings

Headings in order:
1. At a glance
2. The three proposals
3. Why "offer everyone" does not answer these questions
4. The data
5. Set up the analysis
6. Proposal 1: offer navigation to higher-risk patients only
   - Is there enough data for this rule?
7. Proposal 2: double each patient's odds of an offer
   - Fit the nudge and check its treatment model
8. Proposal 3: raise navigation intensity by half a unit
   - What the staffing limit costs
   - Is there enough data for this raise?
9. What if a confounder is missing?
10. What the results mean for the office
11. Go deeper
    - How we know the methods work
    - Why the nudge needs a good treatment model
    - Try to break the screen's result
    - Test the methods on outcomes with a known effect
    - Simulate mislabeled offers
12. Where to go next

From the headings alone, I'd describe the page as: answer first, the three options, why the obvious number is wrong, data, setup, one section per proposal with an overlap check, a hidden-confounder check, the conclusion, then optional robustness material. That's a clear and useful spine.

Headings that did not predict their content:
- **The data**: it opens with the import/seed cell. It also holds the most important teaching moment, the naive 0.199 against the true 0.163, which the heading doesn't hint at.
- **Set up the analysis**: covers the protocol and also the `identify` step and the list of conditions. The conditions are core assumptions, but they sit under a plumbing heading with no heading of their own.
- **The three proposals**: also holds the causal graph and the definition of confounders and the key assumption.
- **What if a confounder is missing?**: reads as covering all proposals, but it covers only the screen and offer-everyone. The page says at the end that `cleverly` has no bound for the nudge or the raise.
- **How we know the methods work**: promises evidence, then says "no study checks these fits exactly as they run here".
- **Go deeper**: reads as optional, but the conclusion depends on it. interpret cites "a bias of up to half a standard error" from it and points to "Why the nudge needs a good treatment model".
- **Simulate mislabeled offers**: the heading is accurate, but the code calls `simulated_confounding`, so heading and code disagree.

Did "At a glance" give me the answer before any code? Mostly yes. It states the question, all three estimates with 95% intervals, the screen's share of the offer-everyone gain, the key untestable assumption, and that the data are simulated. That's enough to draft a manager email.

Three gaps:
1. It says the numbers don't rank the proposals but gives no usable takeaway in their place. The most useful line for a manager, "the screen keeps two thirds of the gain while sparing about half the offers", only half appears.
2. The third bullet puts a number from a different score and different data next to the other two, which invites a wrong comparison.
3. "Odds" and "intensity units" have no plain meaning here.
