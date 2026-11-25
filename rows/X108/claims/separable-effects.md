# Claim ledger: separable-effects

Main-path words: 2,050 before, 1,972 after (budget 2,000). No cell moved. After merging main
23324882, whose `identify-reading` (kept as main wrote it) now lists six conditions, the page is at
1,990.

| cell | claim (short) | fate |
| --- | --- | --- |
| title | numbers rest on conditions no data can check | kept (after the accuracy review: no ranking; the pointer to "Set up the analysis" dropped, `interpret` keeps one) |
| title | age and prior admissions capture every common cause of dose, leaving follow-up and events | kept |
| title | no unrecorded factor, such as frailty, affects both events | kept |
| title | each part of the pill reaches the other event only through its own event | reworded (restored after the accuracy review, as a condition of the supplement numbers) |
| title | supplement blocks only the potassium part | reworded (restored after the accuracy review) |
| title | only a trial giving the parts separately could test the supplement conditions | new in At a glance (from `identify-reading`) |
| title | same-month ordering gives -16.5; simulated truths covered | kept |
| association-reading | no simple comparison can estimate the supplement plan | reworded |
| protocol-heading | write the study description; it does not change the estimate; each result keeps a copy | reworded ("First," and "so a reader knows what was estimated" dropped; the latter is not a claim the reader needs) |
| identify-reading | two of the printed conditions carry most weight | superseded: main rewrote this cell (six conditions); the merge keeps main's text |
| estimate-reading | `followed` counts patients on the plan's dose still event-free and in follow-up in the last month; supplement 2,150 borrows one hazard from each group | reworded |
| estimate-reading | Note [1]: interval built on log-odds scale and turned back, stays in 0 to 1, can sit off-centre | moved to Details (new dropdown "how the intervals are built"; interval construction) |
| assessment-reading | correction step reached its target | kept |
| assessment-reading | `nuisance_models` records the fitted models | dropped (not a claim the reader needs; describes a stored attribute, not a reading of the check) |
| refute-reading | random doses mean -0.0020 as expected | reworded |
| data-heading | generator returns the true answers | reworded ("draws ... and the true answers" read as if the answers were drawn) |
| data-reading | example: day 70 for the death in row 0 | dropped (restated output; its assertion removed from `tests/unit/tutorial_semantics/separable_effects.py`) |
| assessment-reading | warning signs: a few huge weights or an effective sample far below the group size | dropped (not a reading of this output; `assessment-heading` defines the effective sample size and the reading reads the weights) |
