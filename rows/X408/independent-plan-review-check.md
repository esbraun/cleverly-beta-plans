# X408 independent review check

**Implement rev 2.** Checked against cleverly-tmle `65054849c4e3a314496f4161411c34eb5f405296`, Python 3.13 with numpy 2.5.5. No library edits or final draws. All eight findings accepted.

| Finding | Result | Reproduction |
|---|---|---|
| M1 | Confirmed. Intercept plus slope showed 22/22 totals, 0 hits. Signed leaves showed 0 and kept 22/22 differences. | r_msm.py and r_msm_fix.py, 408991 |
| M2 | Confirmed for static hazard fits carrying the supplement. SE .012138 versus 1.56e−12 from the curve, added variance .00014733. Independent check retained 6/6 static and 0/14 dynamic full hazard totals. | r_node.py, amend.py, mask_check.py |
| M3 | Confirmed. Three old per-cell miss estimates .0090, .0092 and .0019. One worst gate per cell gives .0202 combined. Zero differences in 3,360 support checks. | r_gates.py, 408993 and count_paths.py |
| M4 | Confirmed. Haswell twice gave 144/144 equal curves and zero gap. Haswell versus Nehalem gave 26/144 and a maximum gap of 2.1595863e−7. | kernels.py, 408997, 12 weighted fits per run |
| m1 | Confirmed. Summing widths kept 104 instead of 0 with 99 hits. The .9 subtraction still lost all 104 including 103 hits. | r_three.py and r_three_sum.py, 408992 |
| m2 | Confirmed. At 600, m=3, coverage among kept restricted means was .930, .843, .000 at first hazards .2, .02, .005, respectively. Last retention .775. | r_rmst.py, 408994 |
| m3 | Confirmed. Rev 1 names 0 frozen harness commits. The two tracked comparison scripts are historical. Require one reviewed bundle hash in the plan before drawing. | Tracked file inventory and rev 1 §4 |
| m4 | Confirmed. Base moved from f692d5fe to 65054849. The two report hooks moved from 11522 and 15969 to 11577 and 16024. The registry grew from 250 to 251. | Git diff and [ledger](probes/studies.out) |

## Additional attacks

[Prototype and fits](probes/amend.py), [output](probes/amend.out), [extra witnesses](probes/stress.py). Errors below are maximum absolute deviations over the two causes and all coefficients and draws. Projection weights are 2 for rule and 1 for control unless varied. The base terms are 1 and 7 times the rule indicator.

| Design | Error using marginal risks | Interpretation |
|---|---:|---|
| Base | 3.35e−14 | Exact to rounding. Leaving the column scaling in gave .189 |
| Observation weights .2 through 3, 50 clusters separately | 1.17e−15, 3.35e−14 | Exact |
| Five pooled folds, two repeats of three folds | 1.32e−14, 1.32e−14 | Exact per draw. A single three-fold split was refused |
| Three terms on two plans and two visits | 3.71e−14 | Exact, time supplies rank |
| Duplicate and all-zero column | no result | Existing rank refusal at reciprocal condition numbers 2.41e−33 and 0. No automatic drop. Removing the extra column gives the base case |
| Add W to the rule column, or give W its own term | .02514, .21681 | Row leaves exact, pooled slopes only |
| Extra W term, observation weights, clusters and repeats together | .18090 | Same limitation |
| Within-cell projection weights varying with W | .09336 | Same limitation |

The row calculation reconstructed every accepted projection to within 6.3e−14. The positive and negative parts retain the absolute scale of centred columns. A V difference on the extra-term design stayed inferential. An identity projection with modifiers can give a point other than a marginal total even when the common-shift test withholds. No subgroup guarantee follows.

The static hazard fit covered 157/157 terminal rows for both causes. Five folds gave SE .01236, 50 clusters .05299, and three visits .01371 on 114 terminal rows. One survivor in W=1 kept inference without a node. At zero weight the other 156 carried the supplement. Weight 99 on every 37th row preserved the sparse-arm refusal. Weight 1e−9 on late treated rows gave mass .0002903 and SE .0002962. Multiplying the recorded mass by 1e−30 still passed the presence test. Removing mass, one covered row or one node each restored withholding. A terminal cell with only Q and earlier P kept SE .02428. One of two dynamic treatment cells carried the supplement on 83/157 rows. Its SE .0120 did not exempt the total. With both cells covered, the dynamic total still went, including after adding the static plan's early risks.

JK1 linearized and refitted variances both carried .0263953 of node variance and retained inference. The ten-cluster jackknife carried the same amount and kept its unmeasured-estimand refusal. The tree was refused for variance refits, so the successful checks used logistic learners. Repeats carried no node despite a flagged cell, and withheld. Neither the dynamic nor the iterated total gained inference.

Ran attack.py, edges.py and routes.py with the amended prototype. All 18 unit and spacing decisions agreed. Both 1e−5 and 1e−9 contaminations by timing or control went, unit contributions stayed. All three scales, complement, log, .9 weighting, zero slope, both offsets and ATE cancellation went. One control survivor kept the difference. The zero-weight clustered survivor did not save the total. Saved one-visit restricted means stayed withheld. Point and variance assertions passed. Replacing the maximum by addition in oracle.py reproduced every non-timing output line (72,000 paths, 408007). The slope and three-plan reproductions in the table above test each repair in isolation.

## Test risks and scope

[Independent mask](probes/mask_check.py), seed vector [408999,i], i=0 through 29 in each method. Counted 20 full and 10 non-full per method, 6 full static. Zero mismatches for totals, complements, log totals, eligible seen sums and terminal table availability. No full any-event inference in the four B4 checks. These are development diagnostics, not the frozen harness.

[Input calculations](probes/chances.py) and [support enumeration](probes/count_paths.py) use no randomness. The independent count uses a first-event lookup and enumerates changes. The 12 target and 28 control supports cross ten functions. The inherited A validity gate still has .00827984 chance of failure. See §4 for B occurrence probabilities. Using only T as a witness, 14/30 hazard and 20/30 iterated calls changed, 16/30 and 10/30 stayed inferential. Plug-in absence estimates for changed and retained are respectively 4.17e−17 and 1.38e−20 over 60, 1.42e−191 and 3.66e−71 over 400. These extrapolations from 30 are imprecise. For zero observed fit or B4 failures, the one-sided 95% binomial upper bounds per attempt are 1−.05^(1/30)=.095 and per full sample 1−.05^(1/20)=.139. They do not establish a zero miss probability. No full comparator or cross-machine run was attempted.

Review filenames refer to [the review scripts](independent-plan-review/README.md). Use the workspace root, library src and root first, then probes, independent-plan-review and evidence on PYTHONPATH. One numerical thread and no bytecode. Run amend.py with arguments `m h attack edges routes`, stress.py separately, mask_check.py with `hazard 0 30` and `iterated_mean 0 30`. Run kernels.py in fresh processes with arguments 1, 2, 3 and the kernels above, then compare. Clear only those runs' temporary checkpoints before independent repetitions. Additional seeds were 1 for weighted node reproduction, 408001–408004, 408008–408013, 408015–408016, 408019–408021 for inherited fixtures and learners, 408031 for three visits, and 88002–88005 for the mask rehearsal.

The [study scan](probes/studies.py) read 4,258 summaries and 421,070 properties. The two remaining candidates are addressed in §5. All 251 studies have sparse files. No replicate count or fit replay was inferred from summaries. In particular working-model-few-events, canonical-ltmle-competing, canonical-ltmle-competing-crossfit and thin-node-supplement lack replicate tables here. The ledger names all missing files.
