# G-005 independent reproduction

**Release scope** — [density_review.py](../probes/G/density_review.py) once, against read-only library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This tests verdict eligibility on two fixed datasets. It estimates no sampling probabilities. No registered study, pilot, alternate seeds or retry to change a verdict.

## Dispatch

Coordinator only. Use a fresh private eight-vCPU, 32 GiB GCP worker, one-hour lifetime, budget launcher and unused prefix. Verify the pinned library, approved clean detached plans revision `REV`, free fleet capacity and available budget before launch. In `external-review/external-follow-up-audit` run

~~~bash
bash briefs/short.sh g-density-review "$REV"
~~~

Use the same sparse checkout as `g-band-fixed` including `tests/studies` and `tests/parallel.py`. Use locked Python 3.13 dev, no study extras, no `-I`. The existing wrapper sets the numerical thread limits to one, disables bytecode writes, refuses existing outputs, checks 3 GiB available memory and terminates orphan processes. The dispatch arm runs

~~~bash
test -f "$root/tests/parallel.py"
test -f "$root/tests/studies/refuter_calibration_band.py"
export PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1
mkdir -p runs/evidence
one g-density-review runs/evidence/g-density-review 900 probes/G/density_review.py
test "$(cat runs/evidence/g-density-review.status)" = 0
test -z "$(git -C "$root" status --porcelain)"
~~~

Expect minutes, allowing 900 seconds for the probe. The previous unprofiled fixed check took 122 seconds for 164 refits. Capture `runs/wave-g-density-review.txt` and `runs/evidence/g-density-review.{jsonl,stderr,time,status}`. Keep foreground checks active every few minutes until completion and instance and disk cleanup. Verify both archive hashes, pinned environment and all output records. Preserve partial outputs and send the last complete case on interruption. Before any recovery check prior receipts and resume only unstarted work. Coordinator owns dispatch, artifact transfer and pushes of verified partial and final outputs. Keep the earlier `g-band-fixed` records intact.

## Fixed inputs

Use one draw per design via the pinned band study's data generators and policy declarations only. Construct each fit afresh on a deep copy. Keep five folds, simultaneous inference off, the public contrast names, default band permutation for PJ1 and default band Markov draw for LJ1. The data sizes change from the earlier check while remaining above the 2,000-row minimum and below the dimension limits. Confirm at least 688 outcomes of each class for LJ1.

| Cell | Rows | Data seed | Fit seed | Refutation seed | Outcome nuisance |
| --- | ---: | ---: | ---: | ---: | --- |
| PJ1 | 2,400 | 4103 | 4201 | 4303 | OLS, bounds [−15, 15] |
| LJ1 | 2,800 | 5101 | 5209 | 5303 | GLM for both regressions |

For each design run the published quadratic classifier with 20 placebo refits as the positive control. Then run ordinary logistic regression (`max_iter=2000`) for 20 classifier refits and for 20 density refits, keeping that learner specification fixed. Use the density parent again for a **19**-refit count control. Each count starts at the stated refutation seed. Compare the first 19 draws across those two reports. Expected total is six parent fits, eight public reports and 158 refits. Samples and seeds are independent of the original audit records. Counts sharing draws are controls, never independent trials.

## Predeclared reading

Require the correct contrast, finite original and refit estimates and standard errors, the intended bands, no failed draws, matching inference and correct parent route. A temporary current-thread Python profile callback reads each public estimator `refit` return, its resolved route and the return counts from `classifier_ratio` and `fit_conditional_density`. The callback is removed before rendering. It changes no learner, fit, data, return value or verdict. Require `paired=true` for the ordered estimate and SE pairs, an empty unassigned count, no trace errors and only the expected ratio routine returning on every refit. Treat any incomplete trace or mismatch as unresolved for that comparison. An exit code alone cannot clear it.

Expect L2 and a Boolean for the published classifier, conditional L2 for a different classifier under the study page's learner extension and descriptive output for **both** density counts. The extension itself is outside this challenge. A failure on an otherwise eligible classifier is still a Boolean. Check the actual t statistic, p-value, test and report decisions, Boolean conversion, table, short and full summaries, conditions, scope and all warnings. Examine any density-specific exclusion or qualification before deciding severity. An unqualified L2 pass on a traced density run confirms false assurance about calibration. A fail still tests eligibility. Neither establishes actual miscalibration, causal bias, coverage, power, confounding or whether a learner meets a product rate. Keep failures or refusals as observed. Do not substitute new draws.
