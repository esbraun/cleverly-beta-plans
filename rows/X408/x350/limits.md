# X350: limits, written before the final test

2026-12-30. The rule and the prototype (prototype.patch (`probes/prototype.patch` in the X350 commit), on cleverly-tmle `3896fb6b`) are fixed. The pilots (pilot.out (`probes/pilot.out` in the X350 commit), `routes-prototype.out`, `routes2-prototype.out`) used other seeds. The final test is final.sh (`probes/final.sh` in the X350 commit), run once, seed 20261231.

**The rule under test.** At the last horizon H, all followers at risk of a regimen have failed ("full"). A function of the estimates changes by A(j, s) when a follower fails of cause j at visit s, and by 0 when nobody fails. If the A of all the pairs (j, s) that the followers show are above 0, or all below 0, or all 0 while another A is not, the function has no interval (`constant_node_plugin`). Otherwise nothing changes.

**Part A: is what stays shown sound?** Closed form of the saturated estimator, equal to the library within 1.3e-4 (closed.out (`probes/closed.out` in the X350 commit)). 24 cells: 100, 600 and 2,000 people; 2,000 full samples each; an expected 1 or 3 non-failures at the last visit, so full samples are 37% or 5% of all.

**Part B: does the prototype do what the rule says?** 400 random fits by the iterated mean and 60 by the hazard model, on main and on the prototype, each beside a fit of "any event" on the same rows. 1 to 3 visits, 2 or 3 causes, weights with zeros, static and dynamic plans. Each is one sample drawn once.

| limit | must hold | if missed |
| --- | --- | --- |
| A1 | the functions that stay shown (one cause, a difference of two causes, the chance to fail at the last visit, and the first and third as differences between plans) cover at least .90 in every cell with 600 or 2,000 people | the plan stops |
| A2 | the same at least .80 in every cell with 100 people (small counts, not this fault: the pilot gave .83) | the plan stops |
| A3 | the total covers at most .05 in every cell. Otherwise the interval should not be withheld | the plan stops |
| B1 | no reported estimate changes its status or label, and no number moves by more than 1e-9 (main repeats itself only to about 1e-16) | the plan stops |
| B2 | in a sample that is not full, no function changes its number or status | the plan stops |
| B3 | in a full sample the total, its complement, its log, the sum over the causes seen, its difference between plans, the restricted mean that reads H and its difference, and the row of `incidence_total()` are all withheld | the plan stops |
| B4 | in a full sample the any-event fit shows none of the total, its difference, the restricted mean and its difference | the plan stops |

"Stops" means: no amendment of the limit and no second draw. The row then goes back with the numbers. A crash of a script is repaired and the same seeds run again; nothing else is.

**Price, reported without a limit.** The coverage of the intervals that the rule takes away although they often cover: the difference of two totals and the restricted mean. That choice is Eric's.

## Result, 2026-12-30: B1 is missed, the plan stops

The test ran once (final-closed.out (`probes/final-closed.out` in the X350 commit), iterated mean (`probes/final-library-iterated_mean.out` in the X350 commit), hazard (`probes/final-library-hazard.out` in the X350 commit)). A1, A2, A3, B2, B3 and B4 hold. **B1 is missed:** in 8 of the 60 hazard fits a reported number differs by more than 1e-9 between main and the prototype. In the 400 fits by the iterated mean none does.
