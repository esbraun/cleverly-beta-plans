# Persona review 1: schedules-and-intensity

Reviewer: a fresh Opus medium agent, given only the reader's view (after accuracy review 1's
fixes, 2,590 main-path words), the tells table, the data-scientist card and the prompt from
`writing-for-readers.md`. Verdict by the author below the review.

## 1. Flags

| cell | quoted text | class | why |
| --- | --- | --- | --- |
| title | "would raise the average 30-day transition score … by 0.021" | blocking | no sense of whether 0.021 on a 0 to 1 score is a lot; the 0.652 vs 0.478 scale in data-reading is never tied to it |
| title | "nudge the team toward the more intensive schedules" … "Doubling each patient's odds" | blocking | does not say what the team would actually do differently |
| plan | "W = discharge_risk, age, and a third characteristic" | minor | the third column differs between the two questions and is not named |
| data-heading | "`TILTS` names each odds change" | minor | "tilt" defined only later |
| data | `truth[f'ate_ipsi[...]']` | blocking | `ate_ipsi` and `ey[...]` never explained, though every later cell uses them |
| protocol-heading | "The description does not change the estimate" | blocking | is it required? can I skip it? |
| protocol | "intercurrent_event_handling", "composite strategy", "supports consistency", "regardless of completed contacts" | blocking | consistency used before it is defined; the intention-to-treat choice is not explained |
| protocol-reading | "The changed fields are when follow-up starts …" | tell | restates the printed output |
| identify output | "no positivity assumption" | minor | reads as a contradiction until the reading |
| identify output | "the intervention is a functional of the observed-data law" | minor | does it need checking? |
| identify | `condition.split(":")[0]` | minor | why strip the text |
| estimate-heading | "a plain linear regression, too simple for these data" | blocking | why use a model the page calls too simple; should I copy it? |
| estimate-heading | "It has the form of the simulated law." | tell | abstract vocabulary |
| estimate-heading | "So this answer leans on the treatment model." | minor | how do I check it? |
| estimate output | "Arm shares" | minor | "arm" undefined |
| estimate-reading | "The summary's top block restates the setup: …" | tell | narration and restated output |
| estimate-reading | "The last two lines give the answers." | tell | narration |
| estimate-reading | "Both read `supported`" | minor | what other labels exist |
| estimate Details | "registered study", probe path | minor | project vocabulary |
| assessment-heading | "Most TMLE fits divide by chances, so tiny chances can give … huge weights" | blocking | first mention of weights; the method description never mentioned them |
| assessment | `report("support")`, `report("nuisance_models")` | minor | library vocabulary |
| assessment output | "checks that need attention: none" | minor | which checks ran |
| assessment-reading | "0.62 to 0.72 says the team's choices follow the characteristics only in part" | blocking | good or bad? what AUC would worry me? |
| dose-data-reading | "The next cell tries a simple regression." | tell | narration |
| dose-association | `with cleverly.learners.thread_limit():` | blocking | purpose not given |
| dose-protocol-reading | "Follow-up starts before the doses are set …" | tell | restates output |
| dose-identify | `if not name.startswith("with ")` | minor | hidden conditions |
| dose-identify output | "piecewise smooth invertible" | minor | could my caps break it? |
| dose-estimate | "density ratio" vs "weight"; `treatment_learner` estimates weights | minor | terms not tied together |
| dose-estimate | `Targeting()`, cross-fitting off with `PolynomialFeatures(2)` | minor | why no `q_bounds`; is degree 2 flexible? |
| dose-support output | "both 100.0% 3.2%" | blocking | moved 100% and kept 3.2% look contradictory |
| dose-support-reading | "The mean weight should be close to 1 … 6.8 … 14.3" | blocking | why 1; when is a large weight a problem |
| dose-support-heading | "The support report says what each raise did" | tell | narration |
| failure-reading | "in the simulated law" | tell | abstract vocabulary |
| refutation-reading | "All six readings look as they should." | blocking | does not say these checks cannot detect a missing confounder |
| refutation output | "scatter ~ 0.0006292", "rho" | minor | cryptic |
| sensitivity | `simulated_confounding` under "What if the records are wrong?" | blocking | the code names confounding, the prose says recording errors |
| sensitivity | `(0.0, 0.1)` and `(0.0, 1.0)` vs "a tenth of each dose's spread" | blocking | units unstated; no hint how to set them or `arm_pair` |
| sensitivity-reading | "4.6 standard errors" | minor | is a 10% swap realistic |
| interpret | "needs a correct treatment model" | minor | cannot act on it |
| method-evidence | "out of fold", "exact truths", "lmtp pending" | minor | unexplained, acceptable in Go deeper |
| whole page | repeated "simulated data only" comments | minor | harmless |

## 2. Quiz (summary)

- Q1: both questions, with limits. Correct (title, plan, dose-heading, interpret).
- Q2: 0.021 (0.019 to 0.023), 0.015 (0.013 to 0.016), 7.5 points (6.2 to 8.7), sampling only.
  Correct; the persona could not say whether 0.021 matters.
- Q3: risk drives both treatment and outcome; numbers given. Correct.
- Q4: consistency, no interference, no unmeasured confounding, correct treatment model,
  positivity for the raised doses, weights or outcome model close to right, recording. Names
  what the data cannot check. Correct, except it misses that the tilt's interval also needs the
  outcome model not to be badly wrong (the point sits in a Details block) and the piecewise
  invertibility. Partly correct.
- Q5: correct, notes no hints for the sensitivity cell.
- Q6: correct, adds that passing refutation does not establish no confounding.
- Q7: (a) interaction with numbers, (b) experimental vs supported with the reason, plus the 379
  of 400 coverage. (c) the larger weights and smaller effective sample size are missing.
  Partly correct.

## 3. Structure

The persona read the headings as two parallel analyses followed by shared checks, which is right.
Headings that did not predict content: "The data" (setup first), "Set up the analysis" (holds
the conditions with no landmark), "The second question" (no sub-landmarks), "Check the fit"
(vague), "Try to break the results" (cannot detect a missing confounder), "What if the records are
wrong?" (code calls `simulated_confounding`), "Go deeper" (only the evidence table). At a glance
gave the answer before any code, but not the size of 0.021 in practical terms, or what doubling
odds means as an action.

## Author's verdict

Not a pass: 15 blocking flags and 7 tells open, Q4 and Q7 partly correct. Every flag is addressed
for round 2: glosses moved into code comments where the code is the subject; the conditions get
their own headings; the weights are introduced in the method description; readings for AUC, the
weights and the refutation limits; Q7's point (c) is now on the main path in failure-reading.
