# X339: answers to the independent challenge of the plan

The report is on the branch `claude/x339-independent-plan-review` (`e48b5a0c`), on [plan.md](plan.md) rev 3. It rates its findings 3 blockers, 5 majors
and 2 minors. Its separate check counted 0 blockers and 2 majors, and advised an amendment without a repeat. The text of that check
was not in git when rev 4 was written, so this page does not say which two are the majors. The plan's session checked each
finding against the code at `45645f68` and answers all ten. The report's exact designs were rebuilt from their formulas ([joint.py](evidence/joint.py)).
The rare-site law of B2 and the 22-of-30 example were checked by their arithmetic, not run.

| finding | what the code shows | rev 4 |
| --- | --- | --- |
| B1. A nearly collinear site direction passes C | true for a site part of 3e-5 or less, which the fit accepts | adopted: C uses singular values (section 3, item 1; tests 3 and 12) |
| B2. A law just above .75 can cover below .46 | true, with a rare kind of site that the sample misses. Every cluster floor has this limit | adopted as wording: D is a screen, not a promise (sections 1 and 7) |
| B3. Weights that differ by 5e-13 pass B | true, and harmless: the coefficient moves by as little | the tolerance stays, is stated, and is tested on both sides (section 2a, question 4; test 2) |
| M1. D does not measure variation within sites | true. A balanced site sign with 1% noise in one site passes C and D. It covers .945 and .951 in 2,000 draws | the claim that D closes C's edge is withdrawn. No threshold is added, because no shortfall and no study supports one (section 1; test 3) |
| M2. The admitted models are wider than the measured one | true. A site difference between the arms passes a check by arm | adopted: C reads both arms together. The other four-term models are named as an extrapolation (sections 1 and 7; test 3) |
| M3. The support-label test can pass before the change | true: the label is experimental in 12 of 12 fits with the entry in force | adopted: section 1 says what the user sees, and test 2 asserts the reason and the status |
| M4. Callers and readers are missing | true. The call of the classifier by itself for strata would have raised | adopted: section 2a and test 9 |
| M5. No recorded-before entry | half true. `package_kind` is recorded and can change. A second ledger row is forbidden, since the study waits for a rerun | the pending row and its note name the column (section 5) |
| m1. Tests that do not isolate their mutation | true for tests 2 to 5 and 8 to 12 | adopted: section 4. Test 6 stays a route case |
| m2. The denominator and precedence are too absolute | true | adopted: sections 1 and 2 |

The cutoff of .75 stays. The report shows that it drops some good designs and keeps some bad ones, and names no better value.
