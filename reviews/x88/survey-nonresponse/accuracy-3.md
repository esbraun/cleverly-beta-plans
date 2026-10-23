# Accuracy review, round 3: survey-nonresponse.ipynb

Inputs: branch `claude/project-thread-qoefkt` (round 3, notebook re-executed), reader view
`round3.reader.md`, `key.md`, `persona-3.md`. I diffed round 3 against round 2 and checked each
changed sentence. The weight claims were recomputed from my round-1 reproduction of the fit, using
the same seed and n.

Result: no accuracy finding is open. n1 to n4 are closed, and so is the Q6 cell citation in the
key.

## Round-2 findings

| finding | status | check |
| --- | --- | --- |
| n1 refutation caveat | closed | "These checks test the method, so they cannot detect a hidden confounder or a survey that is not missing at random" is right, and it no longer claims that the placebo check is blind to pipeline bias. |
| n2 cap cost | closed | "If many patients sat at a cap, the capped weights would bias the estimate" is right (truncation trades bias for variance). |
| n3 "below it" | closed | "0.688 below that prediction" now refers back to the missing-at-random prediction. "If the other non-responders score as predicted" carries the usual-support condition. As shown in round 2, the claim is exact for any pattern of navigation-arm shifts, given that condition. |
| n4 both assumptions | closed | At a glance names missing at random and no unmeasured confounding. "A hidden factor weaker than discharge risk could overturn the answer" matches the bound: cf_y 0.99 with cf_d 0.2 crosses zero. |
| key Q6 citation | closed | Q6 now cites refutation-reading and title. |

## New or changed prose

All correct.

- **data-reading.** "About a quarter of the scores are missing": 949 of 4,000 is 0.237.
- **protocol-reading.** "In real data a death gives a recorded score without a survey. Whether a
  score is recorded would then depend on survival, which this fit's response model does not see."
  This matches the composite strategy in `docs/examples/index.md`.
- **identify-reading.** The two positivity conditions, "a real chance of each option and of
  answering for every kind of patient", match the identify output: offer positivity, and response
  positivity at each arm the target evaluates.
- **estimate-reading.** "Its interval contains the true 0.1466" is right: (0.1376, 0.1581).
- **assessment and assessment-reading.**

  > "Still, the largest weight on a respondent is 41.2, and only 3 of 3,051 respondents carry a
  > weight above 20, so no handful of respondents carries the estimate."

  I recomputed the respondents' weights 1/(g_A π_A):

  | measure | value |
  | --- | --- |
  | weights above 20 | 3 |
  | weights above 10 | 13 |
  | maximum weight | 41.19 |

  | arm | top three weights' share | top 1% share | Kish ratio |
  | --- | --- | --- | --- |
  | usual support | 2.6% | 6.4% | 0.61 |
  | navigation | 0.6% | 2.5% | 0.94 |

  "No handful of respondents carries the estimate" is a fair plain reading. Weight share is not
  influence, because influence also scales with the residual, but no reading the page could print
  contradicts the sentence.
- **sensitivity-reading.** The rewording is not substantive. The numbers are unchanged and
  correct.
- **bound-heading.** "The share of the variation in the correction weights that only it adds.
  Those weights come from each patient's chances of the offer and of answering" is a faithful
  plain form of the joint representer share.

## Persona flags with an accuracy side

- **assessment output, "PASS: the targeting step solved the estimated efficient score equation"**
  (the persona's only blocking flag). This is a reading gap, not an error. An accurate plain
  reading would be: "The last line confirms that the correction step did its job: after it, the
  weighted average of the respondents' prediction errors is zero, as the method requires." Avoid
  "the estimate is right" or "the model is correct", which this check does not show.
- **At a glance.** The persona suggests "below the 0.727 the model predicts for them" and "if the
  usual-support non-responders score as predicted". Both are accurate, and either may be adopted.
- **failure-reading.** The persona notes that the reason for "still needs missing at random,
  because answering depends on the offer" sits only in the Details. The statement is correct. A
  short main-path reason is optional and would be accurate: "so the respondents are not a fixed
  group chosen before the offer".
- **0.1711 against 0.173.** Both are correct: the sample target and the population target. The
  gloss is optional.

## Quiz grades (persona round 3, against the key)

| Q | grade | note |
| --- | --- | --- |
| Q1 | correct | at-a-glance, plan |
| Q2 | correct | Effect, interval, and "sampling variation only" are given. It names the two uncheckable assumptions by reference to Q4, which lists them. |
| Q3 | correct | Both reasons, with cells. |
| Q4 | correct | All conditions are listed, and the uncheckable ones are right. The MAR wording again omits "no unrecorded cause of both answering and the score" from `plan`. I accept it, because the page supports it and the core definition is right. |
| Q5 | correct | Every key item, plus extras. |
| Q6 | partial | The answer has the respondents' effect, MAR, deaths and post-offer variables, the refutation checks' blind spot, one sample, the E-value, and the model checks. It misses two key items: "a hidden factor as strong as discharge risk could erase the result" and "the checks give no pass or fail". Both are on the main path: title, bound-reading, interpret, refutation-reading. This is a reader omission, not a page gap. |
| Q7 | correct | Complete, including "still needs missing at random". |

**Result: 6 correct, 1 partial (Q6).** The page states the missing Q6 item in At a glance ("a
hidden factor weaker than discharge risk could overturn the answer") and in interpret. I see no
page change that would make it easier to find. My recommendation is to record Q6 as supported by
the page and not as a page failure. Whether that meets the pass criterion is the coordinator's
decision.
