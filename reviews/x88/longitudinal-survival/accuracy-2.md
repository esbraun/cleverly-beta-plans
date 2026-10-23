# Accuracy review, round 2: longitudinal-survival.ipynb

Reviewed cleverly-tmle branch claude/project-thread-rhauxq @ 799c777. Fresh reviewer. Summary of its
report.

Verdict on the key: approve with amendments (Q6 still carried the round-1 wording; seven ledger rows
misstated the page). No claim of the old notebook was lost without a ledger entry. No estimate moved:
every numeric token of the stored outputs matches base b0a533eb apart from roundings and the per-100
conversions, which are correct.

Round-1 findings: 1, 2, 4, 5, 7 (layout), 8 to 13 fixed. 3 partly fixed (main text still said only a
simulation study backs a verdict). 6 over-generalised to plasmode. 7 regressed ("health schedule").

No major findings. Minor:

1. refute-generated-reading: 20-refit verdict is descriptive because no verdict is stated below
   400 refits (`validation/_readings.py:38`, `refute.py:4060-4066`), not only because of width.
2. generated-heading: the recoding of real events as leaving follow-up applies to `dummy_outcome`
   and `simulated_outcome`, not plasmode (`refute.py:2205-2221, 2445-2524`).
3. data comment: "health schedule" typo.
4. contrasts-reading: "differs ... by sampling variation" asserts a cause one sample cannot show.
5. refute-limits: "Four checks" then names five.
6. identify-reading: consistency kept only the "same contacts" half; the recorded events must be
   those under the schedule followed.

All six were fixed in cleverly-tmle 33fed3f, and the key amended.
