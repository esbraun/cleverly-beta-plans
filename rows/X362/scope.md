# X362 A fitted policy at a categorical visit gives every unit the policy of fold 1

Opened on 2026-12-28 from the tests of [X355](../X355/plan.md). Confirmed on cleverly-tmle main `6c3037ae`. This page is the short plan: a builder needs nothing else.

## Finding

`FittedPolicy(name, fit=..., target="fold_average")` calls its fitting step on the training rows of each outer fold. Each unit should then get the policy of the fold that holds it out. At a categorical treatment visit of an `LTMLE` fit, every unit gets the policy of fold 1. No warning says so, and the fit shows an interval.

Two visits, 4,000 rows, levels 0, 1 and 2 at visit 2, `Y = A2 + noise`, four folds. The step returns "leave the treatment as it is" for two folds and "set it to 0" for the other two, so the fold average is about .5.

| policy at visit 2 | `LTMLE` | `SDR` |
| --- | --- | --- |
| as is, for everybody | 1.0122 | 1.0122 |
| 0, for everybody | -.0003 | -.0003 |
| as is in folds 1 and 3, 0 in folds 2 and 4 | **1.0122** (standard error .0131) | .5145 |
| 0 in folds 1 and 3, as is in folds 2 and 4 | **-.0004** (standard error .0027) | .4974 |

Rank S2: the number is wrong without a word, and its interval is many standard errors away. The label is `experimental`, and few users fit a policy at a categorical visit, so it is not S1.

## Reproduction

[evidence/probe.py](evidence/probe.py), a few seconds. Its output on main is [here](evidence/output-main-6c3037ae.txt).

## Cause

`_stitched_plan` (`src/cleverly/longitudinal/regimen.py:1826`) starts from fold 1's plan and replaces only `policy_targets`, row by row. Those exist at a dose visit and at a mixed visit. A categorical visit has no targets. Its policy is in two other fields, which stay fold 1's:

- `Plan.policy`: the `(n, K)` weights of the levels the policy sends a unit to. The regression carries them.
- `Plan.mtp_assignments`: the level maps of each branch. `_mtp_numerators` reads them for the ratio's numerator, so the clever weight is fold 1's too.

`SDR` reads `plan.fold_plans[k]` in fold `k` and is right in its mean. Whether its weight or its stored `RegimenFit.policy` reads the top plan is to be checked. `RegimenFit.policy` is read by the support report, by the at-risk warning and by X355's rule.

Which declarations reach it:

- `FittedPolicy` at a categorical visit: yes.
- A data-tuned cap (`DoseQuantile`, `SupportBoundary`) with `target="fold_average"`: read from the code, no. A tuned cap needs a dose, so its visit has targets, and those are stitched. A categorical visit in the same plan has a fixed policy, which is the same in every fold. The builder confirms it with a test of a plan that has a tuned dose at visit 1 and a fixed policy at a categorical visit 2.
- `FittedPolicy` at a visit of one continuous dose: **yes, when its policy is randomized and the probabilities or the number of branches differ by fold** (added on 2026-12-28, during the build). The sentence above on doses holds only when every fold draws its branches with the same probabilities: the targets are stitched, but the probabilities stayed fold 1's, in the regression, in the classifier's numerator and in the stored policy.
- A mixed visit (a level and a dose) with a `JointPolicy` from the step: right on `ratio="density"` (.4906 and .4878). On `ratio="classifier"` the fit ends in a bare `AssertionError`, in both estimators.

## Fix

Stitch, do not refuse: the fold plans are there, `SDR` already gives the right mean, and the target is documented (`longitudinal-tmle.md`, "Fitted policies").

1. In `_stitched_plan`, build `policy` row by row from the plan of the fold that holds the row out. The probe does this in a trial, and `LTMLE` then gives .5127 and .4992.
2. Do the same for `mtp_assignments`. The number of branches and their probabilities can differ between folds, so the simplest form pads each fold's branches with branches of probability 0, or adds each fold's branches with a per-row probability. If neither fits the readers, compute `_mtp_numerators` from each fold's plan and take the row's own, as `_continuous_node_ratios` does through `fold_plans`. The trial of step 1 leaves this out, so its weights are still fold 1's. A test on the mean alone does not see it.
3. A fold's plan can have a visit resolved as a rule (`collapse=True`), and another fold's not. Then `policy` is `None` in one of them. Give the collapsed one its one-hot matrix before stitching. The same holds for `mtp_nodes`, `point_mass_nodes` and `values`: check each field of `Plan` and say in the function which ones are the same in all folds.
4. The mixed visit with `ratio="classifier"`: find the assertion. Either pass the folds' own maps, or refuse before any learner with a record that names `ratio="density"`.

## Acceptance

1. `LTMLE` and `SDR` on the case above, for an alternating step and for the reversed one, against the fold average by hand (each fold's mean outcome under its own policy). The mutation that keeps fold 1's `policy` must fail.
2. The numerator: with a wrong outcome model (a constant learner) and right treatment probabilities, the estimate still matches the fold average. The mutation that keeps fold 1's `mtp_assignments` must fail. A step whose folds return a different number of branches is one of the cases.
3. One step that returns a policy that collapses to a rule in one fold only.
4. A survival outcome (iterated mean), and a later visit after the fitted one, so that the weight of the fitted visit enters another visit.
5. The tuned plan of "Which declarations reach it", unchanged to the last digit.
6. **The test that needs X355**, in `tests/unit/test_unseen_history_share.py` once X355 is on main: two visits with `(A1, A2)` counts (0, 0): 200, (0, 1): 300, (1, 0): 150, (1, 1): 150, (1, 2): 200. The step returns "one level up, at most 2" for two of four folds and "as is" for the others. Nobody has level 2 after `A1 = 0`, so `RegimenFit.unseen_history.share` must equal the weighted share of the units at (0, 1) in the two folds that move up, about .15. Read with fold 1's policy it is 0 or .3. If this row merges first, X355 adds the test.
7. No study reruns: the registered uses (`canonical_mtp_tuning_extensions`, `canonical_point_mtp_tuning`, `point_mtp_tuning_properties`) shift a dose. Confirm it.
8. A release note that says which fits gave a wrong number.

The change corrects an estimate, so it needs the reviews of a statistical row.

## Added during the build: dose visits

[evidence/dose_probe.py](evidence/dose_probe.py): two visits, 4,000 rows, a dose at visit 2, `Y = dose + .2 W + noise`, four folds. The step returns a randomized shift: up by 1 with the probability shown, else as is. Estimates minus the mean of `Y`, on the tree that had only the categorical repair:

| probability of the shift, folds 1 to 4 | right | `LTMLE` classifier | `LTMLE` density | `SDR` classifier | `SDR` density |
| --- | --- | --- | --- | --- | --- |
| .9 in every fold | .9 | .895 | .898 | .895 | .898 |
| .9, .1, .9, .1 | .5 | **.895** (standard error .019) | **.900** | .499 | .502 |
| .1, .9, .1, .9 | .5 | **.100** | **.098** | .496 | .495 |
| 0 (one branch), .9, 0, .9 | .45 | `ValueError` | **-.002** | `ValueError` | .445 |
| .9, 0 (one branch), .9, 0 | .45 | `ValueError` | .452 | `ValueError` | .453 |

After the repair all four columns give .446 to .453 in the last two rows and .495 to .502 in the two before them; the first row is unchanged. Point-treatment fits were right in the same cases: they keep each fold's policy whole and mask it to its held-out rows.

The repair covers categorical, dose and mixed visits, which are all the kinds of visit that a `FittedPolicy` accepts. [build-notes.md](build-notes.md) lists the routes and the fields of `Plan`.
