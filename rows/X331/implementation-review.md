# X331 implementation review

2026-12-25. A reviewer who did not write the code read cleverly-tmle `102bf605...2a11b1fc` against plan rev 6. Result: 0 blockers, 2 majors, 10 minors. All twelve are answered in the next commit of `claude/project-thread-bfil0o`.

| # | severity | finding | answer |
| --- | --- | --- | --- |
| 1 | major | a known regime's value beside the optimal rule read the optimal rule's reason, which is false for it | it has its own reason ("No registered study"), as does the natural course. It stays `experimental`: the withdrawn row was its only row with known treatment probabilities. A test covers both |
| 2 | major | the user guide and the reference index said that some limits of the optimal value are licensed | corrected |
| 3 | minor | roadmap, registry comments and two docstrings described the old rows or the old interval | corrected |
| 4 | minor | the first-order step is too small for an odds ratio with the optimal value on top (.50 for .63 at .90 against .80) | stated in the reference page. The term left out is of second order in the regret |
| 5 | minor | no test of the allowance with one outcome model per arm | added, against models refitted by hand; the reviewer's mutation fails it |
| 6 | minor | no test that a band stays in the range | added |
| 7 | minor | no test of the moved MOVER contrast | added |
| 8 | minor | the page quoted 3% to 17% for a selecting learner, and the test ran one effect | the test runs three effects, and the page quotes them: 2%, 5% and 20% |
| 9 | minor | two reasons for the label in the docs | one reason everywhere, the plan's |
| 10 | minor | the ledger did not say that the EP reading is at another sample size | stated, with the .02 named as computed |
| 11 | minor | two estimates that share one regret widen both ends | stated in the reference page; it is conservative |
| 12 | minor | the retarget's label was not tested | added |

The reviewer compared the p-value with the interval at 8 levels on every scale and found no disagreement, and checked by mutation that the averages, sides, scales and clamps are tested.
