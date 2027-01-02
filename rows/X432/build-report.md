# X432 · Classifier dose ranges · S3

## Open question

**Pending Google check** See runner-brief-tests.md for 870 focused cases left at the local CPU limit. No study is requested.

Should a future change restrict the optional longitudinal `ratio_trim` quantile to rows with positive observation weight?
The current rule uses all n × T entries, including zeros (longitudinal/ratio_trim.py:246).
I left it intact. Run evidence/build/trim.py to compare the two settings.
Moving only excluded doses changed the 0.95 replay by 0.001095 for LTMLE and 0.001068 for SDR in outcome units.
Both untrimmed replays reproduced the fit. This is separate from setting a classifier step.
The isolated-cluster DataWarning also has its own population. This change concerns the excursion warning.

## Scope and departures

- Followed scope.md and guide/cautions.md. BASE 7d97554d, plans 003eeee2. Only X421 intervened since 99dbbbdf.
  It added positive_rows and changed density decisions in the same preflights, leaving all eight classifier anchors reproducible (anchors.txt).
- The named X421 test is absent at BASE. Read its single file from e841ccebf in the partial clone.
  Adapted its sample, routes and assertions in a separate module. No shared test changed.
- Filtered the training indices at the common classifier callback. This covers point and both panel numerator paths without duplicating masks or changing callback signatures.
  The same positive rows decide whether to keep a step. All prediction rows remain aligned.
- No changes to support labels, inference rules, thresholds, laws, split assignments, declared bounds or defaults.

## Changes

Source references are relative to src/cleverly.

- learners/density_ratio.py:217–253 restricts training indices for range estimation, column selection and prediction.
- interventions/policy.py:1680,3283,4728,5322 documents the input, checks scalar and component atom counts, and computes movement and range warnings on positive recorded rows.
- estimators/_nuisance.py:3321,3355,4168,4201 checks training fold atom mass in the fit and its preview.
- longitudinal/sequential.py:1592,1678,1720,3457 intersects eligibility with the risk set before checking atom mass, overall and by fold.
- docs/development/releases.md:9 gives the measured changes. Under docs/technical-reference see cv-tmle.md:192, longitudinal-tmle.md:1310, nuisance-learners.md:301 and point-treatment-tmle.md:3629,3699.
  Under docs/user-guide see longitudinal.md:101, longitudinal-plans.md:415 and policies.md:54,65.
- tests/unit/test_policy_weight_range.py runs in the default every tier. No study import, new source module, map entry or CI budget change. The entire module took 4.12 seconds.

## Tests and mutations

All 27 cases passed. The initial BASE classifier selection gave 13 failures and two passing controls.
Each mutation ran separately and was restored. See red.txt, green.txt and mutations.txt in evidence/build.

| Test line | Challenge | Result |
| --- | --- | --- |
| 122 | X421 sample with 40 excluded extreme rows and flipped outcomes. Use all training rows again | Point shift, LTMLE, SDR and mixed panel fail on BASE and under mutation |
| 122 | Other cells compare to deletion, including curve with and without strata, continuous MSM, both routes for atoms and vectors, and density counterparts | All pass, no mutation required |
| 141 | Use all recorded doses for excursions | Warning differs on BASE and under mutation |
| 155 | Only excluded rows supply an atom overall or in a training fold, scalar and vector, point and panel | Eight red on BASE. Removing the panel fold mask fails both panel cases. Removing the scalar point fit mask fails its fold case |
| 199 | Undo training selection, undo prediction selection, or retain a step varying only on excluded rows | Each mutation fails, including when an atom and a row outside the risk set are present |
| 245 | Restore scalar or vector counts in point preflight alone | The fit has a second guard. The direct tests catch both mutations and also check undeclared mass |

## Paired comparisons

The default route for shifts uses the classifier. Four samples of 600 used unpenalized logistic learners, no cross-fitting, shifts +0.3 and −0.2 at a point and natural course versus +0.3 at two visits.
Each entry is the range of the largest absolute estimate change per sample, divided by the corresponding standard error after deletion. These are examples, not bounds.

| Exclusion | TMLE | LTMLE | SDR |
| --- | --- | --- | --- |
| 70 copies | 0 | 0 | 0 |
| 70 doses in [−9,14] | .031–.118 | .015–.052 | .015–.053 |
| Lowest and highest 2% at first dose | .021–.115 | .051–.204 | .049–.207 |

After repair the largest gap to deletion was 7.46e-14 SE or less.
All 61 unchanged controls in 97 pairs matched bit for bit on estimates, SEs, intervals, influence curves, labels, inference statuses and warning categories and text.
These include all-positive fits with one and five folds for all three engines, the density controls and the point vector classifier.
The point vector stacks component indicators without scalar steps. A mixed panel can still have a scalar dose at another visit.

The extreme-versus-interior check kept indices and weights fixed. Six point settings and five each for LTMLE and SDR gave zero change in fitted estimates.
These cover clusters, five folds with three repeats, missingness or censoring, four bootstrap draws, and point strata.
Serialization preserved fit signatures and bootstrap draws. Point retargets used each split's own nuisance fit.
Censored replays used cumulative bounds. The policy-weighted variance refuses weighted panels as designed.

## Registered results

No registered cell identified that can move. No rerun, ledger row, study module or Google brief.
inventory.py read 253 registrations, 4,260 summary rows and 421,129 property rows. There were 64 dose candidates.
inputs.py lists 50 weight-related sites. Quadrature, projection and derivative weights do not exclude classifier observations.
The two two-phase studies already restrict fitting to phase two or use positive inverse probabilities.
Hazard MTP passes no observation weights to its container. Weighted SDR and sequential baseline checks use static arms.
Other shared helpers use discrete treatments, positive weights or unrelated analyses.
The lean checkout lacks 71 declared draw files among dose candidates. This is a source audit, not a draw count.

## Commands and limits

Run from the respective source tree with its own src and checkout on PYTHONPATH and Python 3.13.5.
Script names refer to evidence/build unless noted. Full outputs are beside the scripts.

| Command | Last result |
| --- | --- |
| `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` | + wcwidth==0.9.4 |
| BASE `python evidence/classifier_range.py` | LTMLE 3, far 1.5e-02, trimmed 1.8e-01, repaired 2.4e-14 and 1.4e-14 |
| BASE `python -m pytest -q --tb=short red.py -k 'classifier or excursions or mass'` | 13 failed, 2 passed, 9 deselected |
| `python -m pytest -q tests/unit/test_policy_weight_range.py` | 27 passed |
| `python mutations.py` | Eight separate mutants failed their tests, including the two rerun with direct preflights |
| Both trees `python pairs.py`, then `python compare.py` | SDR trim maximum 0.2066517484 SE, residual 2.72e-14 SE |
| `python options.py`, `python trim.py` | SDR weighted variance refused, SDR largest fitted difference 0.0 |
| `python inventory.py`, `python inputs.py` | 64 dose candidates, last site reweighted phase two |
| `python docs.py --worktree --base HEAD --body-file body.md` | PASS with scoped diff and three page waivers |
| `python -m tests.prose --path` on each changed page | Reviewed findings, split long paragraphs |
| `ruff check --extend-exclude tests/canonical .` and `ruff format --check --extend-exclude tests/canonical .` | All checks passed, 3472 files already formatted |
| `mypy` | Success, no issues found in 418 source files |
| `CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit` | 2 failed, 12414 passed, 1 skipped |
| BASE `python -m pytest -q --tb=short` with both failing node IDs in static.txt | Same two failures, missing continuous_time_longitudinal/longitudinal-rows.csv.gz |
| `python select.py` | nearest 72, remaining 523 |
| `python -m pytest -q --tb=short --durations=12 -k 'not test_the_warm_reading_finds_a_real_executor' $(cat nearest.txt)` | 2852 passed, 1 skipped, 1 deselected, 226 warnings in 1196.01s, interrupted at CPU budget |
| `git diff --check` | clean |

The search found 595 candidate files. remaining.txt names those outside the focused run, some covered by static.
The 870 pending node IDs in pending.txt start with the interrupted policy-map case. The new module already passed independently.
The joint memory guard needs Torch, absent here. The real executor test needs extra process trackers beyond the process cap.
The locked dev environment lacks myst_nb. I did not install the docs extras or build the site.
No registered draws, study runs, commits or pushes. No new test failure observed.
