# X340: answers to plan review 7 and to the design review

Plan rev 9 answers [plan-review-7.md](plan-review-7.md) and [design-review.md](design-review.md). Code: cleverly-tmle branch `claude/project-thread-qairtg`.

## Plan review 7

| finding | answer |
| --- | --- |
| 1, major: the stop rule cannot be decided | **Fixed.** Section 2a says which draws count, asks for 1,000 of them, and gives a limit and a coverage line. C1 of `cumulative-bound-rate` was read on its first 1,000 declared draws (`evidence/census/c1auto.py`; each refit gives the committed estimate): .040 and .026 newly withheld, lower limits under .05. The row goes on and the cost is stated. The two sentences are corrected |
| 2, minor: two studies missing from the list | **Fixed.** `survival-ctmle` and `long-horizon-ltmle` are in the table, and `results.md` says "in the cells that ran" |
| 3, minor: two builders without the helper | **Fixed.** `scale_coverage_rows` and `t_band_rows` call `plugin_family` |
| 4, nit: the test does not compare the bands | **Fixed.** The status is put by hand on the seven shown estimates, and the rebuilt band equals the shipped one |
| 5, nit: no trace | the docstring says that every cause of the status is read past, and that a reader finds the draw by the estimates' status |
| 6, nit: cost | **Fixed**: 18 CPU-hours for the pilot, 35 for the declared run |

## Design review

| finding | answer |
| --- | --- |
| 1, blocker: C1, C2, C3 and C6 are too thin | **Fixed** as recommended: p .2 and 96,000 rows |
| 2, blocker: the pilot's floor decides on noise | **Fixed.** 4,000 draws and a floor of .938, at which the declared gate still passes with .91. All cells clear it together with probability .91 |
| 3, blocker: a second pilot reads old rows | **Fixed.** A block's name carries a digest of the cell, the stream, the draws, the library source and the study modules. `--stream` exists, and the tables hold both. Tested |
| 4: E1 passes with .89 | **Fixed.** 30,000 draws for E1 and E2, .997 at the computed .9373 |
| 5: D1 is not compared with the unclipped fit | **Fixed.** Its control has the paired line. No reference gate: the page says that the unclipped fit covers .93 there |
| 6: C4 would pass with a dead ratio | **Fixed.** `below_cut` is in every `withheld` and `derived` gate. The design test turns both red at a ratio of 1 |
| 7: one fit that raises stops the pilot | **Fixed.** Recorded, printed, and the cell goes back. `FAILURE_BOUND` belongs to the declaration, and the plan says so |
| 8, 9, 10, 12, nits | **Fixed.** All reasons are printed; "withheld" is any estimate without inference, and its status is recorded; the design test holds computed shares and controls; the test is in `tests/tiers.py` |
| 11, nit: cost | **Fixed.** A1 keeps its own fits for each estimate, so that no two cells share draws |
