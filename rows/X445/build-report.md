# X445 build at 53895661d8

## Open questions and holds

- **Google coverage is pending.** See `runner-brief-mar-linear.md`. The reserve is
  1.5 CPU-hours. Five smoke frames took 2.36 CPU seconds here, projecting about
  2.63 CPU-hours before startup and reading. Check the reserve on Google before launch.
  Keep every law, sample size and gate fixed. No registered draw ran.
- **The local route check reached its CPU limit.** See `runner-brief-routes.md`.
  The first 552 cases passed. The remaining 6,707 include plotting and the capability
  sweep. Run the remaining shards before treating this as a complete handoff.
- No label decision is needed for this change. X413 still needs a merge check. The trial
  did not run here. No coverage or calibration claim follows from the local tests.

## Revision and departures

- Replaced Rev 1 in `plan.md` with Rev 2 before editing the library. Since c0932d07
  only X441 touched these functions, in a659480b6 and 63631ab31. BASE already handles
  iid PAR, checks endpoints and can verify wide secants. A numeric opposite pair uses
  the larger of the relative tolerance and the rounding allowance from the function
  value. Supplied gradients get no tolerance. Other slopes keep their computed values.
- Applied the three major findings and minors 2–4. Used 7 as the new small8 law
  index and 1844529803 as the disjoint smoke root. The control uses the same delivered
  floor with its result inverted. Each unexpected loss also fails the run.
- Reused the existing two-input prefix calculation in pairs with separate carry
  arrays. An odd last input uses one column. This leaves the fitted scan unchanged.
  Completion is represented by eligibility and the stored payment, including zero,
  instead of changing the return type of the existing dispatcher.
- The first shell closed during an interrupted clone wait. Its scratch directory
  was unavailable. The library clone succeeded on retry in the continuing shell.
  Both worktrees and the plans checkout are detached at the requested commits.
  No push, history change or installation of the library.
- The interval note describes a limitation of nonlinear movement. No new caution,
  threshold, support label, status or fitted target was introduced. At the X413
  join preserve the active reason mask, `_policy_input`, PAR marker and zero-slope
  findings. Clear only a resolved MAR omission with `_missing_drop`. Check the
  support rebuild, transformed calls and split aggregation together.

## Changes

Paths in the next four bullets are relative to `src/cleverly`.

- `inference/_hidden.py:1599,1605,1644,1655` stores a scalar, checks aligned
  surfaces and sums signed components. For each arm it takes the larger of the
  empty-prefix radius allowance without credit and the maximum reach divided by
  the squared critical value less the joint residual credit. Clusters are summed
  before squaring. Folds move on their own scales before averaging.
- `inference/results.py:1762,1905,1994` routes every eligible gradient. The probe
  controls fitted shape and the nonlinear note. Levels, opposite differences and
  static-arm PAR retain their fitted rules. Fold-evaluated differences lose the
  inappropriate component interval. Mapped output takes the outer slope squared once.
- `inference/influence.py:2913,2932,3095` carries the derived payment and rebuilds
  the note. `inference/results.py:2352,2523` propagates it on mapping and pooling.
- `estimators/base.py:1299` and `inference/results.py:854,1305` explain the
  first-order limitation and why diagonal additions cannot recover a new contrast.
- `tests/studies/mar_linear.py:40,69,259,283,332,338,385` declares, fits, reads and
  scores 20,000 tasks with 68,000 outputs across 200 shards. See
  `tests/studies/mar_linear.md:1`. Each of 16 production cells needs 3,724 inclusive
  hits out of 4,000. The independent small12 mean without replay must fall below
  that floor. The dominant contrast without the free term is descriptive.
- `tests/docs_map.py:358` and `tests/tiers.py:143` route the study and once-tier
  design tests. The 1,500-second CI unit budget needed no change.
- `docs/technical-reference/inference.md:545,1358,3806`, `evidence.md:96` and
  `method-evidence/validation-grid.md:12` document the calculation and pending study.
  `docs/user-guide/inference.md:661`, `results-assessment.md:81` and
  `docs/development/releases.md:105` explain what readers will see.

## Tests and mutations

In `tests/unit/test_policy_ratio_interval.py` two shared tests changed because
a missing payment was the old behavior. They now require payment and keep
the shape checks for unequal slopes. No existing tolerance was relaxed.

| Test or witness | Change it detects | Result |
| --- | --- | --- |
| Combined contrast 2206, supplied gradient 2325 | Omit general payment or snap a supplied gap of 1e-10 | Red on BASE, passed here |
| Failed probe 2756 and existing 2263 | Withhold payment on domain error or interaction, or map twice | Passed, new case red on BASE |
| CV 2781 | Attach component limits to a fold average | Red on BASE, passed here |
| Independent prefixes 2804,2875 | Square before grouping | Mutant failed |
| Same | Credit inputs separately | Mutant failed |
| Same | Take absolute slopes | Mutant failed |
| Same | Omit empty cuts | Mutant failed |
| Same | Drop the free term | Mutant failed |
| Same | Reverse slopes alone | Mutant failed |
| Same | Discard block carry | Mutant failed |
| Three arms 2921 | Wrong order on parity or covariate-dependent control splits | Passed |
| Readers 2935 | Wrong covariance diagonal, cross term, band or test inversion | Passed |
| Exact law 2959 | Perturb each binary atom against the signed centered curve | Passed |
| Split note 3001, saved and retargeted 3013 | Lose a note or payment on the second route | Passed |
| Existing node credit 2464 | Stack the old addition with the gross amount | Passed |
| `test_mar_linear_design.py:14,26,48` | Floor edges, allocation, truth, paused resume, missing or duplicated shards and corrupt children | Three passed |

`evidence/build/mutations.py` installed each changed function in isolation, restored
the original after every test and verified a clean pass. The final witness includes
unequal folds, zero raw chance, ties, one responder and a block size of one.
The 40-fit comparison used two exploratory laws, weights including zero, independent
and grouped rows, pooled and fold-evaluated fits, one and three draws. All matched.
The largest SE or endpoint gap was 8.06e-15 including 24 PAR comparisons.
Saved fits matched. Retargeting, four bootstrap replicates, strata with one, two
and three draws, one-step and DR-TMLE checks passed. Constant and unseen outcomes
still refused, as did fold-evaluated PAR. This was not a full Cartesian product.

## Bit comparison and registered cells

`unchanged.py` hashed 177 records including points, variances, curve bytes, limits
where available, status, support and flags, plus 21 warnings in order. Both files
had SHA-256 `607818f88f83639a6e263ed596181545271103ad3f24712fe1565d369a4fb23a`.
The checks included fitted binary targets, eligible unchanged hand contrasts, saved
results, bounded Gaussian, longitudinal, rule and continuous survival routes.
No separate byte comparison covered every mediation, adaptive, structural, blip,
tilt or replicate-design route. The final type-only local rename followed this check.

`audit.py` found 253 registrations, 4,260 summaries, 421,129 property rows and
11 explicit study calls, matching the plan. No existing registered cell was
identified that moves. X426 scores fitted outputs. No rerun or recorded-before
entry follows from this audit. Dynamic calls cannot be ruled out by a name scan.

## Commands and last results

Commands use the library root and the evidence directory E. Files and node IDs
are listed in E. The probes import the row's existing plan probe helpers.

| Command or check | Last result |
| --- | --- |
| Locked dev sync, Python 3.13, no project install | 116 packages installed |
| Import in each worktree | Each used its own source |
| pytest on combined and exact-slope cases at BASE | 18 failed, 239 deselected |
| pytest on missing and node credit | 109 passed, 153 deselected |
| python E/mutations.py | restored pass |
| cmp base.bits tmle.bits | identical |
| python E/matrix.py and E/replays.py | 40 fits, final repeated stratum paid |
| pytest on saved and split-note tests | 5 passed |
| python E/smoke.py | 2.362716564 CPU seconds |
| pytest on test_mar_linear_design.py | 3 passed |
| Scoped docs impact with E/body.md | PASS, two CI procedure waivers |
| tests.prose on six pages | Findings reviewed |
| Offline Sphinx with warnings fatal | Missing myst_nb in locked dev environment |
| Ruff check and format outside canonical | All checks passed, 3,508 formatted |
| mypy after correcting optional policy variable | Success, 418 files |
| Static pytest on E/static.txt | 1,143 passed, 1 skipped, 2 failed |
| BASE rerun of those two ledger tests | Same missing longitudinal-rows.csv.gz |
| pytest on E/selected.txt with E/exclusions.txt | CPU cutoff after 552 pass markers |

Seven recursive static scans were omitted under the checkout constraint.
The search found 271 files. E/omitted.txt names 240 outside the selected and
static lists. The selected run completed measured targets, policy intervals,
study design and 110 point memory checks, then 21 baseline memory cases.
Two registered replays and one process-spawning case were excluded.
E/collection.txt gives file boundaries. The interrupted run has no pytest
completion summary. The full documentation build and Google results remain open.
