# Persona review 2: randomized-pilot

Reviewer: data scientist, five years of Python, pandas and scikit-learn, no formal causal
inference, first time using cleverly. My task is an observational program evaluation, with an
explanation due to my manager tomorrow.

## 1. Flags

| cell | quoted text | class | note |
| --- | --- | --- | --- |
| title / At a glance | "A health plan ran a pilot ... drew who got the offer at random" | blocking | My data are observational. Nothing near the top says this page is for randomized or logged chances and where to go if mine are not. I only find that in `failure-reading` ("Without recorded chances, use flexible models for both") and in `where-next`. One sentence in At a glance would save me reading the whole page before learning it is not my case. |
| title | "a transition score of at least 0.7 of the maximum" | minor | What is a transition score? I can take it as given, but it slows me down. |
| title | "Offering navigation to every eligible patient would raise the share ... by 0.152" | minor | Raise it compared with what? `plan` says "compared with no one", but At a glance doesn't. A manager will ask. |
| plan | "the analysis adjusts for the risk score that defines it" | minor | The confounder is the risk group R (`high_risk`), but the adjustment list has `discharge_risk` and not `high_risk`. I worked out that the group is a cut of the score, but the page never says why it adjusts for the score and not for the group column directly. |
| plan | "adjusting for them makes the estimate more precise" | minor | Why do extra predictors of the outcome tighten the interval? I'd accept it, but a half-sentence of reason would help. |
| protocol-heading | "how deaths count" | minor | Deaths come out of nowhere. The page never says patients can die in the 30 days, or why that matters to the definition. |
| protocol | `program.intercurrent_event_handling[1]` | minor | Indexing into a tuple whose contents I can't see. Only the output tells me item 1 is "Analyze the offer regardless of completed contacts". |
| protocol output | "support consistency", "support no interference" | blocking | "Consistency" isn't defined anywhere on the page. "No interference" is defined later, in `identify-reading`. Library or theory term with no plain meaning at the point it shows up. |
| protocol output | "Use the success indicator regardless of readmission" | minor | Readmission is never mentioned elsewhere. Is readmission part of the success score? |
| protocol | "build cleverly.StudyProtocol(...) with the same ten fields" | minor | Useful list, but no snippet of a hand-built protocol. For my own data I would have to guess at the types (string? tuple?) from `replace(...)`. |
| identify-heading | `PointTreatment` | minor | Why "point"? Without a plain meaning ("one treatment decision at one time") the name doesn't help. |
| identify output | "Answered by: adjusting for covariates" | minor | The page's main idea is that the recorded chances do the work, yet the summary says the answer comes from adjusting for covariates. Nothing explains how the two fit together. |
| identify-reading | "which the [shared study design](index.md#the-shared-study-design) supports" | minor | The justification for two of the four conditions is on another page. Fine, but I'd need one sentence here for my manager. |
| estimate-heading | "with recorded chances it does not need to be right" | minor | A bold claim that is only justified in a collapsed Details block. The main text says "valid in large samples" later, which is enough, but here it reads as magic. |
| estimate output | "p-value <0.0001" | minor | Not read. I assume the null is "no effect", but the page doesn't say so. |
| estimate-reading | "with a wrong outcome model, a correctly specified fitted treatment model can give a less variable estimate" | minor | This seems to contradict the next section, where the fitted treatment model does badly. It took me a second to see that "correctly specified" is the key word and that the next section's model is not. Saying so would help. |
| estimate-reading / Details | "The recorded chances do not always give the narrowest interval" (twice) | tell | Repeated defensive caveat: nearly the same sentence in the main text and again in the Details block. |
| Details (estimate) | "beyond its leading term", "consistent for any limit of the outcome model" | minor | Technical, but collapsed, so acceptable. I skipped it. |
| Details (estimate) | "`reviews/notebook-review/probes/randomized-pilot/sweep.py`" | minor | A repository path I can't open from the docs. As evidence it's a dead end for me. |
| failure-heading | "The code first compares its predicted chances with the recorded ones, and then refits TMLE" | tell | Narration of the page. The code and its comments already say this. |
| failure-mode | `with thread_limit():` | minor | Why does the thread count matter for one logistic regression? The comment ("as cleverly uses for its own") doesn't tell me whether I need it in my own code. |
| failure-reading | "in the low-risk group its chances run from 0.004 to 0.539 instead of 0.2, and in the high-risk group from 0.441 to 0.989 instead of 0.8" | tell | Output restated digit by digit. "The fitted chances spread far from 0.2 and 0.8" plus the bias carries the point. |
| assessment-heading | `assessment.report("support")`, `support.truncated[...]` | minor | "Support" and "truncated" are library words. The prose says "overlap check" and "weight cap", but nothing links those to the names in the code. |
| assessment-reading | "Here the check describes the pilot's design itself." | minor | So what? I think it means "the check passes by construction, so it tells you nothing new here", but I had to guess. |
| assessment-reading | "an AUC of 0.65, where 0.5 is chance and 1 is perfect" | blocking | The reading says what AUC means but not whether 0.65 is a problem here or whether I should do anything. Earlier text implies the outcome model doesn't need to be good, so I think the answer is "fine, a better model would narrow the interval", but the reading should say that. |
| refutation-reading | "spread a little less than the standard error predicts (a ratio of 0.80, where 1 is a perfect match)" | minor | No sense of how far from 1 is worrying. Is 0.80 fine? |
| interpret | "For the sponsor:" | minor | Who is the sponsor? I'd call them my manager or the program owner. |
| interpret | "It rests on the pilot having followed its random draw" | tell | The staff-override caveat appears in At a glance, `identify-reading`, and here. It is the key caveat, so twice is fine, but three times reads as repetition. |
| method-evidence | the "How we know the method works" table (R packages `tmle`, `drtmle`, "in sample and out of fold") | minor | Written for a statistician. I can't use it to explain anything to my manager, and it sits before two sections I'd also skip. |
| comparison | `reduced_mechanism_residual_learner=LinearRegression()`, "DR-TMLE's three extra regressions, fitted on one predicted value each" | blocking | Library vocabulary with no plain meaning. I can't tell what the three regressions are, or which of them to change for my own data. It's in Go deeper, so it doesn't block the main answer. |
| comparison-heading | "The code fits each beside TMLE." | tell | Narration of the page. |
| comparison-reading | "in every situation an analyst can identify in advance, TMLE's interval is valid, or too wide, whenever DR-TMLE's is valid" | minor | Hard to parse. I came away with "use TMLE", which I think is the point. Say that. |
| step-bound | `bounded.fluctuations["mean"]`, "line search", "stopping rule", "remaining error" | minor | Library terms with no plain meaning. The reading tells me to skip the option unless I'm matching `tmle3`, so I skipped it. |
| step-bound-reading | "The capped walk" | minor | Metaphor ("walk") for the iterations. Abstract vocabulary. |
| whole page | headings At a glance / The question / The data / Why a simple comparison misleads / Set up the analysis / Estimate the effect / Check the fit / Try to break the result / What we can and can't conclude / Go deeper / Where to go next | tell (possible) | This reads like a fixed template. I can't confirm that from one page, but the "At a glance" mold and the generic step headings look reusable as is. |

## 2. Quiz answers

**Q1. What decision or question does this analysis answer?**
Whether the health plan should offer the navigation program to every eligible patient going home
from hospital. In numbers: how much the share of successful 30-day transitions would change if
every eligible patient got the offer, compared with no one (the ATE). Cells: `title`, `plan`.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the share of patients with a successful 30-day
transition by about 15 percentage points. The 95% confidence interval runs from about 11 to 19
points, so the effect is clearly positive. The interval covers sampling variation only, and it
assumes the pilot actually followed its random draw. Cells: `title`, `estimate` output,
`estimate-reading`, `interpret`.

**Q3. Why is the simple comparison wrong here?**
The pilot gave high-risk patients a much larger chance of the offer (80% against 20%), and
high-risk patients succeed less often (0.422 against 0.588). The offered group is therefore mostly
high-risk patients, and the raw difference (-0.006) mixes the offer's effect with that baseline
difference. The risk group is a confounder. Cells: `association`, `association-reading`, `plan`.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
Four conditions. (1) Well-defined treatment: an offer always means the same plan and calls. (2) No
interference: one patient's offer doesn't change another's success. (3) No hidden confounding:
within the same risk score, the draw alone decided the offer. (4) Overlap: everyone had a real
chance of either option. The data can't check the first three. Overlap is "partly" checkable and
holds by design (chances of 0.2 or 0.8). No hidden confounding holds only if the pilot followed its
own draw, which only the program's records can confirm. The interval also assumes discharges are
independent; patients who share navigator teams would need a grouped analysis. Cells: `identify`
output, `identify-reading`, `interpret`, `title`.

**Q5. Which lines would you change to run this on your own data?**
In `data`, replace `make_randomized_pilot(...)` with loading my own frame and drop every line that
uses `truth`. In `association`, change the `covariates` list. In `protocol`, build my own
`cleverly.StudyProtocol(...)` with the ten listed fields instead of `navigation_protocol()` plus
`replace`. In `identify`, change `outcome`, `treatment`, and `adjustment`, plus the
`treatment_probabilities` columns if I have recorded chances. In `estimate`, swap the outcome
learner, and set `cross_fitting=CrossFitting(n_folds=5)` if I use a flexible learner. My data are
observational, so I have no recorded chances: I would drop `treatment_probabilities`, add a
`treatment_learner`, and use flexible models for both, following the point-treatment example.
Cells: `data`, `protocol`, `identify`, `estimate`, `failure-mode`, `failure-reading`, `where-next`.

**Q6. What should you not conclude from this page?**
Not the effect of completing the navigator calls (the treatment is the offer). Not the effect at
other hospitals. Not that the answer holds if staff overrode the random draw. Not anything about
how strong a hidden confounder would need to be, since that sensitivity question isn't asked here.
Not how the method performs in general, because the page shows one simulated sample. Cells:
`interpret`, `title`, `protocol-reading`.

**Q7. What does recording each patient's chance buy, compared with fitting a model of who got the offer, and does it always give the narrowest interval?**
Recorded chances make the treatment model right by construction. The analysis needs no model of
who got the offer, and the estimate and interval stay valid in large samples even with a wrong
(too simple) outcome model, provided that model is simple or fitted out of fold. A fitted logistic
treatment model on the four characteristics couldn't reproduce the 20%-to-80% jump. With the same
wrong outcome model, its estimate fell to 0.095 (error -0.047), and over 200 simulated draws its
interval contained the truth only 61 times, against 186 for the recorded chances. Recorded chances
don't always give the narrowest interval, though. When the outcome model is wrong, a *correctly
specified* fitted treatment model (for example, a logistic regression on the risk group) can give
a less variable estimate, although its reported standard error is then too large, so its interval
is conservative. Cells: `estimate-reading`, Details under `estimate-reading`, `failure-heading`,
`failure-mode` output, `failure-reading`, `interpret`.

## 3. Structure from the headings

From the headings alone I would describe the page like this: a summary (At a glance), the business
question, a look at the data, why a naive comparison fails, setting up and running the estimate,
checking it, stress tests, conclusions, then optional depth (validation, alternative estimators, a
tuning option) and links.

Headings that didn't predict their content:

- **The data** holds only one sentence about seeds. The data itself comes under the next cell,
  with no heading of its own.
- **Set up the analysis** is mostly a study-description object (`StudyProtocol`) that "does not
  change the estimate", followed by the list of assumptions. From the heading I expected data
  preparation or model choice.
- **Check the fit** is an overlap/weights check plus an outcome-model AUC. I expected a
  goodness-of-fit check on the estimate.
- **How we know the method works** is a table of simulation studies compared against R packages.
  I expected a plain argument, not a validation registry.
- **A smaller correction step** made no sense to me before reading. It's a niche option for
  matching the R package `tmle3`.
- **What if you fit the chances instead of using the recorded ones?** predicted its content well,
  and it was the most useful section for my own observational case.

Did "At a glance" give me the answer before any code? Yes: 0.152 (15 points), 95% CI 0.112 to
0.193, why the raw comparison misleads, and the main caveat, all before the first code cell. Two
gaps: it doesn't say "compared with offering it to no one", and it doesn't tell a reader with
observational data that this page's main advantage doesn't apply to them.
