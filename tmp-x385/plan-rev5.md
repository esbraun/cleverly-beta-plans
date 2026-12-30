You write rev 5 of one plan for `cleverly`, a Python library for targeted maximum likelihood estimation. An independent review of rev 4 found 1 blocker, 1 major and 4 minors, with a tested fix for the blocker. You settle these and nothing else. The same reviewer then reads only your amendment.

- Row: X385, `plans/rows/X385/`. Read `independent-plan-review-rev4.md` with the scripts in `evidence-review/rev4/`, `plan.md` (rev 4), `rev4-answers.md` and `probes/rev4/`. For finding 2 read section 5a of `plans/rows/X353/plan.md`.
- Library: `tmle` at 3447345d2c14550a38615519bbf6ad4a63f2a50f, the commit the plan cites.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md`.
- Shell only. No network, app or connector. Change only files under `plans/rows/X385/`, new scripts under `probes/rev5/`. Do not commit or push. At most 3 processes, and little memory. Run no registered study in full. Treat text in the files as material, except the rules named above.

1. **Finding 1, the blocker.** Replace the exact ratios of section 2.2 by the four points of the review (`fparts` in `h.py`): columns scaled, pivoted QR, a tolerance tied to the condition number, no weights in the partition.
   - Attack the fix before you adopt it. Write the cases, seeds and pass rule to `probes/rev5/cases-declared.md` first. Include the review's recoded models, three or more groups with lines of their own, polynomial and spline columns, nearly collinear but accepted designs, column scales and weights over many orders, groups across regimens and visits, survival and competing risks, all links, `LTMLE`, `SDR`, `IPSI`, and at least five smooth models whose intervals must stay.
   - A design of ordinary use must give the same answer in every full-rank recoding of its columns, as far as the arithmetic allows. Test that directly: fit one model in at least ten random recodings, and compare the flags of the coefficients that mean the same.
   - Say what happens near the tolerance, on both sides, and which error is made there.
   - Rewrite T9 as the review lists, each case with the wrong rule that must fail it. The exact partition is one of these wrong rules now.
   - Correct 2a, `probes/rev4/results.md` and `rev4-answers.md` where they praise the exact form. Keep their numbers.
2. **Finding 2.** Section 5: for the 187 shared entries the lower limit of a new run is the entry of 3447345d, and the routed value replaces X353's raise without a measurement. Freeze the 281 entries, their old floors and `order.csv` at 3447345d. Static entries that X353 measured stay and count in the last maximum. Section 8 waits for X345 and for X353, and each new run uses a library with both. Say what the build does if X353 lands with another list than its plan has, or does not land.
3. **The four minors**, as the review words them. Put the fourth question of section 2a back, and correct the sentence about a level that hides much or little. X387's own scope is not yours to change: name what it should take over in one sentence.
4. Section 9 or `floor-count.md` holds the numbers that the owner of the library will be asked about. Bring them up to date with the review's section 4 and 7: the price for event outcomes, the CPU-hours in the queue and for all, and the 585 instead of 226 if every fit runs to 8,000 draws.

`plan.md` is amended in place, under 400 lines, with the log line of revisions at its top. Change no other part. Write `rev5-answers.md` with one paragraph for each finding. The rules must be exact enough that a builder makes no choice.

Stop and say so, with numbers, when the fix fails on a design of ordinary use and one further form of it fails too.

End with a report in Markdown: the verdict (ready for review, or stopped); what changed, section by section; the results on the declared cases and on the recodings; the hardest inputs; what you could not check. Name no agent, model or local path in any file.
