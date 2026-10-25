# Persona review 1: randomized-pilot

Reader: a data scientist with five years of Python, pandas and scikit-learn and no causal-inference
training. Their task is an observational program evaluation, due to their manager tomorrow.

A note before the flags. My task uses observational data, and this page is about a randomized pilot
that recorded each patient's chance of the offer. The title says so, and "Where to go next" sends
me to the "one treatment, one outcome" example for my case. I only found that link at the very
bottom, though. The one section that looks like my situation ("What if you fit the chances...")
shows that approach failing, and the page gives me nothing in that place about what to do instead.

## 1. Flags

| cell | quoted text | class | why |
| --- | --- | --- | --- |
| title | "A randomized pilot with recorded chances" | minor | "Recorded chances" means nothing to me until At a glance explains it. It is fine once I have read two sentences. |
| title (At a glance) | "successful 30-day transition" | minor | The page defines it only in the protocol cell (a score of at least 0.7 of the maximum). I would need that to explain the result to a manager. |
| plan | "so it is a confounder" | blocking | The page uses the term without saying what it means here. I know it from elsewhere, but the sentence should say it plainly: something that affects both who got the offer and who succeeds. |
| plan | "the analysis adjusts for the risk score that defines it" | blocking | The page says the draw depended only on the risk group, yet the code adjusts for all four characteristics. It never says why the other three are there. They appear on the W→Y arrow, but the purpose (precision? safety?) is not stated. |
| plan | "which is what a random draw buys" | minor | Slows me down. I can get the point, but it is compressed. |
| data-reading | "`chance_no_offer` is one minus it" | minor | If one column is one minus the other, why does the analysis need both? Later (identify-heading) I learn it wants one column per option, but nothing says whether I can just compute it. |
| association-reading | "the analysis can correct for it without guessing who got the offer" | blocking | We *know* who got the offer, since it is in the data. I think this means "without estimating each patient's chance of the offer", but the wording says something else. The same phrase comes back in interpret ("did not need to guess who got the offer"). |
| association-heading | "The code compares the success rates of offered and other patients, and then looks inside each risk group." | tell | Narration of the page. The code and the heading already say this. |
| protocol-heading | "The description does not change the estimate: it records what the estimate means." | blocking | If it does not change the estimate, I do not know why I must write ten fields before I can fit anything, or what goes wrong if I skip it or fill it in badly. |
| protocol | `navigation_protocol()` / `replace(program, ...)` / `program.intercurrent_event_handling[1]` | minor | I won't have a ready-made protocol for my program. The comment lists the ten fields, which helps, but the index-picking `[1]` and `[1:]` is noise for me. |
| protocol | "intercurrent_event_handling", "interference_unit", "(composite strategy)" | blocking | Library or trial vocabulary. The comment glosses the first two in a few words, but "composite strategy" gets no plain meaning, and I wouldn't know how to fill these fields for my own program. |
| identify-heading | "`study.identify(ATE(reference=0))`" | blocking | "identify" is library vocabulary with no plain meaning. The page says what it prints but not what the word means. `reference=0` is unexplained, though the output's "(1 compared with 0)" lets me guess. |
| identify-reading | "need judgment, which the [shared study design](index.md#the-shared-study-design) supports" | minor | The page sends the judgment to another page. I would like one sentence saying why it is believable here. |
| identify-reading | "That holds only if the pilot followed its own draw" | tell | Repeated defensive caveat. The same caveat appears in At a glance, here, estimate-reading ("as long as the pilot followed its draw"), and interpret (twice). Saying it once, plus once in the conclusion, would do. |
| estimate-heading | "The method, targeted maximum likelihood estimation (TMLE), fits an outcome model ... A correction step then weights each patient..." | minor | Clear enough at the level I need. "Correction step" is the page's own term and later becomes the subject of a whole section. |
| estimate-heading | "with recorded chances it does not need to be right" | minor | A surprising claim. The reason is in a collapsed Details block written for statisticians, so the main text asks me to take it on trust. |
| estimate-heading | "`CrossFitting(enabled=False)` ... out-of-fold predictions" | minor | I know cross-validation, so I can guess what out-of-fold means, but the page never says it in one line, or when I need it beyond "a flexible learner". |
| estimate-reading | "That needs a simple outcome model like this one, or out-of-fold predictions" | minor | "That" is ambiguous. I had to reread to see it means the interval's validity. |
| estimate-reading | "the interval is valid in large samples even though the outcome model is wrong" | tell | Repeated caveat or claim. "Interval holds with a wrong outcome model" appears in the estimate bullets, estimate-reading, failure-reading, assessment-reading, comparison-reading and interpret. |
| estimate-reading | "the Details say when a fitted treatment model does better" | tell | Generic signpost. It could state the fact instead. |
| Details (estimate) | "beyond its leading term", "consistent for any limit of the outcome model", "influence-curve interval is not conservative", "smaller true spread", "conservative" | blocking | Collapsed, and fine for a statistician, but quiz Q7 depends on this block and I can't read "conservative" or "influence-curve" with confidence. "Conservative" means the interval is too wide, I think, but the page never says so. |
| Details (estimate) | "`reviews/notebook-review/probes/randomized-pilot/sweep.py`" | minor | A path into some repository I don't have. It reads like an internal note. |
| failure-mode | "`with thread_limit():` ... One CPU thread for this plain scikit-learn fit, as cleverly uses for its own." | minor | I don't know why I need this. Would the fit be wrong without it, or just different? I'd delete it and wonder. |
| failure-heading / failure-reading | "An analyst without the recorded chances ... fits a treatment model" | blocking | This *is* me (observational data). The section shows the result is biased and covers the truth on only 61 of 200 draws, but it doesn't say what such an analyst should do: a flexible treatment learner, out-of-fold fits, or the other example. The answer is only in "Where to go next". |
| failure-reading | "The estimate stays on target in large samples when either the outcome model or the treatment model is right." | minor | Useful, and plain. This is the most important idea on the page for my own work, and it comes late. |
| Details (failure) | "The interval misses mostly because the estimate is biased, not because it is too narrow." | tell | The "X, not Y" contrast. Others: "describes the pilot's design itself, not a fitted model" (assessment-reading), "changes only the path to the solution, not the answer" (step-bound-reading), "uses ten folds, not five" (method-evidence). It reads like a habit. |
| assessment-heading | "share of patients at the weight cap" | blocking | The page never says what the weight cap is, what value it has, or why patients would hit it. |
| assessment / assessment-reading | `report("nuisance_models")`, "VERDICT: nuisance fits look reasonable." | blocking | "Nuisance" is library vocabulary with no plain meaning. The reading says what the verdict means ("the model checks found no problem") but not what a nuisance fit is. I'd guess the outcome and treatment models. |
| assessment-reading | "Unlike on an observational page, this check describes the pilot's design itself" | minor | Useful for me, because it tells me this check would mean something different on my data. But it mentions "an observational page" without linking to it. |
| assessment-reading | "With recorded chances and a simple outcome model like this one, the interval does not depend on the outcome model being right." | tell | The fourth or fifth time. |
| refutation-reading | "The shuffled offer gives 0.0002, against the original 0.1524, and the noise column moves the estimate by 0.0037 standard errors. The 70% refits spread by 0.0108, a little less than the predicted 0.0136 (a ratio of 0.80)" | tell | Output restated number by number. One sentence would do: all three checks behave as expected. |
| refutation output | "placebo: t = 0.0504" | minor | The t statistic is printed but never read. Is it a test against zero? |
| refutation-reading | "so you judge the numbers" | blocking | The page never states its conclusion. I think it means the result survives all three checks, but I'm left to infer that. It also gives no rule for when a ratio like 0.80, or a shift in standard errors, would be bad. |
| interpret | "For the sponsor:" | minor | A label lead-in, close to the bold-label tell, though it does help me find the manager sentence. |
| interpret | "The page does not ask how strong a missing confounder would have to be." | minor | It introduces a whole analysis (sensitivity to unmeasured confounding) only to say it isn't done. For my observational task, that is exactly the analysis I would need, and there is no pointer to it. |
| method-evidence | "the same law as the TMLE study" | tell | Abstract vocabulary. "The same simulated data-generating setup" would be clearer. |
| method-evidence | "DR-TMLE", "adaptive IPTW" | minor | Both are used in the table before the next section defines them. "IPTW" is never spelled out anywhere on the page. |
| comparison | `reduced_mechanism_residual_learner=LinearRegression()` | minor | The comment says "three extra regressions" but not what each one is for, or whether I'd ever change them. |
| comparison-reading | "TMLE's interval is valid or conservative whenever DR-TMLE's is" | minor | "Conservative" is undefined again, and the sentence stacks conditions ("in every situation an analyst can identify in advance"). |
| step-bound-heading | "`Targeting(step_bound=...)` caps how far each step can move, as the R package `tmle3` can, so the step walks to the solution in several smaller moves." | blocking | The purpose is unclear for me. "Solves its equation", "line search" and "remaining error" are never explained, and the conclusion is that the default is enough. I can't tell when I would ever use this. |
| step-bound-reading | "match it to four decimals (0.1524, 0.1118 to 0.1931)" | tell | Output restated. "Identical" would do. |
| (whole page) | "At a glance" | — | I can't judge the "same template on every page" tell from one page. |

## 2. Quiz answers

**Q1. What decision or question does this analysis answer?**
Whether the health plan should offer the navigation program to every eligible patient going home
from hospital. In other words: how much would the share of patients with a successful 30-day
transition change if everyone got the offer, compared with no one (the average treatment effect)?
Cells: title (At a glance), plan.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the share of successful 30-day transitions by about
15 percentage points. The plausible range (95% interval) is about 11 to 19 points, and this range
covers sampling noise only. It applies to adults going home from a participating hospital. Because
the data are simulated, the true effect is known (14 points), and the interval contains it.
Cells: title (At a glance), estimate, estimate-reading, interpret.

**Q3. Why is the simple comparison wrong here?**
The pilot gave high-risk patients an 80% chance of the offer and others a 20% chance, so the
offered group is mostly high-risk patients. High-risk patients succeed less often (0.42 against
0.59) whatever the offer does. The raw difference (−0.006, about zero) mixes the offer's real
benefit with the fact that the offered patients were sicker. A random draw doesn't remove this
when the chances differ between groups.
Cells: title (At a glance), association, association-reading.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
- The pilot actually followed its random draw with the recorded chances (no staff overrides). This
  is what makes "no hidden confounding" hold by design. The data can't check it; only the pilot's
  records can.
- Well-defined treatment: an offer always means the same plan and calls. Not checkable.
- No interference: one patient's offer doesn't change another's success. Not checkable.
- No hidden confounding. Marked "no" (not checkable) in the summary, and it rests on the first
  point.
- Overlap: every kind of patient had a real chance of either option. Only "partly" checkable, and
  it holds by design (0.2 or 0.8).
- Discharges are independent. Patients sharing navigator teams would need a grouped analysis.
- For the interval: a simple outcome model like the logistic regression, or out-of-fold
  predictions, and a large sample.

Cells: identify (output), identify-reading, estimate-reading, interpret.

**Q5. Which lines would you change to run this on your own data?**
- data cell: replace `make_randomized_pilot(...)` with loading my data frame
  (`pd.read_csv(...)`), and drop every line that uses `truth`. That covers the data, association,
  estimate, failure-mode and comparison cells.
- association cell: the `covariates` list, and the column names (`transition_navigation`,
  `transition_success`, `high_risk`, `chance_offer`). The page gives no hint for the last two; I
  inferred them.
- protocol cell: build `cleverly.StudyProtocol(...)` with the ten fields listed in the comment,
  instead of `navigation_protocol()` + `replace`.
- identify cell: `outcome`, `treatment`, the `covariates` list, and the two
  `treatment_probabilities` columns.
- estimate cell: the outcome learner. With a flexible learner, set
  `cross_fitting=CrossFitting(n_folds=5)`.
- For my actual (observational) data I have no recorded chances. I would drop
  `treatment_probabilities` and add a `treatment_learner`, as the failure-mode cell does. The page
  shows that a too-simple treatment model is biased, and points to the "one treatment, one outcome"
  example for this case.

Cells: data, association, protocol, identify, estimate, failure-mode, where-next.

**Q6. What should you not conclude from this page?**
- Not the effect of *completing* the navigator calls, only of being *offered* the program.
- Not the effect at other hospitals.
- Not that the method always works. This is one simulated sample with a known answer.
- Not a valid result if staff overrode the draw.
- Not that the interval covers anything beyond sampling noise, and not a valid interval if
  patients share navigator teams.

Cells: interpret, estimate-reading.

**Q7. What does recording each patient's chance of the offer buy, compared with fitting a model of
who got the offer, and does it always give the narrowest interval?**
It makes the treatment model right by construction. The estimate then stays on target even with a
wrong (too simple) outcome model, and the interval remains valid in large samples, provided the
outcome model is simple or fitted out of fold, and provided the pilot followed its draw. A fitted
treatment model can be wrong. Here the logistic fit smoothed the 20%→80% jump, the estimate fell
to 0.095, and over 200 simulated draws its interval held the truth only 61 times, against 186 for
the recorded chances. It does not always give the narrowest interval. When the outcome model is
wrong, a correctly specified treatment model fitted to the same offers (for example, a logistic
regression on the risk group) can give an estimate with a smaller true spread, and its reported
standard error is then "conservative". The page doesn't define that word; I take it to mean too
large.
Cells: estimate-heading, estimate-reading, Details (estimate), failure-mode, failure-reading.

## 3. Structure from the headings

From the headings alone, the page reads as follows: a title naming the setting and question; At a
glance; The question; The data; Why a simple comparison misleads; Set up the analysis; Estimate the
effect; What if you fit the chances instead of using the recorded ones?; Check the fit; Try to break
the result; What we can and can't conclude; Go deeper (How we know the method works; Two other
estimators that use the recorded chances; A smaller correction step); Where to go next. That is
question → data → why naive fails → setup → estimate → alternative → checks → stress tests →
conclusions → extras.

Headings that did not predict their content:
- **The data** opens with "Every fit sets its seeds" and a setup cell before the data appear.
- **Set up the analysis** holds two separate steps, the study description and the identify call.
  The second has no heading of its own, so the "what must be true" summary (the conditions list,
  which I needed for Q4) is buried under "set up".
- **Check the fit** is mostly about the recorded chances and the weights, i.e. the design, which
  the reading itself says is "not a fitted model". Only the last lines check the outcome model.
- **A smaller correction step** means nothing to a newcomer. I couldn't predict that it is about a
  TMLE tuning option, and after reading it I still don't know when I'd use it.

**Did "At a glance" give the answer before any code?** Yes. It gives the estimate (0.152, about
15 points), the 95% interval (0.112 to 0.193), why the raw comparison misleads, and the main caveat
(staff overriding the draw), all before the first code cell. It was the most useful part of the
page for my manager conversation.
