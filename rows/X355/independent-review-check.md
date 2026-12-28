# X355: check of the two independent reviews of the finished change

This checks [the main review](independent-review.md) (read at `1ba609f0`) and [the review of the shared last visit](independent-review-shared.md) (read at `21e0d5f9`), by a session that wrote neither the plan nor the change. Findings were reproduced at `21e0d5f9`. The fixes were read and run at `53582ce2` and `6ff98ba7`. Scripts are in [evidence-review/](evidence-review/). "Seeded" numbers come from them.

**Result.** Every finding is factually right. No blocker is left at `6ff98ba7`. Rev 10 stays (section 2). One text change must go in before the merge (section 2, "What the docs must say").

| finding | their rating | verdict | severity here | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| B1 a coefficient is skipped when the terms cancel in the mean | blocker | confirmed | major: a wrong interval, but only at an exact tie | new | yes, closed in `53582ce2` |
| B2 a contrast's copies of its means keep the old status | blocker | confirmed | major: `supported` and an interval on a withheld mean, reached only through `.components` | new | yes, closed in `53582ce2` |
| M1 a fitted probability of zero counts as nothing | major | confirmed | major | new hole in the rule; main shows these intervals too | yes, closed in `53582ce2` |
| M2 `result.bootstrap.interval(name)` has no status | major | confirmed | minor | older, the same for every withheld status | no, own row [X371](../X371/scope.md) |
| M3 the warning calls a tilt's term a share of the population | major | confirmed | minor: the decision is right, the sentence is not | new | yes, closed in `53582ce2` |
| m1 weak tests | minor | confirmed | minor | new | closed in `53582ce2` |
| shared 1: newly shown intervals cover poorly | blocker | numbers confirmed, the conclusion only in part: it belongs to the cutoff and not to rev 10 | major, text only | new with the rule, not with rev 10 | yes, one passage in the docs |
| shared 2, 3: two weak tests | minor | read, not run again | minor | new | 3 is closed in `53582ce2`; 2 is open and can follow |

## 1. The main review

**B1.** At the review's counts the coefficient has a possible shift of 9.43 standard errors and reads `influence_curve`. A refit moves by .16 per unit of error, as the review says. The fault needs the signed terms to cancel to $10^{-12}$. On the review's own law with random counts and whole-number odds, which favours ties, this happens in 1.1% of samples at n = 100, .11% at 1,000 and .06% at 2,000 ([tie.py](evidence-review/tie.py), 200,000 samples each). With any other sample the coefficient is judged correctly. So it is a real error with a very small reach.

**B2.** Confirmed on both models. The reported mean is withheld and `experimental`; its copy under `.components[0]` shows (.1946, .2414) and reads `supported` on the hazard model. No summary, plot or table prints the copy. On fits with few clusters, the statuses of the copies already agree with the report, so this gap came with the new rule. Rebuilding the copies leaves the contrast's own interval bit-identical.

**M1.** The reach is larger than one example. Two visits, 2,000 units, 2% untreated at visit 1, nobody of them treated later, the policy starts .3 of them, risk .45 higher there, three folds, 100 samples ([m1cov.py](evidence-review/m1cov.py)):

| treatment learner | untreated units with fitted probability 0 | shown at `21e0d5f9` | coverage of the shown | shown at `53582ce2` |
| --- | --- | --- | --- | --- |
| 10 nearest neighbours | .81 | 100 of 100 | .83 | 0 of 60 |
| random forest | .66 | 32 of 100 | .94 | 0 of 60 |

The share read .006 for a truth of .15 with the neighbours. This check first tried the fit's bounded weight in those units, and that also withholds all of them. The build's answer, an unknown share, is stricter and simpler, and is accepted: the raw weight does not exist there. It acts only where such a unit feeds an empty history.

**M2.** Reproduced on the merge base `f51e492a` with `truncated_cumulative_plugin` and no policy: `diagnostic` and `withheld` are `True` on the estimate's own summary and `False` on the recomputed one. It is not of this row. X371 holds it.

**M3.** For a tilt with a marginal learner the policy gives the missing path .105 and the warning said .554%. The new sentence gives the move per unit of error, which is what the number is.

**The fixes.** At `53582ce2` this check's own five tests pass (one now expects an unknown share), and all five fail at `21e0d5f9`. Each of the three code fixes was taken out alone ([mutfix.sh](evidence-review/mutfix.sh)): the build's own tests then fail, two for each. 57 estimates of nine kinds of fit (both models, with and without an empty history, folds and repeats, SDR with a trim, clusters and weights, both variances) are bit-identical to `21e0d5f9` in estimate, standard error, curve, interval, status and support ([bit.py](evidence-review/bit.py)).

`6ff98ba7` sets a loading to zero below $10^{-12}$ of the largest one over all coefficients, and not of its own row. A covariate in large units could have been cut by that. It is not: with units from 1 to $10^7$ and powers 1 to 3, every model that the library accepts gives the same shifts as before, and the library refuses the rest as collinear first ([scale.py](evidence-review/scale.py)).

## 2. The shared last visit: keep rev 10

**Answer.** Keep it. The poor coverage is a property of a cutoff in standard errors with a skewed outcome. It meets single means under rev 9 as well, and it does not appear in the registered design or with ordinary outcomes.

**The review's numbers are right.** Its law with new seeds, 2,400 samples: the newly shown differences cover .838 of 278 at an error of .3 and .892 with no error, against .960 and .958 over all samples.

**Why that is not rev 10's.** The missing history plays no part when the error is zero, and the coverage among the shown is low all the same. The estimate and its standard error rise together there (correlation .94), so the samples that pass the cutoff have large estimates. Three comparisons:

1. *The same law with a normal outcome.* The correlation is -.01, and only 4 of 1,000 samples pass.
2. *A single mean on the skewed law*, which rev 10 does not touch. The author's run gives .774 of 115 shown with no error, against .926 of all ([studies.md](studies.md)). Those policies were picked to lie at the cutoff, as the review's was, so the two are a fair pair and neither says how often this is met. In this check, a mean with half of its samples shown covers .969 of 1,360 shown with no error and .901 at an error of one SD.
3. *Ordinary outcomes, with the policies set so that rev 10 newly shows most samples.*

| outcome | newly shown | coverage, error 0 | .3 up, down | 1 up, down |
| --- | --- | --- | --- | --- |
| risk .3 | 1,993 of 2,000 | .947 | .945, .944 | .912, .915 |
| risk .04 | 1,451 of 2,000 | .950 | .937, .964 | .893, .968 |

At an error of one SD the tolerance of the rule itself is .92.
In a third setting (risk .3, the review's policies) only 16 of 1,000 pass and 12 of them cover, which is the same thin slice at the cutoff.

**The registered study.** This was the one piece of evidence that spoke against rev 10 in particular. The 84 registered samples of `sdr_policy_k5` with an empty history were fitted again: of the 30 that rev 10 newly shows, 25 cover (.83, a chance of .02 if the true coverage is .948). So fresh samples were drawn with seeds that no study uses, about 8,100 at n = 44,000, and the 597 with an empty history were fitted ([fresh.py](evidence-review/fresh.py), [fresh.csv](evidence-review/fresh.csv)):

| samples with an empty history | number | coverage | mean error in SE |
| --- | --- | --- | --- |
| newly shown by rev 10 | 190 | .937 (Monte Carlo error .018) | -.11 |
| shown by rev 9 too | 406 | .936 (.012) | .06 |
| withheld by both | 1 | | |

The 25 of 30 was chance. Rev 9 withholds sound intervals in this design, and rev 10 gives them back.
The run stopped at its time limit and not at a result; the number of samples was not chosen after a look.

**The restated condition.** The condition set beforehand was met, and it was restated after the result. That is a fault of procedure, and the plan says so openly. Two things carry the decision without it. The limit of one SD is the rule's own assumption from before rev 10, and a single mean is just as exposed beyond it (.733 against .767 in the [seventh review](plan-review-7.md)). And the fresh samples above are evidence that nobody had when rev 10 was chosen. The derivation has now been confirmed by three sessions that did not write it.

**What dropping it would cost.** Differences of similar policies would lose sound intervals, because the errors would be counted up to eleven times. The bootstrap verdict of "taper vs mix" would fail for that reason alone. Dropping it would not remove the selection, which the cutoff keeps for every mean.

**What the docs must say.** `longitudinal-tmle.md` says that the cutoff "says nothing about the coverage of the intervals that remain". That is true and too thin for what is now known. Add to that paragraph, in these words or better ones:

> Where the outcome is skewed, an estimate and its standard error rise together, and a rule in standard errors then shows the samples with the larger estimates. In a law with a rare large outcome (n = 1,000), the intervals shown for policies just past the cutoff covered .77 of 115 for a mean and .89 of 278 for a difference, with no error in the empty history. Over all samples the coverage was .93 and .96.

**Open for later, not for this row.** A cutoff on a smoother scale than the sample's own standard error could weaken the selection. No sound candidate is known here, and main shows all of these intervals today, so nothing is worse than before.

## 3. Recommendation

1. Merge after the docs passage is in and CI is green on that head. The hold is deleted with this check, because no blocker is left.
2. **No repeat is due.** The fixes that change a status were read and run here, by a session that did not write them. The docs passage changes no number. A further code change to the rule would need one.
3. The test of shared finding 2 (the wrong visit survives) should state the exact last-visit part. It can go into the same push.
