# PR3 persona review, round 1

Reader: a data scientist with five years of Python, pandas and scikit-learn, comfortable with
regression, cross-validation, intervals and p-values, never trained in causal inference, never used
`cleverly`, and due to brief a manager tomorrow. Each page was read on its own, from the rendered
`.reader.md` files only. Cell ids are the `[cell ...]` markers in those files.

Classes: **blocking** (I need it and the page does not give it), **tell** (a row of the tells
table), **minor** (slows me down).

## Patterns on all five pages

These count as tells on every page. I list them once here and do not repeat them per page.

- Same template on every page (tell, "the same template on every page"). Every page uses the same
  headings in the same order: At a glance, The question, The data, Why a simple comparison
  misleads, Set up the analysis, a "What goes wrong when ..." section, What we can and can't
  conclude, Go deeper > How we know the method works, Try to break the result, Where to go next.
  "At a glance" also has the same mold everywhere: setting, answer with interval, the assumption
  the data cannot check, then "the data are simulated and each interval contains its true value".
- Boilerplate in setup on every page (tell, boilerplate opener): "Every fit sets its seeds, so a
  rerun prints the same numbers" plus "Another version of `cleverly` can print slightly different
  numbers."
- Generic closer on every page (tell, generic signpost): "The [examples index](index.md) lists
  every example."
- The refutation section has the same three bullets on every page (placebo / random_common_cause /
  subset), each starting with the test name in backticks. It works like a bold lead-in label
  (tell). The same paragraph about why the verdict reads `descriptive` also appears on every page.
- The page's own 400-draw simulation is cited with the same "checks the page's readings and does
  not validate the method" caveat on each page (tell, repeated defensive caveat when combined with
  the per-page "one simulated sample" closer).
- The protocol step (`StudyProtocol`) is called optional and is said not to change the estimate on
  most pages. I never learn why I should write it for my own analysis (see per-page flags).

---

## 1. discharge-to-readmission

### Flags

| cell | quoted text | class | note |
| --- | --- | --- | --- |
| title | "Readmission by day 30, 60 and 90: longitudinal TMLE" | minor | "longitudinal TMLE" is not defined until `estimate-heading`, so the title is opaque. |
| title (At a glance) | "The team answer rests mostly on one risk score." | blocking | I cannot tell a manager what this means. The page explains it only in `sensitivity-reading`, under Go deeper: a missing confounder as strong as `discharge_risk` could erase most of the team effect. At a glance should say that in plain words. |
| protocol-heading | "The description is optional and does not change the estimate; each result keeps a copy of it." | blocking | The purpose of the step is unclear. If it is optional and changes nothing, why do I write ten fields for my own data? |
| identify-heading | "`cleverly` refuses a patient who left follow-up between two checks" | blocking | My own data will have dropout on arbitrary days. Nothing tells me what to do: drop those rows, round them, or add every dropout day to `grid=`? |
| identify (output) | Methods table listing eight methods; "4 other methods cannot estimate this question" | blocking | The output has no reading. I do not know why TMLE was chosen over g-computation or IPW, or whether I should care. |
| identify (output) | "Answered by: adjusting for history" | minor | Not explained. |
| estimate-heading | "`pseudo_learner` must be a regression model, because it predicts a chance of readmission by the later day" | minor | "pseudo" is never explained. I understand the rule but not the name. |
| estimate (output) | "Censoring: day>=15, day>=30, day>=60, day>=90; each plan keeps every unit observed" | blocking | The reading never covers this line. (The weekly page does explain the same line.) |
| estimate (output) | "What each plan assigns ... max weight ... effective size" | minor | Read only two sections later. |
| curve (output) | `[figure]` from `result.plot(...)` | blocking | The figure has no reading. `curve-reading` never mentions it, so I do not know what it shows or what to look at. |
| curve-reading | "In this sample the fitted day-90 difference lies farther from the truth than the simple one, though inside its interval" | minor | Honest, but it undercuts the method on the main path. The reassurance ("over 400 samples only the fitted one averaged the truth") points to Go deeper. A manager will ask exactly this question. |
| assessment (output) | "nuisance_models completed" | minor | "nuisance" is library vocabulary and no reading covers it. The code comment "(deferred)" is also unexplained. |
| team-identify (output) | "Interference unit: Individual patient" printed for the team program | minor | `teams-heading` explains why this is not interference, but seeing "individual patient" printed under a team design made me stop. |
| team-estimate-reading | "The largest weight, 58.2 among patients who got neither" | minor | The first fit called 4.3 the largest weight. I am not told whether 58 is worrying, only that the check flags nothing. |
| failure-reading | "With 20 to 39 teams the interval widens for the few teams" | minor | Awkward. It reads as if the interval widens for some teams. |
| interpret | "under the four conditions and the treatment and censoring models" | minor | I assume this means "if those two models are right", but it does not say so. |
| interpret | (whole section) | blocking (Q7) | It points to Go deeper for `discharge_risk` only. It never says that the refutation checks behaved as expected, or what the E-value (2.15) found for the first program. |
| method-evidence | "`reviews/notebook-review/probes/discharge-to-readmission/`" | minor | A repository path I cannot open from the docs. |
| evalue-reading | "an unrecorded factor ... twice as common among offered patients and doubling the risk of readmission could not explain the effect away, though it could pull the interval to no effect (1.87)" | minor | I had to re-read it three times. It works only once I realise 2 sits between 1.87 and 2.15. "Twice as common" is also not the same quantity as a risk ratio of 2 with the offer. |
| evalue (output) | "[4] The validation study licenses no derived estimate for this estimate." | minor | "Licenses" is library vocabulary. The reading paraphrases it. |
| simulated-confounding-heading | "The treatment strength is the share of patients whose recorded offer is flipped, taken from those with the highest hidden values. The follow-up is then replayed check by check" | blocking | A dense mechanism description. I could not follow what the check is for. |
| simulated-confounding-reading | "So no cell plants a real confounder." / "a move along that axis is not bias from a confounder." / "The treatment rows measure something else ... so they do not match the grid." | blocking | After a long cell, the reading says the check did not do what its heading promises. I cannot state a plain conclusion from this section, or say why it is on the page. |
| simulated-confounding-reading | "the outcome axis", "the replay", "the calibration table" | tell (abstract vocabulary) | Name the thing. |
| simulated-confounding-reading | "0.1897 for `lives_alone` and 0.2147 for `prior_admissions` ... moves the estimate by 0.0011, and one five times stronger (1.0) moves it to -0.1392. Flipping ... moves it to -0.0848" | tell (output restated digit by digit) | |
| refute-reading | "paired shift in standard errors" | minor | Shown in the output and never defined on this page. |
| refute-generated (code) | `LogisticHazardOutcome(intercept=-1.5, effect=-0.4, adjustment_scale=0.5)` | minor | The comment explains the arguments, but nothing says how to choose them for my own data. |
| refutation-heading | "- `placebo` swaps in ...; - `random_common_cause` adds ...; - `subset` refits ..." | tell (bold lead-in labels, as backticked names) | |
| association-reading / curve-reading / interpret / method-evidence | "In this sample ... by luck", "In this sample the fitted ...", "One simulated sample of each program does not show how the method performs in general", "It checks the page's readings and does not validate the method" | tell (repeated defensive caveats) | |

### Quiz

- **Q1.** Does offering discharge navigation change the chance of readmission by day 30, 60 and 90,
  had everyone stayed in follow-up? And in the team program, does the offer plus a day-30 call
  change readmission by day 90? (title / At a glance, plan)
- **Q2.** Offering navigation to everyone instead of no one would cut readmission by day 90 by about
  17.5 per 100 patients (95% CI 12.8 to 22.1 fewer). The cut is 9.4 per 100 by day 30 and 13.6 by
  day 60. In the team program, offer plus call cuts day-90 readmission by about 13.2 per 100 (8.2 to
  18.1). (At a glance, curve output, interpret)
- **Q3.** Navigation went to higher-risk patients, those living alone or with more prior
  admissions, which pulls the simple difference toward zero. The simple shares also count patients
  who left follow-up as not readmitted. (association-reading) In the team program, early
  readmission is both a result of the offer and a confounder of the call, so one regression fails
  (team-data-reading). Ignoring teams makes the interval too narrow (failure-reading).
- **Q4.** Well-defined offer, no interference, and no hidden confounder of the offer, dropout and
  readmission: none of these can be checked. Overlap can be checked only in part. The treatment and
  censoring models must also be right. In the team program, teams must be declared as clusters, and
  death is counted as readmission. (identify-reading, At a glance, interpret, protocol-reading,
  failure-reading)
- **Q5.** The data-loading cell (the load call and the rename), `checks` and `horizons`, the
  protocol fields, the `TimeToEvent` column names and `grid=`, the learners (keep the default cross
  fitting for flexible ones), the team design columns and `cluster=`, the E-value risk names, and
  the list of dropped confounders. (data, protocol, identify, estimate, team-identify, evalue,
  sensitivity code comments.) Gap: what to do about dropout between checks (identify-heading).
- **Q6.** How much of the team effect comes from the call rather than the offer; other schedules;
  real data with deaths (decide death handling first); general method performance from one sample;
  the patients-as-independent interval. (interpret, failure-reading)
- **Q7.** Partly. At a glance says "the team answer rests mostly on one risk score", and interpret
  says it "leans on `discharge_risk` (see Go deeper)". I could not tell from that phrase what it
  means. The E-value result (2.15 / 1.87), the refutation outcome (all six behave as expected) and
  the 4.1-SE move are all after "Go deeper". The main path never says the refutation checks exist.
  The made-up confounder section is there too, and it concluded that it planted no confounder.

### Structure from headings

At a glance > The question > The data > Why a simple comparison misleads > Set up the analysis >
Name the columns and the question > Estimate readmission risk by day 30, 60 and 90 > Check the
weights behind the estimate > Patients who share a navigator team > What goes wrong when teammates
are treated as independent > What we can and can't conclude > Go deeper: How we know the method
works / How much could a missing confounder move the answers? / A made-up confounder / Try to break
the result > Where to go next.

As I would describe it: a single-offer survival analysis, then a second program with teams and two
decisions, then robustness.

Headings that did not predict their content:
- "Set up the analysis": it writes a description that, by its own text, does not change the
  analysis.
- "A made-up confounder": the reading says no cell plants a real confounder.
- "Patients who share a navigator team": the heading hides that this is also a second decision (the
  day-30 call) with time-varying confounding.

At a glance gave the answer with intervals before any code: yes.

---

## 2. treatment-rules

### Flags

| cell | quoted text | class | note |
| --- | --- | --- | --- |
| title | "Who should get the offer: learned rules and random offers with TMLE" | minor | TMLE is undefined in the title. |
| title (At a glance) | "Under current practice 67.0% did, a gap that `cleverly` does not yet give an interval." | blocking | My manager's question is "how much better than today?" The page gives a point gap of about 4.7 points with no uncertainty, and no advice on how to report it. |
| title (At a glance) | "raises the share by 2.6 per 100 patients, against offering it to no one" | blocking | Why compare against no one instead of current practice? `lottery-heading` explains only "which means the same anywhere, unlike current practice", which I could not decode. |
| title (At a glance) | "Navigation helps patients with high need and harms patients with low need." | minor | Stated as a fact before any analysis. It is true of the simulator, but on my data this is what I would want to learn. |
| protocol-heading | "Each result keeps a copy as a record of what the estimate means." | minor | Weak purpose (see cross-page note). |
| identify (output) | "11 other methods cannot estimate this question" | minor | No reading. |
| identify-reading Details | "a clear best rule, meaning the offer has some effect, good or bad, for almost every patient ... On real data nothing checks the clear best rule directly." | blocking | A condition that can make the interval too narrow is hidden in a collapsed block on the main path. It surfaces again only in interpret. |
| rule (code) | `learned.nuisance.regimes.values[:, 1, 0]` with "regimes.values[i, a, r] is patient i's chance of offer a under option r" | minor | Library internals in a cell I am meant to copy. "nuisance" is not explained. |
| rule-reading | "When the fold rules settle on one rule, as the conditions below require, that rule settles on the same one, so the fold rules' value is the guide to it." | blocking | This is the bridge from "the value of ten fold rules" to "the rule I would deploy", and I could not parse it. The page also gives no code for fitting and extracting the deployable rule. The Details block points to another guide. |
| rule-reading | "Its true value here is 0.7175 (the logistic row of the in-sample comparison below)" | minor | A forward reference to a table I have not seen yet. |
| assessment (output) | "elements completed", "contour completed" | minor | Never explained. The reading only says they belong to a later section. |
| lottery-heading | "`Static(0)` offers to no one, and `reference=` makes it the baseline, which means the same anywhere, unlike current practice." | blocking | The reason for the comparator is unclear (see At a glance flag). |
| lottery-heading | "`CrossFitting(enabled=False)` fits every model on every patient" | minor | The previous fit used ten folds. I am not told whether the switch matters for the learned-rule comparison. |
| sensitivity-reading | "a confounder as strong as lives_alone ... (one-sided 95% limits 0.0128 and 0.0404)" | minor | I cannot tell whether these are limits of the gain or of the shift. |
| sensitivity-reading | "Whether unrecorded support at home could reach 0.040 on both sides is a judgment about the program." | blocking | There is no plain conclusion. Is 0.040 large or small? The only yardstick is living alone at 0.003. `need`, the strongest confounder, cannot be benchmarked, so I cannot say whether the gain is fragile. |
| rule-sensitivity (code) | `omitted_confounding(estimand=RULE, cf_y=0.03, cf_d=0.03)` | blocking (Q5) | Nothing explains why 0.03, or how to pick these strengths for my own data. |
| interpret | (whole section) | blocking | The conclusion never says who should get the offer, which is the question in the title. It gives the rule's value and the random offer's gain, but not "offer navigation to patients with need above about 0 to 0.2". It also does not say whether to run the random offer. |
| interpret | "if the conditions under 'Name the columns, the question and its conditions' hold and the models are good enough." | minor | Points me back to a heading instead of naming the conditions. |
| method-evidence table | cells with full sentences of coverage results | tell (a table where a sentence fits, borderline) | The table does compare rows, but its third column is prose. |
| sensitivity Details / rule-sensitivity Details / refute-reading | "so read it as a description" (twice), "so you judge the numbers" | tell (repeated defensive caveats) | |
| data-reading / rule-sensitivity Details | "rather than a clinical cut-off", "not how the rules were learned" | tell ("X, not Y" habit, light) | |
| sensitivity-reading | "(one-sided 95% limits 0.0128 and 0.0404)" | tell (output restated) | |

### Quiz

- **Q1.** Which patients should be offered navigation, by a rule learned from need and living
  situation, and what does a random offer to half of the high-need patients achieve when capacity
  is limited? (title / At a glance, plan, lottery-heading)
- **Q2.** If staff offered navigation by the learned rule, about 72 of 100 patients would stay home
  for 30 days (95% CI 69 to 74), against 67 of 100 today. There is no interval on that gap. The
  random half-offer to high-need patients adds about 2.6 per 100 over offering no one (1.1 to 4.2).
  (At a glance, rule output, gains-reading, interpret)
- **Q3.** Staff offered navigation to higher-need patients and to those living alone, who do worse
  without it. So the raw difference (-3.3 points) says navigation hurts, while in truth offering it
  to everyone helps (+2.4). (association-reading) Scoring a rule on the patients it was learned from
  also overstates its value, especially with a forest (failure-reading).
- **Q4.** Consistency, no interference and no hidden confounding cannot be checked. Overlap can be
  checked in part. The learned rule also needs a clear best rule, which the data cannot check, and
  models good enough. (identify-reading and its Details, rule Details, interpret)
- **Q5.** Column names in the data and design cells, the need cut-offs and bands in the rule cell,
  the outcome model's interaction terms, `random_chances`, the benchmark covariates and `shift`.
  (data, identify, estimate, rule, lottery, sensitivity, rule-sensitivity comments) Gap: how to
  choose `cf_y` and `cf_d` (rule-sensitivity), and how to extract the rule to deploy (rule-reading).
- **Q6.** The best possible rule's value. A narrow interval is not safe if the offer has no effect
  for some patients. The gap to current practice has no interval. (interpret, At a glance)
- **Q7.** Partly. The missing-confounder section sits on the main path before the conclusion, and
  interpret repeats the 0.079 threshold. At a glance says nothing about either. The refutation
  checks sit after Go deeper, and the main path never mentions them.

### Structure from headings

At a glance > The question > The data > Why a simple comparison misleads > Set up the analysis >
Name the columns, the question and its conditions > Estimate the value of a learned rule > Check the
weights behind the estimate > What goes wrong when a rule is scored on the patients it was learned
from > When capacity is limited: offer at random > How much could a missing confounder move the
answers? > What we can and can't conclude > Go deeper: How we know the method works / Try to break
the result > Where to go next.

As I would describe it: learn a targeting rule, score it honestly, then a fallback random-offer
policy, then sensitivity.

Headings that did not predict their content:
- "Estimate the value of a learned rule": the section also shows who the rule offers (the need-band
  table), which is the actual answer to the title and deserves its own heading.
- "Set up the analysis": as on every page.

At a glance gave the answer before any code: yes for the value and the random offer. It did not
say who to offer in any concrete form beyond "mainly above a need score of 0".

---

## 3. weekly-outcomes

### Flags

| cell | quoted text | class | note |
| --- | --- | --- | --- |
| title | "Weekly orders under repeated offers: longitudinal TMLE" | minor | Title jargon. |
| title (At a glance) | "Doubling the odds adds 0.0248 in week 1 (0.0223 to 0.0273) and 0.0114 by week 3 (0.0060 to 0.0166)." | blocking | At a glance reports this interval with no caveat. `ipsi-reading` says "the theory gives no interval guarantee here; report them with that caveat." A reader who stops at At a glance will over-report it. |
| title (At a glance) | Paragraph 2: ten numbers with intervals | tell (output restated digit by digit) | A manager needs the week-1 effect, the fade and the three-week total. |
| plan | ASCII graph with `Y_{t-1}`, `L_t`, `A_{t-1}` and pipes | minor | Hard to read. The prose after it ("Last week's order is the trap") does the work. |
| plan Details | seven-row table of arrows | tell (a table where a sentence fits, borderline) | |
| identify (output) | "Methods: tmle, sdr, ipsi"; "Answered by: adjusting for history" | minor | No reading. SDR and IPSI turn up later without a link back. |
| ipsi-reading | "Every row reads `supported` because a simulation study checks this kind of fit ... so the theory gives no interval guarantee here" | blocking | After this I do not know what `supported` means. The label says supported, and the text says no guarantee. |
| assessment-heading | "Check the weights and the models" (placed after the IPSI section) | minor | It checks the LTMLE fit only (`result.assess()`), but sits after IPSI, so I assumed it covered both. |
| assessment-reading | "calibration slope near the ideal of 1" | minor | Calibration slope is not defined on this page. |
| refute (output) | "expectation ... scatter ~ 0.01526" | minor | Not explained. |
| interpret | (whole section) | blocking (Q7) | The section does not say that the robustness checks ran or what they found. A hidden cause as strong as engagement could move the estimates by up to about 2 SE (`sensitivity-reading`). That bears on the conclusion and sits only under Go deeper. |
| interpret | "For `always` and `win_back`, the outcome models or the offer and tracking models must also be right, and for doubling the odds, the offer and tracking models" | tell (stacked qualifiers) | |
| ltmle Details / failure Details / total Details / ipsi Details / sdr Details | "373 to 389 of 400 draws", "378 of 400 ... 367", "384 to 389", "374 to 388" | tell (output restated digit by digit; repeated) | |
| method-evidence | three-row table with long prose cells | tell (a table where a sentence fits, borderline) | |
| method-evidence / interpret | "The page's own simulation checks the numbers this page reports; it does not validate the methods." / "This is one simulated sample with a known answer, so it says nothing about real customers or about how the methods perform in general." | tell (repeated defensive caveats) | |

The page is otherwise the clearest of the five on mechanism. `association-reading`,
`failure-mode-reading` and `total-reading` each give the finding and the one number that carries
it.

### Quiz

- **Q1.** How would the weekly share of customers ordering change under a code every week, or under
  win-back (a code only after a week with no order), compared with no codes? And how would it change
  if each customer's odds of a code were doubled, compared with current scoring? (title / At a
  glance, plan)
- **Q2.** A code every week lifts week-1 ordering by about 17 customers per 100 (95% CI 15 to 18),
  fading to about 8 by week 3 (3 to 12). That is about a third of an extra order per customer over
  three weeks (0.29 to 0.42). Win-back adds about 0.23 orders per customer. Doubling the odds adds
  about 2.5 per 100 in week 1, and the page says that interval has no guarantee. Whether any of this
  pays depends on what a code costs, which the data do not hold. (At a glance, ltmle output, total
  output, ipsi-reading, interpret)
- **Q3.** The scoring system sends more codes to customers who did not order last week, and those
  customers order less anyway. So customers who happened to get every code look worse, and the crude
  comparison understates every effect and flips sign by week 3. (association-reading) Leaving last
  week's order out of a week-by-week analysis makes the code look weaker. One big regression that
  holds earlier orders fixed would cut off part of the effect. (plan, failure-mode-reading)
- **Q4.** Three conditions cannot be checked: no hidden cause of code (or tracking loss) and order
  at each week, one declared code, and no interference. Overlap of codes and tracking can be checked
  in part. Either the outcome models or the offer and tracking models must be right, and for
  doubling the odds, the offer and tracking models. (identify-reading, interpret, ipsi Details)
- **Q5.** The data-loading cell, `WEEKS`, the column names in `weekly_design`, the win-back rule
  function, the learners (use `CrossFitting(n_folds=5)` with flexible ones), and `reduced_designs`.
  (data, identify, ltmle, sensitivity comments)
- **Q6.** Profitability (no cost data). Anything about real customers. General method performance.
  A guaranteed interval for doubling the odds. (interpret, ipsi-reading)
- **Q7.** No. Neither At a glance nor interpret mentions the refutation checks or the
  drop-one-covariate result. Both sit after Go deeper, and from the main path I would not know they
  exist.

### Structure from headings

At a glance > The question > Load the tools > The data > Why a simple comparison misleads > Write
down the study design > Columns, policies, and what must hold > Estimate the weekly order curve >
What goes wrong when earlier orders are left out > Total orders over the three weeks > A softer
policy: double each customer's odds of a code > Check the weights and the models > What we can and
can't conclude > Go deeper: How we know the method works / Try to break the result / What if a
confounder is missing? / A second method: sequentially doubly robust estimation > Where to go next.

As I would describe it: three fixed or rule-based policies over three weeks, a total, then a
softer odds policy, then checks.

Headings that did not predict their content:
- "Check the weights and the models": it covers only the main curve fit, not the odds policy just
  above it.
- "What if a confounder is missing?": it gives no bound, only drop-one refits. The reading says so
  plainly, which is good.

At a glance gave the answer before any code: yes, if anything too much of it.

---

## 4. schedules-and-intensity

### Flags

| cell | quoted text | class | note |
| --- | --- | --- | --- |
| title (At a glance) | "raise the average 30-day transition score (0 is worst, 1 is best) by 0.021" | minor | Is 0.021 on a 0 to 1 patient-reported score meaningful? The comparison to "an eighth of the true 0.17 gap" leans on a truth I will not have on real data. |
| data-heading / data (code) | "current practice is a factor of 1 on the low schedule"; `"current practice": {"low": 1.0}` | minor | Confusing at first. Why name the low schedule to mean "no change"? |
| association-heading | "A first guess applies the odds change to the overall share on each schedule and keeps each schedule's raw average." | minor | I would never build this "simple answer" myself, so it does not feel like the mistake I would make. |
| protocol-heading | "The optional study description ... does not change the estimate." | minor | Weak purpose (cross-page). |
| identify (output) | "the intervention is a functional of the observed-data law" | blocking | No plain meaning. `identify-reading` explains lines 1 to 4 and skips the fifth. |
| estimate (output) | "Its t distribution has 250 or more degrees of freedom" | minor | Why does a TMLE interval have a t distribution? The reading does not say. |
| dose-identify (output) | "the policy is a known function of (A, W), and of a randomizer of known law when it is randomized"; "d is piecewise smooth invertible (Diaz, Williams, Hoffman & Schenck 2023, Assumption 4)" | minor | The reading says "which you check by reading it", and the Details block explains. Still notation-heavy on the main path. |
| dose-identify (code) | `if not name.startswith("with "):  # missing outcomes or a mediator: not used here` | minor | The code filters out conditions. On my data I would not know whether I should keep them. |
| dose-support (output) | "both  100.0% moved  3.2% kept own dose" | minor | It looks contradictory until the reading explains. |
| interpret | (whole section) | blocking (Q7) | It says no check can test unmeasured confounding, which is good. It does not mention that the refutation checks behaved, or that swapping high and low in 7% of records moved the schedule estimate by 4.6 SE. That second result is a real fragility of the size of the answer. |
| sensitivity-heading | "What if the records are wrong?" with `simulated_confounding(...)` in the code | minor | The function name says confounding and the section says recording errors. The reading clarifies, but every other page uses this slot for missing confounders, so I misread it. |
| estimate Details / dose-estimate Details / failure Details | "377 draws ... 378", "384 ... 379 ... 372", "1.04, 1.02, and 0.98", "379 draws ... 0.97 ... 394 draws" | tell (output restated digit by digit) | |
| estimate-heading | "(the Details cover the interval)" | tell (narration of the page) | |
| method-evidence | two-row table with long prose cells | tell (borderline) | |
| interpret | "the dose answer needs raised doses that similar patients get, and the weights or the outcome model close to right. They are not the effects of putting everyone on the high schedule, or of doses beyond the observed range. One simulated sample cannot show how the method does in general." | tell (repeated caveats; "One simulated sample" again) | |

### Quiz

- **Q1.** If a nudge doubled each patient's odds of the high contact schedule while the team still
  chose, how would the day-30 transition score change? And how would successful transitions change
  if every patient got half an hour more navigator time and five more pharmacist minutes, within
  limits? (title / At a glance, plan)
- **Q2.** Doubling the odds of the high schedule raises the average score by about 0.021 on a 0 to 1
  scale (95% CI 0.019 to 0.023). Adding both service times raises successful transitions by about
  7.5 percentage points (6.2 to 8.7). That is more than the two raises give apart, so plan them
  together. (At a glance, estimate-reading, dose-estimate-reading, failure-reading, interpret)
- **Q3.** The team gives the high schedule and more service time to higher-risk patients, who do
  worse anyway, so raw comparisons understate both answers several times over. (association-reading,
  dose-association-reading) Adding up single raises misses the interaction (failure-reading).
- **Q4.** Consistency, no interference and no unmeasured confounding cannot be checked by anything
  on the page. The schedule answer needs a right treatment model. The dose answer needs raised doses
  that similar patients sometimes get, and the weights or the outcome model close to right.
  (identify-reading, dose-identify-reading, interpret) The fifth condition in the identify output
  is never explained.
- **Q5.** The data-loading lines, `TILTS` and `SCHEDULES`, the protocol fields (the comment lists
  all ten), `covariates`, the outcome and treatment names, the learners, `DOSES`, `dose_covariates`,
  the `Shift` amounts and caps, and the sizes in `simulated_confounding`. (data, protocol,
  identify, estimate, dose-data, dose-identify, sensitivity comments)
- **Q6.** The effect of putting everyone on the high schedule. Doses beyond the observed range.
  Whether a real nudge doubles the odds. General performance from one sample. (interpret)
- **Q7.** Partly. Interpret says plainly that no check on the page tests unmeasured confounding, and
  `sensitivity-reading` says the bound does not apply. Neither At a glance nor interpret mentions
  the refutation results or the 4.6-SE recording-error move, which are after Go deeper.

### Structure from headings

At a glance > The question > The data > Why a simple comparison misleads > Set up the analysis >
What must be true for a causal answer > Estimate the effect of each odds change > Check the weights
and the models > The second question: more navigator and pharmacist time (Why a simple regression
misleads / Record the dose question / What the dose answer rests on / Estimate the effects of the
raises / Check the weights / Why the two raises can't be added up) > What we can and can't conclude
> Go deeper: How we know the method works / Try to break both results / What if the records are
wrong? > Where to go next.

As I would describe it: two questions, each a full mini-analysis.

Headings that did not predict their content:
- "Record the dose question": vague; it is the protocol again.
- "What if the records are wrong?": I expected the missing-confounder check that sits in this slot
  on other pages.

At a glance gave the answer before any code: yes.

---

## 5. population-impact

### Flags

| cell | quoted text | class | note |
| --- | --- | --- | --- |
| title (At a glance) | "from 0.5756 under current practice to about 0.67, a gain of 0.0956 (95% confidence interval 0.0739 to 0.1173)" | tell (output restated digit by digit) | "About 10 more per 100 (7 to 12)" carries it. |
| protocol-reading | "such rows need another design first." | blocking | My real data will have deaths. The page does not say which design or where to read about it. |
| identify-heading | (no Markdown heading; the cell opens "Next, name the columns and the quantity.") | minor | The column-naming step has no heading. It sits inside "Set up the analysis", and its conditions get a lone `###` heading. |
| identify-heading | "the gain is minus the PAR with `reference=1`" | minor | The sign flip is explained, but the output then prints `par -0.096`. Under pressure I could report the sign wrong. |
| identify (output) | "adaptive_iptw" in Methods; "10 other methods cannot estimate" | minor | No reading. |
| estimate-heading | "products, so the offer's effect can differ between patients. - `treatment_learner`, `missingness_learner`: ... safer. - `CrossFitting(n_folds=10)`: ..." | minor | A rendering bug: the bullet list collapsed into one paragraph with stray hyphens. |
| estimates (code) | `PopulationAttributableFraction` | minor | Not introduced in prose before it is used. The printed label "as a share of today's rate" carries it. |
| assessment (code) | `support.mechanisms["P(Delta=1\|A,W)"]` | minor | Library notation in the code. The comment explains Delta. |
| tilt-reading | "against an odds ratio of about 2 for the offer itself (under Go deeper)" | minor | The yardstick sits in a later optional section. I also wanted one plain sentence: "so non-response would have to be very lopsided to erase the gain". |
| sensitivity Details | "the second moment of the Riesz representer" | minor | In Details, so acceptable for the technical reader, but opaque to me. |
| refutation-heading | "They run on the ATE fit, because `cleverly` runs them on a comparison of the two options" | blocking (Q7) | The headline number (the gain) is never refuted. The main path does not say this. |
| evalue-reading | "A weaker link to one of the offer and the outcome can be offset by a stronger link to the other. The E-value is about everyone against no one; it is not a bound on the gain over current practice." | blocking | The reading never says what 2.09 means, or whether it is large. It only says what the number is not. |
| association-reading / failure / estimates / evalue / method-evidence | "not everyone with today", "not a bound on the gain", "the estimator is checked, not this exact setup", "not to this product" | tell ("X, not Y" habit) | |

This page has the strongest At a glance and conclusion of the five. Both say plainly that an
unrecorded cause of the outcome much stronger than anything recorded could erase the gain.

### Quiz

- **Q1.** What would offering navigation to every eligible patient add to the day-30 top-box rate
  over current practice, counting non-responders? What does current practice already achieve over
  offering no one? And does the offer still help when everyone gets the 7-day visit? (title / At a
  glance, plan)
- **Q2.** Offering everyone would add about 10 top-box patients per 100 over today (95% CI 7.4 to
  11.7). Today's practice already adds about 8.7 per 100 over offering no one. The 18-point
  "everyone against no one" effect is the wrong number for this decision. (At a glance, estimates
  output, failure-reading, interpret)
- **Q3.** Using only respondents compares offered with not offered, not everyone with today. Offered
  patients were higher risk. The respondent rate overstates today's rate because high-risk patients
  answer less. (association-reading) The ATE adds back what current practice already collected
  (failure-reading).
- **Q4.** No hidden confounder of the offer and the outcome, and missing at random for the survey:
  neither can be checked. Well-defined offer and no interference rest on the protocol. Overlap and a
  chance of answering can be checked in part. For the direct effect, add no confounder of the visit
  and the outcome, and a chance of a visit. (plan, identify-reading, direct-heading, interpret)
- **Q5.** The data-loading cell and response column, `covariates`, the design column names, the
  learners, the protocol fields, `direction` in the tilt, and the benchmark list. (data,
  association, identify, estimate, tilt, sensitivity comments)
- **Q6.** Do not report the ATE as the gain. Do not read the direct-versus-total gap as the visit's
  share. Do not read the E-value as a bound on the gain. Do not generalise from one sample. Rows with
  deaths break missing at random. (interpret, direct-reading, evalue-reading, protocol-reading)
- **Q7.** Mostly yes. At a glance and interpret both give the non-response tipping point (odds
  factor 6.77) and the missing-confounder result before the conclusion. The refutation checks sit
  after Go deeper and run on the ATE, not the gain. The main path never mentions them.

### Structure from headings

At a glance > The question > The data > Why a simple comparison misleads > Set up the analysis
(with an unheaded column-naming step and "### What the answer assumes") > Estimate current practice
and the gain > Why the average effect overstates the gain > Does the offer help beyond the 7-day
visit? > Check the overlap and the models > What if non-responders differ in ways we can't see? >
What if a confounder is missing? > What we can and can't conclude > Go deeper: How we know the method
works / Try to break the result / The everyone-against-no-one effect as a ratio / How strong would a
confounder be on a risk-ratio scale? > Where to go next.

As I would describe it: the gain over today and why the ATE is wrong for it, a mediator question,
then two sensitivity analyses before the conclusion.

Headings that did not predict their content:
- "Set up the analysis": it silently also contains naming the columns, defining PAR and the
  conditions.
- "What the answer assumes": an H3 under the wrong H2.
- "How strong would a confounder be on a risk-ratio scale?": it measures the ATE's ratio, not the
  gain, which the heading does not signal.

At a glance gave the answer before any code: yes.
