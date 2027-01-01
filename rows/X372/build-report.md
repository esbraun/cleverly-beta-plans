# X372 build report

## Study decision

`working-model-few-events` stands. All 12 projected gates passed in the Google check of 240 pairs. For `hazard_dose`, projected coverage of the kept intervals for `V` moved by -0.0042 to 0.9886 (floor 0.94). Control coverage moved by -0.0083 to 0.8833 (limit 0.95). No study rerun is declared. No study ran here. No new brief or registered draw.

## Changes and departures

- BASE ab7b9df6, plan 2797f924. X412 added an interval mixin and moved estimator anchors by one line. No merged row changed the walk. The registry still has 253 entries. No branch name was supplied, so work stayed detached.
- `longitudinal/hazard.py:1702,4997,5012,5092,5303,5366,5417` shares the current weighted QR and SVD bound. Relative coefficient walks screen on raw score, then require a finite bound at most tol. The trace stays raw. The reported state is checked again. Numerical failures warn and use the existing classifier. The metric, declared rules and labels stay in place.
- `longitudinal/_summary.py:1311` and `assessment.py:5255` report the evaluated bound. `rows/X413/mapping.md:36` assigns a bound above report tolerance to `not_solved`. The separate mapping diff is in the evidence.
- `tests/unit/test_projection_basis_longitudinal.py:300` redirects the existing weight mutation to the extracted function. The old method now delegates. Its assertions and the full-metric test are unchanged.
- `longitudinal-tmle.md:2056,2080,2107` explains the rule and rounding. The four method-evidence opening notes and `recorded-before.md:65,149,197,242` extend existing rows with verified pins. No new module, tier or budget entry.
- The first shell expired during docs impact. Recovery required a fresh shell and the same two lean clones and locked install. All seven earlier patch sizes and hashes matched after reconstruction. Early logs and scripts were reconstructed from the recorded commands and outputs. Original scratch files became inaccessible.

## Tests and mutations

| Check | Result |
| --- | --- |
| T1 and T4, projection basis lines 490–536 | Both zero-step fits falsely passed on BASE. Both now fail with a bound, warning, failed score rows and matching summary and assessment. Both advance with a two-step budget. Removing the bound failed. |
| Dense two-cause SVD, line 539 | Missing field on BASE. Passed on build. Substituting unit weights or initial hazards failed. |
| Verdict and leverage, lines 552 and 608 | Equality, zero rank, nonfinite scores and bounds, linear algebra failure and forced best restoration passed. Strict inequality and including zero mass failed. Each mutation was removed. |
| T2, hazard MSM and multinode | Exact, complex-step, weighted, competing-cause and metric checks passed. Worst additive projection error 1.335e-12. All 12 shifted pairs kept intervals, largest move 4.17e-12 SE. Reversal and rescaling stayed within 1e-6 SE. |
| T3, routes | Direct walks matched the recorded walks, including three bootstrap and 16 stratified replicate refits. Tested zero weights, 40 clusters, flat outcomes, pooled hazards, trim, empty event cell, missing outcome, two causes, lower bound .6, saves and fitted-bound replay. Two three-fold splits took 28 and 30 steps. Reverse refit took 31, contrast −0.155028. |
| Refit variance | Private replay matched the trace but differed on full artifacts on both revisions. It computes linearized variance. The public curve refuses refit variance, as documented at estimator.py:16933. |
| Light group | Default alpha reached −0.16985 in 50 steps and warned. A deeper start gave the same estimate with bound 3.01e-9. No rounding allowance. |
| Rare group | Shifted 0.214568 at 537 steps, plain 0.216964 at 20000. Both warned and kept experimental and few_deciding_units_plugin. |

## Bit comparison and studies

`compare.py` matched 14 direct walk fixtures and nine end-to-end fits including both declared MSM rules, per-horizon and joint cell fits and backward targeting. Estimates, interval or diagnostic limits, curves, labels, statuses and warnings matched on the fits. Both output hashes were `af8c005568d6541b47f203885f0d84431580b78d0e05b19a79e081b2ffe224c6`.

Potentially exposed primary/property rows are hazard-msm 12/68, hazard-multinode 4/4, projection-thin-cells 6/28 and working-model-few-events 6/30. The first two stand at tight tolerance on regular designs. The third is reporting only. Actual changed registered draws are unknown.

## Commands and limits

- `python -m pytest -q` on the three new red cases gave 3 failed. The selected MSM, multinode and projection run gave 113 passed, 19 deselected. The focused rerun gave 5 passed.
- `python -m tests.docs_impact --worktree` with seven guide waivers gave PASS. Prose checked five pages. Offline Sphinx stopped at missing myst_nb. The installation excludes the project and docs extra.
- `ruff check` and `ruff format --check` on src, scripts, tests/unit and docs gave All checks passed and 2337 files already formatted.
- mypy gave Success: no issues found in 418 source files
- Static tier interrupted at 99%. 12402 passed, 1 skipped. Both failures in test_red_cell_ledger lacked continuous_time_longitudinal/longitudinal-rows.csv.gz.
- Selected tests interrupted at the local budget. 684 passed, 1 skipped, 35 deselected in 165.76s (0:02:45)
- The 369-file search is in evidence/build/search.txt. The exact selections are in checks.sh. Remaining files and full-checkout CI were not run. No study artifacts were fetched.
- Full delivery exceeds 100 KB. The first part follows. Five more patch parts remain, with evidence and command output in the last.

## Release note draft

- Hazard LTMLE working models now check relative convergence across coefficient codings. A small score in the supplied columns can hide an unsolved equation. The fit can take more steps or warn, and the summary reports the coefficient score bound when evaluated.
