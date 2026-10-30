# Persona review U: schedules-and-intensity

Reader: a data scientist with five years of Python, pandas and scikit-learn, comfortable with
regression, cross-validation, intervals and p-values, new to causal inference and to `cleverly`,
who has to explain a program's effect to a manager tomorrow. I read only the rendered page and the
tells table.

## 1. Flags

### Blocking

| # | cell | quoted text | why |
| --- | --- | --- | --- |
| B1 | title vs failure-mode Details | title: "no simulation study checks the interval for the size of that extra"; Details: "In the 400 repeated draws, the interval for the difference contained its true value (0.0175) on 379 draws" | These two statements contradict each other as I read them. The page's own 400-draw simulation does check that interval and it held. I guess the title means "no validation study shipped with `cleverly`" (failure-reading says "no validation study covers a contrast built from several estimates"), but the title says *simulation* study. I need this exact point to tell my manager how far to trust the interaction number (Q7), and I can't settle it. |
| B2 | title | "In these data the two services help each other, so that is more than the two raises give apart" | The headline gives no size for the extra and no interval for it. The 0.0175 (0.0135 to 0.0214) shows up only in failure-reading. A manager will ask "how much more?" and the summary can't answer. |
| B3 | dose-support / dose-support-reading | "max weight ... 14.3" (output); the heading intro says "A raise that moves patients to doses rare among similar patients gives those patients large weights, so a few of them carry the answer." | The intro warns me about large weights, then the reading never says whether 6.8, 8.7 or 14.3 counts as large or what threshold to use. It reads the mean weight and the effective n ("without a pass mark... If yours falls much lower") but skips the column the intro told me to look at. "Much lower" gives me no number either. |
| B4 | assessment-reading | "the characteristics shape the team's choices only in part. An odds change needs no positivity (overlap), so no AUC is a problem here." | estimate-heading tells me "this answer leans on the treatment model", and the heading here is "Check the weights and the models". The only model check is AUC, and the reading uses it to talk about overlap, not about whether the treatment model is right. I come away not knowing what the model check found about the model the answer depends on. The useful check (refit with a flexible learner and compare by about one standard error, in estimate-heading) is never run on the page. |
| B5 | identify output / identify-reading | "the intervention is a functional of the observed-data law" | Library vocabulary ("functional", "observed-data law"). The reading paraphrases it ("the changed chances are built from the current chances") but doesn't say whether this is something I have to believe, something I can check, or automatically true. The same goes for dose-identify's "and of a randomizer of known law when it is randomized", which the reading never explains. |
| B6 | protocol | the 10-field comment block and the `replace(program, ...)` call with `program.intercurrent_event_handling[0]`, `program.assumption_rationale[2]` | The page says this step "is optional and does not change the estimate", then makes it the longest code cell. For my own data I'd have to write all ten fields, but I can't see what `navigation_protocol()` holds until the printed output, so I can't tell which indexed `program.*` values I'm keeping. It's unclear whether I can skip the cell entirely (does `CausalStudy` need `protocol=`?). |

### Tells

| # | cell | quoted text | tells row |
| --- | --- | --- | --- |
| T1 | sensitivity-heading | "The code's comments give the size of each corruption." | narration of the page |
| T2 | estimate-heading | "(the Details cover the interval)" | narration of the page |
| T3 | dose-protocol-heading | "The study description changes the same fields as before, now for doses." | narration of the page (a signpost with nothing in it) |
| T4 | refutation-reading | "t of -0.17 and -0.07 ... spread 1.26 and 0.80 times as much as predicted" | output restated digit by digit; the conclusion plus the one threshold ("beyond about 2") would do |
| T5 | assessment-reading | "is 2,788 and 2,712 of 3,000" | output restated (the line right above prints exactly this) |
| T6 | estimate output note, title, failure-reading, method-evidence | "No validation study covers ...", "no simulation study checks ...", "no validation study covers a contrast ...", "Neither study uses this page's data" | repeated defensive caveats about validation coverage, four times in slightly different wording, and inconsistent with each other (see B1) |
| T7 | dose-identify-heading | "Each plan is a `JointPolicy`... `Shift(0.5, cap=7.0)` adds 0.5... `policy_kind="known"` says... In `PointTreatment`, `continuous_treatment` marks..." | a run of one-idea sentences, one API name each |
| T8 | interpret, second paragraph | "Both answers rest on the three conditions that need judgment. The schedule answer also needs ...; the dose answer needs ..., and the weights or the outcome model close to right. These are not the effects ... One simulated sample cannot show ..." | close to a checklist of what is not concluded, packed into prose; I'd keep two or three of these limits |

### Minor

| # | cell | quoted text | why |
| --- | --- | --- | --- |
| M1 | title | "about an eighth of the true 0.17 gap" | "true" comes before I've been told the data are simulated (that comes two paragraphs later). |
| M2 | data | "`ey[low]` ... `ey_ipsi[name]` ... `ate_ipsi[...]`" | `ate` and `ipsi` are expanded but `ey` isn't (expected Y?). |
| M3 | data-heading | "Current practice multiplies nothing, written as a factor of 1 on the low schedule." | Took me two reads. "Current practice is the odds change that multiplies every schedule's odds by 1" is clearer. |
| M4 | setup-heading | "Every fit sets its seeds ... Another version of `cleverly` can print slightly different numbers." | Sits under "The data" but is about reproducibility. |
| M5 | estimate output | "p-value <0.0001" | Never says the null is "no change", though I can infer it. |
| M6 | estimate-heading | "On your own data, refit with a flexible learner, such as gradient boosting with `CrossFitting(n_folds=5)`" | Good advice, but no code. The dose-estimate cell reuses `method` through `replace`, so it inherits `CrossFitting(enabled=False)`. If I swap in a flexible learner there as told ("Swap in your own learners"), nothing reminds me to turn cross-fitting on. |
| M7 | dose-identify-reading / dose-estimate Details | "the original dose can be recovered from the new one" vs "The fit never computes a patient's original dose from the raised one." | It's unclear why I must check a condition that the fit then doesn't use. |
| M8 | refutation-reading | "a ratio from 20 refits is noisy" | The number 20 appears nowhere in the code or the output. |
| M9 | failure-heading | "Why the two raises can't be added up" | They can be added. The point is that the sum underestimates the joint raise. "Why adding up the two raises falls short" would fit better. |
| M10 | sensitivity-heading | "lets it corrupt the recorded treatment" via `simulated_confounding` | The function name says confounding but the page uses it for recording errors. It takes a moment to see why. |
| M11 | method-evidence | "in sample and out of fold" | Jargon on a page that otherwise defines its terms. ("Out-of-fold" is defined in passing in the estimate comment.) |
| M12 | method-evidence | "because here the outcome model has the simulated data's form" | "Here" is ambiguous. For the schedule fit the outcome model was "deliberately too simple", so this has to mean the dose fit only. |
| M13 | interpret | "Whether a given nudge doubles the odds is a separate question." | This is the gap my manager will hit first: the page gives no hint how to turn a real nudge into an odds factor. It's correctly stated as a limit, but it leaves me with no next step. |
| M14 | dose-support output | "both ... moved 100.0% ... kept own dose 3.2%" | The columns add to more than 100% in this row. The reading explains it, but the column name "kept own dose" should say "kept at least one dose". |

Blocking count: 6.

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
The program's owner has two ideas. (a) Nudge the discharge team so each patient's odds of the high
contact schedule double, while the team still chooses. What does that do to the average day-30
transition score? (b) Add 0.5 navigator hours and 5 pharmacist minutes per patient, up to 7 hours
and 70 minutes. What does that do to the share of successful transitions? There's also a related
choice: plan the two raises together or one at a time. (title, plan, dose-heading, interpret)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
If the nudge doubles each patient's odds of the high schedule, the average transition score rises
by about 0.021 on a 0-to-1 scale (95% interval 0.019 to 0.023). Doubling the odds of medium and high
raises it by about 0.015. Adding half an hour of navigator time and five pharmacist minutes raises
successful transitions by about 7.5 percentage points (6.2 to 8.7), more than the two raises would
give separately. These answers hold only if the recorded characteristics capture everything that
drove the team's choices. (title, estimate-reading, dose-estimate-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
The team gives more contact and more service time to higher-risk patients, and those patients do
worse anyway. High-schedule patients average discharge risk 0.432 against -0.430 on low, and the
higher-risk third gets 4.47 navigator hours against 3.45 but succeeds 0.36 against 0.54. Raw
comparisons mix the effect of the schedule with who gets it (confounding), so they understate the
effect: about a third to a sixth for the odds changes, and one fifteenth for the dose raise. A
straight-line regression with the characteristics added still falls short (+0.0616 against
+0.0731) because it has no room for the two doses helping each other. (association-reading,
dose-association-reading, title)

**Q4. What must be true for the answer to be trusted, and which of those conditions can the data
not check?**
The data cannot check consistency (a schedule or dose means the same thing for every patient), no
interference (one patient's schedule doesn't change another's outcome), or no unmeasured confounding
(the three characteristics capture everything that drove both the team's choice and the outcome).
No bound is available here for how strong a missing confounder would have to be, so this rests on
knowing how the team chooses. Also needed: for the schedule answer, a treatment model flexible
enough for how the team chooses. For the dose answer, raised doses that similar patients sometimes
get (positivity, partly checked through the weights), and a classifier or outcome model close to
right. The raise rule must be fixed in advance and invertible on each piece, which I check by
reading the rule. (identify-reading, dose-identify-reading, sensitivity-reading, interpret,
estimate-heading, refutation-heading)

**Q5. Which lines would you change to run this on your own data?**
- data cell: replace `make_contact_schedules(...)` with `pd.read_csv(...)`, relabel `TILTS` and
  `SCHEDULES`, and delete the `truth` printing.
- association cell: remove the `true_average` line and the `truth` comparisons.
- protocol cell: write all ten `StudyProtocol` fields yourself.
- identify cell: change `covariates`, `outcome=` and `treatment=`.
- estimate cell: swap the learners and use `CrossFitting(n_folds=5)` for a flexible learner. Keep
  `q_bounds` at your outcome's range.
- dose-data cell: load the frame and set `DOSES` and `dose_covariates`.
- dose-protocol cell: rewrite its fields.
- dose-identify cell: change the `Shift` amounts, the caps and the dose columns.
- dose-estimate cell: swap the learners.
- failure-mode cell: drop the `true_added_up` line.
- sensitivity cell: choose plausible corruption sizes in the grids.

(data, association, protocol, identify, estimate, estimate-heading, dose-heading, dose-data,
dose-protocol, dose-identify, dose-estimate, failure-mode, sensitivity)

**Q6. What should you not conclude from this page?**
- That putting everyone on the high schedule, or giving doses beyond the observed range, would have
  these effects.
- That a particular real nudge doubles the odds. That is a separate question.
- That the intervals cover anything but sampling variation.
- That the refutation checks rule out a missing confounder.
- That the recording-error checks rank the two answers.
- That one simulated sample shows how the method does in general.
- That adding up single-dose effects gives the joint effect.

(interpret, refutation-heading, sensitivity-reading, failure-reading)

**Q7. Why does the page estimate the two raises together rather than estimating each raise and
adding the effects, and how far can you trust the extra part?**
In these data the two services help each other: more navigator time helps more when the patient also
gets more pharmacist time. Adding the single raises gives +0.0573, but both together give +0.0747.
The difference is about +0.0175 (95% interval 0.0135 to 0.0214), and the shortcut fell below the
joint interval on 394 of 400 repeated draws. On trust, the three plan estimates read `supported`, but
the difference reads `experimental` because no `cleverly` validation study covers a contrast built
from several estimates. The page's own 400-draw simulation found that interval contained the truth
on 379 draws (about 380 expected), with standard error 0.97 times the spread. So it held on data
shaped like this page's, with an outcome model of the simulated form. That's decent but
page-specific evidence, and the title's "no simulation study checks" confuses the issue.
(failure-mode, failure-reading, failure-mode Details, method-evidence, title)

## 3. Structure from the headings

From the headings alone: At a glance → The question → The data → Why a simple comparison misleads →
Set up the analysis → What must be true for a causal answer → Estimate the effect of each odds
change → Check the weights and the models → The second question: more navigator and pharmacist time
(Why a simple regression misleads / Record the dose question / What the dose answer rests on /
Estimate the effects of the raises / Check the weights / Why the two raises can't be added up) → Try
to break both results → What if the records are wrong? → What we can and can't conclude → Go deeper
(How we know the method works) → Where to go next. The order (question, data, naive comparison,
assumptions, estimate, checks, then a second question in the same pattern, robustness, conclusion)
reads clearly.

Headings that didn't predict their content:
- "The data": its text is about seeds and version reproducibility, and the data description comes
  in the next cell.
- "Set up the analysis": this turns out to be an optional study description that "does not change
  the estimate". The actual setup (design, covariates, odds changes) happens under "What must be
  true for a causal answer".
- "What must be true for a causal answer": it also holds the study and intervention construction,
  not just the conditions.
- "Check the weights and the models": the model check is only AUC, read for overlap rather than for
  model correctness.
- "Why the two raises can't be added up": they can be added. The section shows the sum falls short.

"At a glance" did give me both answers with intervals before any code. It also gave the direction of
the confounding and the key unverifiable condition, and noted the data are simulated. What it left
out was the size of the interaction extra, and its line on simulation checks conflicts with the
failure-mode Details (B1, B2).
