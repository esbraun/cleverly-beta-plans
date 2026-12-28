# X352 plan review, rev 1

**Verdict: amend then implement.**

Read: plan rev 1 at plans commit `1997538a`, code at cleverly-tmle `581e1a3a`, X334 plan rev 6.
Counts: 0 blockers, 4 majors, 6 minors, 0 nits.

The repair itself holds. The log-scale sum, the grouping by the sign of the gap, the shared group and the slopes are right, and the scripts compute them. The majors are two routes that the plan misses or that its own design breaks, one wrong statistic, and a multi-node carry that is incomplete for early events and that nothing tests.

## Verified claims

| claim | verdict |
| --- | --- |
| The log ratio's curved term is at most `sd(L)` times the larger relative SE of a mean | right. Derived, and not broken in 20,000 random covariances (`algebra.py`). The bound does not use shared rows, so it holds for static arms too |
| The rule contains today's interval on every sample | right where today's interval is unclustered: the variance and the critical value only grow |
| Slopes `1/psi`, `1/(psi(1-psi))`; the survival view flips both signs and not the groups | right. They match `ratio_contrast`'s `slopes` (`results.py:2054`) |
| Groups by the sign of `p1 - p0`, plus a shared group of mass `p abs(l1 - l0)` | right. `search.py` (`key`, `C`, `hid`), and `pilot.py` (`sg` in -1, 0, 1) compute it |
| Several nodes: early groups take the slope of the larger chance, the last node `s_K abs(l1 p1 - l0 p0)` | the weight identity is right: largest relative error 4.9e-16 in 20,000 random policies of 1 to 4 nodes. With the early slopes swapped it fails in 6,597. See finding 4 for the outcome |
| `mediation.py` computes the rule of section 3, item 5 | yes: sign of `H1 - H0`, cuts by `abs(l1 H1 - l0 H0)`, both signs, V with the same slopes |
| Section 2a.1 tables, the 19 laws left (17 / 2, 7 tilts, 13 tied), r at most .3 | all match `search_read.txt`, `pilot.txt` and `mediation.txt` |
| `mediation_rare` is `supported` and covers .753 | reproduced on other seeds: .752 today, .992 with the rule, 1,200 fits, all `supported` |
| Direct and total mediation ratios need no change | supported by my fits: .954 and .966 at the primary law, .944 and .940 at a law with a rare mediator (3 expected mediator events in the controls). The rule for the indirect ratio covers .966 there |
| Static arms: 646 laws, .9347 or more, length 1.17 to 1.19, rejection .72 to .73 against .77 | right. I ran `static_arms.py` (5 s), because its output is not committed (finding 9) |
| Gate sizes | `size.py` rerun gives `size.txt`. Its rates match the pilot, and the 97 withheld fits of `natural` count as misses |
| `_takes_skew`, `_asymmetric_interval`, `_grid_limits`, `_interval_limits`, `median_estimates` (`influence.py:5569`), `_point_ratio` (`base.py:1595`), `h_y` in `_weighted_tilts` | the cited code is as the plan says |
| `_inverted_test` needs no change | **wrong**, finding 2 |
| `ratio_contrast` builds every ratio of two means of a result | not exactly. `targets/builtin.py:995` builds `rr` and `or` itself. These are static arms, so nothing follows. `paf` is finding 1 |
| No nuisance learner is certified, the remainder does not change | right |

## Findings

### 1. Major: the attributable fraction is this ratio, reads `supported`, and is not in the plan

`paf` is `1 - E[Y^a0] / E[Y]` (`targets/builtin.py:667`). It compares a static arm with the natural course, so the two means share every row of the reference arm. It is built outside `ratio_contrast`, on the scale `"fraction"`, and takes a symmetric identity interval. The plan names neither `paf` nor `par`. Its label paragraph says that a ratio of two policies is always `experimental`.

Command: `.venv/bin/python /tmp/x352-review/paf.py 3000`, with the laws below in its list `L` (in-sample `TMLE`, one yes/no covariate, reference arm 0; the last row has 1,500 fits). `result.ratio("ey0", "ey_obs")` on the same fits is the same functional.

| rows, treated, risks untreated and treated | `paf` label | `paf` | `par` | `ratio(ey0, ey_obs)` |
| --- | --- | ---: | ---: | ---: |
| 2,000, .02, .05 and .30 | `supported` | .939 | .937 | .935 |
| 4,000, .02, .05 and .15 | `supported` | .935 | .935 | .934 |
| 3,000, .05, .10 and .05 | `supported` | .932 | .933 | .931 |
| 2,000, .02, .05 and .05 (2 treated events) | 1,307 `supported`, 193 `experimental` | .869 | .869 | .871 |

At the first three laws the misses are one-sided, .053 to .057 above. At the last law the 193 fits without a treated event all read `experimental`, and the other 1,307 cover .998. So the hidden side is already labelled there, and the fault under a `supported` label is the uncorrected skewness. After this row `ratio(ey0, ey_obs)` and `paf` would give different intervals and tests for one functional.

Fix: name `paf` in sections 1 and 2a.2 and decide it. Best: give it the same rule in this row. Either use the skew-widened t and the added part on its own scale with the slopes of its gradient, or map the log ratio's interval by `1 - exp`. Add a cell, a T3 route and a check of the registered `paf` cells. `par` is a difference that shares rows. It records no `components` (its scale reads `identity`), so X334's rule does not reach it either. Tell X334. Correct the sentence on labels.

### 2. Major: the test statistic of a ratio below 1 gets the wrong sign

Section 3, item 4 says that `_inverted_test` already gets the null on the inference scale and lists no edit there. Its last lines read `sign = 1.0 if self.psi >= null else -1.0`. For a ratio `psi` is positive and the null of 1 arrives as `log(1) = 0`, so the sign is always positive. For `psi = .6` the unchanged code gives +1, and the Wald test gives a negative statistic today (`sign.py`). `wald_test().statistic`, the printed z and `_z_clause` in `refute.py` read it. T7 checks p-values only, so no test would fail. `_policy_grid` also centres on `self.psi`, and the plan names only `_policy_union`.

Fix: list both. `_inverted_test` and `_policy_grid` read `inference_value`. T7 also asserts the statistic's sign at a ratio below 1, at a null other than 1, and under a decreasing transform.

### 3. Major: a transform of a ratio-shaped contrast loses the rule, on every repeated fit

Item 3 lets `smooth_contrast` carry the added part "for `scale="ratio"` and `transform=` only", and lets `transform_estimate` multiply a part that is already there. An untransformed `p0 / p1` is neither: `smooth_contrast` returns it with scale `difference`, no components and the identity interval (`transform.py`). So it holds no part and no mark that its means share rows. Two consequences:

- `transform_estimate(smooth_contrast(f), T)` and `smooth_contrast(f, transform=T)` agree bit for bit today, and the docstring promises it (`results.py:1281`). They would differ for every `f` except a plain difference.
- On a fit with repeated splits, `contrast(..., transform=T)` always takes the first form. `per_draw` builds the untransformed contrast and `median_derived(transform=T)` maps it (`base.py:1323`, `longitudinal/estimator.py:2897`, `results.py:1516`). So the same call takes the new rule on one split and today's interval on three. The table marks both routes covered.

Fix: let every two-mean contrast of one unclustered fit keep what the rule needs (the two records with their slopes, or the part and the shared mark) without changing its own identity interval, and let `transform_estimate` read it. T8 needs a ratio function under `transform_estimate`, and a three-split `contrast(transform=)`, each against `ratio()`.

### 4. Major: the carry over several nodes is incomplete for early events and has no witness

- **Definition.** The shared group exists at the last node only. In a survival fit a shared row can have its event before that node. Such a row is not at risk at the last node and takes no treatment there, so it belongs to no level and no gap sign. For a difference that is harmless, because its mass is 0. On the log scale it carries `s (l1 - l0)` times its outcome, and the plan says neither where its mass and residual go nor which outcomes make the shared group "hidden". The identity that I checked covers the weights of an outcome read after the last node.
- **Tests and study.** No evidence script, test or cell has two policies that part before the last node. In `pilot.py` the cell `regimens` differs at node 2 only, and earlier nodes enter as the factor `1 / g1`. T9 lists no early node, and T3 asks for one fit per route, which a fit like `regimens` satisfies. An early group with the wrong policy's slope would pass everything, although the swap breaks the sum. The slopes nearly agree when the means are alike, so the witness needs unlike means.
- **`regimens` has no control.** Today's interval covers .951 there, so the cell passes whether or not the longitudinal route takes the rule.

Fix: define the shared part for events at each node. Add to T9 a two-node record that parts at node 1 with means that differ at least threefold, a survival record with shared events at node 1, and the mutations "swap the early slopes" and "drop early shared events". Replace `regimens`, or add a cell, with a law where today's interval fails the floor, and let the pair part at node 1.

### 5. Minor: repeated splits and leverage contradict each other

Item 6 has the median read the summed variance and keep no parts. Then `_DrawCorrection.applied` (`base.py:203`) calls `apply_leverage`, which multiplies the whole variance. T5 asks that the added part is not scaled. Also, `uncorrected` restores `record.total_variance`, which is the curve's part alone if X334 stores the parts apart. Fix: say that the median keeps an added part, or that the multiplier acts on the sum, and make T5 agree. The error widens, so it is safe.

### 6. Minor: no gate notices an added part that is too large

The cells with a real added part have no ceiling, and `two_ways` adds 1% to the length. A reach that is wrong by a constant would pass, if T1 and T9 share the mistake. X334 gates the length ratio at its `hidden_side` for this reason. Fix: gate the mean length over "nothing added" at `hidden_side` or `mediation_rare`, with the prediction from the pilot. Also put the lengths in the table of 2a.1. They are part of the cost: median 2.7 times today's at `mediation_rare` and 2.6 times Wald's at `two_parts`, and a mean of 11.2 times at `empty_side`.

### 7. Minor: mediation record

`h_y` is computed again for either submodel in the block loop of `_mediation_targeting.py`, beside `final["b[k]"]`. Read it there, because `_weighted_tilts` runs only for the weighted submodel and `_pooled_tilts` is the other. State also that the record covers the outcome rows and not the mediator stage among the controls. My law with 3 expected mediator events covers .966, so this is a sentence for the docs and not a gap in coverage.

### 8. Minor: readers left out of item 4

`_summaries.py:167` picks the dose wording whenever `skew_interval` is set, so a ratio of policies would be explained as a dose response. `survival/result.py:1335` and `:2068`, `_strata.py:944`, `tmle.py:11494` and `:12268`, `iptw.py:2069`, `two_phase.py:1432` and `_tilt_targeting.py:765` copy `skew_interval`. Say for each whether a ratio of two policies can arrive there, and that the added part travels with the flag. `tests/unit/_inference_status_support.py:267` rebuilds intervals by scale and needs the two new names.

### 9. Minor: evidence files

`static_arms.py` has no committed output, though section 2 quotes six numbers from it. Commit it. `skewed_or` is said to test "the other slopes", but at risks near .2 the odds slope is 1.25 times the risk slope and the gate passes with either. T1 is what tests them; say so.

### 10. Minor: "regimens that part at the first node"

The row "a mean without a record" exempts only pairs that part at the first node. `(1, 1)` against `(1, 0)` parts at node 2 and still shares no row with a positive weight in both, so by section 1 it keeps today's interval. Write "two static regimens that differ at some node".

## Early challenge

The four answers are there. The feasibility numbers agree with the committed search, and the primary fault and its repair reproduce on fresh seeds. The routes left out are findings 1 and 3. Of my own inputs, the direct and total mediation ratios and a rare mediator did not break the rule; the attributable fraction showed the same fault outside it.

## Plots, docs, nuisances

The plot answers are right: no plot compares with `"log"` or `"skew_t"`. Docs: add the `paf` row next to line 2754 of `inference.md` (line 2755), `docs/user-guide/survival.md` and `docs/user-guide/assessment.md`, which describe log-scale intervals, and the "transform" row of the same table. No learner is shipped or read by class, and the study uses correct parametric models, as the standard asks.

## Open questions

1. **Ship before X334?** No. I agree: the repair needs its records.
2. **Static arms too?** No. Exact coverage is .9347 or more there and the rule costs length. A row for sparse strata should read both scales, as the plan says.
3. **`supported` after the study?** Not in this row. I agree. Finding 1 shows that one such ratio is `supported` already, under the name `paf`.

## Remediation (plan revs 2 and 3)

| finding | answer | section | reason |
| --- | --- | --- | --- |
| 1 `paf` | adopted, with `par` since rev 3 | 1, 2, 2a.1 to 2a.4, 3 item 3, T12, 5 | The skew-widened t with the added variance, on its own identity scale. The log scale covers the same within .01 at six laws, so the documented scale stays. X334 handed `par` back to this row, with the indirect mediation effect as a difference |
| 2 sign of the statistic | adopted | 3 item 4, T7 | `_inverted_test` and `_policy_grid` read `inference_value` |
| 3 transforms | adopted | 2a.2, 3 item 3, T8 | An untransformed contrast keeps the shared mark and the added part in a private field |
| 4 several nodes | adopted | 2, 2a.3, 3 item 1, T9, 5 | One group of shared rows over the whole follow-up, read by full weight. Two new cells part at node 1 with means over 3 times apart. Swapping the early slopes covers .871 in the pilot. `regimens` stays as the check of the last node, without a control |
| 5 repeated splits and leverage | adopted | 2a.2, 3 item 6, T5 | The multiplier acts on the sum after the median |
| 6 length | adopted | 2a.1, 5 | Lengths in the table, and a two-sided length gate at `hidden_side` |
| 7 mediation record | adopted | 3 item 5 | Read beside `final["b[k]"]`; the limit goes to the docs |
| 8 readers | adopted | 3 item 4, 4 | Listed |
| 9 evidence | adopted | 4 | `static_arms.txt` is committed. T1 is named as the test of the odds slopes |
| 10 regimens | adopted | 1, 2a.2 | "static regimens that differ at some node" |

Rev 3 also carries the third set of cuts of X334's plan rev 7, by the predicted outcome, and repeats every number with it.
