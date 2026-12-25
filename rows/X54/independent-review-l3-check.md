# X54, part S-l3: check of the independent review

Reviewed change: cleverly-tmle `48012281...ba354396`. Every finding is judged at `25364f4d`, the commit after it. A session that did not write the change checked the seven findings.

**Two findings must be fixed before the merge: B1 and B3.** Both let a working-model coefficient show its interval without a few-cluster label where the interval covers far too little. One small patch closes both. It only adds labels or withholds an interval, and moves no estimate, standard error or shown interval.

**No recorded floor and no cell verdict changes, and no study needs to run again.** The other findings are text, or can wait.

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | an unmeasured coefficient loses its few-cluster label | **confirmed**: coverage 0.59 and 0.68 | blocker | **blocker** | in part: the page says that only the measured terms were run | before the merge |
| B2 | the study's known-mechanism fits read 40 themselves | confirmed as a fact; estimates and intervals are equal | blocker | minor, a sentence and a test | in part: `inference.md` says such a learner is not a declaration | text, with B1 |
| B3 | equal saturated estimates have unequal intervals and labels | **confirmed**: coverage 0.85, and 0.78 in a simpler design | blocker | **blocker** for the label; the interval itself is older | no | before the merge |
| M1 | a harmless change of weights reads 40 | confirmed | major | nit | the rule yes, the exact equality no | can wait |
| M2 | the paragraph and its test give the reason of each of the 14 red cells: coverage for eight, lost fits for the others |
| M3 | the record test replays a sample of the keys | confirmed; I replayed all of them, no difference | major | nit | yes, finding M3 of the S-l2 check | can wait |
| m1 | the grid overstates the degrees of freedom | confirmed | minor | nit, text | yes, the same sentence in the S-l2 reviews | with B1 |

**What `25364f4d` already closes.** No finding in full. It closes the part of B1 on terms that vary only between clusters, and the part of B3 on the truncation checks.

---

Method: fits through `LTMLE.fit` on the study's laws and learners, and simulations of 100 to 1,500 fits a cell (standard error of a coverage about 0.01 to 0.02). At the merge base `102bf605` every coefficient here reads 40 and carries `unmeasured_estimand_plugin`. Every fit at every commit has the support label `experimental`.

## B1. A coefficient that few clusters decide

**Confirmed. Blocker.** Design `k2_l2_none_end`, cross-fitted, 10 equal clusters, plans never and always, terms 1, A, W1, B, AB. The subgroup B is 30% of the rows of two clusters.

One fit, 8 degrees of freedom:

| coefficient | estimate | floor, status | interval | with the tried fix |
| --- | ---: | --- | --- | --- |
| A | 0.223 | 5, `influence_curve` | -0.146 to 0.592 | the same |
| B | -0.270 | 5, `influence_curve` | -0.491 to -0.049 | 40, `unmeasured_estimand_plugin` |
| AB | 0.734 | 5, `influence_curve` | 0.308 to 1.159 | 40, `unmeasured_estimand_plugin` |

**Coverage of the nominal 95% interval:**

| clusters that hold B | clusters | fits | 1, A, W1 | B | AB | share of clusters that decide B and AB |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| **2** | 10 | 1,500 | 0.94 to 0.95 | **0.59** | **0.68** | 0.22 |
| 2, in sample | 10 | 800 | 0.93 to 0.95 | 0.62 | 0.73 | 0.22 |
| 3 | 10 | 500 | 0.93 to 0.95 | 0.77 | 0.81 | 0.34 |
| 5 | 10 | 500 | 0.93 to 0.95 | 0.89 | 0.92 | 0.58 |
| 7 | 10 | 500 | 0.92 to 0.95 | 0.92 | 0.94 | 0.79 |
| all | 10 | 600 | 0.94 to 0.96 | 0.95 | 0.95 | 0.98 |
| 2 | 20 | 300 | 0.95 to 0.96 | 0.52 | 0.61 | 0.11 |

So the coefficient does under-cover, by a lot, and more clusters do not help. The estimates have almost no bias. The interval assumes 8 degrees of freedom where two clusters decide.

**A covariate that varies mostly between clusters** has the same fault. The present check removes only one that varies purely between clusters. In sample, 6 clusters, 500 fits each:

| share of the covariate's variance between clusters | B | AB | share of clusters |
| ---: | ---: | ---: | ---: |
| 0 | 0.92 | 0.93 | 0.97 |
| 0.2 | 0.91 | 0.93 | 0.94 |
| 0.5 | 0.89 | 0.90 | 0.83 |
| 0.9 | 0.82 | 0.86 | 0.58 |

**Why a blocker.** A subgroup interaction is a normal analysis. The status says the interval is ordinary, and the study never ran such a coefficient. The merge base labelled it. The support label `experimental` is the only warning left, and it does not name the cause.

**Which rule is enough?**

| rule | closes B1 | cost |
| --- | --- | --- |
| exact match of the measured design | yes | no user writes the study's five columns, so every entry becomes useless |
| a sentence | no | the status stays plain at a coverage of 0.59 |
| **a check on how many clusters decide the coefficient** | yes, for few clusters | none on the study's own model in 24 cells of 40 fits |

**Fix, tried.** A cluster's part in a coefficient is the sum of its rows' squared weights in the least-squares projection. The effective number of parts must be at least 0.75 of the fit's effective clusters. Otherwise that coefficient reads 40, and the others keep their entry.

- The limit comes from the study: over five designs and 4 to 39 clusters, 99% of draws of every measured coefficient lie at 0.76 or more.
- With the fix, B and AB take the label in every one of 120 fits for 2, 3 and 5 clusters, and in 7% for 7 clusters. At 0.9 between clusters, 92% take it, and at 0.5, 32%.
- A power such as W1 cubed often takes it too (coverage 0.86 to 0.89). Two existing fixtures used powers and now use signs.

**What it does not close.** A small subgroup spread over all clusters: with a tenth of the rows at 6 clusters the two coefficients cover 0.81 and 0.84 and mostly keep the entry. With a fifth they cover 0.91 and 0.93. The patch says so in the limitations.

**Curves on a subset of horizons.** I read the code only: the claim is right that such a model can read the entry. I found no failure to attach to it.

**Test.** The subgroup in 2 and in all 14 clusters. The first fails on `25364f4d`.

## B2. Known probabilities through learners

**Confirmed as a fact, not as a defect. Minor.** The study's known fits return the true probabilities from learners under the bound 1e-8, so they read 40. The page's result row says "declared", which is wrong.

**The two routes are equal.** Nine designs, both families, identity and logit links, 6 draws each, both size laws, with `treatment_probabilities=` and `censoring_probabilities=`:

| | largest difference |
| --- | ---: |
| estimate | 3e-15 |
| standard error, relative | 1e-14 |
| degrees of freedom | 2e-14 |
| interval ends | 6e-15 |
| fits lost by one route only | 0 |

The declared fits read the entry, such as 5 on the primary's design, unless the draw's follow share is too low. The learner fits read 40 on all draws.

**Why minor.** The coverage is that of the declared route to rounding. No label or number is wrong for a user.

**Fix, tried.** The result row, a sentence in the limitations, and a test that both routes agree and that only the declared one reads the entry. The S-l2 page has the same wording and is not in the patch.

## B3. Plans that few clusters follow

**Confirmed. Blocker for the label.** The reviewer's design: three binary nodes, five static plans, a saturated identity model, 24 clusters of 40, one plan followed by 20 rows in each of four clusters.

In sample, the same estimate from two fits of one data set (0.355, standard error 0.105):

| | df | clusters read | floor, status | interval |
| --- | ---: | ---: | --- | --- |
| plan against never, `reference=` | 2.105 | 4.1 | 11, `few_cluster_estimand_plugin` | -0.073 to 0.784 |
| the coefficient, `25364f4d` | 22 | 24 | 20, **`influence_curve`** | **0.139 to 0.572** |
| the coefficient, merge base | 22 | 24 | 40, `unmeasured_estimand_plugin` | 0.139 to 0.572 |
| the coefficient, tried fix | 22 | 4.1 | 20, `few_cluster_estimand_plugin` | 0.139 to 0.572 |

Cross-fitted it is the same: 2.105 against 22 degrees of freedom. Coverage on 500 fits:

| | the coefficient | the plan's contrast |
| --- | ---: | ---: |
| in sample | **0.85**, no label | 0.97, labelled |
| cross-fitted | 0.91, no label | 0.98, labelled |

**A simpler design is worse.** Whole clusters are treated at the first of two nodes, terms 1, A, W1, B, AB with B half of all rows, in sample. "Coefficients" gives the lowest and the highest of 1, A, W1 and AB:

| clusters treated | fits | coefficients | their label | the means' label |
| --- | ---: | --- | --- | --- |
| 3 of 6 | 500 | **0.78** to 0.91 | none | labelled or withheld |
| 4 of 8 | 500 | 0.86 to 0.94 | none | labelled |
| 3 of 12 | 400 | 0.86 to 0.92 | none | always: labelled or withheld |
| 6 of 12 | 500 | 0.90 to 0.93 | none | none |

**Why a blocker.** Treatment by cluster is common with few clusters, the study assigned it by row, and the coefficient of a plan mean loses the label that the mean itself keeps. The 22 degrees of freedom are not new. The lost label is.

**Fix, tried.**

- On an end-of-study design the label compares the clusters that follow the plans the coefficient reads, as the means do. Below 3 the interval is withheld, as theirs is.
- On a curve that rule would label too much. Followers fall with the events there, also in the study's draws, and on six curve cells the plain label fell from 70% to 98% of fits to 43% to 60%. So on a curve a coefficient reads 40 only when the followers number fewer than 0.4 of the fit's clusters, about the lowest hundredth of the study's draws on most curve designs with an entry.
- The degrees of freedom stay. The text "with the same intervals" is corrected.

**Left open.** Giving the coefficient the plan's degrees of freedom is the full repair. It would change intervals on the study's curve designs, so it is a separate change.

**Test.** Clusters treated: 2, 3 and 7 of 14, each compared with the plan's contrast, and a curve. They fail on `25364f4d`.

## M1. Weights that change nothing

**Confirmed. Nit.** The measured one-node model with weight 2 on the rule plan, 13 clusters, both families, three links: estimates agree to 1e-15 and standard errors to 6e-14. The weighted fit reads 40. In the draw I used the unweighted fit read 40 too, for its follow share, so I confirm the entry's loss from the code and from the next case.

**The opposite case.** The same plan under two labels gives the numbers of weight 2, and reads 6 where the weighted fit reads 40.

**Why nit.** The first errs on the safe side. The second needs a plan declared twice. Recognizing blocks that separate would add a rule to a rule.

## M2. Why the four-cluster cells are red

**Confirmed. Minor.** I read the stopping reason from the committed looks. All 14 red coefficient cells of the cross-fitted `msm_identity` of `k2_l2_censored_end` stopped at 3,000 draws:

| cells | lost fits | share of losses proven above 1% | coverage proven below 0.90 | reason |
| ---: | ---: | --- | --- | --- |
| 8 | 32 | no (50 are needed) | yes, 0.861 to 0.879 | coverage |
| 4 | 54 | yes | yes, 0.860 to 0.879 | both |
| 2 | 54 | yes | no, 0.882 and 0.886 | lost fits |

The coverage is short because unequal clusters fall below 3 effective ones and show no interval.

**The rest of the paragraph stands.** With the right limit the count of curve keys is still 90 of 96. All 4,316 red curve cells above the allowance also pass the stricter limit.

**Why minor.** The floor of 5 does not move. One sentence and one assertion are wrong.

**Fix, tried.** The paragraph, and the test with the registered limit.

## M3. The replay of the record

**Confirmed as a fact. Nit.** The fast test replays 7 of the 1,231 keys. I replayed all 1,231 with the same function, in eight parts: moments, looks, first deciding look, summary and audit block. **No difference.** It took about 20 minutes on one processor.

**Later.** A weekly test of the whole record, for both studies.

## m1. The grid's degrees of freedom

**Confirmed. Nit.** The fix says "two fewer degrees of freedom than effective clusters (J - 2 for equal clusters)". The S-l2 row has the same words and is not in the patch.

## My own look

- **Floors.** The shipped tables equal the committed floors, except for the seven declared raises. The page's tables equal the package's.
- **Derived contrasts** of coefficients read 40 with "derived after the fit".
- **Saved results** keep every status and floor.
- **Truncation curve** runs with the fix on a fit with a labelled coefficient.
- **Repeated fits** (`repeats=3`) read no entry and take the default floor. This is by design. With the fix they also take the label of B3.
- **The study's own model** reads its entry on 65% to 98% of fits. The fix changes none of the 24 cells but one, by 2 points.

## Recommendation

- **Before the merge:** B1 and B3, in one commit. B2, M2 and m1 are text and tests in the same patch.
- **Later:** M1, M3, and the degrees of freedom of a coefficient whose plans few clusters follow.

**No repeat of the review is needed after this fix.** It changes labels, and in one case withholds an interval, always in the strict direction. The tests compare the result with the plan's own contrast, whose rule was already reviewed. A repeat is due if the row also changes the degrees of freedom, or picks looser limits than 0.75 and 0.4.

## Tests on the scratch copy

- Two tests of floors by plan or subgroup and one on a curve fail on the reviewed code and pass with the fix.
- The modules on floors, cluster status, cluster population, longitudinal working models, repeats, prose, links and the API pages pass.
- Three tests of the S-l2 record fail because the lean checkout lacks that study's files. A selection of the evidence-page tests gives the same failures with and without the fix, from missing study files.
- Lint and format pass on the changed files.

## What was not checked

- The registered study, the full suite, the type check and the docs build.
- Coverage with the log or logit link, sampling weights, or more than two nodes in the simulations of B1.
- The limit of 0.4 beyond 100 draws a cell. On the three-level, three-node curves some draws lie below it, and those designs read 40 anyway.

The tried fix is [fix.patch](evidence-l3-review/fix.patch), against `25364f4d`. At `222d9505` only its hunk in `validation-grid.md` needs a hand edit. The probes are beside it.

## What the registration branch fixed

| # | closed by |
| --- | --- |
| B1 | a coefficient whose deciding clusters number fewer than 0.75 of the fit's effective clusters reads 40. Below 3, X319 (cleverly-tmle #1316) withholds its interval |
| B2 | a sentence on the page and in its limitations, and a test that the declared probabilities and the same probabilities through learners give equal intervals |
| B3 | on an end-of-study design a coefficient compares with its entry the effective number of clusters that follow the plans it reads, and shows no interval below 3. On a curve it reads 40 below 0.4 of the fit's |
| M2 | the paragraph and its test give the reason of each of the 14 red cells: coverage for eight, lost fits for the others |
| m1 | text: the reference of the run, and the shipped one that counts the deciding clusters |
| M1, M3 | left as they are, as judged above |

The patch in `evidence-l3-review/fix.patch` was applied on the code that holds X319, which owns the degrees of freedom. X319 also hides intervals that the run showed, so entries are raised: [raise-rule-l3.md](raise-rule-l3.md).
