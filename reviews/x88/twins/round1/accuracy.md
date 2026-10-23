# X88 twins: accuracy review of the rewrite (round p1)

Reviewed: `p1/page.md` (reader view with stored outputs), the mechanical report
(`r2/twins-causal-inference.report.md`), `reviews/key.md` and `reviews/key-review.md`, the persona
review `p1/persona.md`, the probe logs `sensitivity_all.log` and `generated_outcome_400.log`, the old
page (`git show 9d3f63b6:docs/examples/twins-causal-inference.ipynb`), and `src/cleverly`
(`utils/bounds.py`, `sensitivity/positivity.py`, `sensitivity/simulated_confounding.py`,
`validation/nuisance.py`, `validation/_readings.py`, `validation/refute.py`,
`validation/outcome_processes.py`, `study.py`). I edited no repository file.

## Verdict

**FIX NEEDED.** No number on the page is wrong. Every prose decimal I checked matches its stored
output or the probe log. Three claims are wrong as worded or invite a false inference (A1, A2, A5).
Four more are imprecise (A3, A4, A6, A7). Of the persona's 15 blocking flags, I agree that 12 block
under the guide. Five of those also expose an accuracy gap (A4, A5, A6, A7, A10). The quiz has
Q2, Q3, Q5 and Q7 correct and Q1, Q4 and Q6 partly correct. The ledger is complete except for
two small gaps (L1, L2).

The word budget is the binding constraint, so the "Word budget" section below gives an addition and
cut plan that keeps the main path at or under 2,000 words.

## Accuracy findings

| # | cell | quoted text | problem | evidence | proposed fix (main-path word change) |
| --- | --- | --- | --- | --- | --- |
| A1 | `interpret` | "That is the gain if quitting works like never smoking for mothers of the same background." | False for the program the page names. The comparison arm is *no tobacco use at any time in the pregnancy*, and any recorded use "in any trimester" counts as smoking. A pregnant smoker who quits partway through, which is what a cessation program for pregnant smokers produces, is in the smoking arm. So the ATT is the gain from no smoking throughout the pregnancy, not the gain from quitting during it. The title's first sentence ("A program that helps pregnant smokers quit needs to know...") makes the mismatch matter. | `protocol` `treatment_versions`: "Any recorded tobacco use, at any amount and in any trimester" / "No tobacco use at any time in the pregnancy". `protocol-reading`: "whether the mother never smoked or quit" (meaning quit before the pregnancy). | "That is the gain from no tobacco at any time in the pregnancy; a mother who quits partway through is recorded as a smoker." (+8) |
| A2 | `overlap` code comment and `overlap-reading` | "Recompute the estimate under five lower limits" / "across the five lower limits" | `truncation_curve` uses each scalar as the symmetric pair `(b, 1 − b)`. The 0.05 row also caps at 0.95, which binds on the smoking pairs (max 0.954) and on the non-smoking look-alikes, and those pairs carry weight in the ATT. The conclusion (the limit does not drive the answer) still holds. The description of what varied does not. | `sensitivity/positivity.py` `truncation_curve` docstring: "A scalar bound ... remains shorthand for the symmetric treatment-mechanism pair `(bound, 1 - bound)`"; `assessment.py` `truncation_curve`: "treatment-mechanism scalars use symmetric `(bound, 1 - bound)` bounds". | Comment: "Recompute the estimate under five pairs of limits, b and 1 - b, without refitting the models." Reading: "across the five pairs of limits" (+2) |
| A3 | `assessment-reading` | "The highest probability is 0.954, so smoking mothers have non-smoking counterparts, but these thin out at high probabilities" | Overreach. The maximum below 0.975 shows that no smoking pair reached the upper limit, and that the fitted model gives every smoking mother some chance of not smoking. It does not show that non-smoking counterparts exist in the data. The quantiles in the same sentence show they become scarce. The old page stated the comparison with the limit (0.9537 < 0.975). | Output: highest 0.954, 5% of smokers above 0.745, 1% of non-smokers above 0.563. Old `overlap` reading. | "The highest probability is 0.954, below the upper limit, so no smoking pair is capped, but non-smoking counterparts thin out at high probabilities" (+3) |
| A4 | `simulated-confounding-reading` (and `-heading`) | "at outcome strengths of 0.138 and 0.171 outcome standard deviations, between the grid's 0 and ±0.1 by the `induced_outcome_association` column" / "Flipping smoking alone moves it toward zero" | (a) `induced_outcome_association` is a Pearson correlation between the latent variable and the recorded weight. The benchmark values divided by the outcome SD are a multiple correlation (education) and a standardized coefficient (marital status), which are on a correlation-like scale. The page calls them "outcome standard deviations" and never says the column is a correlation, so the reader cannot check the claim (persona flag). (b) A treatment-only row is not confounding: the latent variable does not reach the weight. The old page said "No confounding path exists" for that row, and the heading "Simulate a hidden confounder" invites the misreading the persona reports. | `sensitivity/simulated_confounding.py` lines 190–194 ("Pearson correlation between the shared latent vector and this cell's recorded outcome"). Page Details: "a block multiple correlation times the outcome SD ... a signed standardized coefficient". Old `simulated-confounding-reading` table. | (a) "and at outcome correlations of 0.138 and 0.171, between the grid's 0 and ±0.1, whose correlations with the weights (`induced_outcome_association`) are 0.0018 and about ±0.23." (+5) (b) "Flipping smoking alone, which is not confounding, moves it toward zero" (+4) |
| A5 | `gestation-reading` | "before 32 weeks the gap shrinks and even reverses, to 28.9 g heavier at 20 to 27 weeks. A fit within weeks would estimate neither the total effect nor the part that bypasses gestation." | The reading reports a reversal and never says that it is not a protective effect. The explanation (collider) sits only in the heading cell, and the persona read the reversal as a possible effect. "Total effect" is not defined. This is a simplification that leaves a false inference open. The old page said that associations within strata are not effects, next to the numbers. | Persona blocking flag and Q7 note. Old `gestation` reading. | "The reversal does not show that smoking helps early twins; it comes from comparing them with troubled non-smoking pregnancies. A fit within weeks would estimate neither the whole effect of smoking nor the part that bypasses gestation." (+21) |
| A6 | `protocol-heading` | "It records what the estimate means and does not change it." | True, but it leaves out the two facts a reader needs to decide whether to write it: the protocol is optional, and each result records its ID. The old page said that results store its fingerprint. | `study.py` lines 3884–3929: `protocol: StudyProtocol \| None = None`, "`None` records that no protocol was supplied". Output line "causal study protocol: schema 1; 2ca4fc1d3e961ddb" in the identify and fit summaries. | "It is optional and does not change the estimate; each result carries an ID that ties it to this description." (+9). The guide allows the fingerprint one mention. |
| A7 | `att-fit-reading` and `assessment-reading` | "valid in large samples when both models are reasonably accurate" / "explains a share of 0.085 of the variation in birth weight, which is expected without gestational age" | The page leaves an apparent contradiction open (persona flag). "Accurate" in the rate condition means close to the true mean weight for each background, not a high R². An R² of 0.085 is compatible with an accurate model when the covariates explain little. Without that sentence, the reader cannot tell whether the interval condition holds. | att-fit Details: the condition is a product of estimation errors. | `assessment-reading`: "...which is expected without gestational age: accurate means close to the true average weight for each background, which a low R² allows." (+15) |
| A8 | `interpret` | "The answer assumes that the 18 facts capture every common cause ..., that the certificates record smoking correctly, and that smoking does not change the chance of two live births..." | The conclusion's list of assumptions the data cannot check leaves out "smoking does not change the 18 facts" (the key's Q4 item). The page states it only in Go deeper (`over-adjustment-heading`), as a check rather than an assumption. Q4 lost it (see below). | Key Q4. Ledger: "over-adjustment (A on C)". | Add "that smoking did not change the 18 facts," after "correctly," (+7) |
| A9 | `refute-generated-reading` Details | "so the check prints level `L2` and passes. The pass shows that these models recover the effect" | The pass covers the bias reading only. The run withholds the standard-error ratio and coverage readings, so the pass says nothing about the interval. The text does not claim interval coverage, but "the check passes" reads as all three readings. | `generated_outcome_400.log`: "standard-error ratio and coverage withheld (covariate part of the curve)". | In Details: "...passes on bias; the standard-error and coverage readings are withheld for this outcome." (0 main-path words) |
| A10 | `title` | "A missing factor as strong as the strongest recorded fact on each side would still leave the interval below zero." | The numbers are right (−44.4 g upper limit; tipping `cf_y` 0.0278 = 1.9 × 0.0145 at `cf_d` 0.1822). But the paragraph has just written the interval as positive ("156 to 191 g"), so "below zero" reads as a contradiction, and "each side" and "as strong as" are undefined at that point (persona blocking). | `sensitivity` output; `sensitivity_all.log`. | "A missing factor as tied to birth weight as birth order and to smoking as alcohol use, the strongest recorded facts on each count, would still leave a clear loss. One twice as tied to birth weight could stretch the interval to no loss." (about −1) |
| A11 | `assessment-reading` | "The last line confirms that the correction step ran." | Understated. The line confirms that the step solved its estimating equation, which a run can fail to do. | `validation/score.py` (key-review); output line "PASS: the targeting step solved...". | "...confirms that the correction step did its job." (+2) |
| A12 | `title`, `plan` legend | "18 recorded facts about the parents, earlier births, and the mother's health" | Minor. Residence region, birth year and alcohol use are not about the parents' health or births, and the 18th variable, `risk_factors_recorded`, is a recording indicator. The legend lists 17 items. | `load-data` code, `ADJUSTMENT`. | Legend: add "whether the medical items were recorded". Title: "18 recorded facts about the parents, place and year, earlier births, and the mother's health" (+3, optional) |
| A13 | `data-heading` | "keeps each covariate as recorded, with 'not recorded' for a missing value" | Minor. Sparse levels are pooled, and the seven risk items are zero-filled with one indicator rather than given a "not recorded" level. The Details names the indicator. | `load-data` code. | "...keeps each covariate as recorded, pooling sparse levels, with 'not recorded' for a missing value" (+3, optional) |

Verified without change: crude −195.5 [−209.7, −181.2]; the shares and weights in
`association-reading`; −173.27, SE 8.872, [−190.66, −155.88]; 2,231.7/2,405.0/2,427.2; counts
71,345/16,739/2,732/51,874 and the state codes (5 CA, 15 IN, 19 LA, 28 NE, 33 NY, 37 OK, 42 SD); the
plausibility counts; gestation 0.5024/0.4873, −135.9 to −255.8, +28.9; calibration 1.07 [1.05, 1.10]
and its "above 1 means more moderate" direction (`validation/nuisance.py`); AUC, R² 0.085; the ATT bounds
(0.025, 0.975) and the reason that the upper one limits dominance (`utils/bounds.py`
`resolve_g_bounds`); the `support` flag comes from the ATT group's clipped fraction (12.89%), which
matches "flags the lower limit" (`sensitivity/positivity.py` ~l.693, `assessment.py` ~l.3162);
6,581/105 clipped; refutation numbers, 20 refits per test and the 0.7 subset (`refute.py`
l.184–188, 4743), and the expected scatter 8.872·√(0.3/0.7) = 5.808; the robustness value 0.0827/0.0757
and the per-covariate strengths against the log; the bound shift 114.0 and limits [−302.0, −44.4];
bisection 0.0278 and 1.9×; Beta draw on `q_bounds` (`outcome_processes.py` l.641–649); bias in units
of the SD of the draws and the L1 rule below 400 draws (`_readings.py` l.313, `refute.py` l.4051–4067);
the 400-draw values against its log; E-value 1.88/1.81, RR 0.7798, SD 630.6, and the claim that no
study covers a continuous outcome (`evalue-limit-coverage.md` uses binary outcomes); the stacked study
has bounded continuous ATT rows (`stacked-point-treatment-cv-tmle.md` l.67–68); surface
displacements; over-adjustment moves −5.0 (−0.57 SE) and +7.7 (+0.87 SE).

## Claim ledger against the rewrite

Every ledger fate that points at the rewrite holds: prenatal care (`plan`), gestational diabetes
(`over-adjustment-heading`), equal-weight removal (`protocol-reading`), the 28 probable errors
(plausibility Details), the benchmark caveat (sensitivity Details), the missing-confounder clause
(`assessment-heading`), the score line (printed), the 400-draw run (Details), the population in
`interpret`, and the condition on the title's 1.9× claim. Two gaps remain:

- **L1** (`simulated-confounding-reading`). The old reading said "No confounding path exists" for the
  treatment-only and outcome-only rows. It is dropped without a fate, and its loss causes the persona's
  misreading. A4(b) restores it.
- **L2** (`simulated-confounding-reading`). The old "The surface reads only nine cells" and "nearer
  ±0.1" have no fate. Both are fine to drop. Record them as "redundant: the printed grid shows the nine
  cells", and "dropped: imprecise between two grid points".

## Dropdowns

None of the six holds a main-path explanation. Two are borderline, and I accept both:

- The sensitivity Details carries "a missing confounder unrelated to them could be stronger than any
  single benchmark". This qualifies the meaning of "strongest recorded fact", not its truth, and the main
  path keeps "only subject experts can judge whether a hidden factor is that strong". The guide allows
  an exact condition in Details.
- `overlap-reading` uses "which weigh little in the ATT", and its reason (weight g/(1−g)) is only in
  the att-fit Details. A short plain clause in the reading fixes this: "which weigh only their small odds of
  smoking in the ATT" (+4).

## Library words: plain definition at or before first use

| term | cell | verdict |
| --- | --- | --- |
| ATT | plan | defined |
| protocol | protocol-heading | defined ("describe the study") |
| identify | identify-heading | defined ("lists what must be true for the answer to be causal") |
| nuisance | identify-reading | defined ("two helper models, one for the outcome and one for smoking") |
| positivity, overlap | identify-reading | defined |
| targeting | fit-heading | **weak.** The correction step is defined one sentence before, but the bullet never ties `Targeting` to it. Fix: "`Targeting(q_bounds=NCHS_RANGE)`: the correction step, kept inside the outcome's known range, 227 to 8,165 g." (+4) |
| q_bounds | fit-heading | defined (known range) |
| placebo, random_common_cause, subset | refute-heading | defined |
| verdict | refute-reading | defined at use |
| sensitivity analysis | sensitivity-heading | defined by the question |
| cf_y | sensitivity-heading | defined |
| cf_d | sensitivity-heading | **not plain.** "The variation in the estimate's weights" has no meaning for this reader (persona). Fix: "`cf_d`, how much it adds to the prediction of who smoked, measured on the weights the estimate gives each pair" (+3) |
| benchmark | sensitivity-heading | defined (refit without it) |
| robustness value | sensitivity-reading | defined at use |
| CV-TMLE | method-evidence | **not defined.** Fix: "[stacked point-treatment CV-TMLE](...) (TMLE with cross-fitting)" (+4) |
| folds | method-evidence | defined earlier by the `CrossFitting(n_folds=3)` bullet |
| method evidence | method-evidence | false positive: it occurs only in the link path |
| L0, L1, L2 | refute-generated-reading | defined at use |
| E-value | evalue-heading | defined |
| cross-fitting | where-next | defined earlier (fit-heading bullet) |

## Persona blocking flags

| flag | blocking under the guide? | accuracy problem? |
| --- | --- | --- |
| title "as strong as the strongest recorded fact on each side ... below zero" | yes (term not given at that point; conclusion not in plain words) | yes, a sign-convention clash (A10) |
| protocol-heading "does not change it" | yes (purpose of the step unclear) | yes, an omission: optional, and results carry its ID (A6) |
| protocol output vocabulary, "Exchangeability" | partly. "Exchangeability" is library vocabulary in code the reader writes, and it has no plain meaning. The other fields are not needed, because the reading names the two lines that matter. Fix the code string: "No unmeasured confounding (exchangeability): ..." (code only, re-execute) | no |
| att-fit initial-predictions code | yes (purpose of the step unclear) | no. Put the purpose in the att-fit Details: "...inside the declared range, so the range did not have to clip them." (0 main-path words) |
| att-fit "covariates = 60" | yes (output with no reading of a surprising number) | no, but it looks like an error. Add to `att-fit-reading`: "`covariates = 60` counts the 18 facts after each category becomes its own column." (+14). Check the count against the design matrix before you write it. |
| att-fit header lines | no. The reading says where the answer is, which R12 asks for. A minor flag | no |
| gestation-reading reversal | yes | yes (A5) |
| assessment-reading "asks for a review" | yes (no next step) | no. Add "The next step is to try a richer treatment learner and see whether the estimate moves." (+16) |
| assessment-reading R² vs "reasonably accurate" | yes (conclusion not in plain words) | yes (A7) |
| assessment "too moderate" / lower-limit flag | yes for "too moderate" (fix: "above 1 means the predictions sit too close to the average", +5). The lower-limit flag is answered in the next reading, with the clause from "Dropdowns" | no |
| sensitivity-heading `cf_d` | yes | the definition is not false, but it is not plain (library words table) |
| simulated-confounding flips | yes (purpose unclear) | yes, a lost condition (A4b, L1) |
| simulated-confounding units and sign | yes for the units | yes (A4a). The sign convention is stated in the heading, so no change there |
| over-adjustment "a biased path that they open" | yes (term not given) | no. Fix: "or a bias that adjusting for them creates, through unrecorded causes they share with this birth's weight" (+10) |
| missing "for your own data" comments (plausibility, gestational-age, simulated-confounding, over-adjustment) | yes (guide: "code you would change ... with no hint which lines") | no. Code comments only |

On the persona's tells: the narration sentences in `plan`, `association-heading` and
`sensitivity-reading` are real, and the cuts below remove them. The digit-by-digit restatements in
`refute-reading` and `simulated-confounding-reading` are real. R6 allows rounding.

## Quiz grades (part 2)

| Q | grade | reason, against the key and the cited cells |
| --- | --- | --- |
| Q1 | **partly correct** | Has the ATT among pairs whose mother smoked. It leaves out the population scope (same-sex, two live births, 1989–1991, reporting states and years) and does not cite `load-data-reading`. Its framing ("How much would a cessation program raise twin birth weights?") equates the program's effect with the ATT, which the page's own wording led to (A1). After A1, the program framing would carry its condition. |
| Q2 | **correct** | 173 g, 156 to 191 g, sampling only and a little narrow, conditional on the 18 facts. The cited cells support it. |
| Q3 | **correct** | Unmarried and less educated, both lighter among non-smokers; birth order the other way. Supported by `association-reading`. |
| Q4 | **partly correct** | Has confounding, smoking record, selection with unequal weights, unstated pairs, consistency, interference, overlap (partly checkable), and accurate models. It is missing "smoking does not change the covariates" (A8) and "birth weights recorded correctly, partly checked by the plausibility rule". The first gap is the page's fault: `interpret` does not list it. |
| Q5 | **correct** | Every key item, plus the generated-outcome parameters. Its note on the uncommented cells agrees with the blocking flag. |
| Q6 | **partly correct** | Has survival, singletons and other years or states, the split through gestation, and no check that detects a missing confounder. It also has the correct extras (E-value and surface are not bounds; the 400 pass is not about the real law). It is missing the modest margin of the bound (a confounder about twice birth order's outcome strength with alcohol's smoking strength could bring the interval to zero) and that the break-the-result checks give no pass or fail here. Both are on the cited pages (`sensitivity-reading`, `refute-reading`), so this is a reader miss, not a page gap. "Within-week table compares means, not effects" is accepted for the within-band item. |
| Q7 | **correct** | The collider mechanism, the mediator point, and "neither the total effect nor the part that bypasses gestation". It is supported by `plan`, `gestation-heading` and `gestation-reading`. The persona's note that the reading does not say the reversal is not protective is A5. |

## Word budget

The main path is at 1,999 of 2,000. These are the additions, if all are taken. Priority 1 is the
accuracy fixes, and priority 2 is the persona blocking fixes.

- Priority 1: A1 +8, A2 +2, A3 +3, A4 +9, A5 +21, A6 +9, A7 +15, A8 +7, A11 +2, overlap clause +4,
  for **+80**.
- Priority 2: Targeting +4, `cf_d` +3, CV-TMLE +4, covariates=60 +14, calibration next step +16,
  "too moderate" +5, biased path +10, for **+56**.
- Total: **+136** (A10 is about neutral; A12 and A13 are optional and not counted).

Cuts, each a tell or a restatement:

| cell | cut | words |
| --- | --- | --- |
| association-heading | delete "The code compares the two groups' mean weights, then shows four facts ... with and without each fact." (narration; the column names say it) | −30 |
| evalue-reading | shorten "A missing confounder would need a risk ratio of 1.88 with both smoking and birth weight, beyond the recorded facts, to explain the effect away, and a weaker link to one can be offset by a stronger link to the other." to "A weaker link to one can be offset by a stronger link to the other." (the heading defines it) | −28 |
| gestation-reading | delete "The 115 pairs with no stated gestation leave this table only." (in the code comment and the output) | −11 |
| simulated-confounding-heading | delete "and shows which kind of hidden influence the estimate reacts to" | −11 |
| simulated-confounding-reading | delete "With both strengths at 0, the estimate is the original -173.27 g." (restated output) | −11 |
| plan | delete "The section "Why not adjust for gestational age?" shows why." (narration; the heading follows) | −9 |
| overlap-reading | delete "The check describes the fitted model, not the population." (repeats `assessment-heading`) | −9 |
| sensitivity-reading | delete "The table gives each recorded covariate's strengths." (narration) | −7 |
| att-fit-reading | delete "with a standard error of 8.872 g" (printed in the table; no later reading uses it) | −7 |
| refute-reading | "spread by 7.7493 g, against 5.808 g predicted (ratio 1.3342, p = 0.0386)" → "spread about a third more than predicted (p = 0.04)" (R6) | −6 |
| evalue-heading | delete "Epidemiology papers often report it." | −5 |

The cuts total **−134**. With all additions the main path is at about 2,001, so drop either the
calibration "next step" sentence or the covariates=60 sentence, or shorten one of them. With priority 1
only, the main path is at about 1,945.

## Findings, numbered

1. A1 `interpret`: the ATT is the gain from no tobacco at any time in the pregnancy, not from quitting partway. Reword (+8).
2. A2 `overlap`: the truncation curve varies symmetric pairs (b, 1 − b), not lower limits. Fix the comment and the reading (+2).
3. A3 `assessment-reading`: "so smoking mothers have non-smoking counterparts" overreaches. Compare with the upper limit instead (+3).
4. A4 `simulated-confounding-reading`: say the column is a correlation and that the benchmarks are on that scale. Say that flips alone are not confounding (+9; also closes ledger gap L1).
5. A5 `gestation-reading`: say that the reversal is not a protective effect, and why (+21).
6. A6 `protocol-heading`: say that the protocol is optional and that results carry its ID (+9).
7. A7 `assessment-reading`: say that "accurate" does not mean a high R² (+15).
8. A8 `interpret`: add "that smoking did not change the 18 facts" (+7).
9. A9 400-refit Details: the pass is on bias only, and the SE and coverage readings are withheld (Details only).
10. A10 `title`: rephrase the sensitivity sentences without "below zero" and "each side" (neutral).
11. A11 `assessment-reading`: "did its job", not "ran" (+2).
12. `overlap-reading`: give the reason that the non-smoking pairs weigh little (+4).
13. Library words: tie `Targeting` to the correction step (+4), give `cf_d` a plain meaning (+3), define CV-TMLE (+4).
14. Persona blocking, non-accuracy: covariates = 60 (+14), calibration next step (+16), "too moderate" (+5), "biased path" (+10), "Exchangeability" in the protocol code, the purpose of the initial-predictions print (Details), and "for your own data" comments in four code cells.
15. Ledger L1 and L2: record the fates of the dropped surface sentences.
16. Optional: A12 (legend lists 17 of 18 variables; title grouping) and A13 (data-heading omits pooling).
17. Apply the cuts in "Word budget" (−134), then re-execute the notebook (the protocol string change alters the protocol ID line) and rerun `python -m tests.prose`.
