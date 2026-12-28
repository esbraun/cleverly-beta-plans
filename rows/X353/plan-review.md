# X353 plan review

**Verdict: amend then implement.** The amendment to the bound (finding 1) changes the theory and the study, so a repeat review should read it before library code starts.

Read: plan.md rev 1 and probes at cleverly-beta-plans `d2a7f459`; code at cleverly-tmle `e5b8b2c1`. Scratch scripts are in `/tmp/x353rev` and are not committed.

Counts: 1 blocker, 4 majors, 7 minors, 2 nits.

## Verified claims

| claim | check | result |
| --- | --- | --- |
| the shipped term is not a variance bound for five units or fewer | `node_variance.py`, `sequential.py:5239` | true |
| the added standard error grows by 3.2, 1.7, 1.4, 1.2, 1.08, 1.03 | recomputed for equal weights | 3.203, 1.665, 1.375, 1.192, 1.078, 1.027 |
| no interval gets narrower | fewer units give a larger limit, p(1-p) grows up to 1/2, the factor is at least 1, and `NodeLoadings.bound` is monotone in nonnegative loadings | true |
| the factor is well defined when cells are added | it is set cell by cell before the sum, and the norm of a sum of nonnegative loadings is at least each part's | true |
| hidden error at most the summed hidden hazard times the mass, for competing causes, cells held at 1, cause contrasts, shared cells and restricted means | derived again. Horizons of one regimen load proportional vectors, so same-sign errors add in full. A shared cell in a difference partly cancels. A cause contrast can move by twice the hazard, and its two gradients sum to that | true, given a correct limit on the hidden hazard (finding 1) |
| pilot, horizon 3, flagged draws, plan's rule | recomputed from the stored pickles, plain scale | .948, .996, .996 and .925, against .944, .996, .988 and .930 on the logit scale in the plan |
| primary standard-error ratio | the same pickles | 1.12 as a root mean square, 1.07 as a mean. With the mean form it stays under 1.2 in 98% of resampled studies of 1,000 |
| `boundary-node-ltmle`, primary row `never` | 300 paired fits of `interior_n200` with the prototype | flagged on 11%; SE ratio .9563 to .9579; coverage .923 both ways. It stands |
| the mass can be computed where section 3 says | `_target` (`hazard.py:4822`, `:4842`) holds the state for both algorithms and for policies through `target_mtp` (`:4941`). `_bounded_records` passes the report on. `target_hazard_msm` has its state at `:5229` | true |
| linear remainder not affected | no reduced regression is fitted | no finding |
| count followers instead of all units | the followers are a subset of rows without the event, so the limit is valid for them, and it agrees with X347's follower masks | right in direction. The count alone is not enough (finding 1) |
| order against X337, X345, X347, X334, X343 | their plans | no finding on the order. X334 has a device that this plan needs (finding 1) |

## Findings

### 1. Blocker: the bound fails when followers have unequal weights, and the plan claims the opposite

Section 2.2 says that one hidden cell makes the interval miss with probability at most alpha/2 "at any m and any hazard". The limit is for the unweighted mean hazard of the m units. The error weights the units by the clever covariate. If a few units carry most of the weight and the hazard, and many units of small weight have a low hazard, m is large and the limit is small. The "Limits" paragraph admits that such a cell "can hide more". That contradicts the claim, and section 2a.3 does not try the case.

By hand, one visit, known weights. "Error" is the hidden error over the mass:

| cell | chance of no event | error | reach today | reach, plan |
| --- | ---: | ---: | ---: | ---: |
| 3 units of weight 1, hazard .4, and 100 of weight .01, hazard 0 | .216 | .300 | .157 | .157 |
| 5 units, hazard .3, and the same 100 | .168 | .250 | .133 | .133 |

In the package (`het3.py`): the design of `sup.py`, 2,000 rows, but the policy treats with .3 when W = 1 and .003 when W = 0. The treated shares are .005 and .06, and the treated hazards .3 and .01. This is an ordinary policy that depends on a covariate. In 300 samples the horizon 1 estimate was `supported` with a flagged cell in 36. The cells listed had 37 to 76 followers.

| flagged estimates, `supported` | today | plan |
| --- | ---: | ---: |
| horizon 1 (36) | .278 | .278 |
| horizon 2 (104) | .750 | .750 |
| horizon 3 (163) | .730 | .730 |

The row changes nothing here. The horizon 1 misses are 26 of 283 estimates, 9% and not 2.5%. The plan's statement that intervals change only under 50 units hides this, because these cells have about 50 followers.

**Remediation.** Replace the limit by the largest weighted hidden share the data allow. With unit weights v_u = |C_u|, maximize sum(v_u d_u) / sum(v_u) subject to prod(1 - d_u) at least alpha/2. The solution is 1 - d_u = min(1, lambda / v_u), with one root for lambda. It equals the shipped limit for equal weights and is never smaller, so no interval narrows. Use the larger of the two in the reach. A prototype on 300 fresh samples of the law above covered .955 at horizon 1 (44 estimates, today .409), .881 at horizon 2 (101, .673) and .838 at horizon 3 (167, .737). The remaining gap needs an explanation: estimates without a flagged cell cover only .71 to .84 on this law. X334's plan (section 2, "the reach") solves the same problem with cuts by size, so use one device in both rows or say why not. Restate the claim with what stays unproved: strata that hold mass but have no follower in the cell. Add this law to 2a.3, and a T1 case with unequal weights and hazards whose mutation is the unweighted limit.

### 2. Major: the study cannot see finding 1

No law in section 5 lets the policy share or the hazard depend on W (`sup.py`, `draw` and `regs`). The followers of a cell therefore have nearly equal weights. Every gate would pass with the defect above in place.

**Remediation.** Add a gated cell with a policy share and a hazard that depend on W, with the unweighted limit as its negative control. Pilot it. Read horizon 1 or choose a law whose rest is calibrated, because the rest of the estimate undercovers at horizons 2 and 3 above.

### 3. Major: a route is missing, a path on which nobody is left at a later node

`_held_cells` holds a cell only when it has a row (`hazard.py:2862`, `:2874`: `present & ...`). When the last follower of a path leaves by censoring, or by events mixed with censoring, the path keeps fitted mass at the next node. Its hazard there is an extrapolation, no cell is flagged and no supplement is added. The check `_check_policy_arm_support` (`sequential.py:3735`) reads the level and not the path, so the fit runs. This is the plan's case "m is 0, the limit is 1" without any row to carry the loading, and "spread evenly over the units of the cell" has no unit to use.

On the pilot's own laws this happens in 5.7%, 9.8%, 12.4% and 2.6% of samples (2,000 draws each, `absent.py`; the count includes the about 2% of samples of the two rarest laws with nobody treated, which are refused). In 110 such samples of the `rare_high` law, estimates at or after the empty node with no flagged cell read `supported` and cover .81 (116 estimates), today and with the plan. The route table does not name it. [X355](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/scope.md) covers levels nobody took after a history nobody had, and is not triaged.

**Remediation.** Either flag such a path with its mass, a limit of 1 and a stated carrier for the loading, and add a test, or put it out of scope by name, extend X355 or X357, and publish its share and coverage in the study.

### 4. Major: the primary's gate is not defined, and one reading of it fails half the time

Section 5 says "On the flagged draws, the exact 99% lower end of coverage is at least .90" and does not say whether this binds `primary`. The pass probabilities are given only for the "gated" cells. With 1,000 fits, 62% flagged and the pilot's .930, the primary passes that gate with probability .50. At the .925 of the plain scale it is .32. On all draws with .940 it is .98. The harness also applies bias, coverage and standard-error legs to a primary (`tests/studies/evidence/performance.py:198`, `:234`), which the plan does not mention.

**Remediation.** Name the primary's legs. Gate coverage on all draws, or raise its size for the flagged gate. Compute the probability of the whole study with every leg, after the change of finding 1, which widens intervals.

### 5. Major: two gated cells lose more fits than the harness allows

At a treated share of .002 nobody is treated in 2.0% of samples of 2,000 rows (3,000 draws each for `rare` and `rare_high`), and the package refuses the fit. The pilot lost 9 of 300 and 7 of 300. `docs/development/method-benchmarking.md` (the table on failures) sets a loss bound of .01 by default. A cell above it reads "bound exceeded" before any clause runs. At 2,400 fits the allowance is 24 and the expected loss is about 50 to 70, so both cells fail whatever the interval does. The plan does not mention lost fits.

**Remediation.** Raise the treated share or the number of rows until the expected loss is well under .01 (at .003 it is .3%), and pilot again. Or declare a bound of up to .05 before the run, and include the harness's worst-case reading in the pass probability.

### 6. Minor: T8's mutation cannot fail its test

The mutation is "the count of followers without the maximum over the shipped term". The rule has no such maximum, and the plan's own next sentence shows that the result holds without one. **Remediation.** Use mutations that narrow: a factor allowed below 1, or p(1-p) past 1/2 with the factor removed.

### 7. Minor: the iterated-mean mass is misdescribed for held treatments

Section 2.2 calls it "the weights before the last treatment factor". On a held design the weights at node t-1 already contain the only treatment factor, so from node 2 on the mass is about a and has the truncation it is meant to avoid. In 60 fits of `static_it` the two agreed to about .01 on average at node 3. The probe shows no gain there with one or two units (.565 and .75, today and plan), so "covered" in 2a.2 means only that the code runs. These fits read `experimental`. **Remediation.** Correct the text and state the limit. One minus the fitted all-cause risk at the horizon before is a mass without that truncation, where that horizon is available.

### 8. Minor: modified policies and ratio trimming are not in the route table

A shift on a continuous dose is inside the reach. Its cell is the whole node and its observed slot has plug-in probability 0 (`mtp_inputs`, `hazard.py:2258`), so the mass must sum the policy slots and not the observed one. `test_a_continuous_dose_policy_reads_the_shared_cell_of_its_slots` rebuilds the old formula with a count of all rows. `ratio_trim=` replaces the clever weights and leaves the plug-in. Ratios are also the usual source of unequal weights (finding 1). **Remediation.** Add both routes, and a T2 case for a continuous dose with the observed slot as the mutation. I did not trace two-phase or missing-data compositions; the plan should name their state too.

### 9. Minor: the classification of the other survival studies is left to the implementation

`guide/studies.md`, "When a study reruns", asks for it in the plan. A wider standard error can turn a leg with an upper limit. **Remediation.** Count supplemented estimates in the committed or replayed draws now, at least for the studies of hazard policies, survival DR-TMLE without the guard, and few clusters.

### 10. Minor: "a little further out" understates the declared red legs

In 300 paired fits the standard-error ratio of the always risk moved from 1.36 to 1.49, and of the contrast from 1.22 to 1.32. The verdicts do not change. **Remediation.** Give the numbers in the "Recorded before" note, and check the texts of the owner `X54-supplement-width` in `roadmap.md:489` and `:643`, which section 7 does not list.

### 11. Minor: `rare_zero` has no pilot

Its flagged share is asserted and its bias, loss and coverage are not measured, yet the text says that each gated cell passes with probability over .99. **Remediation.** Pilot it with the others.

### 12. Minor: the control of `rare_high` will probably be dropped

At the pilot's .870 its upper end is under .90 with probability .96, and at .88 with .65. The plan's own threshold is .98. **Remediation.** Decide it now: gate only the paired gain there, and keep the control on `rare` and on the new cell of finding 2.

### 13. Nit: the range "every m under 50"

With the right variance the cell's own interval already reaches the error at one unit (.980 against .975) and from about 46 units.

### 14. Nit: one line reference

`estimator:6828` is a line inside `_warn_boundary_nodes`, not its definition. The other code lines checked in sections 1 and 3 point where the plan says.

## Checks by number

| check | result |
| --- | --- |
| 1 lines | finding 14 |
| 2 theory | findings 1 and 7 |
| 3 followers | right, not sufficient: finding 1 |
| 4 linear remainder | no finding |
| 5 routes | findings 3 and 8 |
| 6 code plan | no finding beyond the carrier in finding 3 |
| 7 tests | findings 1, 6 and 8 |
| 8 study | findings 2, 4, 5, 9, 10, 11 and 12 |
| 9 section 2a | findings 1 and 3 |
| 10 docs and open questions | finding 10. Question 2: no finding. Question 1 stays reasonable only once finding 1 is repaired, because the failing estimates read `supported` |
| 11 order | no finding |

## What rev 2 of the plan does with each finding

| finding | rev 2 |
| --- | --- |
| 1 blocker, unequal weights | fixed, with cuts by the policy's share, the device of X334, in place of the proposed weighted limit. On random laws of one visit the cuts leave 21 of 1,205 above a miss rate of .03, the weighted limit 52 and rev 1 160. The claim is restated and its limits are named with numbers (2.2). The law is in 2a.3 and T1 has the mutation. The gap at horizons 2 and 3 is few events: samples without a flagged cell fall short as much |
| 2 major, blind study | fixed: cell `unequal`, read at horizon 1, with today's form and the one-cut rule as controls (section 5) |
| 3 major, a path with nobody left | fixed: such paths become a cell without a follower, on several treatment nodes and on held treatments, with their loading spread over all units (2.2, T9) |
| 4 major, the primary's gate | fixed: legs named, coverage on all samples, whole-study probability about .97 |
| 5 major, lost fits | fixed: treated share .003, new pilots of 1,000 fits, 0 to 6 lost |
| 6 minor, T8 | fixed: two mutations that narrow |
| 7 minor, iterated-mean mass | text corrected and the limit stated. The alternative needs the horizon before, which a fit may not report, so it is not used |
| 8 minor, missing routes | added to 2a.2 and T2 |
| 9 minor, other studies | classified by replaying committed seeds: no flagged cell (section 5) |
| 10 minor, declared red legs | numbers and the two roadmap places added |
| 11 minor, `rare_zero` | piloted |
| 12 minor, control of `rare_high` | dropped |
| 13, 14 nits | corrected |
