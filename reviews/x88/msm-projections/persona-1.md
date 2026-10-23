# Reader review: msm-projections.ipynb (persona: a data scientist who is new to causal inference)

## 1. Flags

### Blocking

| # | cell | quoted text | location | why |
|---|---|---|---|---|
| B1 | data (code comment) | "Real data have no `truth`: drop `population` and every line that uses it." | code | `population` is used in association, estimate-arms, failure-mode, msm-step-coding, share-weight and generated (`arm_effects`). If I drop "every line that uses it", half the notebook breaks, and nothing says which of those cells are optional on real data. |
| B2 | failure-mode (code) + failure-reading | `misfit_weights = (design @ np.linalg.pinv(design))[1] - np.eye(3)[1]` and "On your own data, the same contrast checks whether a line is an adequate summary." | code / prose | The page tells me to rerun this check on my data, but the code hard-codes index `[1]` (medium) and `np.eye(3)`. There is no hint how to change it for a different number of arms or a different arm. The `gradient=` argument of `contrast` is never explained. The comment "skip `in_population`" conflicts with `projection` being used again in share-weight. |
| B3 | estimate-arms-heading | "`CrossFitting(enabled=False)` … Out-of-fold predictions protect flexible models from overfitting, but `cleverly` needs a known score range to use them here" | prose | The page tells me to use flexible models on real data, then says cross-fitting needs "a known score range". It never says what that means or how to supply one. So I can't tell what to set for my own fit. The trend output also prints "outcome scaled from [-6.044, 7.723] to [0, 1]", which looks like a range it worked out by itself, and that adds to the confusion. |
| B4 | estimate-arms-heading | "The cell also fits each schedule's difference from `low` (`ATE(reference="low")`)." | prose | The purpose of this step is unclear. `ATE` is never spelled out, and the reason for fitting it only shows up two sections later (sensitivity, saturated). |
| B5 | trend (output) | "Nearest row: T18 (point-msm), differing on treatment" | output | Library jargon with no plain meaning. The reading explains "experimental" but not T18 or "nearest row". |
| B6 | trend (output) | "fluctuation: logistic (iterative)", "influence correction", "neither phi nor h depends on the observed-data law", "weighted Gram matrix is invertible" | output | The reading points me to the bottom table and paraphrases two conditions. It doesn't tell me which header lines I can ignore. `fluctuation` and `phi`/`h` stay unexplained. |
| B7 | trend-heading / trend (code) | "`design_kind="known"` says those inputs are fixed numbers, not taken from the data" vs `"""One row per patient: …"""` and `len(data)` | prose / code | The function takes `data` and returns one row per patient, yet the text says the inputs aren't taken from the data. Why per patient if the line is through three schedule averages? `terms=` isn't explained either. |
| B8 | generated-reading | (no comment on) "simulated_outcome … bias -0.319 in (-0.76, 0.12), band (-0.2, 0.2)" | output | The one point estimate outside the band gets no reading. "Each interval is also wider than the band, so the point values say little" doesn't tell me whether -0.319 is a problem. |
| B9 | surface-heading / surface-reading | "The treatment strength swaps the schedules `high` and `low` …" then "that movement comes from mislabeling who got which schedule rather than from confounding" | prose | A section called "Simulate a hidden confounder" ends by saying its main movement isn't confounding. So what was the step for, and what should I take from it? The only conclusion given is to report the earlier bound instead. |
| B10 | assessment-reading | "a simulation for this page (`truth.py`) finds …" and "report the capping curve with the estimate" | prose | What and where is `truth.py`? "Capping curve" isn't the name of anything printed (the output says "the slope under each cap"). |
| B11 | interpret / at-glance | "rises by about 0.27 score units per assigned contact" | prose | A manager will ask what a score unit is. The page only says "simulated units with no fixed range", so the answer can't be put in terms of size. That's acceptable for a simulation, but the page never says how to express the size with a real outcome. |
| B12 | share-weight (output) | "standard error of the Step 7 slope: 0.0086" | output (code string) | There is no "Step 7" on the page. This is a stale label. |
| B13 | protocol (output) | "causal study protocol: schema 1; ec77f97f713c2306"; "interference unit"; "intercurrent-event handling" | output | The fingerprint and "schema 1" aren't explained, and the field names are library and trial vocabulary. Separately, the protocol step's purpose is weak: "It does not change the estimate but records what it means". Why should I bother on a deadline? |

### Tell

| # | cell | quoted text | location | tells-table row |
|---|---|---|---|---|
| T1 | trend-reading | "This full summary appears once on the page, and the answer is its bottom table." | prose | narration of the page |
| T2 | data-reading | "so no straight line passes through all three, which the page uses on purpose." | prose | narration of the page |
| T3 | data-heading, association-heading, failure-heading, msm-step-coding-heading, share-weight-heading, saturated-heading | "The code compares…", "The code fits a second line … and prints both slopes", "The code fits it and pairs…" | prose | narration, and the same template repeated across sections |
| T4 | failure-heading | "A trend line is a summary, not a fitted curve" | heading | "X, not Y" habit |
| T5 | several cells | "not taken from the data" (trend-heading); "and not as the effect of one more contact" (failure-reading); "it is not a test of two fitted slopes", "contains its own true value and not the equal-weight one" (share-weight-reading); "rather than from confounding" (surface-reading); "applies to the differences from `low` and not to the slope" (sensitivity Details); "The surface is not a bound" (surface Details) | prose | "X, not Y" habit (about 8 instances) |
| T6 | trend-reading | "is 0.26875 score units per contact (95% interval 0.25191 to 0.2856)"; "94% of the time (0.9405)" | prose | output restated digit by digit |
| T7 | refute-reading | "average a slope of -0.0003, the 70% refits spread by 0.0063 against 0.0056 predicted, and the noise moves the slope by -0.0013 standard errors" | prose | output restated |
| T8 | generated-reading, surface-reading | "-0.0004 … 0.2631 and 0.2654 … 0.2657"; "-0.0124, or -1.44 … -0.1696 (-19.74 standard errors)" | prose | output restated |
| T9 | trend-reading, refute-reading, sensitivity-reading, method-evidence | "no simulation study covers this setup" / "none covers this one" / "no simulation study checks the slope's limits" / "No study checks a trend across three treatment levels" | prose | repeated defensive caveats (said four times) |
| T10 | trend-reading, interpret | "94%" coverage stated twice; "The page shows one simulated sample." | prose | repeated caveat |
| T11 | most readings | heavy backticks on labels such as `medium`, `high`, `low` in nearly every sentence | prose | backticks on every token (mild) |

### Minor

| # | cell | quoted text | location | issue |
|---|---|---|---|---|
| M1 | setup-heading | "Every fit sets its learners and seeds" | prose | "learners" isn't defined. It means the sklearn models, but the page doesn't say so here. |
| M2 | plan (diagram) | "cadence" | prose | Used as a node before the page says it's the schedule column. |
| M3 | association-reading | "In these data a higher risk raises the score and an older age lowers it" | prose | Stated without anything on the page showing it. |
| M4 | identify (output) | "identified by explicit-adjustment: E_W[E(…)]", "almost surely", "Y^a is independent of A given W" | output | The reading covers most of it, but "explicit-adjustment" and the notation are left as they are. |
| M5 | estimate-arms (output) | "protocol fingerprint on the fit:" | code/output | Why is this printed? |
| M6 | estimate-arms-heading | "a correction step uses the treatment model to remove the bias the outcome model leaves" | prose | Which bias? It's acceptable at skim level but vague. |
| M7 | trend (output) | "p_value <1e-4" | output | The null hypothesis (slope = 0?) isn't stated. |
| M8 | failure-mode (code) | `contrast_slope = (...) / 14` | code | Computed and never used or printed. |
| M9 | failure Details | "joint influence curve" | prose (Details) | Not defined. |
| M10 | refute (output) | "scatter ratio rho = 1.1242", "scatter ~ 0.005627" | output | `rho` isn't named in the reading. |
| M11 | refute Details | "identity link", "negative-control outcome" | prose (Details) | Not defined. |
| M12 | sensitivity-heading | "the share of the variation in the patients' weights that only it adds (`cf_d`, the weight side)" | prose | Hard to picture. Which weights? |
| M13 | sensitivity (output) | "score-side strength, cf_y 1.000" for discharge_risk | output | The cap at 1 is explained only inside the collapsed Details, so in the main text it looks odd. |
| M14 | sensitivity-reading | "Among the differences from `low`, `medium` is weaker (0.204)." | prose | Why should I care about the differences from `low` here? |
| M15 | sensitivity Details | "Riesz representer", "second moment", "E[1/g]", "probe `truth.py`", "E-value" | prose (Details) | Jargon. It's inside Details, but "probe" is library vocabulary and "E-value" is never introduced. |
| M16 | msm-step-coding / share-weight (output) | "population slope" | output | Here "population" means the true value, which clashes with "target population" in the protocol. |
| M17 | saturated-reading | "It cannot test the parts of a fit that vanish when the line fits exactly, such as the weight" | prose | Opaque. |
| M18 | generated (code/output) | `test.rung`, "level L1" | code/output | "rung" is library vocabulary. The reading explains L1 only by what it does. |
| M19 | surface (output) | "unpenalized multinomial class-prediction change fraction", "signed standardized marginal coefficient" | output | Printed, and then the reading says not to use them. |
| M20 | method-evidence | "against an independent R implementation" | prose | Which implementation? |
| M21 | protocol-reading | "a real analysis would then treat a death like a patient lost to follow-up" | prose | It doesn't say what that means I should do. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
The program board wants one number: how much the average 30-day transition score would rise per assigned navigation contact if everyone got each of the three schedules (1, 2 or 6 contacts). Cells: title (At a glance), plan.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
After adjusting for the recorded patient traits, the score rises by about 0.27 units per assigned contact, with a 95% interval of 0.252 to 0.286. The line fits poorly, though. The second contact adds much more than the later ones, so report the three schedule averages beside the trend: about 0, 0.64 and 1.46. The answer is causal only if no unrecorded factor drove both the schedule and the score, and a hidden factor as strong as discharge risk or age could wipe the trend out. Cells: title, interpret, failure-reading, sensitivity-reading. I couldn't say what a "unit" means in real terms (B11).

**Q3. Why is the simple comparison wrong here?**
Staff chose schedules based on discharge risk and age, which also affect the score. Patients on `medium` had higher risk and were younger, and both of those push the score up. So the raw averages put `medium` (1.324) above `high` (0.808), while the true averages reverse that order (0.60 against 1.44). Cells: association-heading, association, association-reading.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
Four conditions must hold:
- **Consistency:** a schedule means the same contacts for everyone.
- **No interference:** one patient's schedule doesn't change another patient's score.
- **No unmeasured confounding:** nothing unrecorded drives both the schedule and the score.
- **Positivity, or overlap:** every kind of patient had a real chance of each schedule.

The data can't check the first three. The data can partly check overlap, and here it was flagged (1.2% of patients at the weight cap), though the slope didn't move across caps. The interval also needs both models to be reasonably accurate in large samples, and the line's inputs and weights must be fixed in advance. Cells: identify-reading, estimate-arms-reading, trend-reading, assessment-reading, interpret, plan.

**Q5. Which lines would you change to run this on your own data?**
- **data:** load the frame and rename the columns. Replace `ARMS` and `CONTACTS_30D` and drop `truth`.
- **protocol:** write all ten `StudyProtocol` fields.
- **identify:** set `outcome`, `treatment` and `adjustment`.
- **estimate-arms:** swap in flexible learners. The page doesn't say what to do with `CrossFitting` (B3).
- **trend:** the contact numbers in `contacts_design`.
- **sensitivity:** the benchmark covariate list.
- **generated:** `arm_effects`.

The page doesn't say which downstream cells need `population` and must be dropped or rewritten (B1). The failure-mode contrast is hard-coded for three arms (B2). Cells: data, protocol, identify, estimate-arms, trend, sensitivity, generated.

**Q6. What should you not conclude from this page?**
- Don't read 0.27 as the gain from one more contact (failure-reading, interpret).
- The line says nothing beyond six contacts (failure-reading, interpret).
- Passing the placebo, subset and noise checks doesn't rule out a missing confounder (refute-heading).
- Don't treat the result as validated: it is marked `experimental` and no study backs this setup (trend-reading, method-evidence).
- The shift in the true slope from share weighting isn't a test of two fitted slopes (share-weight-reading).
- The hidden-confounder stress surface isn't a bound, so don't report it (surface-reading, surface Details).

**Q7. What does the 0.27 trend summarize, and why not report it as the gain from one more contact?**
It is the least-squares straight line through the three schedule averages, with contacts coded 1, 2 and 6 and each schedule weighted equally. Cells: plan, trend-heading, failure Details.

The true gain per contact falls from 0.60 (low to medium) to 0.21 (medium to high), so no line fits all three. The line misses `medium` by about -0.21, and that interval excludes zero (data, data-reading, failure-mode, failure-reading). The slope also depends on how the schedules are coded: 0.73 per step under 0/1/2 coding (msm-step-coding-reading). It depends on the weights too (share-weight-reading). So it summarizes the three averages and doesn't measure a per-contact effect.

## 3. Structure from the headings

The headings in order:
- Title
- At a glance
- The question
- The data
- Why a simple comparison misleads
- Set up the analysis (covers the protocol, and then identify, which has no heading of its own and starts with "Next, …")
- Estimate each schedule's average score
- Fit the trend line
- A trend line is a summary, not a fitted curve
- Check the fit
- Try to break the result
- What if a confounder is missing?
- What the analysis tells the board
- Go deeper
  - How we know the method works
  - Code the schedules to match the board's question
  - The weights are part of the question
  - A check with a model that cannot miss
  - Test the method on a score with a known slope
  - Simulate a hidden confounder
- Where to go next

From the headings alone, I'd describe the page as: question, data, why naive fails, setup, estimate, trend, checks, sensitivity, conclusion, then optional extras. That arc is clear.

Headings that didn't predict their content:
- **"A trend line is a summary, not a fitted curve"**: a line *is* a fitted curve. The section is really a lack-of-fit test showing the line misses `medium`. Something like "Does a straight line fit?" would say that.
- **"Check the fit"**: I expected a goodness-of-fit check of the line, but that was the previous section. This one covers overlap, weight caps and the score-equation check.
- **"The data"**: also holds the setup imports and the version note, which is fine, but its first prose is about seeds, not data.
- **"Set up the analysis"**: hides a second step (identify, which lists the assumptions) that has no heading.
- **"A check with a model that cannot miss"**: vague. It's a saturated model that reproduces the per-schedule results.
- **"Simulate a hidden confounder"**: the reading says the main movement comes from mislabeling, not confounding.

Did "At a glance" give the answer before any code? Yes. It gives 0.27 per contact (0.252 to 0.286), the warning that the line doesn't fit, what the answer needs to be causal, and the sensitivity warning, all before the first code cell. The one gap is that it doesn't name the three averages that it tells me to report beside the trend; they first appear in data-reading, estimate-arms and interpret.
