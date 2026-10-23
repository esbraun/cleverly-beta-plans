# Accuracy review, round 2: survey-nonresponse.ipynb

Inputs: branch `claude/project-thread-qoefkt` at 5f2842a. Reader view `round2.reader.md`; report
`round2.report.md` (main path 1,997 of 2,000 words). Amended `key.md`. Callback
`tests/unit/tutorial_semantics/survey_nonresponse.py`.

Result: every round-1 finding is closed. Two new minor findings and one key correction remain
open.

## Round-1 findings

| finding | status | check |
| --- | --- | --- |
| M1 MAR arrow | closed | The legend now lists "an unrecorded cause of A and Y, or of R and Y". The plan prose says nothing beyond the offer and the recorded characteristics links answering to the score. |
| M2 81.8 weight | closed | The page computes 1/(g_A π_A) at the received arm over respondents and prints 41.2, which matches my round-1 reproduction (41.19). The callback asserts 41.2, the respondent count, and the nonzero witness (report maximum > 1.5 × 41.2). |
| M3 robustness value | closed | "Weaker than that on both sides cannot erase the effect, but one stronger on one side can, even if weaker on the other" is right. At cf_y = 1 the tipping cf_d is 0.17. |
| M4 "as strong as discharge risk" | closed | "A hidden factor weaker than discharge risk could overturn it" is true. A factor at cf_y = 0.99 and cf_d = 0.2 is weaker than discharge risk (1, 0.361) on both sides, and it still crosses zero, since at cf_y = 0.99 the tipping cf_d is about 0.171. |
| M5 tilt condition | closed | At a glance and interpret now state the usual-support condition. Given that condition, the claim is exact for any pattern of navigation-arm shifts, not only the logit tilt. The estimate's move is the mean of (1 − π̂(1,W)) × shift(W), so the interval reaches zero exactly when the non-response-weighted mean drop reaches 0.688, whatever the shape of the shift. |
| m1 "agree only when" | closed | Now "agree when". The added reason, "still needs missing at random, because answering depends on the offer", is correct. Without MAR the respondents are a post-offer selection, not a fixed subgroup. |
| m2 option chances | closed | The labels now read "smallest chances over both options". The prose no longer misreads 0.166. |
| m3 medication and site | closed (dropped) | The ledger gives the reason: the shared study design, linked in identify-reading, lists the program's adjustment set. |
| m4 deaths | closed | "A death would give a recorded score without a survey, so whether a score is recorded would also depend on survival" matches the composite strategy in `docs/examples/index.md`. |
| m5 subset reading | closed, with n1 | "Twenty refits cannot pin down that spread exactly" is right. The replacement caveat is too broad: see n1. |

## New prose: checked and correct

- **assessment-heading.** The caps quoted are 0.0095 for the offer and 0.01 for answering. The
  fit header gives [0.009532, 0.9905] and [0.01, 1]. The callback asserts `support.bounds[0]` to
  4 places and `nuisance_bound == 0.01`. "Every kind of patient needs a real chance of each option
  and of answering under it" matches the identify output's two positivity conditions.
- **assessment code.** The page builds the weight from `bounded_propensity(support.bounds)` and
  `bounded_missingness(0.01)`, indexed by `nuisance.arms`. The values are the ones the targeting
  uses. Nothing is clipped, so bounded and raw agree.
- **bound-heading.** cf_d is described as "the share of the weights' variation that only it adds,"
  with the weights built from the offer and answering chances. That matches the joint representer
  in validation-methods.md ("Second mechanisms and strata"). The Details still say so exactly.
- **generated-outcomes-reading.** "0 for `dummy_outcome`, 0.1029 for the other two" matches the
  stored output.

## New findings

### n1. refutation-reading: "none of these checks can reveal a bias" (minor)

> "Twenty refits cannot pin down that spread exactly, and none of these checks can reveal a bias."

**What is wrong.** The sentence is too broad. The placebo check can reveal a bias of the pipeline
itself: a method that returns a nonzero effect when the offer has none. That is the purpose of its
t statistic (validation-methods.md, Refutation operations). The caveat the reader needs is
narrower, and it disappeared when "None can detect a missing confounder or a survey that is not
missing at random" was cut from refutation-heading. The key's Q6 still cites refutation-heading
for that claim. As written, the page no longer says plainly that these checks are blind to the two
untestable assumptions.

**Fix.** "... and none of them can reveal a hidden confounder or answers that are not missing at
random." Restoring the cut sentence also works. Then update the Q6 cell list in the key to
refutation-reading.

### n2. assessment-reading: the cap sentence leaves out the cost of the cap (minor)

> "If many patients sat at a cap, a few respondents would carry the estimate; narrowing the
> population to patients with a real chance of each option helps but changes the question."

**What is wrong.** At a cap, a patient's weight is held down to the cap. The weight is no longer
one over the true chance, so the corrected estimate is biased toward whatever the cap implies.
That is the reason the truncation curve exists (validation-methods.md, Truncation stability). The
sentence names only the variance risk, a few heavy respondents. It reads as if hitting the cap
were harmless apart from noise. This is not false, but it leaves out the condition a reader would
act on.

**Fix.** "If many patients sat at a cap, a few respondents would carry the estimate and the cap
itself would bias it; ..." This adds about five words, and the budget has three to spare, so trim
elsewhere. "These checks cannot show that the models are right" can lose its line break and stay
as is.

### Note (persona domain, not an accuracy finding)

The assessment output still prints "PASS: the targeting step solved the estimated efficient score
equation," and round 2 removed the only reading of it. A persona may flag it as an output with no
reading. If it is kept, a short clause is accurate: "the last line confirms the correction step
did its job."

## Key

The round-1 amendments are applied correctly: Q4 adds the answering–score cause, Q7 says "agree
when", and ledger rows 32, 51, 53, 76 and 81 are corrected. One fix remains. Q6 cites
`refutation-heading` for "cannot detect a hidden confounder or MAR failure", and that sentence is
gone. Change the cell to `refutation-reading` once n1 is fixed.

## Persona flags with an accuracy side

I judged these flags from `persona-2.md` for accuracy. The tells and the wording flags are left to
the author.

### n3. title: "0.688 below it" points at the wrong thing (minor, agrees with the persona's blocking flag)

> "If the missing usual-support scores match that assumption, the interval reaches zero only when
> the navigation patients who did not answer scored, on average, 0.688 below it, near the bottom
> of the scale."

**What is wrong.** By grammar, "it" refers to "that assumption". The quantity is 0.688 below their
predicted score under that assumption, 0.727. As written, the headline sensitivity number has no
correct referent.

**Fix.** "... scored, on average, 0.688 below what that assumption predicts for them, near the
bottom of the scale."

### n4. title: "The main caveat is ..." ranks missing at random above confounding without support (minor, agrees with the persona's blocking flag)

**What is wrong.** On the page's own numbers, the two assumptions are about equally fragile:

- A hidden factor weaker than discharge risk could overturn the result (bound-reading,
  interpret).
- Under the tilt, the missing navigation scores must fall near the floor to overturn it.

Calling one of them "the main caveat" makes a ranking the page does not show. A manager briefed
from At a glance alone would also miss the confounding caveat. The interpret cell states it, but
the summary is the cell the persona says it would repeat.

**Fix.** Name both assumptions in At a glance, about 25 words, which the budget needs a trim to
pay for. For example: "It rests on two assumptions the data cannot check: non-responders score
like comparable respondents, and no unrecorded factor drives both the offer and the score. A
hidden factor weaker than discharge risk could overturn it."

### Other persona flags checked for accuracy

These need no accuracy change. Each is a clarity point.

- **0.1711 against 0.173.** Both are correct. 0.1711 averages over these 3,051 respondents'
  characteristics. 0.173 (0.172772) is the population target over the law's respondents. A
  four-word gloss in the Details would remove the confusion.
- **0.0081 below both caps, yet "no patient reached a cap".** Both are correct. The caps apply to
  each chance separately, and 0.0081 is a product of two uncapped chances, so it is not a
  contradiction. A clause would help.
- **"cf_y 1.000 looks like a bug".** It is a clip, explained in the Details. A main-path pointer
  ("1 means at least all") is optional.

## Quiz grades (persona round 2, against the amended key)

| Q | grade | note |
| --- | --- | --- |
| Q1 | correct | `title`, `plan` |
| Q2 | partial | The number, the interval, and "sampling variation only" are right. The key's conditions are missing: valid only if non-responders resemble comparable respondents and no hidden confounder exists. `interpret`, which the persona cites, states both. |
| Q3 | correct | Both reasons are given, with supporting cells. |
| Q4 | correct | All conditions are named, and the uncheckable ones are right. The MAR wording omits "no unrecorded cause of both answering and the score", which is in `plan`. The page supports it, so I accept the answer. |
| Q5 | correct | It covers every key item, plus the assessment and generated-outcome settings. |
| Q6 | partial | It misses "a hidden factor as strong as discharge risk could erase the result" and "the checks give no pass or fail". The refutation item reads "prove there is no bias", which follows the over-broad n1 wording rather than "cannot detect a hidden confounder or MAR failure". These gaps trace to n1 and n4. |
| Q7 | correct | Both parts are answered, and "agree when" is in the right direction. It omits "it still needs missing at random", which is a minor part of the key. |

**Result: 5 correct, 2 partial (Q2, Q6).** Both partials trace to the summary leaving out the
confounding caveat (n4) and to the refutation caveat (n1). Fixing those should close them.
