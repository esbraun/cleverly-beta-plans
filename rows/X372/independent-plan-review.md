# X372: independent review of plan rev 1

2027-01-01. **Verdict: implement.** Plan at plans `8cd5c9ab`. Code read and run at cleverly-tmle main `ab7b9df6`. `longitudinal/hazard.py` is the same there as at the plan's base `30b94302`.

**0 blockers, 0 majors, 5 minors.** The builder folds the minors in. None of them changes the rule. Scripts: [independent-plan-review/](independent-plan-review/README.md).

## The rule, derived apart

Write the score as `s = sum m x r`, with one row for each person, node and cause, and `G = sum m x x'`. For a coding direction a:

- `|a's| <= sqrt(a'Ga) sqrt(s'G+s)`, because s lies in the range of G.
- `a'Ga = sum m (a'x)^2 <= max|a'x| sum m|a'x|`, and `max|a'x| <= L sqrt(a'Ga)`. So `sqrt(a'Ga) <= L sum m|a'x|`.
- The coded scale adds absolute values before it sums over cells and causes, so it is at least `sum m|a'x|`.

The relative score in any coding is therefore at most `B = L sqrt(s'G+s)`, as the plan says. B is sufficient and not necessary: its median was 3 to 6 times the worst recoding that I found.

## Claims checked

| claim | verdict |
| --- | --- |
| B bounds every coding | right. At every step of five fits (one and two causes, zero weights, trimmed weights, the scope's rare group) B was at least the worst of 4,500 recodings, and equal to a dense computation (`bound.py`) |
| the scope case passes on main and fails with the guard | right, rerun: 0.005755 after 0 steps on main, 0.214568 after 537 steps and not converged with the guard |
| oracle, guard and attack probes | rerun. Same results, with rounding differences below 2e-13 in the oracle errors |
| ordinary fits keep their verdict | right on my inputs too. 11 kinds of data were tried: ages, incomes, years, rare groups, heavy tails, uneven and tiny weights, weak overlap, two causes. Every one that ended kept its verdict, with at most 41 more steps and a move of at most 3.4e-8 standard errors (`sweep.py`). Raw squares and cubes also keep it, with at most 19 more steps (`polynomial.py`) |
| event-free and rare groups at the default `alpha` | each fit that did not converge was unconverged on main as well. The sweep of event-free groups ran out of time after one fit |
| loose tolerance | at `tol=1e-3` with weak overlap, 5 to 11 more steps and moves up to 0.22 standard errors, towards the solved equation |
| routes | right. `hazard_backward.py:986` and the cell walks pass no `combination`. I found no caller that the list leaves out |
| cost | at 40,000 rows and two causes the peak memory was unchanged (28 MB) and the time 2% higher (`size.py`) |
| existing tests | with the prototype swapped in, 85 of 86 selected tests pass in `test_hazard_msm.py`, `test_projection_basis_longitudinal.py`, `test_hazard_multinode.py` and `test_hazard_walk_blocks.py`. `test_the_full_metric_changes_the_path_and_not_the_solution` fails only because the prototype holds a copy of the module's names, so the test's mutation does not reach it. It passes on main and must pass on the build |
| studies | right. Only `_hazard_walk` in `working_model_few_events_law.py:366` uses a loose `tol`. The other three studies use 1e-10 or the default. The design-width working model is untimed, and the outcome-floor hazard fits have no working model |
| the projection can fail | yes. It reads the committed gate at its own sample size with the study's own gate function. The limits are 0.05 away for coverage and 0.06 for control and loss, and 240 pairs resolve that. The two shares at 0 have a limit of 0.01, which three changed decisions in 240 would pass |

## Minors

**m1. The fault is wider than the scope says, and the better witness is missing from T1.** It needs neither an event-free group nor an extreme `alpha`. With 300 people, 20 of them in a group that has events and weight 1e-4, the default `alpha`, and the group coded 2010/2011, main reports 0.00000 as converged after 0 steps. The solved value is -0.16985. With the guard the walk takes 50 steps and ends at -0.16985, not converged (`rounding.py light`, depth 1). *Add it to T1, and correct the limitation text in `longitudinal-tmle.md`.*

**m2. Rounding can keep B above `tol` on a solved fit.** The same data with a deeper tree start solved (relative score 3e-16), and the guard ends "not converged" with B at 3e-9. It happened only when a group had a relative weight of 1e-4 or less and a far-off coding. Without weights, the library refused such codings as collinear before B's rounding passed 1e-11. The estimate stays right, and no label changes. I tried an allowance for rounding, `L || |T|'(8 eps scale) ||`. It removes these false alarms, but its constant is not proven, and at weight 1e-6 it accepts a state 0.01 standard errors away. *Keep the plan's rule and state the limit in the docs.*

**m3. A failure by B alone reads as a contradiction in the assessment.** The score rows fail, while `assessment.py:5240-5250` prints the worst score over its threshold as far below one. *Name the bound in that line, from `coding_bound`.*

**m4. The support label does not see B.** `_support.py:5335` reads the raw relative score against 1e-3, so such a fit keeps its label and interval beside the new warning. That is better than today, where nothing warns, and the plan leaves labels to X413. *Write it into X413's mapping as a named case of `not_solved`: a walk whose `coding_bound` is above the report's tolerance.*

**m5. Three machines are too many for 0.6 CPU-hours.** *Run the three shards as three processes on one machine, each in its own folder*, because `project.py` writes through one fixed temporary name. The scripts, seeds and reading stay as they are. The brief's checkpoints are not needed for a run of about 15 minutes.

## Open questions

Keep the metric and the point solver as they are: agreed. The ridge on raw columns still decides where a stalled walk stops, which is another fault than a false verdict. The extra steps on ordinary fits are acceptable. The Google check decides the loose study, and the build need not wait for it.

## The Google check

Run on 2027-01-01 at the plan's library commit, 240 pairs. All 12 projected gates pass ([merge.log](evidence/projection-merge.out)). Two moved: coverage of `hazard_dose__V__kept` by -0.0042 to 0.9886 (floor 0.94), and the control `hazard_dose__V__today` by -0.0083 to 0.8833 (limit 0.95). **`working-model-few-events` stands**, so no study reruns for X372.
