# Accuracy review of the answer key, round 1, and the implementation review

## Key review (Opus medium, repository access): CHANGES NEEDED

| # | finding | remedy |
| --- | --- | --- |
| 1 | Q7's "instead" half cited the first fit's recursion; the page never tied the backward fit to early readmission | page: `team-identify-reading` now says how the backward fit handles early readmission; key grades on that cell |
| 2 | Q5: deleting "simulation only" lines broke the code (`horizons` below the marker; an unmarked `print` of `true_value`) | page: `horizons` moved above the marker; the print split and marked |
| 3 | "515 offered patients reached day 90" misreads `n_followed` (at risk entering the last interval) | page: `estimate-reading`, `assessment-reading` and the `assessment` comment reworded; callback pins 515 = offered with day > 60 |
| 4 | the binned survival cell fits saturated cell means, not logistic models | page: `method-evidence` reworded; ledger row 77 |
| 5 | generated-outcome verdict is descriptive because 20 < 400 draws, not because intervals are wide | page: `refute-generated-reading` reworded; callback pins `minimum_draws == 400` |
| 6 | weak sources on rows 29, 36, 37, 38 | ledger sources replaced with in-repo lines |
| 7 | missing ledger claims (four conditions at each decision; `prior_admissions` range); `readmitted_30` called a characteristic | rows 12a, 56a, 56b added; page says "recorded variable" |
| 8 | budget reason; why generated outcomes skip the team fit; plasmode also refuses clustered panels | review settings rewritten; page states the team-fit skip |
| — | in passing: weight-size explanation; "the same too-narrow interval"; bands' experimental mark; models not exactly correct | page reworded in each place |

## Implementation review (Opus medium): nothing blocking

| # | finding | remedy |
| --- | --- | --- |
| 1 | no test ran the generator's own team component against the truth | `test_the_generated_outcome_has_the_late_risk_as_its_mean`, with signs {0, 1} as mutation control |
| 2 | Monte Carlo tolerance ignored team clustering | tolerance from team means; comment corrected |
| 3 | the earlier-node test could not fail for its stated property | it now flips every team's sign and checks the earlier columns |
| 4 | inherited second strategy and rationale named a navigation decision, not the call | protocol overrides both; page and callback updated |
| 5 | probe divides by the team fit's SD for both ratios | kept: both SDs print 0.0258, so 0.7131 is unaffected (recorded in the key) |

## Key review, round 2: CHANGES NEEDED on three small items, everything else approved

| # | finding | remedy |
| --- | --- | --- |
| 1 | `team-data`'s bare `# simulation only` left an unmarked line that reads `team_truth` | marker now says "to the end of the cell" |
| 2 | deleting `association`'s marked lines joined the output onto one line | the true value is appended to the printed line by one marked line |
| 3 | ledger row 54 said five changed fields | six, the condition reasons included |

The reviewer confirmed Q7 and its grading rule, Q5 in the other cells, every corrected reading, the
review settings and the revised ledger rows. With these three fixes the key stands approved for
round 1.

## Final accuracy review, round 1 (fresh Opus medium, repository access): FINDINGS OPEN

All seven persona quiz answers graded correct.

| # | finding | remedy |
| --- | --- | --- |
| F1 | "rerun with 400 for a pass or fail": no study row covers a fit with several checks, so 400 also reads descriptive | page corrected; library evidence text fixed (`refute.py`) and tested in `test_longitudinal_generated_events.py`; callback pins the text |
| F2 | "record a leaver as of their last check" contradicts the reference (both conventions biased) | page now says why the day is refused |
| F3 | weight rule of thumb unsourced; weights cannot exceed 100 here | replaced with the floor reading and the 5% attention rule |
| F4 | the weight check's limit was dropped without a reason | restored |
| F5 | E-value is a worst case, and its treatment link is prevalence among the offered | "could"; "twice as common among offered patients" |
| F6 | time zero is the discharge order, not the offer | corrected |
| F7 | follow-up columns record the next check after each decision | comment corrected |
| F8 | cross-fitting "needs" read as a statistical requirement | stated as where the evidence is |
| gaps | ledger rows missing or stale; dropdown count | "Ledger revision" section added to the key; dropdown 98 words |

## Final accuracy review, round 2: PASS

The reviewer confirmed F1 to F8, the 0.7 to 1.3 range, ledger rows 92 to 111 and the fates of the
changed rows, and that a fit a study row covers keeps the old evidence text (now pinned in
`tests/unit/test_check_summaries.py`). Row 46 was dropped in round 3's edits and restored here.

## Pass criteria

| criterion | state |
| --- | --- |
| mechanical report | gates pass, 2,597 of 2,600 main-path words |
| blocking flags | round 3's flags remediated without a fourth round, on the recommended option of the card put to Eric after three rounds |
| tells | retained instances and reasons in persona-round-1.md and persona-round-2.md |
| quiz | Q1 to Q7 correct in all three rounds, graded against the key by the accuracy reviewer |
| At a glance | the answer was found there in all three rounds |
| accuracy review | no finding open |
| claim ledger | every claim has a fate; dropped claims have reasons |
| tests | targeted fast and slow runtime tests, the link test and the dataset and refutation tests pass; CI runs the fast suite and `nox -s docs` |
