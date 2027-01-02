# X421: independent review of the build

**Verdict: clear.** 0 blockers, 1 major, 3 minors. The major was missing tests, and the reviewer added them. Read at cleverly-tmle `7d97554d`, on main `99dbbbdf`.

The change waits for X415's battery (PR 1405) to merge. Then it takes main, deletes its mark, and its own PR opens.

## Does it do what the rule says?

I added 70 rows of weight 0 to samples of 600. Unlike the copies in the battery and in the builder's tests, their doses lie far outside the sample (-9 to 14) and their outcomes are flipped. I compared each fit with the one that leaves them out
([far_doses.py](independent-review/far_doses.py), 3 samples a route, standard errors after the factor for n).

| route | main, points | build, points | build, standard errors |
| --- | --- | --- | --- |
| dose-response curve | .087 to .15 SE | 8.1e-7 SE or less | 2.3e-6 or less |
| dose-response curve in strata | .064 to .24 SE | 2.9e-6 SE or less | 1.2e-5 or less |
| shift policies, `ratio="density"` | .36 to .55 SE | 4.7e-6 SE or less | 1.1e-6 or less |
| continuous working model | .021 to .22 SE | 7.6e-7 SE or less | 1.3e-4 or less |
| longitudinal TMLE, density route | .089 to .95 SE | 2.4e-6 SE or less | 1.3e-6 or less |
| sequentially doubly robust, density route | .090 to .93 SE | 2.3e-6 SE or less | 1.3e-6 or less |
| shift policies, classifier route | .033 to .13 SE | the same | the same |

- What is left on the density routes is the learner's own tolerance. Labels and statuses equal those without the rows.
- On samples with positive weights only, all 21 fits equal main bit for bit, influence curves and labels included.
- **So the fault was larger than the row says:** near one SE when the excluded doses are far out, which is what trimming leaves behind. S3 stands for the release note, because weights of 0 are needed.
- With X415's battery in the tree, 134 cells pass, and the one failure is the expected XPASS of `("dose_response", "Z")`.

## Major, fixed

**1. Only the dose-response curve had tests that fail without the repair.** I removed eight of its masks outside that curve, one at a time. The builder's tests and the battery caught one, the mask in the density fit. They passed without the one in `msm_rule`, which the plan
calls necessary, and without those of the longitudinal and vector nodes. The reason: every padded row was a copy from inside the sample, which hardly moves the grid.

*Fix* (commit "Test every density route against excluded doses outside the sample's range", tests only): seven routes with excluded doses far outside, against the fit without them, and the memory bound of a panel. All seven routes fail on main. They take 3 seconds.
Most masks are doubled, once at the caller and once in the density fit, so removing one alone is harmless. Removing both fails the route's test, for the scalar, atom, vector and panel nodes.

## Minors, not fixed

2. `build_submodel` reads `getattr(data, "weights", None)` only because one test passes a stand-in without weights. The stand-in should have them.
3. `branch_ratio` calls `mixed_ratio` in two ways to leave out an argument whose default is the same value. One call is enough.
4. The zero-density refusal now has two texts, one of them only when some weight is 0. The longer one is right in both cases.

None changes a result. Take them when these lines are next edited.

## The classifier route

The plan left the classifier out, and the build respects that. It is the default of every shift policy, and it has its own fault of this kind: it reads the observed dose range from rows of weight 0. That is a new row, [X432](../X432/scope.md).

## Checks with no finding

- Departures: the working model's score guard and the assessment reader also read the changed densities, so including them is right.
- Two-phase data keep their own mask; the builder's four comparisons cover it. I did not repeat them.
- The docs state the rule, the alignment of the curves and the limit for replicate weights. All true.
- No study reruns: no registered study was found with a weight of 0 on these routes. CI runs the rest of the suite, which neither the builder nor I ran in full.
