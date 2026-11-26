# X122 (d) answer key: `ranking-exposures`

New page, so the claim ledger lists the page's own claims (no prior version).

## Q7

Why does navigation's estimate change between the two runs, and which one answers the plan's
question? (Cells: `chain-heading`, `chain`, `chain-reading`, `plan`, `data-reading`.) Answer: the
first run adjusts navigation's fit for the follow-up booking, which the offer causes, so it holds
bookings as they were and leaves out the visits navigators book (true 0.0165); the second stops
adjusting for the other practices and estimates what offering navigation would do (0.059, 0.032 to
0.086; true 0.0506). The second answers the plan's question. Holding a later practice fixed can
also add bias when something unrecorded drives that practice and the outcome.

## Q1 to Q6

1. Which of five discharge practices, if given to every patient, would change the share staying
   home 30 days (`title`, `plan`).
2. Booking a follow-up visit +0.089 (0.062 to 0.117); medication review +0.044 (0.017 to 0.071);
   navigation with the bookings it brings +0.059 (0.032 to 0.086); teach-back and home-health
   referral no detectable effect (`title`, `estimate-reading`, `chain-reading`, `interpret`).
3. Teams gave practices to patients by risk: referred and navigated patients had higher
   discharge risk and are readmitted more anyway, so home health looks harmful (-0.133) and
   navigation harmful (-0.028) (`association-reading`).
4. Per practice: no unrecorded common cause of that practice and staying home; overlap; one meaning
   of each practice; no interference; for navigation's default fit also no unrecorded common cause
   of booking and staying home. Only overlap is partly checkable (`identify-reading`,
   `assessment-reading`).
5. The `make_discharge_practices` line (load own data), `candidates`, `covariates`, the outcome
   name in `arguments`, the learners, and in `chain` the practice listed as coming first (`data`,
   `identify`, `chain` comments).
6. Not: that rows are shares of one total or add up; that the order is by size; that the adjusted
   p-values guarantee no false lead; that navigation's effect is robust to a confounder as strong
   as discharge risk; that one simulated draw shows the method works (`estimate-reading`,
   `interpret`, `multiplicity-reading`, `sensitivity-reading`).

## Claim ledger (new page)

| cell | claim | evidence |
| --- | --- | --- |
| title | booking 0.089 (0.062, 0.117); review 0.044 (0.017, 0.071); navigation default 0.030, adj p 0.0794; second run 0.059 (0.032, 0.086); truth 0.0506 | `estimate`, `chain` outputs; `discharge_practices_truth` |
| plan | graph: W to all; navigation to booking to Y; teach-back, home health no arrow | `src/cleverly/datasets/discharge_practices.py` law table |
| data-reading | two truth columns differ only for navigation (0.0165, 0.0506) | `data` output; `test_the_other_practices_need_not_adjust_for_one_another` |
| association-reading | home health -0.133, navigation -0.028; risk 0.580 vs -0.282 | `association` output |
| identify-reading | 50 fits; conditions per practice; extra booking condition for navigation's default fit | `identify` output; review finding M1 |
| estimate-reading | all five intervals cover; nulls adj p 0.7214; sorted by adjusted p; BH condition | `estimate` output, note [2]; validation-methods.md |
| chain-reading | 0.059 covers 0.0506, excludes 0.0165; booking 0.0892 vs 0.0893; first interval also covers 0.0506; missed on 254 of 400 draws | `chain` output; probe sweep.log |
| assessment-reading | home health thinnest overlap 0.0070, 0.0448 below 0.05, 54%; simulated-confounder check not run | `assessment` output; `ranking.assess()` |
| sensitivity-reading | rv 0.094, 0.050, 0.063; bounds 0.042-0.137, 0.012-0.076, -0.088-0.206; weight side 0.195 | `sensitivity` output |
| multiplicity-reading | raw 0.0477 vs adj 0.0794; 33, 20 of 400; FDP 0.0158 (SE 0.0035) vs 0.02; no study (X125) | `multiplicity` output; probe sweep.log |
| refutation-reading | placebo near 0 (0.0061 booking); noise <= 0.0002; subset vs expectation; all descriptive | `refutation` output |
| method-evidence | studies listed use other laws; no study of the adjustment | method-evidence pages |

## Ledger notes after the reviews

- Plan rev 2 m5 (the outcome model matches the law for the default fit; the second fit's outcome
  model is slightly off): dropped. The page makes no claim that any model is right, so there is no
  claim to scope; adding one would only add words to the main path.
- Round-1 persona flags and the implementation review's 13 findings changed: units in percentage
  points; At a glance leads with the main condition; `psi` relabelled; adjustment sets printed from
  the result; second-run navigation overlap added; robustness at the 95% limit explained; both
  single-draw relations qualified "in this sample" (the sweep records 266/400 and 304/400); the BH
  bound stated with its condition; the controlled-direct-effect link corrected.
- Persona round 3 (fresh reviewer, all seven answers correct) still raised seven blocking flags,
  so the reader review ends without a clean pass after the three rounds the guide allows. All seven
  were fixed in the final build rather than left open: TMLE defined in At a glance; At a glance no
  longer names "the first ranking" or "the plan's question" before they appear; "confounder" tied to
  the plan's U; the folds explained in the estimator comment; the overlap reading gives a verdict;
  the weight side defined as sharpening the prediction of who got the practice (wording from
  `docs/user-guide/sensitivity.md`); the sensitivity reading opens with who survives the benchmark.
  Also: "law" replaced in method-evidence, two repeated caveats trimmed, the chain comment moved to
  the covariates line, a clause that a row is not predictive feature importance. Main path 1,961
  words. Left as is: the single-draw qualifiers the accuracy review required (fewer than 90% of
  swept draws), and the FDR condition in the estimate output's note, which the library prints.
