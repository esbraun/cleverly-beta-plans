# X340: answers to plan review 5

Plan rev 7 answers [plan-review-5.md](plan-review-5.md). Code: cleverly-tmle branch `claude/project-thread-qairtg`.

| finding | answer |
| --- | --- |
| 1, blocker: both stand-ins are too large with a tree | **Fixed by option 2.** A scored follower with a raw 0 gives $R=0$ again. Three stand-ins each hid biased intervals on a law that the next review built, and $R=0$ is the limit of the ratio as $g\to0$, so a stand-in treats an exact 0 more leniently than a tiny number. The extra fit, the pooled share and `Mechanism.zero_filled` are gone from the code. The cost is stated: 1,190 estimates in the three registered cells, which mostly would have covered. Options 1 and 3 are in the rejected list with the reason |
| 2, major: no raw-zero gate can fail | **Fixed.** Z1a, Z1b and Z2 are gone. Z1 is the law of finding 1 at 4,000 rows, a clipped cell with that role's four gates: reference, control, withheld and old line. The design test turns its withheld gate red by leaving the rows with a raw 0 out of the curve. R4 reports the cost on law D and gates nothing |
| 3, minor: Z2 is not the law of review 4 | gone with Z2 |
| 4, minor: a second status passes the model check | **Fixed.** The internal `LTMLE` of the check runs with the mode `"off"`, so it files the statuses that main files, less the 5% one, which a helper reads. Test 12 has the second-status case |
| 5, minor: the harmful case has no bias | **Fixed.** Finding 11 and the docs page say that no biased contrast was measured |
| 6, minor: the pilot decides less than the plan says | **Fixed.** A red share or control returns "design review", the floor is .943 for every cell with a reference, and the design test holds the truths, the gates and the paired interval |
| 7, minor: missing tests | **Fixed.** The hazard test has a lone follower with a raw 0, its hand value ($R=0$) and the mutant that leaves the row out. The study has its design test. `_mode_ignoring_msm` is not restored: no code that a coefficient's warning reaches reads the mode, and the plan says so |
| 8, nit: the reference of the *tree* rows | **Fixed** in the heading of the table |
