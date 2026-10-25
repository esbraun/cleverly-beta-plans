# Persona review 2: schedules-and-intensity

Reviewer: a fresh Opus medium agent, given only the reader's view after the round 1 fixes (2,572
main-path words), the tells table, the data-scientist card and the guide's prompt. The prompt
added one sentence: "do not inflate a minor point to blocking".

## Blocking flags (5)

| cell | quoted text | why |
| --- | --- | --- |
| dose-heading, dose-data, plan | "The outcome is now a successful transition"; a second dataset; `medication_burden` | the second question switches dataset, outcome and covariates without saying why |
| dose-association | `LinearRegression().fit(dose_frame[DOSES], ...)` | why not a regression that adjusts for the covariates? |
| estimate-heading | "pick a model flexible enough" | no way given to check the treatment model |
| sensitivity-reading | "4.6 standard errors … only 0.2 standard errors" | corruptions of different sizes set side by side; no next step |
| data comment, estimate, dose-estimate, failure-mode | "drop every line that uses it" | following it deletes the result prints |

## Tells (9)

protocol-reading "Two lines decide what the number means"; estimate-reading "The summary above
them shows the setup"; the validation caveat explained three times; dose-data-reading and
association-reading restate printed numbers; dose-estimate-reading restates nine numbers;
failure-reading "costs precision" repeats dose-support-reading; refutation-reading "All six
readings look as they should"; method-evidence "this page's law".

## Minor flags (selected)

"ate" and "propensity score" in the key comment; "move only some patients"; "composite strategy";
"overlap" first used without tying it to positivity; dose-identify-reading "unchanged at it" is
imprecise, and reads as contradicting the Details ("never needs to compute"); "route"; no guidance
for effective n or the scatter ratio; "a confounding tool for recording errors"; interpret should
say that whether a nudge doubles the odds is a separate question; H2 headings after H3 children in
the second question; At a glance "more than the two raises give apart" gives no size; headings
"Set up the analysis" and "What the answer rests on" read as swapped.

## Quiz

Q1 to Q6 correct with supporting cells. Q7: (a) and (b) correct; (c), the larger weights and the
smaller effective sample size, missing (optional link to the interval width). Partly correct.

## Structure

Read as two parallel analyses then shared checks; mostly accurate. Mismatches: "Set up the
analysis" (only the optional description), "What the answer rests on" (also declares the
question), "The data" (setup first), "What if the records are wrong?" (also the confounder bound),
H2 sections of the second question. At a glance gave the answer before any code.

## Author's verdict

Not a pass (5 blocking, 9 tells, Q7 partly). All addressed for round 3: the second sample is
explained; an adjusted regression is shown and read (+0.0616, still short, no room for the doses
helping each other); a practical check of the treatment model (swap in a flexible learner); the
sensitivity reading says the two corruptions are not a ranking and names the next step; the
truth comments say which lines to edit; the tells removed; the dose sections nested under the
second question; Q7 (c) placed in failure-reading.
