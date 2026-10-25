# Persona review 3: schedules-and-intensity

Reviewer: a fresh Opus medium agent, given only the reader's view after the round 2 fixes (2,583
main-path words), the tells table, the data-scientist card and the guide's prompt verbatim.

## Blocking flags (11)

| cell | quoted text | why |
| --- | --- | --- |
| title | "twice as likely as now, against the other schedules, to pick the high one" | reads as a doubled probability; the page doubles odds (an accuracy error introduced in round 2) |
| title | "That is 0.0175 more than the two raises give apart" | stated as fact, without its interval or its `experimental` status |
| data | "(ipsi: incremental propensity-score intervention)" | "propensity score" never defined |
| protocol | `navigation_protocol()`, `program.intercurrent_event_handling[0]` | copies values I cannot see; dose-protocol has no own-data hint |
| estimate-heading | "check that the estimate barely moves" | no next step if it moves |
| dose-association-reading | "a straight-line model has no room for the two doses helping each other" | why not a regression with an interaction term? |
| dose-support-reading | "No fixed limit marks a weight as too large" | what effective sample size should worry me? |
| sensitivity-heading | "The tool is named for confounding …" | is there any check of the untestable assumption? |
| sensitivity | "0.1 is the share of patients in the swap tail" | "swap tail" undefined; no guidance on sizes for my data |
| sensitivity-reading | "moves the high-odds estimate by 4.6 standard errors" | does the conclusion survive? |
| sensitivity-reading | "bound on a missing confounder does not apply" | what the bound is, and why it cannot apply |

## Tells (6)

plan "The graph shows what we assume causes what."; protocol-reading "The next step defines
'consistency'."; dose-support-heading narrates the output; dose-support-reading and failure-reading
restate printed numbers; refutation-heading "the code's comment says what each should show".

## Minor flags (selected)

0.17 is the simulated truth, not estimated; W set wording; "ate" not spelled out; "identify";
`condition.split`; "functional of the observed-data law"; supported rows with experimental bands;
the probe path; `row.guaranteed`; "nuisance"; Details "never computes the original dose" reads
against the invertibility condition; "patients like each one"; "route"; refutation gives no next
step; repeated simulation caveats; truth lines not all marked.

## Quiz

Q1 to Q7 correct with supporting cells, Q7 with all three grading points. Q2 notes the title's
"twice as likely" would have misled.

## Structure

Read as answer, framing, question 1 end to end, question 2 end to end, shared checks,
conclusions, evidence. Mismatches: "Describe the study", "Declare the question and what it rests
on", "Set up the dose analysis" (only the protocol), "What if the records are wrong?", H2 against
H3 steps between the two questions. At a glance gave the answer before any code, with the two
defects above.

## Author's verdict

Third round without a pass: 11 blocking flags and 6 tells open, the quiz now fully correct. Per
the guide, reported to the maintainer with a recommendation (decision card in the N4 thread).
The two At a glance defects are accuracy errors and are fixed regardless.

## Quiz cells cited (added after accuracy review 2)

Q1 title, plan, dose-heading, interpret. Q2 title, estimate-reading, dose-estimate-reading,
interpret. Q3 association, association-reading, dose-association, dose-association-reading. Q4
identify-reading, dose-identify-reading, refutation-heading, sensitivity-reading, estimate-heading,
interpret, assessment, dose-support. Q5 data, association, protocol, identify, estimate, dose-data,
dose-identify, dose-estimate, failure-mode, sensitivity. Q6 interpret, refutation-heading,
sensitivity-reading, failure-reading. Q7 failure-heading, failure-mode, failure-reading and its
Details, dose-association-reading, dose-support-reading.

## Disposition

Every blocking flag and tell above was fixed before accuracy review 2, which checked the fixes
(`accuracy-2.md`). No flag is retained. No fourth persona round ran: the decision card's
recommended option was to fix round 3, run the accuracy check and open the PR.
