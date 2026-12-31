# X385: independent review of plan rev 4

**Verdict: amend, then implement. The hold stays.** Plans commit `d9c4441a`, library `3447345d`. 1 blocker, 1 major, 4 minors.
Of the two points that rev 4 had to close, the **floors are closed**, apart from their meeting with X353 (finding 2). The **working models are not**: exact
arithmetic loses the group again when its code is centred or scaled. A tested fix is below, and it is simpler than the text it replaces.

Scripts and outputs: [evidence-review/rev4](evidence-review/rev4/). All of the plan's rev 4 scripts were run again except `masks.py` and the two timing scripts. Every count is the same;
only CPU times, the order of ties in printed counters and rounding digits of the 1e8 weight law differ. The 258 of rule (a) therefore rests on the committed masks. Rule (b) does not use them.

## 1. Blocker: exact arithmetic joins groups that are separate

**Derivation.** The finest direct sum of the design's row space is the right set of groups, and connecting basis rows through the nonzeros of C = X B⁻¹ finds it. I derived that before reading
[rules.md](probes/rev4/rules.md) and agree. But the plan reads the *stored* numbers as exact. With a group code of .7 and −.3 the column (V − .3)·Z holds the rounded product, which is not .7 times the stored
Z. The rows of a group then no longer lie exactly in a plane, every group connects, and one block is left. Its pooled test sees a varying outcome and shows the interval.

**It occurs in ordinary use.** The model is 1, V, Z, V·Z, the plan's own case of separate lines, with only the code of V changed ([centred.py](evidence-review/rev4/centred.py), 40 draws, 21 of them flat):

| code of V | shown today | covered | caught by rev 4 | caught by the closing check's blocks | caught by the fix |
| --- | --- | --- | --- | --- | --- |
| 0 and 1 | 21 | 0 | 21 | 21 | 21 |
| 1 and 2 | 21 | 0 | 21 | 21 | 21 |
| −.3 and .7 | 21 | 0 | **0** | 21 | 21 |
| V less its mean | 21 | 0 | **3** | 21 | 21 |
| standardised | 21 | 0 | **3** | 21 | 21 |
| 0 and .1 | 21 | 0 | **0** | 21 | 21 |

The fitted model is the same in all six rows. Rev 3's closing check had this right. The change to exact ratios was made for the minor on tolerances, and it undoes the fix of the blocker. No draw of a varying group was withheld in any column.

**Smallest fix, tested** (`fparts` in [h.py](evidence-review/rev4/h.py)). Keep the groups, the pooled test, and the test inside each group on the loaded rows. Do the arithmetic in floating point, and keep weights out of the partition:

1. Scale each column of the live design by its largest absolute value. Take B by pivoted QR. C = X B⁻¹.
2. An entry of a row of C, or of a row of B⁻¹, is zero when it is at most τ times the largest of that row, τ = max(1e-9, 100 · machine epsilon · condition number of the scaled design). Observation weight, projection weight and link slope do not enter here.
3. A group with one direction needs no weights for its loadings: they are C times B⁻¹. In a group with several, solve that group alone, by QR of its rows times the root of w·h·d, and call a loading zero below τ of the coefficient's largest in that group.
4. Withhold as unresolved only when a solve fails or a slope is not finite and positive in a group with several directions. The library refuses collinear terms before this.

| check of the fix | result |
| --- | --- |
| the plan's 26 frozen cases, 60 draws each ([frozen.out](evidence-review/rev4/frozen.out)) | same flags as rev 4 in 25, no wrong flag, all smooth controls kept |
| the 26th, `small` (a loading of 2⁻⁴²) | the 32 flat draws stay shown, and **31 of the 32 cover** |
| the plan's attack with opposite predictors | same: 60 slopes kept, 60 intercepts flagged, twice |
| weight 1e8 on one group ([rest.out](evidence-review/rev4/rest.out)) | right in 10 of 10 for both coefficients |
| the middle loading on x = −1, 0, 1 | absent for identity, present for log and logit |
| 300 random designs of 2 to 4 separate groups, randomly recoded, column scales over 8 decades, weights over 8 | the groups are found in 300 |
| run time, 20,000 rows and 8 terms | .08 s against .39 s for the exact form; the fit takes 1.9 s |

`small` and `tiny` are no loss. A loading of 1e-11 of the largest matters only for a cost that is 1e11 times the others, and nearly all of those intervals cover.

**Changes to the text.** In 2.2 replace the two paragraphs on exact ratios by the four points. Drop from T9d `small`, `tiny` and the normal-matrix mutation, and from T9e the step of one floating-point unit. Add to T9b separate lines
with V centred at .3, at its mean, standardised and times .1 (the seeds of `centred.py`), each with the exact partition as the mutation that must fail. Correct 2a, results.md and rev4-answers where they praise the exact form.

## 2. Major: the floors do not yet fit with X353

[X353](https://github.com/esbraun/cleverly-beta-plans/blob/535cbc30af97c2fabe345033048e6db906466414/rows/X353/plan.md) section 5a changes the same table. It lands first, raises entries of rules and stochastic plans without measuring them, and leaves their measurement to X385. **The order works, and the count is right:** 364 entries of means and contrasts are below 40,
and 187 of them (95 rule, 92 stochastic) are among X385's 281 ([shared.py](evidence-review/rev4/shared.py)). The other 94 of X385 are working-model entries, which X353's wider interval does not reach. Three parts of section 5 fail as written:

- **Step 3 keeps `max(shipped, routed)`.** After X353 "shipped" includes its unmeasured raises, so a new run could never bring such an entry back. For the 187, use the entry of `3447345d` as the lower limit and let the routed value replace X353's raise.
- **The list is made from entries "below 40" in the shipped table.** An entry that X353 puts at 40 would fall out of it. Freeze the 281, their old floors and `order.csv` at `3447345d`, as [entries.csv](probes/rev4/entries.csv) has them. The build then *changes* fewer than 281 entries, by the number that X353 puts at 40.
- **Section 8 waits for X345 only.** It must wait for X353 too, and each new run needs a library with both changes.

X353's raises of static entries are measured, stay, and count in the last maximum. They can block more of the ten queued identity entries than the four that are blocked now. Between the two merges X353 has the stale maximum of the closing check itself:
a raise in `ENTRY_RAISES` does not reach the identity entry. The committed-record test (`test_few_cluster_longitudinal_committed_record.py:254-255`) turns red on it, so X353 has to bring step 4's last maximum along.

The price stays an estimate at the old stopping points. X353 makes some cells harder to pass, so some will need more draws. If every fit of the 14 combinations ran to 8,000 draws, their property part would go from 226 to 585 CPU-hours before overhead. The cap of 384 holds, and what is not finished stays at 40.

## 3. Minors

1. **Something closed was removed.** Section 2a no longer has its fourth question, what ends the row. Put the sentence of rev 3 back. Section 5 step 4 still has the rule. Nothing else that was closed changed: the diff touches only the working models, the floors, their tests and texts.
2. **"The data cannot tell a level that hides much from one that hides little" is too strong** (section 1). The largest variance a yes/no level can hide is computable from its weights and size, and it does separate the laws tried (section 4). Say that no *validated* rule tells them apart yet, and that X387 brings one.
3. **Small groups.** The docs should give the number: with an indicator for a group of 8 to 12 people the coefficient often loses its interval, from 20 people on rarely (section 6). With effect coding the intercept reads that group too and goes with it.
4. **Seven labels need no computing.** Of the 23 entries that no screen touched, 7 are outside the queue. A checked screen could give them back later. That is not a reason to change rule (b).

## 4. The price for event outcomes

**It is the same price per interval, and it is paid more often.** The 266 of 596 come from very different cases:

| cases of the plan's probe | shown and withheld | of these cover today |
| --- | --- | --- |
| cost outcomes with a rare large cost | 310 | 0 |
| `small`, no longer withheld with the fix | 32 | 31 |
| a four-person site | 5 | 5 |
| survival | 120 | 112 (.93) |
| competing risks | 129 | 118 (.91) |

.93 and .91 are at and just below the low end of the .93 to 1.00 that Eric was told for yes/no outcomes. How often it happens is another matter. In my own law (500 people, six visits, a rule that follows a changing state, hazard about .02 per visit, 85 draws) the rule's risk at a visit loses its interval in 22% of cases, and in about half of them at visits 5 and 6.
89 of those 90 intervals cover. With a hazard of .05 it is 5% ([events.out](evidence-review/rev4/events.out)). The plan had numbers of this kind since rev 2 (61 of 130 final risks, 121 of 130 restricted means), but they never reached Eric. He should hear them.

**Could a rule separate the cases? For most, very likely yes.** Let R be the standard error with the largest variance that the level can still hide, over today's. In my event law R was 1.04 to 1.11 in the middle 80% of the withheld intervals.
On the saturated means of [widen.py](probes/rev1/widen.py) and two laws of my own ([sep.out](evidence-review/rev4/sep.out)) it stays apart from the failing kind:

| law | R, middle 80% | covers today |
| --- | --- | --- |
| a tenth treated, risk .05 | 1.10 to 1.12 | .948 |
| half treated, risk .03 | 1.18 to 1.23 | .833 |
| few and heavy, risk .3 | 1.57 to 1.83 | .598 |
| few and heavy, risk .5, two backgrounds | 1.55 to 3.16 | .37 and .09 |
| six rows of weight 30, and one of weight 40 | 3.8 and 11.4 | 0 |

A limit on R somewhere between 1.2 and 1.5, with the widened interval below it, would return most event intervals and none of the failing kind. It is a new claim: my R is for means and not for contrasts, and it takes a study with a design review. So it belongs in [X387](../X387/scope.md), which should name event curves as its first case and follow directly. It is no reason to hold X385.

## 5. 40 for all entries

**Worth it.** Compared with the finer rule (258 with the step pilots; 251 was the count before them) it costs 23 labels, all of stochastic plans with one outcome at the end. 16 of the 23 are in the queue anyway. No interval is lost by a raise: at 15 clusters the raised estimate keeps its limits and reads `few_cluster_estimand_plugin`. The finer rule would need a proof of absence for every exempted entry, kept up with each change of the study.

## 6. A group of very few people

60 draws, 600 people, an ordinary cost, coefficient of the group's indicator, whose truth is 0 ([sites.out](evidence-review/rev4/sites.out)):

| people in the group | flagged | shown today among these | cover |
| --- | --- | --- | --- |
| 1 (the plan's probe) | 33 | 0 | |
| 4 | 32 | 5 | 5 |
| 8 | 35 | 19 | 17 |
| 12 | 17 | 15 | 13 |
| 20 | 3 | 3 | 3 |
| 40 | 0 | 0 | |

A level with a single follower is constant by definition, and that is most of the flags. The cost is real but small, it falls on coefficients that rest on a handful of people, and the other coefficients keep their intervals unless the coding makes them read the group. An exception for one or two units was tried earlier and failed. Accept it, with the docs line of minor 3.

## 7. Checked numbers for the question on computing

| | end of study | survival | competing risks | all |
| --- | ---: | ---: | ---: | ---: |
| entries raised to 40 | 129 | 88 | 64 | 281 |
| of these in the queue | 67 | 18 | 6 | 91 |
| CPU-hours, queue | 183 | 119 | 40 | 342 |
| CPU-hours, all | 1,192 | 827 | 1,317 | 3,336 |

By kind: 95 rule, 92 stochastic plan, 94 working model. The earlier [guess](probes/close-check/rerun_guess.out), from coverage alone and without X353, expects 52 of 54 queued entries that it could read to come back below 40, and 177 of 214 overall. At most 87 of the 91 can come back, fewer if X353 raises static entries.

## Limits

The library has none of this code yet. My event law is one law with 85 draws for the main hazard, and its contrasts with "never" cover only about .75 today, withheld or not, so I draw nothing from them. R was computed with the known treatment chances.
