# X361 independent plan review, reading of rev 2

**Verdict: cleared. Build with the limit of four, once the owner has answered assumption A.** 0 blockers, 0 majors, 2 minor, no further round.

Read: the change from rev 1 to [plan rev 2](plan.md) (`9ff80cb8`), its [check](independent-plan-review-check.md) and new
probes. The library changes from `f692d5fe` to main do not touch the DR-TMLE files or the width reader.

| finding of rev 1 | state |
| --- | --- |
| 1, blocker: foldwise fits | closed. §2 step 2 exempts them before any width is read, with a mutation control for both probability sources |
| 2, major: the default | closed. The table in §1 gives it. This review was wrong on one point: a bare two-arm `DRTMLE()` is refused, because its estimands include ATT and ATC. The default with `estimands=("ate",)`, and the three-arm default, are the cases that matter |
| 3 to 6, minor | closed, with the correction below |

## The three questions

**1. Four or twenty? Four.** The plan's grid makes one slot flexible at a time. A user who sets one learner everywhere makes all three
flexible. [all_slots.py](independent-review/all_slots.py) does that: in sample, wrong main-effects outcome model, 300 draws a cell, 1:1
trial or law `two`, estimated probabilities (Monte Carlo SE .013 at .95, .020 at .857; [all cells](independent-review/all_slots.txt)):

| law, n | plain TMLE | 4 pieces | 10 pieces | 20 pieces |
| --- | ---: | ---: | ---: | ---: |
| trial, 300 | .960 | .963 | .950 | **.850** |
| trial, 500 | .957 | .957 | .920 | **.857** |
| trial, 1000 | .940 | .923 | .940 | .920 |
| `two`, 300 | .967 | .970 | .940 | **.803** |
| `two`, 500 | .943 | .943 | .940 | **.900** |
| `two`, 1000 | .970 | .950 | .933 | .940 |

SE over spread at 20 pieces is .724, .734, .840, .642, .798 and .980. In the trial at n = 500 all 300 fits with 20 pieces read `supported` today
and 257 cover, so a limit of twenty would keep a wrong label. Ten is marginal there: 276 of 300, SE over spread .895. At four that ratio is .924
or more in every cell. With declared probabilities 20 pieces also fail on law `two` (.764 at 300, .893 at 500).
A fixed twenty does have d/√n going to zero, but at n = 500 it is .89 for each slot. So four does buy something measured.

**2. The cells at .945 and .935.** No finding. They are the lowest of 12 estimated cells of 200 draws; .935 is one Monte Carlo SE below .95.
Rev 1's review ran the .935 setting on other seeds: 107 of 110. Together 294 of 310, .948. SE over spread is .988 and 1.080. Keep both exempt.

**3. The table on the ATE.** Right, see finding 2 above.

## Minor, for the build

1. §2 and §5 say that 5 to 20 pieces show no measured fault. Correct it to "with one flexible slot at a time", and cite the table above.
   The same sentence in finding 3 of [the first review](independent-plan-review.md) is corrected by this page. Drop the option of twenty.
2. Use the trial at n = 500 with 20 pieces in all slots as one more test of the label: `supported` before, `experimental` after.
