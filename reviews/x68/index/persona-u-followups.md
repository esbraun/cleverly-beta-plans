# X68 item U: persona recheck, open flags for follow-up

Fresh data-scientist persona, one reviewer per page, on branch `claude/project-thread-tlozpn`
@ 4bd0a34b (cleverly-tmle). Full reviews: `reviews/x68/<page>/persona-u.md`. On every page, At a
glance gave the answer before any code, and Q2 and Q7 were answered correctly from cited cells.

The flag on this branch's own wording (schedules-and-intensity title: "no simulation study checks
the interval for the size of that extra" against the page's 400-draw check) is fixed in e0183a09.
The rest predate item U, and the three earlier rounds on each page left them open by the owner's or
Eric's choice. Candidates for X69 (the documentation review) or a page follow-up:

| page | blocking flags still open |
| --- | --- |
| population-impact | StudyProtocol fields (`treatment_versions`, `interference_unit`, `intercurrent_event_handling`) and "composite strategy" have no plain gloss in the protocol cell; "handled by another design" names no design; the 0.0045 smallest chance is called "thinner" with no verdict; `cf_d` has no plain scale |
| randomized-pilot | `scatter ~` column unread; `reduced_*` learners explained only in library terms; "out-of-fold predictions" defined late; the fitted-model variance claim's reason sits only in Details; `nuisance_models`; "remaining error", "stopping rule", "line search", `fluctuations` in the step-bound section |
| schedules-and-intensity | joint-raise extra (0.0175) only in failure-reading; max weights 6.8/8.7/14.3 have no verdict; model check is AUC only; "functional of the observed-data law" and "randomizer of known law" in outputs; protocol cell pulls `program.*` by index |
| model-based-over-time | why not TMLE uses undefined terms; note [2] "natural-treatment model" read before it is printed; `support` field never defined; protocol reading skips the assignment-not-receipt line and "composite strategy"; 1.50 (At a glance) against 1.66 (conclusion) gap |
| discharge-to-readmission | the censoring line of the estimate output is unread and looks like it contradicts "515 of 2,000 followed"; "remaining correction" in assessment-reading; the follow-up coding rules in the team-data comment have no reason |

Common tells: repeated "the data are simulated" or "no study covers" caveats, four-decimal
restatements of the output just above, "X, not Y" contrasts, "readings" as a noun.
