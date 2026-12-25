# X54 part S-l2: check of the repeat of the independent review

Reviewed change: the fix in cleverly-tmle `b3233f21...72155316`. Review: independent-review-l2-2.md. A session that did not write the change checked its seven findings.

**One major, finding 1, to fix before the merge. It is a regression of this fix.** The other findings are minor or smaller. While checking 3 and 4, I found a gap that the review does not name (8 below), in the same short function. **No measured floor and no cell verdict changes, and no study needs to run again.**

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | a constant rule on a continuous dose crashes `ParametricGFormula` | confirmed | blocker | **major** | no | before the merge |
| 2 | the cap admits a plan with coverage of at most .469 | partly confirmed: the number is right, the cause is a law no study covers, not the cap | major | minor, one sentence in the docs | in part: the page says the two conditions prove nothing | text, with 1; keep the cap |
| 3 | a declared mechanism skips the effective-size check | confirmed; no interval is ever shown there | major | nit | no | with 1 |
| 4 | a retention declaration that no fit reads costs the floor | confirmed; errs on the safe side | minor | nit | no | with 1 |
| 5 | the follow-share identity is false in a sample | confirmed; exact in the population | minor | nit, text | no; the first check proposed the sentence | text, with 1 |
| 6 | the page rounds the cap across the limit | confirmed | minor | nit, text | no | text, with 1 |
| 7 | two sentences omit conditions | confirmed | minor | nit, text | no | text, with 1 |
| 8 | **new:** a declared retention alone counts as a fully known mechanism | reproduced here | not in the review | minor | no | with 1 |

**Must be fixed before the merge: 1.** Findings 3, 4 and 8 are one small edit in `measured_cumulative_bounds` and belong in the same commit, with the sentences of 2, 5, 6 and 7.

The tried fix for all eight is one patch against `72155316`, with tests.

**No further outside repeat is needed after this fix.** The reasons are at the end.

---

Code: `72155316`, compared with `b3233f21` and with the merge base `e3862e42`, where these estimates read 40. Method: fits through the public API and simulations of 300 to 2,700 draws a cell. No registered study and no full suite was run.

## 1. Constant continuous-dose rules

**Confirmed. Major.** `_estimand_kinds.py:396` looks up `data.treatment_levels[k][code]`. A dose node has no levels, so the lookup raises `IndexError: tuple index out of range`, after all models are fitted.

**Reproduced** on the continuous-dose panel of the g-formula tests, 300 rows:

| estimator, plan | merge base | `b3233f21` | `72155316` |
| --- | --- | --- | --- |
| `ParametricGFormula`, both nodes constant callables (.2, .3) | 1.77894 (.09651) | the same | **IndexError** |
| the same, one number and one constant callable | 1.77894 (.09651) | the same | **IndexError** |
| the same, clustered, beside the fixed dose | works | works | **IndexError** |
| the same, fixed doses (.2, .3) | 1.77894 (.09651) | the same | the same |
| the same, a rule that varies | 2.21549 (.12411) | the same | the same |
| `LTMLE` and `SDR`, constant or fixed dose | refused | refused | refused, same words |

`LTMLE` and `SDR` refuse any set dose before a learner runs. `ParametricGFormula` is the only estimator that accepts one, so it is the only one affected. It has no floor, so the lookup served no purpose there.

**Why major and not a blocker.** It breaks a documented use that worked, in an estimator the change should not touch, and the message does not help. But a constant callable is an uncommon way to write a dose, a plain number works, and no wrong number is shown. A rule that varies in principle but gives one dose in the sample also crashes.

**Smallest fix, tried.** Read the class from the codes and do not look levels up. A continuous design then gives `"static"`, as a fixed dose already does.

**Test.** Two constant rules equal the fixed dose in estimate, standard error and status. It fails on the reviewed commit.

## 2. The cap and the rare cluster feature

**Partly confirmed. Minor, text.** The arithmetic is right. It does not show that the cap is wrong.

**The reviewer's law, through the package.** One binary node, known mechanism. All fits read floor 6 and `influence_curve`:

| clusters | the reviewer's density | the measured density, same draws | draws with no rare cluster |
| ---: | ---: | ---: | ---: |
| 6 | .454 | .965 | .531 |
| 10 | .668 | .984 | .349 |
| 20 | .860 | .954 | .122 |
| 39 | .874 | .952 | .016 |

So on this one law it is a transfer failure between two densities. The density differs from .5 only in a tenth of the clusters, and that tenth carries the whole effect.

**Any plan fails on such laws.** I moved the same rare feature from the plan to the outcome. A tenth of the clusters has an outcome mean higher by .5 (400 rows a cluster, exact balance, known mechanism):

| clusters | never | always | measured density | constant .5 |
| ---: | ---: | ---: | ---: | ---: |
| 6 | .468 | .468 | .468 | .468 |
| 12 | .728 | .728 | .728 | .728 |
| 20 | .865 | .865 | .865 | .865 |
| 39 | .910 | .910 | .910 | .910 |

- The always and never means read 12 on this design. At 12 they show `influence_curve` and cover .728.
- The measured density reads 6, shows `influence_curve` and covers .468. That is the reviewer's figure, with the plan the study ran.
- So this is a limit of every finite study, and of every floor here. No rule about densities removes it.

**On the study's own laws the cap holds.** Coverage at the measured floor, estimated mechanism. "Shown" counts only fits that read the entry:

| design, family, clusters | measured | constant at the cap, all draws | the same, shown | .77 or .23 by the sign of W1, all draws | the same, shown | always (its floor) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `k1_l2_none_end`, in sample, 6 | .951 | .950 | .944 | .952 | .950 | .947 (12) |
| `k2_l3_none_end`, in sample, 6 | .949 | .927 | .936 | .939 | .948 | .881 (30) |
| `k2_l3_censored_end`, in sample, 6 | .949 | .927 | .933 | .936 | .935 | .873 (39) |
| `k3_l2_none_end`, in sample, 6 | .962 | .947 | .949 | .939 | .946 | .902 (20) |
| `k3_l2_censored_end`, in sample, 6 | .944 | .941 | .948 | .937 | .951 | .849 (30) |
| `k3_l3_none_end`, in sample, 10 | .922 | **.900** | .903 | .899 | .920 | .759 (40) |
| `k2_l3_censored_end`, cross-fitted, 5 | .966 | .944 | .948 | .960 | .964 | .884 (30) |
| `k3_l2_censored_end`, cross-fitted, 5 | .974 | .954 | .955 | .963 | .966 | .885 (17) |
| `k3_l3_none_end`, cross-fitted, 14 | .955 | .929 | .931 | .926 | .940 | .826 (40) |

Equal clusters of 40 rows, 890 to 2,670 draws, standard error .005 to .009. Unequal clusters, run in sample only, give the same picture: the constant at the cap covers .914 to .948.

- A density that works against the treatment mechanism (.77 on the less likely level) is refused by the follow share on every draw with two or three nodes, and on 98% or more with one. The two conditions work together.
- The weak place is `k3_l3_none_end` in sample at 10 clusters: .900. That is the limit itself, not below it. I did not run curve designs.

**Recommendation: keep the cap.**

| choice | what it gives | what a user loses |
| --- | --- | --- |
| **keep the cap** | about .90 or more for the constant and W1 plans above, on nine design and family pairs | nothing |
| only the measured density | no transfer claim | every stochastic floor: nobody else declares `expit(.4 + .8 L)`, so all other plans read 40, as at the merge base. The rare feature still gives .874 at 39 clusters, and nothing changes at 40 |
| raise to the largest static or rule entry | a margin on `k3_l3` | 21 of 28 in-sample means rise (median 6 to 18.5) and 19 of 28 cross-fitted (6 to 16.5). Contrasts rise in 11 and 12. Three-level and three-node plans lose the most: 6 becomes 13 to 39. It does not cure the example: at 12 clusters at most .72 |

The strict choices take away most of what the study measured and do not repair the law in the example.

**Smallest fix, tried.** A short paragraph in `inference.md`: no floor covers a law in which a rare kind of cluster decides the estimate, for static plans and rules too. No code and no new test.

## 3. The effective-size check and declared mechanisms

**Confirmed. Nit.** With all treatment factors declared and `g_bounds=(.02, 1)`, a refit on 82 rows with effective size 2.04 gives `measured_cumulative_bounds` true. The never mean of the parent on 800 rows reads `influence_curve`.

**Another guard always withholds the interval.** The refit has fewer than 3 effective clusters, so it takes `no_cluster_variance_plugin` and `.ci` raises. This holds in general. The squared weight mass of a cluster is at least the sum of its squared row weights, so the effective cluster count never exceeds the effective row count. Below 3 effective rows there are always fewer than 3 effective clusters. The two older commits withhold such a refit too.

It is also not clearly wrong: the study ran the true mechanism without truncation, so a declared one does not need the automatic bound. Only the docstring ("`False` on a panel too small") is broken.

**Smallest fix, tried.** Test the size first. **Test.** The present test, with a declared mechanism as a second case.

## 4. A retention declaration that nothing reads

**Confirmed. Nit.** 20 clusters, weights, `mechanism_law="sample"`, treatment declared as the rule itself, retention declared .95, `g_bounds=(1e-8, 1)`:

| panel | law | floor at `72155316` | at `b3233f21` | with the fix |
| --- | --- | ---: | ---: | ---: |
| nobody leaves | sample | **40** | 6 | 6 |
| nobody leaves | target | 6 | 6 | 6 |
| some leave | sample | 40 | 6 | 40 |
| nobody leaves, `"auto"` | sample | 6 | 6 | 6 |

Estimate and interval do not change. Only the label is stricter than needed, and it takes five settings together.

**Smallest fix, tried.** Ask for each factor whether the fit divides by the declaration (`divided_treatment_at`, `divided_censoring_at`), and skip the retention when the panel lost no row. **Test.** The first and third rows of the table as real fits.

## 5. The follow-share identity

**Confirmed. Nit, text.** The sentence is exact in the population and false as a statement about a sample. The first check proposed it without that condition.

- Population: with g the true probability of the treatments and of staying, and a plan that has support, the mean of q/g is 1. So the mean of 1/g over the followers, weighted by q, is exactly 1 / E[q]. Without the weight q it is a different number for a stochastic plan.
- Checked on `k3_l2_censored_end` with the measured density:

| rows | 1 / follow share | mean 1/g, weighted by q | mean 1/g, not weighted |
| ---: | ---: | ---: | ---: |
| 2,000,000 | 9.179 | 9.175 | 10.491 |
| 240 | 9.366 | 9.026 | 10.497 |

- The reviewer's four rows are right: 4/3 against 2.

**The right sentence, tried.** "In the population, the inverse of the follow share is the average inverse probability of treatment and retention over the rows that follow the plan, each counted by the plan's probability of its treatments. In one sample the two can differ." The docstring of `follow_share` drops the identity and keeps the warning. No test.

## 6. The rounded cap

**Confirmed. Nit, text.** On `k2_l2_none_end` a constant .768 reads 6, .7685 reads 6, .769 reads 40 and .77 reads 40. The page says "above 0.77" and gives a plan of .77 as its example inside the limit. The code is right and errs on the safe side.

**Smallest fix, tried.** Write expit(1.2), about .7685, and .768 in the example. Say that the one-hot case means densities that vary. **Test.** The cap test gets .768 and .769.

## 7. Two missing conditions

**Confirmed. Nit, text.** Sizes 39, 40, 40, 40, 40, 41 have effective count 5.9988, which rounds to 6. So unequal clusters *can* need more clusters. The reference is normal when both rounded counts reach 40. The look-bias table is conditional on the coverage test alone. Its numbers are right for that.

**Smallest fix, tried.** The three phrases. No test.

## 8. New: a declared retention alone counts as a known mechanism

**Reproduced. Minor.** When only `censoring_probabilities=` is given, the stored treatment declaration is empty. The check asks whether every entry is declared, and an empty list passes. `k2_l2_censored_end`, 20 clusters, `g_bounds=(1e-8, 1)`:

| declared | floor at `72155316` and `b3233f21` | status | with the fix |
| --- | ---: | --- | ---: |
| nothing | 40 | `unmeasured_estimand_plugin` | 40 |
| treatment only | 40 | `unmeasured_estimand_plugin` | 40 |
| **retention only** | **6** | **`influence_curve`** | 40 |
| both | 6 | `influence_curve` | 6 |

The treatment is estimated and nearly untruncated, which the study never ran. The support label reads `experimental`. It needs a fixed bound below the default, so it has the weight of the first review's M1. At the merge base the estimate reads 40.

**Smallest fix, tried.** The edit of 4, which also asks that each list holds entries. **Test.** One unit case and one real fit. Both fail on the reviewed commit.

## Tests on the scratch copy

- Five test cases fail on the reviewed code and pass with the fix, at least one for each of 1, 3, 4 and 8. The .768 and .769 cases pass on both, because 6 is text.
- The floor, g-formula, known-mechanism, cluster-status, longitudinal data and bounds, continuous-dose, prose and link tests pass.
- Four tests of the committed record fail with and without the fix, because the lean checkout lacks their data files.
- The API example tests that draw plots fail because the plotting library was not installed.
- The first version of my fix for 4 crashed on panels with a held treatment. `test_known_node_mechanisms.py` caught it, and the patch is corrected. So run the full fast suite on the final commit.
- The documentation site was not built.

## Is another repeat needed?

**No.** The fix removes a crash, closes a gap that only raises floors, and lets one unread declaration keep its floor. It moves no table, cap or class that the review found sound. An ordinary code check of `measured_cumulative_bounds` and `_codes_class`, with the full suite, is enough. A repeat would be due only if the row takes one of the two stricter choices in finding 2, because those change floors.

The tried fix is [fix-2.patch](evidence-l2-review/fix-2.patch), against `72155316`.
