# Accuracy review, round 1: survey-nonresponse.ipynb

Inputs: `docs/examples/survey-nonresponse.ipynb` on `claude/project-thread-qoefkt` (reader view
`round1.reader.md`), the baseline notebook, `key.md`, the probes under
`reviews/notebook-review/probes/sn-bounded` and `sn-refute` in the cleverly-tmle checkout, and
`tests/unit/tutorial_semantics/survey_nonresponse.py`. I reproduced the stored fit (seed 71,
n = 4000) with `.venv/bin/python` to check the weights, the tilt weighting, and the bound. The
scripts are in the session scratchpad. They are not part of the repository.

Result: 5 major, 5 minor. The main-path budget is at 2,000 of 2,000, so each fix below needs a cut
of the same size somewhere else.

## Verdict on the key

**Approved with amendments.**

- **Q7** is page-specific: no other example has a respondents-only target. It is hard enough,
  because the "when would they agree" half needs the failure-reading and not only At a glance.
  Change its answer from "agree only when the characteristics that predict answering do not also
  change the size of the effect" to "agree when ..." (finding m1). "Only when" states a necessary
  condition that does not hold.
- **Q4**: once M1 is fixed, the missing-at-random condition should also say that no unrecorded
  factor drives both answering and the score.
- **Q6** ("a hidden factor as strong as discharge risk could erase the result") is correct as
  written. Do not strengthen it to "would have to be as strong" (M4).
- **Claim ledger.** Four rows record the wrong fate:
  - "absent arrows: Y -> Δ / hidden Δ-Y cause" is marked kept, but the hidden Δ-Y cause was
    dropped (M1).
  - "positivity is a property of g·π; clever covariate max 81.76 ..." is marked simplified, but
    the simplification is false (M2).
  - "subset ... cannot indicate bias" is marked kept (rounded), but the caveat is gone and the
    reading now overclaims (m5).
  - "protocol-reading: in real data a death row would make response depend on survival" is
    marked simplified, but the simplification contradicts the composite strategy (m4).

  Every other row matches the rewrite, and every dropped claim has a sound reason.

## Major findings

### M1. plan: the missing-at-random arrow loses the hidden common cause

> "Two missing arrows carry the analysis: no unrecorded factor drives both the offer and the
> score, and answering does not depend on the score itself. The second means non-responders would
> have scored like respondents with the same offer and characteristics, an assumption called
> "missing at random"."

Graph legend: "not drawn: an unrecorded cause of both A and Y, and any arrow from Y to R".

**What is wrong.** Missing at random (Y ⊥ R | A, W, the identify output) also fails when an
unrecorded factor drives both answering and the score. A patient's health after discharge is the
natural example. "The second means ..." states an equivalence, but "answering does not depend on
the score itself" is only part of the assumption. A reader who accepts that a low score does not
stop people answering would wrongly conclude that MAR holds.

**Evidence.** In the baseline title table, the absent-arrow row reads "`Y -> Δ`, or a hidden
common cause of Δ and Y | missingness at random". The key marks it "kept". The identify output
states MAR as conditional independence. The interpret cell gives a failure example (navigation
failed, so the patient ignored the survey), and that example is also a common cause.

**Fix.** Legend: "not drawn: an unrecorded cause of both A and Y; an arrow from Y to R, or an
unrecorded cause of both R and Y". Prose: "... and nothing beyond the offer and the recorded
characteristics links answering to the score: neither the score itself nor an unrecorded factor
such as health after discharge."

### M2. assessment-reading: 81.8 is not a weight on any respondent

> "The largest weight on a respondent is 81.8, so that patient stands in for about 82 like them."

Code label: `largest weight on one respondent: 81.8`.

**What is wrong.** `clever_covariate_max` is the largest |H| over every row at the row's received
arm. That includes non-responders, whose H never enters the score because Δ masks their residual.
In this fit the 81.76 occurs on a non-responder. The largest weight that a respondent carries is
41.2. The sentence and the printed label are false, and so is "stands in for about 82".

**Evidence.** The fit, reproduced. I computed H = 1/(g_A π_A) at each row's received arm from
`full.nuisance` (bounded π at 0.01, cross-fitted g):

| rows | max H |
| --- | --- |
| all rows (matches the report) | 81.757 |
| non-responders | 81.757 |
| respondents | 41.19 |
| both arms, all rows (= 1/0.0081) | 124.0 |

`SubmodelCovariates.max_abs` (`src/cleverly/fluctuation/submodel.py:326`) takes
`max(abs(self.observed))` with no Δ mask. The callback comment at
`tests/unit/tutorial_semantics/survey_nonresponse.py:254` repeats the error ("the largest weight
on a respondent").

**Fix.** Print the respondents' maximum, for example
`max_respondent = float(np.max(1.0 / joint_at_received[responded]))`, or read the fluctuation's
own score weights. Then write: "The largest weight on a respondent is 41.2, so that patient
stands in for about 41 patients like them." If the page keeps the report's 81.8, describe it as
the largest value of one over the chance of the patient's own option and of answering, reached at
a patient who did not answer and so carries no weight. The plain version is shorter. Add a nonzero
witness to the callback that the respondent maximum is below the report value: a deliberate
mutation that drops the mask then fails.

### M3. bound-reading: the robustness value is read as a necessary condition

> "The robustness value is 0.388 (0.361 for the interval's lower limit): a confounder would need
> both strengths that large to erase the effect."

**What is wrong.** The robustness value is a sufficiency threshold on the equal-strength
diagonal. A confounder with both strengths below 0.388 cannot erase the estimate. One strength
can be smaller if the other is larger. The page's own next paragraph says so (cf_y = 1, cf_d =
0.17), so the two paragraphs contradict each other.

**Evidence.** From the reproduced fit:

| cf_y | cf_d | bound lower | one-sided ci_lower |
| --- | --- | --- | --- |
| 1 | 0.30 | -0.047 | -0.064 |
| 0.36 | 0.9 | -0.388 | |

Both rows have one strength below 0.388 and still cross zero. Chernozhukov et al. read RV as "a
confounder weaker than RV on both sides cannot ..." (validation-methods.md, Omitted-variable
bounds).

**Fix.** "A confounder with both strengths below 0.388 (0.361 for the interval's lower limit)
could not erase the effect. One that is weaker on one side must be stronger on the other."

### M4. interpret (and At a glance by implication): "about as strong as discharge risk" overstates robustness

> "To overturn it, ... or a hidden factor would have to be about as strong as discharge risk."

**What is wrong.** On the page's own numbers, a hidden factor that matches discharge risk on the
score side needs only about half of discharge risk's weight-side strength to pull the lower limit
to zero. Discharge risk's cf_y clips to 1, and the bisection gives cf_d = 0.17 against its 0.361.
"Would have to be about as strong as discharge risk" tells the sponsor that the result survives
anything weaker than discharge risk. That is false.

**Evidence.** The bound output: tipping 0.1696 at cf_y = 1, against discharge_risk's
(cf_y = 1.000, cf_d = 0.3607) and age's (0.872, 0.0318). The callback asserts
`0.4 < tipping / cf_d(discharge_risk) < 0.6`. The bound-reading itself says "about half that of
`discharge_risk`".

Related context, which belongs in the fix and not a separate finding: cf_d is joint over the
offer and response models (Details; validation-methods.md, "Second mechanisms and strata"). In the
law, W1 enters the response logit at -1.4 and the offer logit at 0.4. Most of discharge risk's
weight-side strength probably comes from answering. A reader who pictures an offer-only confounder
"as strong as discharge risk" pictures something stronger than the comparison means.

**Fix.** "... or a hidden factor would have to move the score as much as discharge risk does and
the offer and answering about half as much." Alternatively: "a hidden factor stronger than age
but weaker than discharge risk could overturn it."

### M5. title (At a glance) and interpret: the tilt's tipping point is stated without its departure

> At a glance: "The interval reaches zero only if the navigation patients who did not answer
> scored, on average, 0.688 below that prediction, near the bottom of the scale."
>
> interpret: "To overturn it, the missing navigation scores would have to sit near the bottom of
> the scale ..."

**What is wrong.** 0.688 is the tipping point of one departure. That departure lowers only the
navigation arm's missing scores, by one log-odds shift across all patients, and holds the
usual-support missing scores at their prediction. "Only if" and "would have to" make it a
necessary condition for any failure of the survey assumption. The sensitivity-reading itself
says a departure that also raised the usual-support missing scores reaches zero sooner. R7
requires the condition to stay in the sentence.

**Evidence.** Sensitivity code (`arm_gamma={0: 0.0, 1: -1.0}`); the sensitivity-reading's last
sentence; validation-methods.md, "Missingness tilt and tipping gamma".

The weighting is not part of this finding. "Navigation patients who did not answer" is a fair
plain reading of a mean weighted by 1 - π̂(1, W): among the 466 observed navigation
non-responders, the same quantities are 0.698 and 0.734, against 0.688 and 0.727.

**Fix.** At a glance: "If only the navigation patients who did not answer scored lower than
predicted, the interval would reach zero once they averaged 0.688 below that prediction, near the
bottom of the scale." interpret: "If only the missing navigation scores were lower, they would
have to sit near the bottom of the scale ...".

## Minor findings

### m1. failure-reading (and key Q7): "agree only when" reverses the implication

> "The two targets agree only when the characteristics that predict answering do not also change
> the size of the effect, and here discharge risk does both."

**What is wrong.** What holds is the converse. If no predictor of answering modifies the effect,
the targets agree. Equivalently, they differ only when some predictor does both. They can also
agree by cancellation when such a predictor exists. The baseline had the correct direction: "the
targets differ only when a predictor of response also modifies the effect".

**Fix.** "The two targets agree when the characteristics that predict answering do not also
change the size of the effect. Here discharge risk does both." Apply the same change to the key.

### m2. assessment-reading: "the offer model's probability closest to 0 or 1 is 0.166"

**What is wrong.** No fitted offer probability is 0.166. The fitted range is 0.181 to 0.834.
`truncated['most_extreme']` returns min(g₁, 1 - g₁) on the simplex, so 0.166 is 1 - 0.834, the
smallest predicted chance of either option. In the same paragraph, "some patients had only a 0.038
chance of answering" is the minimum over both options. Here it falls under usual support, and for
some patients that is the option they did not get. The sentence on 0.0081 says this; the 0.038
sentence does not.

**Evidence.** `src/cleverly/sensitivity/positivity.py:918`. Reproduced: g₁ min 0.1807, max
0.8336; π min 0.0382 (arm 0), 0.0669 (arm 1).

**Fix.** "The smallest predicted chance of either option is 0.166." Change the printed label to
match, for example `smallest chance of either option:`. For the 0.038 and 0.0081 values, one
clause covers both: "both minimums count each patient's other option too".

### m3. protocol-reading: "which the program's description names as common causes"

**What is wrong.** On this page "the description" is the `StudyProtocol`, and its printed output
names neither medication burden nor site. The adjustment set is listed in the shared study design
on the examples index ("baseline adjustment: discharge risk, prior utilization, medication burden,
age, and applicable site or calendar factors").

**Evidence.** `src/cleverly/datasets/navigation.py:159-192`; `docs/examples/index.md` line 47.

**Fix.** "... medication burden and site, which the [shared study design](index.md#the-shared-study-design)
lists for adjustment."

### m4. protocol-reading: "a patient who died cannot answer"

**What is wrong.** Under the program's composite strategy, a death before day 30 is scored as the
worst score and enters the data as an observed outcome. The problem is not a missing answer. The
response then depends on survival, which tracks the outcome, so MAR given the offer and the
characteristics fails. The analysis would need MAR among survivors, given survival. The rewrite
reads as though the deaths become non-responders, which the composite strategy rules out.

**Evidence.** `docs/examples/index.md` lines 43 to 46; the baseline protocol-reading.

**Fix.** "In real data a death would count as the worst score, so whether a score is recorded
would depend on survival, which this fit's response model, seeing only the offer and the baseline
characteristics, cannot account for."

### m5. refutation-reading: "so the standard error is about the right size"

**What is wrong.** Twenty 70% refits cannot pin the standard error down. The sampling SD of a
20-draw SD ratio is about 0.16, so the ratio 0.9994 is consistent with errors of roughly ±30%. The
ledger also says that "cannot indicate bias" was kept, but it is gone. The reader may take the
subset check as evidence about bias.

**Evidence.** `refuted_sd` from 20 draws; baseline refutation-reading; the key's ledger row.

**Fix.** "... a ratio of 0.9994, consistent with the standard error, though 20 refits would miss
an error smaller than about a third. This check says nothing about bias."

## Claims checked and found correct

These need no change.

**Graph against `missing_outcome_bounded_dgp`.** The arrows match the law:

| arrow | coefficients in the law |
| --- | --- |
| W1, W2 -> A | logit 0.4 W1 - 0.3 W2 |
| W1, W2, W3, A -> Y | all four |
| A, W1, W3 -> R | 1.2 + 0.6A - 1.4 W1 + 0.3 W3 |

"Prior hospital use does not drive the offer, but ... predicts both answering and the score" is
correct. The logistic offer and response models have the true form.

**Effect modification.** The effect falls with risk: the true τ by W1 quintile is 0.275, 0.215,
0.159, 0.085, -0.001.

**Estimate and interval.** 0.1478, (0.1376, 0.1581), the true 0.1466. Both clips are unreached:
the offer probability spans 0.181 to 0.834, and π min is 0.038 > 0.01. Probe: 478 of 500.

**Respondents-only fit.** 0.1722, (0.1621, 0.1823), its own target 0.1711, 0.2 SE away. Probe
summary: 0.173 (0.172772), 0 of 500 cover the ATE, 480 of 500 (0.960) cover the target,
+0.00043 (MC SE 0.00023). The Details reason that the shortcut needs MAR, because answering is
post-offer, is correct.

**Tilt.** The mean-drop arithmetic is right (0.688, 0.727, 0.0025, γ = 4.921). The plug-in and
standard-error reuse match validation-methods.md. Probe: 485 of 500, 3.17 to 5.48, 358.

**Bound numbers.** RV 0.3881 and RVa 0.3612. Benchmarks:

| covariate | cf_y | cf_d |
| --- | --- | --- |
| discharge_risk | 1 | 0.361 |
| age | 0.872 | 0.032 |
| prior_utilization | 0.128 | 0 |

Bisection 0.1696: 0.47 of discharge_risk ("about half") and 5.3 times age ("more than five
times"). The age lower limit is 0.0881. "Could erase" for discharge_risk is correct, since its
range includes 0. The Details definitions are right: cf_d is joint, rho = 1, the gain of 1.272
more than doubles the variance, and the negative prior_utilization gain is refit noise.

**Plasmode.** "Redraws offers and answers from logistic models fitted once to these data" matches
validation-methods.md: Δ* given (W, A*) from a frozen clipped logistic model.

**Generated outcomes.** The bias is in SDs of the draws, the band is ±0.2, 10 draws give L1, and
400 draws give L2. 400-draw probe:

- `dummy_outcome` and `plasmode` sit inside all three bands.
- `simulated_outcome` reads -0.134 (-0.232, -0.03598).
- The truth is 0.10287 and the mean is 0.10231, so the mean is 0.00056 low.
- The spread is 0.004196.
- Run times are 370 to 566 s (6.2 to 9.4 min).
- On the held design the logit link withholds the SE ratio and coverage.

**Skipped checks.** The `simulated_confounding` refusal and `observation_reads=` match F12 in
docs/roadmap.md.

**E-value.** "[experimental] means that no validation study covers this conversion for this kind
of fit" is a fair plain reading. The converted effect is a derived estimate, and support row
T26.continuous does not license it (`sensitivity/evalue.py:997`).

**Method evidence.** "Tree models and ten folds on a characteristic with three levels" matches
the study page. The refuter and limit studies cover recorded outcomes and binary outcomes, as the
page says.

**Dropdowns.** All five hold only formulas, exact conditions, derivations, or probe numbers. No
main-path explanation was moved into a dropdown to meet the budget.
