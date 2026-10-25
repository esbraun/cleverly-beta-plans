# Persona review 3: randomized-pilot

Reader: a data scientist with five years of Python, pandas and scikit-learn experience. Knows regression, cross-validation, intervals and p-values. Has never studied causal inference or used cleverly. Has observational data and a manager meeting tomorrow.

A note before the flags: my own data are observational, and this page is about a randomized pilot. "At a glance" says so at once and points me to the [one treatment, one outcome] example, so I lost no time finding out the page is not my case. I read it anyway to learn the workflow.

## 1. Flags

| cell | quoted text | class | why |
| --- | --- | --- | --- |
| protocol-heading / protocol | "The description does not change the estimate. It records what the estimate means ... and every result stores an ID that ties it to this description." | blocking | If the protocol does not change the number, I can't tell whether I must build one for my own data or can skip it. The comment lists ten fields but does not say whether they are free text (the output suggests they are), which ones are required, or what happens if I leave the protocol out. For my data there is no `navigation_protocol()` to copy, so this is the step I'd most likely get stuck on. |
| protocol | `program.intercurrent_event_handling[1]` and `*program.assumption_rationale[1:]` | minor | Indexing into tuples I can't see. I had to match it against the output to learn that `[1]` is "Analyze the offer regardless of completed contacts". |
| identify | `effect.summary().splitlines()[:38]` | minor | Why cut the summary at 38 lines? Now I wonder what the rest says and whether I need it. |
| identify: output / identify-reading | "overlap ... partly" | minor | The reading says each condition is "marked by whether the data can check it", then explains "no" but never "partly". I can guess (the chances can be inspected, but not every group), but the page doesn't say. |
| identify-heading | "keyed by the treatment's value" | minor | I needed a second look to see this means the dict keys 0 and 1 are the treatment levels. |
| estimate-reading | "The recorded chances do not always give the least variable estimate: with a wrong outcome model, a correctly specified fitted treatment model (unlike the one in the next section) can vary less, though its printed interval does not show the gain." | blocking | One sentence with three twists. I take it to mean that a correct fitted model could be more precise, but its reported interval would be too wide, so I would never see the gain. The page doesn't say what I should do about it: keep using the recorded chances anyway? It's a conclusion with no plain bottom line. |
| estimate-reading Details | "consistent for any limit of the outcome model", "beyond its leading term" | minor | Terms of art I don't know ("consistent" in the estimator sense, "limit" of a model). Fine inside a Details block, but I skipped the paragraph. |
| estimate-reading Details | "on 186 of them (a 95% interval should contain it on about 190)" | minor | It doesn't say whether 186 against 190 is within normal noise or a small shortfall. I'm left to decide whether that's good. |
| estimate-reading Details, failure-reading Details | `reviews/notebook-review/probes/randomized-pilot/sweep.py` | minor | An internal path I can't open from the docs, so the evidence is a pointer I can't follow. |
| failure-reading Details | "its mean standard error is 1.27 times the standard deviation of its estimates" | minor | It doesn't say what 1.27 means (the reported intervals are too wide). The 0.98 earlier has the same gap. |
| failure-mode | `with thread_limit():` "One CPU thread for this plain scikit-learn fit, as cleverly uses for its own." | minor | I can't tell why this matters for a teaching example, or whether I need it in my code. It distracts from the comparison. |
| assessment-heading | "`cleverly` caps fitted chances away from 0 and 1 (the weight cap) ... asks for a wider cap (`g_bounds=`)" | minor | The cap's default values aren't given, and `g_bounds` is a name with no plain meaning (why "g"?). |
| assessment | `assessment.report("nuisance_models")` | minor | "nuisance" shows up in the code two cells before the reading explains it ("`cleverly` calls the outcome and treatment models nuisance models"). |
| assessment-reading | "Nothing needs attention." | minor | Good for this run, but there's no hint of what to do if `attention` were not empty on my data. |
| refutation-reading | "the 70% refits spread a little less than the standard error predicts (a ratio of 0.80, where 1 is a perfect match) ... so you judge the numbers." | blocking | The page tells me to judge the numbers but gives me no yardstick. Is 0.80 fine? Would 0.5 be bad? It also calls the result one that "survives all three checks" and then says no pass/fail exists. I can't tell my manager the checks passed if the page won't say what passing looks like. |
| refutation: output | "expectation: scatter ~ 0.01358" | minor | Why 0.0136 when the standard error is 0.021? I assume a 70% subsample is scaled somehow, but it isn't explained. |
| method-evidence | "DR-TMLE (doubly robust TMLE)" | minor | "Doubly robust" is used without a meaning. The failure-reading's "either the outcome model or the treatment model is right" is the idea, but the term is never tied to it. It sits in "Go deeper", so I don't need it. |
| comparison | "the outcome residual on the chance, the offer on the predicted success, and the weighting error on the predicted success" | minor | I couldn't follow what these three regressions do. Opaque, but it's an advanced section. |
| comparison-reading | "in every situation an analyst can name in advance, TMLE's interval is valid or too wide whenever DR-TMLE's is valid" | minor | Hedged and hard to parse. The plain point, "with recorded chances, use TMLE", comes first and is enough. |
| step-bound-heading / step-bound | "line search", "stopping rule", "remaining error", "capped walk", `tmle3` | minor | Unfamiliar words in a section I would skip. The purpose (matching a `tmle3` analysis) is stated, which helps. |
| association / identify | `covariates = [...]` is defined in the "Why a simple comparison misleads" cell with no "change this" comment | minor | The identify comment says to change "the `covariates` list", but the list lives two sections earlier. Someone adapting cell by cell could miss it. |
| association-reading | "The second table shows why." | tell | Narration of the page. |
| estimate-reading | "The answer is in the bottom table: 0.152, with a standard error of 0.021 and a 95% interval of 0.112 to 0.193, which contains the true 0.142." | tell | Narration plus output restated. The code already prints these numbers twice (the summary table and the extra `print` lines), and the reading prints them a third time. |
| failure-reading | "the estimate falls to 0.095, an error of -0.047, while the recorded chances give 0.152. In this sample the fitted-chance interval, 0.043 to 0.147, ..." | tell | Output restated almost number by number. The 61-of-200 against 186 is the number that carries the point. |
| identify-reading | "The summary lists four conditions, each marked by whether the data can check it." | tell | Narration of the output. |
| comparison-heading | "The last column says whether a simulation study covers each setup" | tell | Narration. |
| estimate-heading, estimate-reading, Details, failure-reading, assessment-reading, interpret | "with recorded chances it does not need to be right" / "the outcome model need not be good" / "its interval holds even though the outcome model is too simple" | tell | The same point is repeated about six times (repeated caveat). "A better outcome model would narrow the interval" also appears twice. |
| title / interpret | "## At a glance", "## What we can and can't conclude" | tell (tentative) | These look like fixed template headings, but I only have this one page, so I can't confirm they repeat. |
| title | "the answer leans on the pilot having used the recorded chances" | minor | "Used" made me pause. "Followed the draw" (the wording in interpret) is clearer. |

## 2. Quiz answers

**Q1. What decision or question does this analysis answer?**
Whether the health plan should offer the navigation program to every eligible patient: how much would the share of successful 30-day transitions (score at least 0.7 of the maximum) change if everyone got the offer, compared with no one? That difference is the average treatment effect. (title, plan)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to every eligible patient would raise successful 30-day transitions by about 15 percentage points, and we're 95% confident the true gain is between 11 and 19 points. This applies to adults going home from participating hospitals. The range covers only sampling noise, and it assumes the pilot really followed its random draw. (title, estimate: output, estimate-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
The pilot gave high-risk patients an 80% chance of the offer and others 20%. High-risk patients succeed less often (0.422 against 0.588), so the offered group is mostly high-risk patients. The raw difference (-0.006) mixes the offer's effect with that baseline gap and hides a true effect of +0.142. A random draw doesn't fix this when the chances differ between groups. (title, association, association: output, association-reading)

**Q4. What must be true for the answer to be trusted, and which can the data not check?**
- Well-defined treatment: an offer always means the same plan and calls. The data can't check this. (identify: output, identify-reading)
- No interference: one patient's offer doesn't change another's success. The data can't check this. (identify: output, identify-reading, interpret)
- No hidden confounding: holds by design if staff actually followed the recorded draw. The data can't check it, and if staff overrode the draw, the answer fails. (title, identify: output, identify-reading, interpret)
- Overlap: every kind of patient had a real chance of either option. The data can partly check it, and it holds by design since the chances are 0.2 or 0.8. (identify: output, identify-reading, assessment)
- Discharges are independent. Shared navigator teams would need a grouped analysis. (interpret)
- The outcome model is simple, like this logistic regression, or is fitted out of fold. A flexible model fitted in sample can overfit and make the interval too narrow. (estimate-reading)

**Q5. Which lines would you change to run this on your own data?**
- In data, replace `make_randomized_pilot(...)` with loading my frame, and drop every line that uses `truth` (data comment).
- The `covariates` list in the association cell.
- In protocol, build my own `cleverly.StudyProtocol(...)` with the ten fields, in place of `navigation_protocol()` and `replace` (protocol comment).
- In identify, the `outcome` and `treatment` names, `adjustment`, and the `treatment_probabilities` columns (identify comment).
- In estimate, the `outcome_learner`. A flexible learner needs `cross_fitting=CrossFitting(n_folds=5)` (estimate comment).
- Since my data have no recorded chances, I'd drop `treatment_probabilities`, add a `treatment_learner`, and use flexible models for both, which the page says the other example shows. (failure-mode, failure-reading, title)

**Q6. What should you not conclude from this page?**
- That this is the effect of completing the calls. It is the effect of the offer. (interpret, protocol-reading)
- That the effect carries over to other hospitals. (interpret)
- That the method performs well in general. This is one simulated sample. (interpret)
- That anything is known about unmeasured-confounder strength. The page doesn't run that check. (interpret)
- That the interval covers anything beyond sampling variation. (interpret)

**Q7. What do recorded chances buy, compared with fitting a model of who got the offer, and do they always give the narrowest interval?**
The recorded chances make the model of who got the offer correct by construction, so nobody has to estimate anyone's chance. The interval then stays valid in large samples even when the outcome model is too simple. Here, a logistic model fitted to who got the offer smoothed the 20%-to-80% jump and pulled the estimate down to 0.095. Over 200 simulated draws its interval contained the truth only 61 times, against 186 for the recorded chances. The recorded chances don't always give the narrowest interval. When the outcome model is wrong, a correctly specified fitted model of the offer can give an estimate that varies less, but its reported standard error is too large, so its printed interval doesn't show the gain. A better outcome model also narrows the interval. (estimate-heading, estimate-reading and its Details, failure-mode: output, failure-reading, interpret, assessment-reading)

## 3. Structure from the headings

From the headings alone: an "At a glance" answer, then the question, the data, why a naive comparison fails, setup, estimation, a what-if about fitting the chances, fit checks, attempts to break the result, conclusions and limits, then optional "Go deeper" material (evidence, two alternative estimators, a smaller correction step), and links onward. The order is the order I'd want.

Headings that did not predict their content:
- **"Set up the analysis"** holds both the study description and the identify step, which lists the conditions the answer rests on. That condition table is one of the most important outputs on the page, and I wouldn't look for it under "setup". The identify step has no heading of its own.
- **"A smaller correction step"** doesn't hint that its only use is matching a `tmle3` analysis. A reader can't tell from the heading whether it matters to them.
- **"Go deeper"** is vague, but it's a common convention, and its subheadings make up for it.
- The other headings predicted their content well. "What if you fit the chances instead of using the recorded ones?" and "Try to break the result" were especially clear.

**Did "At a glance" give the answer before any code?** Yes. It gives the estimate (0.152, about 15 points, 95% CI 0.112 to 0.193), why the simple comparison misleads (-0.006), the main caveat (staff must have followed the draw), and where to go if you have no recorded chances. That redirect was the most useful line on the page for my observational-data task.
