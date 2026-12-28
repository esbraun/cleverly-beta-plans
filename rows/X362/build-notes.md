# X362 build notes

## Before library edits

I agree. At f22542f3 the supplied probe gave 1.0122 and -0.0004 for LTMLE
(truth 0.5), 0.5145 and 0.4974 for SDR. Replacing just the carry gave 0.5127
and 0.4992. The target stays the equal mean of the held-out fold means.
_regimen_target and _resolve_tuned_plan build the right plans. _stitched_plan
copies only dose targets onto the first plan.

| route before repair | verdict and evidence |
| --- | --- |
| Sequential LTMLE, iterated means including survival | Wrong. _untargeted_recursion_in_fold's training carry uses the fold plan but pooled_node_inputs and _fold_fluctuations get the top carry and cumulative numerator, including at later visits. |
| Hazard one_step and iterative | Unreachable. hazard.py H16 rejects fitted nodes. |
| Stacked and fold-wise evaluation | The stacked out-of-fold mechanism is wrong through _mtp_numerators. Each fold's own recursion is right. Fold-average targeting always splits the updates, with no separate longitudinal cv_evaluation option. |
| SDR | Mean and recursive clever weights right via fit_fold_mechanisms and the held-out slices. Reported node ratios, cumulative numerator and _fold_average_sdr's stored policy wrong via the top plan. |
| Strata | Baseline strata unreachable on LongitudinalData. Design strata only change _folds, so the same stitch is wrong. |
| Replay and other refits | Wrong wherever the original is wrong. _refit_bound reuses frozen plans and mechanisms. refit calls fit and resolves again. |
| Bootstrap, repeats | Unreachable via _refuse_fold_average_compositions and the declares_fold_average check before draws. |
| Support and warnings | Wrong mean ratio in validation.longitudinal and wrong level maps in _weight_longitudinal. _skips_positivity correctly skips the modified node. Support classification examines returned policies in _support.py. |
| Saved and loaded | Serialization preserves the wrong fit and recipe. _frozen_plans copies the top arrays. |
| Level maps | Wrong for _mtp_numerators, known-mechanism support and the plan fingerprint. Policy-weighted variance refuses tuned fits. |
| Dose and mixed | Tuned dose targets and fixed categorical visits right. Mixed density right on the probe (0.4906, 0.4878). _mixed_node_ratios asserts JointPolicy on the unresolved declaration for both classifiers. Use each resolved fold. |

fit_policy accepts only modified policies. _resolve_plan handles those before the
Stochastic collapse check. A one-level map is reachable, a fitted Stochastic
is not. Test collapse at the plan seam.

## Dose audit before extending the repair

The dose probe confirms the same cause. With up probabilities .9 and .1
the classifier gave .895 or .100 above the sample mean, and density gave
.900 or .098, against .5. The point route expands each fitted policy and
masks it to its held-out rows in _tuned_policies.py.

| reader | before the dose repair |
| --- | --- |
| Dose carry, targets, stored policy | Wrong. _stitched_plan skipped the carry for scalar doses and used its first width for targets. A short first fold lost later branches. |
| Classifier numerator | Wrong. _classifier_numerator zipped every fold's targets against fold 1's law, also in the stored SDR mechanism. The variance-only plural helper duplicates it but fitted policies cannot request that variance. |
| Density numerator, grids and atoms | Right. _density_numerator sums the fold's own branches and selects its rows. _continuous_node_ratios uses the common at-risk grid, declared support and node_atoms. |
| Classifier cutpoints | Right. _node_steps passes each branch set to _policy_steps, which indexes by fold and uses its training rows. |
| Mixed components | Right after the categorical repair. _mixed_node_inputs takes each resolved joint map, _mixed_node_ratios pairs its probabilities with component_design codes. Component levels and atoms belong to the data. |
| Names, labels and warnings | Right. _describe_node uses the public fitted name and _node_descriptor the fitted target. _support checks all returned policies. Support checks run on each resolved plan. Positivity skips policy nodes. |
| Support report, replay, fingerprint | Wrong inputs. The report reads node_ratio, replay uses the frozen plan, and _plan_fingerprint hashes the top policy and targets. |
| SDR | Its own fold recursion uses fit_fold_mechanisms, including its own branch law. Its stored classifier ratio and policy were wrong. |
| Separate learner diagnostic | _learner_longitudinal.balance_components resolves declarations again and takes targets[0] for randomized policies. This is a first-branch assumption independent of fold stitching, outside this estimate repair. |

## Verification after repair

The scalar dose uses the same carry and target stitch as a mixed visit. The
classifier pairs each resolved law with its own targets. The fallback block
passed to classifier_ratio is unused on cross-fitted plans because run_fold
selects fold_blocks[fold]. The repaired dose probe gave .496 to .502 against
.5 and .445 to .453 against .45. Both estimators replayed saved dose fits
under both ratios. Calling balance_components separately on those four
results raised DataError while resolving the fitted declaration again.

## Each field of `Plan` on a fold average

The top plan is the stitched one. A held-out row reads it. A fold's own training reads `fold_plans[k]`.

| field | on the top plan, before | after | who reads the top plan |
| --- | --- | --- | --- |
| `regimen` | the public declaration | the same | names, target descriptors, `balance_components` (which resolves it again and fails, a separate defect) |
| `values` | fold 1's. Observed arms at a policy visit, assignments elsewhere, so common to all folds unless a node collapses to a rule | row by row where a node collapses | recursion, masks, fingerprint, `RegimenFit.assignment` |
| `policy` | **fold 1's** at every fitted visit | the row's own fold, missing branches with weight 0 | regression carry, `RegimenFit.policy`, frequency report, fingerprint, replay |
| `point_mass_nodes` | fold 1's | only nodes that collapse in every fold | the note on collapsed plans, `sequential._is_rule_node` |
| `mtp_nodes`, `node_factors` | common to all folds | the same | policy visits, tilts |
| `policy_targets` | the row's own fold, but fold 1's number of branches | every branch, a missing one repeats a valid dose with weight 0 | regression designs, ratio support checks, fingerprint |
| `mtp_assignments` | **fold 1's** | the row's own fold, with a probability per row | `_mtp_numerators`, the check of a declared mechanism, fingerprint, `_weight_longitudinal` |
| `mtp_numerators` | computed from the fields above, so **fold 1's** at a categorical visit and at a dose visit with a classifier | the row's own fold | clever weight, cumulative weight, support report, `SDR`'s stored ratio |
| `tuning`, `folds`, `fold_average` | belong to the whole fit | the same | labels, refusals, targeting by fold |
| `fold_plans` | right | the same | each fold's recursion, `SDR`'s mechanism, density numerator, classifier |
