# X426 rev 2 — ready for amendment review

**Google pending — mar_hidden, 9.01 CPU-hours before integration overhead. Owner attention needed on M2.** I kept the requested gate. The new challenge found silent misses that warrant S1 review before merge.

**M1.** Remove the targeted contribution, insert the replacement risk and recompute both means and the link. For ratios use exact movement with moved-gradient noise, adding the noise linearly on empty cuts and keeping BASE as minimum. Means and differences keep their slope floor, and only estimates crossing the frozen pre-addition overlap count qualify.

Independent gross reaches agreed with mar.py mix within 1e-10 for ratios and ATE on the checked draws. With five stacked folds extrap RR, OR and natural ratio each covered 100/100. Grouped extrap did too, though RR median log width remained 28.60. These widths use the actual interval readers, whereas mar.py approximates a symmetric interval.

**M2.** Hits per 100 and median widths, each ordered nowhere / where the count fires / everywhere. RR widths are log lengths. Continuous laws use the review's logistic designs.

| Law | Estimate | Count fires | Hits | Width |
|---|---|---:|---|---|
| few | RR | 100 | 47/100/100 | 1.716/4.695/4.695 |
| extrap | RR | 100 | 67/100/100 | 1.637/7.487/7.487 |
| ref_p2 | RR | 100 | 38/100/100 | 1.401/4.604/4.604 |
| extrap five folds | RR | 100 | 67/100/100 | 1.683/7.576/7.576 |
| extrap grouped | RR | 100 | 67/100/100 | 5.556/28.602/28.602 |
| few | ATE | 100 | 27/98/98 | .0757/.4517/.4517 |
| extrap | ATE | 100 | 67/100/100 | .0738/.9783/.9783 |
| ref_p2 | ATE | 100 | 36/100/100 | .0796/.4807/.4807 |
| good 2000 2% | ATE | 5 | 95/96/98 | .0337/.0340/.0365 |
| good 500 10% | ATE | 1 | 96/96/97 | .1356/.1361/.1391 |
| poor 1000 30% | ATE | 7 | 96/96/97 | .1683/.1695/.1735 |
| poor 1000 10% | ATE | 75 | 94/98/98 | .1229/.1471/.1487 |
| poor 2000 5% | ATE | 99 | 94/98/98 | .0622/.0821/.0821 |
| poor 500 5% | ATE | 100 | 97/100/100 | .1364/.2293/.2293 |

**M3.** Added gated five-fold extrap, continuous good and poor overlap, exact silent parity on good, paired widths, .92 thin threshold and a reporting RR slope control. The Google run decides the coverage claim. No new rerun evidence.

**Minors.** With copied fours, few RR rose from 73 to 100 hits and log width from 1.814 to 5.289. Among the 26/150 ordinary n=400 fits, median log width was 2.240 on BASE, 2.410 in rev 1 and 2.240 in rev 2. Three of the 26 widen now. The plan documents mixed cuts and skips an empty cut if every direction fails, explicitly warning that the finite limits omit a possible pole.

**Challenge.** Dropping just the response interaction on few left 100/100 ATEs experimental without any X413 caution. Coverage and width were 10/10/85 and .0429/.0429/.4271. RR gave 21/21/85 and .832/.832/3.355. On extrap with that learner, all seven silent RR fits missed, versus 100/100 overall with universal widening. The fitted response model hides the thin subgroup. I recommend reopening the gate decision before release. Universal widening also falls short on few-main, so none of these options justifies a general coverage promise.

With saturated small12, ey1 still covered only 130/150, including all four silent fits. On small8 the silent ey1 count was 32/36. These are exploratory screens.

**Limits.** Screens use d78172a3 as the count proxy, matched against BASE ratio screens. The join with 4faa773c, shared implementation, final tests and Google results remain unchecked. No registered keys drawn. The lean checkout still prevents exact registered movement counts.

## Commands and last results

Start `date -u` Fri Jan  1 22:30:40 UTC 2027. The former shell was gone. Sites reached were GitHub for both repositories and PyPI and its package files for locked dependencies.

- `git clone --filter=blob:none --no-checkout` twice and sparse checkouts ended at 8a9c84e84 and f53face3e. `git show` read X424 403e0f501576 and X428 520dbaed. Source-only scratch copies used both X413 commits.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended wcwidth 0.9.4. Verified cleverly from checkout src.
- `python recheck.py 100 extrap extrap-group extrap-cf few-group ref_p2-group few-copy` on BASE ended few-copy 99 nat. With repair source first, `100 few extrap ref_p2 extrap-cf extrap-group few-group ref_p2-group few-copy` ended few-copy 99 nat.
- `python recheck.py 150 ordinary` identified 26. `100 s2000_2_mild s500_10_mild s1000_30_strong s1000_10_strong s500_5_strong s2000_5_strong` ended s2000_5_strong 99 nat. `100 few-main extrap-main small20-main` ended small20-main 99 nat.
- `python study.py smoke` ended 12.1609156 9.008085629629628. `git status --short` showed only the four files below, library clean. No commit or push.

End `date -u` Fri Jan  1 22:41:30 UTC 2027

