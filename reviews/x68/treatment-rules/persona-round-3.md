# Persona round 3 (fresh Opus medium reviewer, reader's view only): not passed

Quiz: Q1 to Q7 correct and supported. At a glance gave the answers before any code. Three rounds
without a pass, so the open flags went to Eric with a recommendation (decision card in the thread):
fix round 3's flags, state the method's limit plainly, run a fourth round, then the final accuracy
review. The recurring flag is a limit of the method, not of the wording: `cleverly` gives no
interval for the learned rule's gain over current practice, nor for the one rule you would deploy.

| flag | class | remedy |
| --- | --- | --- |
| what to tell a manager about rule against current practice | blocking | At a glance now says it plainly in its own paragraph: no interval for the gain over current practice (67.0%) |
| which rule 71.7% belongs to | blocking | At a glance: the average of ten versions, the guide to the one rule you would deploy, which has no interval of its own |
| how to judge "the fold rules settle" on real data | blocking | `identify-reading`: nothing checks the clear best rule directly |
| "the next section fits that rule" pointed to the wrong section | blocking | corrected to the section on scoring a rule on the patients who chose it |
| 0.039 has no scale; offer-side strength unclear | blocking | offer side reworded ("roughly how much better the confounder would predict who got an offer, beyond need and living alone"). No "13 times living alone": `example-notebooks.md` says to quote the tipping strength |
| `regimes.values[:, 1, 0]` if options change | blocking | retained: the comment says option 0 is the learned rule; a learned-rule fit has one option |
| rule-cell `edges` not listed for change | blocking | `data` comment lists the bands |
| no example of `StudyProtocol` fields | blocking | protocol comment lists every field |
| why the lottery is compared with no offers | blocking | `lottery-heading`: no offers means the same anywhere, while current practice depends on these staff |
| one-sided limits clause; fold-share digits | tell | shortened; digits removed |
| refute walkthrough; "where they are reported" | tell | retained: the persona of round 1 asked for each statistic's reading; the qualifier is the key review's correction |
| defensive caveats across the page | tell | retained: each sits where its verdict is read (probe, Details, generated tests) |
| "X, not Y" | tell | retained: each states the contrast the reader needs (not a clinical cut-off; given, not estimated) |
| table cell as a paragraph | tell | retained: the row compares the two studies' data |
| one-sentence paragraph in `assessment-reading` | tell | retained: the prose check's six-sentence limit split it |
| minor: consistency used in the protocol output before its definition; 10 other methods; "out-of-fold"; `identify` verb; filtered statuses; is 3.19 fine; CV-TMLE; probe path; "good enough" | minor | CV-TMLE expanded; the rest retained (library output, or said once elsewhere) |
| headings | heading | retained: plan 3.1 outline |

Main-path words after remediation: 2,578 of 2,600.
