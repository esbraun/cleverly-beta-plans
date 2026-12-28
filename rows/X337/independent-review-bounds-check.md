# X337 check of the independent review of the bounded walks

| finding | reported | checked | state |
| --- | --- | --- | --- |
| Per-horizon fallback is accepted without a check of its event likelihood | major | real, minor: the text promised too much, the estimates are right | repaired in the text, pinned by a test, no change of code |
| The bounded tests pass when the event likelihood is replaced by the old walk loss | major | real for the solver, major as a test gap; one of the tests now catches the full replacement, but only by its direct check of the formula | repaired with tests |
| Two sentences on the quasi-binomial loss near a bound are not generally true | minor | real, minor | repaired in the text |

**No estimate and no converged flag changes.** The repair touches docstrings, one comment, one documentation page and tests. The parsed code of `hazard.py` without its docstrings is equal before and after. The 10-hour study can start on the code as it is.

The check read branch head 3c04a6b57cbe, which contains commit d6dc58b6. The repair is `x337b-fix.patch` and applies to that head.

## Finding 1: the fallback has no limit

The finding is real at the branch head. The review's one-visit example converges with a loss more than 5% above its start and returns 14/40, which is the correct arm mean.

A limit in code would do harm. I searched small samples for converged fits that took the fallback and ended more than 5% above the start. Seven simulated laws with 80 to 300 rows, bounds that bind, weights, clusters or two causes gave 3,797 converged fits. Of these, 117 were such fits.

- **Refusing the fallback at the limit loses all 117.** None of them converges any more.
- **The estimates are as good as those of the Newton step without a limit.** Bias and coverage of the two agree closely in each law. In the law with the most cases (62 fits, one visit, 80 rows, uneven weights) coverage of the two arms was .89 and .81 for both. All converged fits of that law had .88 and .75.
- **One law looked bad and was not.** With a bound below the true hazard, 100 rows and strong confounding, 18 such fits covered the control risk in 17% of cases, against 82% over all converged fits of the law. The same 18 samples without a binding bound gave the same bias (-.194 against -.193) and the same coverage. The samples are extreme, and the fallback did not cause the error.
- **The two routes do not always reach the same root.** The largest difference was .157, in the one-visit law with 80 rows. Neither route was better on average.
- **The registered study does not meet the case.** In 300 calibration draws (600 walks) every walk converged, none took the fallback, and the largest loss ratio was 1.0009.

A statement in the documentation is therefore enough. The repair says where the limit applies and that the fallback of a bounded fit has none. A test pins the review's example, and it fails if someone adds the limit to the fallback.

## Finding 2: the tests did not separate the two likelihoods

At the reviewed commit the finding is as reported. The branch head already has two of the requested tests: the event loss against a likelihood computed by hand, and the early end of a fallback that stands still. No test at the head showed that the solver needs the event likelihood to converge. Two mutations of the one-step walk also passed all bounded tests.

| mutation | tests at the head | tests with the repair |
| --- | --- | --- |
| event likelihood replaced by the walk loss | 1 fails (formula only) | 4 fail |
| one-step candidate reads the walk loss | none fails | 1 fails |
| one-step trace records the event likelihood | none fails | 1 fails |
| fallback refused at the limit | none fails | 1 fails |
| early end of a still fallback removed | 1 fails | 1 fails |

The separating draw is the one the review gave: seed 1074, upper bound .12. Both algorithms converge on it, and neither converges with the old loss.

## Finding 3: the quasi-binomial loss

The finding is real. The loss is negative on seed 1074 and rises there by more than 5% of its size on the way to the right solution. So it neither grows without limit in general nor falls with every update. The text now says that it can take either sign and can change by much near a bound, and that the update solves its score.

## Does a diverging fit newly read converged?

I could not find one.

- **Known false roots.** Among 10,003 draws of the rare-event tree law, 84 reach a risk above .5 when the limit is removed. I refitted these 84 under nine sets of bounds and without bounds, with both algorithms. None of the 1,680 fits returned a risk above .35.
- **Weights, clusters and competing causes.** Of 3,697 further draws, 11 had a false root without the limit. Six sets of bounds on each gave 66 per-horizon fits, 57 converged. The largest risk was .28, and that fit ended below its starting loss.
- **Random designs.** Of 1,766 designs, 1,514 converged, and 101 of these did not converge under the old loss with the old limit. Coverage of these 101 was .85 and .93, against .87 and .89 over all converged fits. The largest error was .24, within the range of the other fits (.39).

One newly converged fit moved from .045 to .104 where the truth is .047. Its declared bound at visit 3 lies below the true hazard, and the fit makes up for it at visit 1, where the largest hazard rises from .33 to .38. This is the effect of a wrong bound, not a run to a hazard of one.

These searches do not prove that 5% is safe for every input. The limit on a large bounded group beside a small free group is already stated on the page.

## Checks

9,119 related tests pass, including the documentation tests. Ruff and mypy pass. I did not build the documentation site, run the full suite or run the registered study.

The commit may merge from the review's side, with the repair of the texts and tests.
