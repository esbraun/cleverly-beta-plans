# Persona review U: model-based-over-time

Persona: a data scientist with five years of Python, pandas and scikit-learn, comfortable with
regression, cross-validation, intervals and p-values, new to causal inference and to `cleverly`,
who has to explain to a manager tomorrow whether a program worked.

I read only the rendered page (`model-based-over-time.reader.md`) and the tells table.

## 1. Flags

### Blocking

| cell | quoted text | why it blocks |
| --- | --- | --- |
| identify-reading | "For the plan means alone, TMLE (in the weekly outcomes example) needs only all its offer models or all its score models right, and no form for the effects." | This is the only reason the page gives for choosing its two methods over TMLE, and I can't follow it. TMLE isn't defined here; "LTMLE" gets a definition later, in compare-reading. "No form for the effects" has no plain meaning either. I can't tell my manager why we used the g-formula and not TMLE. |
| gformula-heading (second paragraph) | "For fixed plans like these the simulation reads no offer model (note [2]'s "natural-treatment model"); only the overlap check does." | This points to a note in an output I haven't seen yet. "Natural-treatment model" is never defined. Note [2] then says the interval holds only if the natural-treatment model the simulation reads is right, which seems to contradict "reads no offer model". I can't tell whether the offer model matters for the answer. |
| gformula-plans, failure-mode, snmm, compare, assessment | "support: ['supported']", "support: experimental", `assessment.report("support")` | Here "support" means the validation status of the method: supported, experimental, descriptive. But `assessment.report("support")` prints the overlap table, which is also about "support" in another sense. failure-reading tells me the label is not a model check. It never says plainly what the `support` field is or how it differs from overlap. I'd mix the two up in front of my manager. |
| protocol (output) / protocol-reading | "The protocol scores death before day 30 as 0 (composite strategy); Analyze each navigation offer regardless of completed contacts" | The reading explains the death rule but skips the "regardless of completed contacts" line. That line decides what the number means: the effect of *offering* navigation, whether or not the patient took up the contacts. "Composite strategy" is also left undefined. I'd need that sentence to word the answer correctly. |

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| data, gformula-plans, failure-mode, failure-reading | "Real data have no `truth`, so drop every line that uses it." / "against_truth needs the true values, so on your own data read result.summary() instead." / "This check needs the true values, so it runs only on simulated data." / "On real data no truth is printed" | repeated defensive caveats (the same warning four times) |
| gformula (note [1]), compare-reading, refute-reading | "No validation study covers the bands…", "no simulation study covers it for this kind of fit", "no simulation study backs a pass or fail" | repeated caveats: the same "no simulation study" explanation three times, for three labels |
| the four Details blocks | "In the page's simulation, …" / "Details: … over 400 draws" | the same template repeated: four collapsed blocks with the same opener and shape |
| gformula-reading | "The two rows are the plan means. The p-values test a mean score of zero, which nobody asks, so ignore them here. "Followed in data" counts the patients whose actual offers matched each plan. The simultaneous bands are not needed…" | runs of one-idea sentences (four separate instructions in a row) |
| plan, gformula, failure | "the record before it", "record columns", "the whole record" | abstract vocabulary: "record" stands in for "the columns measured before this decision" and is never defined |
| failure-reading | "because the label describes the kind of fit, not whether your models match your data" | "X, not Y". This one earns its place; I note it only because the page has several others ("this comparison is not a bound", "a large one does not prove them right") |

### Minor

| cell | quoted text | issue |
| --- | --- | --- |
| title / At a glance | "With models of the symptom flags that are too simple, the g-formula reports 12.32 points and misses the true 11.22" | In the summary I don't yet know why a second, deliberately wrong fit exists. One clause saying "to show what a wrong model looks like" would help. |
| plan | "Both methods below adjust each offer for the flags recorded before it and keep the early offers' effect through the later flags." | It promises a "how" that only arrives two sections later. That's fine, but I read it twice. |
| plan | very long source line (line 56 of the render) | a formatting slip, invisible in the rendered page |
| protocol-reading | "the rationale gives the reason to believe three of the conditions the next section lists, and the fourth, overlap, is probed from the data" | This refers forward to conditions I haven't seen yet. |
| identify (output) | Methods table: tmle, sdr, ipsi, gcomp, ipw, parametric_gformula; "5 other methods cannot estimate this question" | Six names and no hint about which to pick. The reading names two, which is enough. SDR and IPSI are pure noise to me. |
| identify (output) | "Answered by: adjusting for history" | "history" is used here and nowhere else |
| gformula (output) | "Out-of-fold predictions: no" | The blip model uses folds and the g-formula doesn't, and the page never says why or whether it matters. |
| gformula-reading | "The\nsimultaneous bands" | a stray line break in the source |
| snmm-heading | "Its own conditions are that the models of who is offered are right, and that the blips are linear" | It also fits score models, and I can't tell what role they play or whether they need to be right. |
| snmm (code) | `f"blip[{column}:1.0:{feature}]"` and the loop that "assumes one 0-or-1 feature" | String-built names I'd surely get wrong on my data. The comment warns me, but I'd want an accessor. |
| snmm-reading | "ordinary sampling variation for one interval among several (Details)" | The Details block gives coverage rates across the draws, which supports this, but I had to connect them myself. |
| compare-reading | "No exact test of such a gap exists, but on these data the page's 400 draws separate the two cases cleanly" | The usable rule (warn when the gap is more than half the interval width) is given, but it is buried in the middle of a long paragraph. |
| compare-reading | the second paragraph, about LTMLE and `q_bounds` | Too much machinery ("works on a 0-to-1 scale and, fitted in folds, cannot take that scale…") for a reader who only needs "give it the score's range". |
| assessment (output) | "Result: no pass or fail", columns "max weight", "capped", "assigned" | Only "eff. rows" gets a reading. Fine for the decision, but the other columns are unexplained. |
| refute (output) | subset `refuted_mean` 10.644 against 10.824; "paired shift in standard errors = -0.003" | Not read. I assume they're fine, but the page doesn't say so for these numbers. |
| sensitivity-reading | "a cause whose omission moved the gain a third as far as the smallest move here could put the estimate outside it" | Correct (6.26 / 3 is about 2 SE), but I had to do the arithmetic to believe it. |
| interpret | "simple symptom models moved it by 1.66 points" | At a glance compares 1.50 (to the blip model), and this compares 1.66 (12.32 minus 10.66). Two different gap numbers for the same story made me stop and check. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
What the average day-30 recovery score would be if every patient were offered navigation at all
three decisions (discharge, day 10, day 20) compared with no offers, and how much each single
offer adds. The program lead asks for it. (cells title, plan)

**Q2. The answer, in manager words.**
Offering navigation at all three points would raise the average day-30 recovery score by about
10.7 points on a 0-to-100 scale, from about 49 to 60. The plausible range is 9.5 to 11.8 points.
About half of the gain comes from the discharge offer, mostly for patients who live alone (about
13 points for them, about 2 for others). This holds only if the recorded columns capture
everything that drove both the offers and the score. (cells title, gformula-plans,
snmm-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
Navigators offered more often to patients who live alone, patients with high discharge risk, and
patients with symptoms. Those patients would score lower under any plan. So the raw difference is
-1.83, while the true gain is +11.22. A naive fix fails too: adjusting for the symptom flags in one
regression would remove the part of the discharge offer's effect that works by preventing
symptoms. (cells association, association-reading, plan)

**Q4. What must be true, and which conditions can't the data check?**
Four conditions: (1) an offer means the same contact for every patient; (2) one patient's offers
don't change another's score; (3) at each decision, nothing unrecorded drives both the offer and
the score; (4) overlap, meaning patients with every history the plans produce had a real chance of
the plan's offer. The data can't check (1) to (3); (4) is only probed. On top of that, each
method's models must be right: the g-formula's symptom and score models, and the blip model's
offer models with effects that are linear in the named columns. (cells identify,
identify-reading, gformula-heading, snmm-heading, interpret)

**Q5. Which lines would I change for my own data?**
- The `make_recovery_score` line, replaced by loading my wide table, plus the `OFFERS` list (cell data).
- The protocol fields (cell protocol).
- The column names in `LongitudinalTreatment` and the `plans` dict (cell identify).
- The `FEATURES` dict and the column arguments of `snmm` (cell snmm).
- `q_bounds` set to my score's range (cell compare).
- The `reduced` dict in the sensitivity cell.

I'd drop every line that uses `truth` (`against_truth`, the failure-mode cell, the truth
columns). Also, possibly, the learners: the page tells me to allow products in the symptom models
(cell gformula-heading).

**Q6. What should I not conclude?**
- Anything about real patients. The data are simulated, and one sample says nothing about how the methods perform in general (cells data, interpret).
- That a plan targeting only patients who live alone would work. No such plan was estimated (cell interpret).
- That a `supported` label means my models are right (cell failure-reading).
- That agreement between the methods or the refutation checks rules out a hidden confounder (cells compare-reading, refutation-heading).
- That the p-values in the g-formula summary mean anything here (cell gformula-reading).
- That the interval covers model error. It covers sampling and simulation noise only (cell interpret).

**Q7. With only the simple-model g-formula and the blip model, and no truth, what would have warned me, and what can't agreement catch?**
The warning is the gap between their gains. The simple-model g-formula gives 12.32 and the blip
model 10.82, a gap of 1.50. That is more than half the width of the g-formula's interval, the size
the page says to treat as a warning (cells compare, compare-reading). The page's 400 draws show
that this rule separates good from bad g-formula fits on these data (compare Details). The
`supported` label would *not* have warned me (failure-reading). The `check_model()` comparison of
the blip model with LTMLE (10.80 against 10.41, p = 0.29) would have suggested the blip model is
not the one that's off (cell compare). Agreement can't catch an unrecorded cause of both the
offers and the score: both methods adjust for the same recorded columns, so both would be biased
the same way. The refutation checks can't detect it either (cells compare-reading,
refutation-heading, sensitivity-reading).

## 3. Structure from the headings

From the headings alone: the question, then loading tools and data, then why the naive comparison
fails. Next come writing down the design and declaring columns and conditions. Then the main
estimate (simulate forward), a deliberately broken version of it, and per-offer effects. Last, a
comparison of methods, overlap and robustness checks, the missing-confounder question,
conclusions, evidence, and next steps. That's a sensible order for my task.

Headings that didn't fully predict their content:
- **"Columns, plans, and what must hold"** also holds the method choice: why the g-formula and
  the blip model and not TMLE. I wouldn't look there for that.
- **"Compare the two methods"** also introduces a third method, LTMLE, through `check_model()`.
- **"Try to break the result"** is fine once read, but from the heading I expected stress tests of
  the g-formula answer. The checks run on the blip model.
- **"Load the tools"** also carries the note on reproducibility and version drift. That's minor.

Did "At a glance" give the answer before any code? Yes. It gives the gain with its interval
(10.66, 9.51 to 11.82), the plan means, the per-offer pattern, the key causal condition, and the
truth comparison, all before the first code cell. Its third paragraph, about the too-simple
symptom models, is the only part I couldn't read on first pass without the rest of the page.
