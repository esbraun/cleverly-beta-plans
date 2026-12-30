# X382 evidence

First-run measurements retained. Code references checked on main
fcae02df915bfdb07c1e94d8c87d6d709453331f. See [the decision test](plan.md#2a-early-challenge).

Running probes/partial_node.py (seed 0) gives risk 0.216535 throughout.
With 600 rows then 476 retained, LTMLE gives separated_score_plugin (plugin SE
0.02634) then influence_curve (0.02745, node supplement). SDR gives
influence_curve then constant_node_plugin (both plugin SE 0.02634).

## Reach and severity

probes/reproduce.py prints the summaries and warning classes. All four labels are
experimental. With zeros, SDR shows [0.169, 0.273] and the difference
[-0.296, -0.132] silently. Its support reason mentions zero effective events.
Deleting zeros gives a DataWarning and neither interval. LTMLE gives
ConvergenceWarning and DataWarning then, after deletion, a node DataWarning,
[0.168, 0.275] and [-0.298, -0.131]. The reference stays at 0.433.
Keep S2 for a silent interval contrary to policy. No population usage data.

probes/rates.py gives exact per-plan mask exposure before fitting. Fair treatment,
first risk .2, independent 20% deletion by weight, visit-two hazard h among
survivors. Require at least one weighted follower and both outcomes before
masking. For h=.20/.05/.01 the shares are .1102%/6.668%/5.599% at n=100,
5.83e-18 (fraction)/.00572%/5.587% at n=600. Subtract the case of no weighted
followers from no weighted event with some deleted event, then add the
symmetric case. Zero exposure for positive weights including unweighted fits,
apart from refits assigning zeros. These are opportunities, not interval counts.

## Screen before choosing a rule

probes/refits.py reads the two sets of 5,600 committed property keys,
checks equality, reconstructs the draws and applies all multipliers by PSU.
At decision two, 0/179,200 BRR and 0/347,200 JKn refits change the decision.
Minimum retained count per outcome per regimen 32 and 90 respectively.
116 and 0 reported failed refits are included. CPU 0.422 s for first 100
draws and 21.016 s total. See tests/studies/replicate_weight_ltmle.py:102,
:215,:387 and replicate_weight_ltmle_properties.py:186.

## Smallest trial and feasibility (2a.1)

probes/trial.py changes just endpoint detection and the shortcut equality in
memory on the example path. Oracle knows visit 2 under a is structurally
event-free (true risk .2), deletes the uninformative rows and retains all
library gates. Need two corrected risk decisions out of two. Oracle and
trial both deliver two, with point differences under 2e-15. LTMLE regains
the supplemented interval (trial SE .0274485211, oracle .0274538359).
For SDR only the point survives under existing safeguards
(estimator.py:12769–12821,7165 and docs/architecture-invariants.md:366).
No extension of a binomial supplement to the SDR transform follows from
masking. Trial diagnostic SE .0263388093 versus .0263443498. Both SE ratios
match sqrt((600/599)/(476/475)). A constant check alone cannot guarantee
literal row-deletion equality of finite-sample corrections. No coverage
claim follows from a status match.

## First-run stop, resolved 2026-12-30

probes/ordinary.py screens seeds 0 through 199 of trial.sample, h=.01,
true risk .208. Fit all 14 exposed samples (7, 11, 18, 26, 47, 67, 73, 80,
95, 102, 115, 138, 144, 188). No events planted. Existing code after row
deletion and trial on retained rows agree on every decision below.

* All 14 SDR fits lose risk and contrast intervals. Seed 7 risk .202834
  (SE .026969), difference -.137621 (SE .040561), both experimental,
  become constant_node_plugin. Relabelling alone cannot restore the
  missing variance. The true second hazard is positive.
* All 14 per-plan LTMLE fits regain both intervals. Seed 7 risk .202834,
  SE .028269 with supplement versus diagnostic .026969 before.
* All 14 LTMLE MSM fits lose both coefficients and the intercept
  interval to CapabilityError (msm.py:718-731). Seed 7 loses even the
  varying reference's .340456 (SE .030445), alongside -.137622.
  The intercept reads b alone in this saturated identity projection.
  Refusing it is collateral loss for an ordinary varying target.

The decision permits SDR withholding and per-regimen LTMLE restoration.
It excludes every MSM path. The original trial deliberately exercises
the unsafe blanket rule. Use probes/check.py for the scoped comparison.
The summary above describes the old experiment, including the MSM loss
it would cause. No such loss occurred in the scoped test.

## Reproduction notes for the second run

Run the probes by path from the workspace root with the two library
import roots first, bytecode disabled and one numerical thread.

- check.py compares full results at fixed provenance time. edges.py
  compares training flags and statuses and round-trips the results.
  witness.py exercises initial equality, weight units, saved diagnostic
  omissions and the jackknife guard. survey.py uses both arms of an
  actual JKn comparison. It sets the two late event covariates to 0
  and 1 to avoid a separated full regression.
- inventory.py reads the registry, index and available committed
  summary, performance and property CSVs. inventory.txt lists every
  directory, row count, sparse count, source mentions and modules
  with explicit refit declarations. Mentions include shared imports.
- earlier.py without arguments screens property keys. Arguments 0 5600
  check the uncovered columns. Add --pilot with 0 800 for pilot keys.
  columns-0.txt and pilot-0.txt checkpoint each completed draw in order.
  Fields are index, BRR replays, JKn replays, comparisons, raised fits,
  cumulative CPU seconds for the invocation. A changed decision aborts
  before checkpointing. Use separate start indices for fresh shards.
  laws.py checks the totals and fixed weights. smoke.py times both full
  refit arms. See section 5 of the plan for the basis of the screen.
