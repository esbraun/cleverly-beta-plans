# Round 1 persona review (fresh data-scientist reviewer, reader view of commit 2abe80e4 + key-review fixes)

Verdict: fail (blocking flags open). Fixes in cleverly-tmle 3c513f5c.

## Blocking flags and fixes

| cell | flag | fix |
| --- | --- | --- |
| title | methods unnamed; which number to report | names the parametric g-formula as the headline and the blip model as the second method |
| plan | way out of the trap not stated | sentence: both methods adjust each offer for earlier flags and keep the early offers' effect through later flags |
| data-reading | `ate_` undefined | defined |
| association | "skip this cell" but it defined `OFFERS` | `OFFERS` moved into the data cell |
| protocol / output | intercurrent events, versions, consistency undefined | protocol-reading defines intercurrent events and versions |
| identify-heading | `identify`, regime/regimen/plan, units | plain meaning given; regime = plan; unit = patient |
| identify output | why the g-formula of six methods | the page models the symptoms; weekly-outcomes fits TMLE |
| identify-reading | "declared contact" | "an offer means the same contact for every patient" |
| gformula | why an offer model | it is read by the overlap check only |
| gformula | how to choose symptom models on own data | allow products and compare with a second method |
| gformula output | p-value of a mean | told to ignore it |
| gformula Details | is 373 of 400 acceptable | chance range 371 to 389 given |
| failure-heading | "process model" | heading renamed to "What goes wrong when the symptom models are too simple" |
| snmm-heading | "withheld" | "set to no offer" |
| snmm | name scheme `blip[...:1.0:...]` | code comment explains it |
| snmm-reading | five vs six rows | day-20 rows repeat one estimate; "five distinct effects" |
| compare | heading did not predict it; what is a large gap; which ATE to report | new heading "Compare the two methods"; printed gaps; rule of thumb against the interval; report the g-formula when they agree |
| compare | `RECOVERY_BOUNDS` for own data | comment "your score's known range" |
| assessment | weights for a method with no weights | heading "Check overlap"; weights from the offer models |
| refutation | why the blip model only | `refute(result, ...)` runs on the g-formula too |
| sensitivity-reading | no plain conclusion | "the answer holds only if no unrecorded cause is nearly as strong" |
| interpret | "more than half" not derivable; "start there" not estimated | snmm prints parts of the gain by offer and group (5.98 of 10.82); targeted plan not estimated, said |

Tells fixed: restated output in gformula-reading and snmm-reading trimmed; narration ("the next
section", "The section on a wrong process model shows") removed; "checks the numbers ... does not
validate" rephrased; overlap added to the conditions in interpret (now by reference to the list).

## Quiz (persona's answers, condensed)

- Q1 correct (title, plan).
- Q2 correct: 10.7 (9.5 to 11.8), 49 to 60; discharge offer 13 vs 2; later 2 to 4.
- Q3 correct, including the regression-on-flags point (association-reading, plan).
- Q4 correct: four conditions plus models; first three uncheckable (identify, interpret).
- Q5 mostly correct; flagged the `OFFERS` bug and `RECOVERY_BOUNDS` (both fixed).
- Q6 correct; added "not a targeted program" (fixed in interpret).
- Q7 correct: the 12.32 vs 10.82 gap visible without truth; `supported` gives no warning; shared
  hidden confounding not caught (sensitivity moves both). Asked how to tell which method is off
  (now answered in compare-reading).

## Structure

Persona's description matched the headings except: "process model" (renamed), "What each offer
adds" also held the method comparison (new heading), "Check the weights" (renamed). At a glance gave
the answer before any code.
