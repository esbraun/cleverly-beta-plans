# X408: independent review of plan rev 1

2026-12-31. **Verdict: amend, then implement.** Plan at plans `ea34c92f`. Code read and run at cleverly-tmle main `65054849`; the plan's prototype applies there unchanged.

**0 blockers, 4 majors, 4 minors.** The gap and span rule is right for a report of plans. Two repairs narrow or complete it (M1, M2). Two more keep the final test from ending the row for a reason that has nothing to do with the rule (M3, M4). Scripts: [independent-plan-review/](independent-plan-review/README.md). The reserved seed was not drawn.

## Answers to the two questions

**Can the rule spare the static hazard total? Yes, and it should.** Its standard error is not an accident of the engine. It is main's node supplement, which exists for this error (M2).

**Are the limits fixed before a draw?** Yes: every limit of parts A and B is a number or an exact comparison in rev 1, and `40827031` occurs in the two repositories only as the reservation (one other match is a run of digits in a study table). The harness is not written yet, so commit it before the draw (m3). A rehearsal of part B's laws on main, seed 408999, gave no error, no refusal and no nonfinite number in 260 iterated-mean and 30 hazard samples. B4 held in all 202 full samples. B3 held too, but M2 changes what it must ask.

## Claims checked

| claim | verdict |
| --- | --- |
| the total under a dynamic plan misses whenever everyone has failed | right. Derived apart: the total's indicator is 1 for each follower, so centring leaves no variance, while the chance of a survivor is positive |
| $A(j,s)=\sum_{h\ge s} b_{jh}$, and a survivor adds 0 | right |
| timing and between-plan differences keep an interval that mostly covers | right on the plan's laws. It fails for a small first hazard (m2) |
| tolerance, scale, offset, zero slope, cancelling leaves | right: attack.py gives the plan's decisions on `65054849` |
| "neither gives a generally justified boundary interval" for the static hazard fit (§1, §9) | wrong (M2) |
| the working-model rule is "exact for a saturated identity cell" | right, but the usual intercept and slope model escapes (M1) |
| fixed checks need no pass probabilities (§5) | wrong for part A (M3) |
| the code anchors at `f692d5fe` | ten opened, all right. Main has moved in `estimator.py` and `results.py` |
| no registered study moves | the plan's screen was read, not repeated. No reason found to doubt it |

## Majors

**M1. A working model with an intercept and a slope still shows the false interval.** §2.1.5 screens sums within one term only. In the commonest working model the total of a plan is the intercept plus the slope, added over the causes, so it reads two terms and is let through. `r_msm.py`, 22 full samples of 600 people, true total .9975:

| total of the full plan | shown under rev 1 | covers |
| --- | --- | --- |
| from the plan's own risks | 0 of 22 | |
| from a model with one term a plan | 0 of 22 | |
| from an intercept and a slope | **22 of 22**, 1.00000 with SE 3e-4 | **0 of 22** |

*Smallest repair, tried (`fix.py`, B).* For the identity link, a coefficient is a signed linear function of the plans' risks. Give it those leaves, with the projection weights that `_model_scope._loadings` already computes, summed over the rows. The ordinary rule of §2.2 then reads any function of the coefficients, and the special cases for one term and mixed signs go. Result: 0 of 22 shown for all three totals, and the difference of two plans' totals, which covers 22 of 22, stays in both forms. Undo the column scaling of `_loadings` when terms are combined. For another link keep the rule by term, and state the limit in the docs. T5 needs the intercept and slope model as a case that fails without this.

**M2. The rule takes away an interval that main has built for exactly this case.** Under a static plan the hazard fit reads a treatment cell whose people at risk all failed. Main flags that cell and adds the node supplement, which reaches the exact one-sided binomial limit of the hidden risk (`docs/technical-reference/longitudinal-tmle.md`, "A node with no event"; `inference/node_variance.py`). It is documented to pass to a contrast, a ratio and `rmst()` at their own gradient. `r_node.py`: the total has a standard error of .0121, of which the curve gives 1.6e-12 and the supplement all the rest. The dynamic plan and the iterated mean carry no supplement, and their totals have a standard error near 0.

So this is no "SE cutoff" and no exception for an engine. The missing outcome is already paid for. The plan counts 6,000 of 6,000 covered. Here it covered in 1,680 of 1,680 more full samples, over n = 100 to 2,000, first hazards .2 to .95 and a survival chance that sits in one stratum (`r_static.py`), and in 180 of 180 with heavy rows, clusters, or three visits (`r_static3.py`).

*Smallest repair, tried (`fix.py`, A).* A full plan has no gap when every masked follower at H lies in a cell of `boundary_cells(fit)` at node H that has a mass and whose people all had an event. Such a plan adds nothing to the width either: the supplement pays for its own plan, not for another. Results (`r_fix.py`):

| fit | total shown | today's interval covers |
| --- | --- | --- |
| hazard, static, n = 100 and 600 | 80 of 80 | 80 of 80 |
| hazard, dynamic, n = 100 and 600 | 0 of 68 | 0 of 68 |
| iterated mean, static and dynamic | 0 of 120 | 0 of 120 |

Where the supplement is out of reach, main already withholds, and the plan never reopens that. Change B3 to match: a full hazard sample whose plan is static keeps today's inference, and the independent mask of the harness must decide which samples those are. Six of the 20 full hazard samples of the rehearsal were static, so both cases occur.

One difference stays and belongs in the docs: a fit of any event on the same rows withholds its risk, because main withholds a risk that sits at 1 even with the supplement. The total of two causes has no such range check today, and its interval can pass 1. That is not this row's defect, since the interval covers.

**M3. Part A can end the row by chance, and cannot find a wrong rule.** A1 to A3 count coverage of a closed form. No line of the build runs in them, so an error in the rule cannot fail them. A correct build can: with 60,000 full samples a cell (`r_gates.py`), three gates at n = 100 sit close to .80.

| cell at n = 100 | gated | coverage | chance to miss 1,600 of 2,000 |
| --- | --- | --- | --- |
| h .2, share .5, m 3 | T2−T1 | .8203 | .009 |
| h .2, share .1, m 3 | T2−T1 | .8202 | .009 |
| h .7, share .1, m 3 | P2−Q2 | .8247 | .002 |

Together at least .020, and under §2a.4 a miss closes the row. *Repair:* report the coverages of part A without a limit. Put a limit on what the build decides there: feed the drawn event paths to the shipped decision function, and require T2 withheld and each of P2, P2−Q2, T2−T1, d:P2 and d:T2−T1 kept in every full sample whose observed pairs say so by an independent count. That limit fails on a wrong sign, a lost cause or a wrong span, and has no chance error.

**M4. The byte comparison needs one processor type, and the plan does not ask for it.** Part B splits three runs into twelve shards and fixes Python, numpy and the packages, not the machine. OpenBLAS picks its kernel by processor. `r_blas.py`, 12 weighted full hazard fits with every seed fixed:

| two runs of main | equal curves | largest gap in a point or SE |
| --- | --- | --- |
| same kernel | 144 of 144 | 0 |
| Haswell against SkylakeX | 41 of 144 | 3.3e-7 |

The limit is 1e-9 and equal bytes, so two cloud machines of different types would miss it with no change in the code. X350 closed on a miss of that kind. *Repair:* run the three members of a shard on the same machine, set and record `OPENBLAS_CORETYPE`, and make the comparator refuse, as an infrastructure failure, a triple whose recorded processor or kernel differs.

## Minors

- **m1. A plan against the mean of two others loses an interval that covers.** The width W takes the largest single plan, so in T(rule) − (T(none) + T(all))/2 each half counts .5 against a gap of 1. In 104 full samples it covers 99 and rev 1 withholds all 104 (`r_three.py`). With the widths added over the plans it is kept in 104, and all perturbations of attack.py still lose the interval (`r_three_sum.py`, `fix_sum.py`). People of different plans can vary apart, so the sum is the better reading. T(rule) − .9 T(none) covers 103 of 104 and is withheld either way: name that cost.
- **m2. The kept restricted mean can miss as badly as the total.** One early failure gives the whole width. In samples of 600 with m = 3, coverage of the kept interval is .93 at a first hazard of .2, .84 at .02 and .000 at .005, where 78% of full samples are kept (`r_rmst.py`). It is today's interval, so nothing gets worse. But §1 rests on hazards of .2 and .7. Add these numbers to the plan and one sentence to the docs.
- **m3. Freeze the harness.** Commit the worker, the comparator and the list of expected decisions, after the build review, and name that commit in the plan before the first draw.
- **m4. The base has moved.** Pin the build to a main at or after `65054849` and refresh the anchors. X385 may land first; §8.2 covers that.

## Not checked

Repeats, replicate designs, bootstrap marks and saved results were read, not rerun. Repair A was tried with one fold and up to three visits, repair B with a design that is the same for every person.
