# X353 implementation review

**Verdict: needs another review.** The library change is right. The argument that `few-cluster-longitudinal-designs` stands is false: that study has a gate that a wider interval can turn red, and a probe projects that it does, at a shipped floor.

Counts: 1 blocker, 1 major, 7 minor, 2 nits. Read at commit `4a5d5f5d` against `3e2fe8ff` and plan rev 7.

## Verified, no finding

- **Theory in code.** Signs, masks, guards and units of `cell_reach`, `boundary_loadings`, `_weighed`, `_iterated_mass` and `_reported_cells` match plan section 2.2. Traced: several treatment nodes, a held treatment, a modified treatment policy, `ratio_trim`, one-step and iterative walks, competing causes, a cell held at one, and the iterated mean with static, dynamic and drawn nodes, cross-fitted and with clusters.
- **Rows of weight 0.** A fit of 900 rows with 20% of weight 0 and the fit without these rows give the same units, reach and node variance (relative 1e-14), on the hazard walk with three treatment nodes and on the iterated mean.
- **Plan sections 3 and 4.** Every item is built, and nothing outside the plan changed. The four departures in `progress.md` are sound.
- **Statuses.** `decision_variance` is read in both places and in every branch. No other status, label or refusal compares an error with a standard error that holds the supplement: the omission rule reads the curve, and the band leaves these estimates out.
- **The other three studies stand.** `boundary-node-ltmle`: the recorded numbers follow from the two runs' tables. No draw loses coverage, no interval is shorter, and every other gate is a bias, a lower end or a gain. The two clustered floor studies do have a gate on the upper end of the SE ratio, but at 4 to 8 clusters its largest committed value is 1.001 against 1.20, and under 1% of the fits are flagged.
- **Study truths.** All 36 truths agree with a simulation of the intervened process (2,000,000 rows a law, largest deviation 1.8 standard errors).
- **Study arms, streams, shards, lost draws.** Right. No coverage, width, gain or control gate can pass for the wrong reason.
- **Checks run.** The new tests, `test_boundary_node_variance.py`, the design test and `test_hazard_limit_targets.py`: 433 pass, and 1 fails for the pilot table that is still missing. The `static` tier: 12,227 pass. Ruff is clean.

## Mutations tried

| mutation | caught by |
| --- | --- |
| hazard order by the bounded chance | `test_a_few_heavy_followers_are_read_on_their_own[under the bound]` |
| no mass part in the reach | the same test (`nobody`, `under the bound`, `chance zero`), `test_the_units_are_the_followers_of_the_regimen` and others |
| rows counted for clusters | `test_a_cut_by_rows_counts_clusters`, `test_the_added_variance_is_never_below_today_s` |
| no cluster cuts | reach tests (12 failures at the cap) |
| the whole supplement in `decision_variance` | `test_each_variance_route_adds_the_new_part_and_moves_no_status` (all five routes), `test_a_replay_and_a_saved_result_keep_the_status` |
| the whole supplement only in the jackknife and refit branch of `_analytic_variance` | the variance-route test (2 failures) |
| the whole supplement only in the replicate branch of `_judge_unseen` | the variance-route test (2 failures) |
| mass without the observation weight, hazard walk | 1 failure |
| `cell.terms` left out of the loading | 3 failures |
| iterated mass without the at-risk mask | 6 failures |
| iterated order without the observation weight | 1 failure |
| a weighted walk ordered by the chance | 2 failures |
| an iterated-mean fit at its limit keeps the mass | not in the new tests; `test_t1_review` in `test_hazard_limit_targets.py` |
| **iterated order by the bounded chance** | **nothing** (finding 2) |
| **a hazard fit at its limit keeps order and mass** | **nothing** (finding 3) |

## Findings

### 1. Blocker: `few-cluster-longitudinal-designs` does not stand by the argument given

`tests/canonical/recorded-before.md:43` and `docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:14-20` say that the positive cells gate a lower end and the bias, that the control reads a standard error over a wider one, "so no passing cell can fail", and that a rerun "could only lower a floor". Plan section 5 says the same.

The control has a second clause: the upper bound of the shipped interval's SE ratio is at most 1.20 (`SE_CEILING`, `tests/studies/few_cluster_sequential.py:67`; clause `C2`, `tests/studies/few_cluster_longitudinal_record.py:233-239`). A wider standard error raises it. The page itself says that 26 floors are set by this clause ("Floors set by a wide interval"), all on competing-risks designs.

**Probe.** Fresh draws of `k3_l2_none_competing`, in sample, known mechanism, equal clusters. For each estimate: the mean shipped standard error over the mean with `decision_variance`, times the committed SE ratio of the passing cell.

| clusters | draws | flagged estimates | passing cells whose deciding bound passes 1.20 | passing cells whose last-look 99% upper end passes 1.20 |
| ---: | ---: | --- | ---: | ---: |
| 7 | 120 | .19 on average, up to .68 | 15 of 64 | 5 |
| 9 | 400 | up to .58 | 12 of 66 | 2 |
| 11 | 150 | up to .50 | 2 of 66 | 1 |
| 12, 13 | 150 each | up to .45 | 1 and 2 of 66 | 0 |
| 20 | 100 | up to .22 | 0 of 66 | 0 |

The deciding bound comes from an early look and is loose, so a rerun would read some of these cells again at a later look. The last-look column does not have that slack. The clearest cells:

- `ate_regimen[adverse vs never, death @ t=3]` at 9 clusters: SE ratio 1.16 becomes 1.32.
- the same estimate at **11 clusters**: 1.09 becomes 1.21, upper end 1.12 becomes 1.24. This is a `contrast_static` cell, whose shipped in-sample floor for the design is 11 (`point-floors.csv`). The projection moves that floor up.

`k2_l2_none_competing` at 15 clusters and `k3_l2_none_survival` at 9 show no such cell. The other seven competing-risks designs, the unequal clusters and the cross-fitted fits were not probed at low counts.

**Consequences.** The published claim is wrong. `docs/development/method-benchmarking.md` ("When a study reruns") lists "a probe that projects a failed verdict" as a reason to rerun, and the plan stops the row "if a registered study's gated verdict would turn". The projected failures are of width and not of coverage, so the affected intervals are wide and not short.

**Smallest fix.** Correct both texts to name the second clause. Then settle the floors with one of these, which is a plan decision:

1. Probe each survival and competing-risks design from its shipped floor up, on both size laws, both mechanisms and both fit families, and rerun or raise the entries that turn.
2. Rerun the affected competing-risks keys.

The "2% to 14%" of flagged estimates in both texts also needs its scope. It holds for the six replayed design and count pairs. At 7 clusters of `k3_l2_none_competing` it is 19%, and up to 68% for one estimate.

### 2. Major: no test holds the order of an iterated-mean cell to the chance before `g_bounds`

`src/cleverly/longitudinal/sequential.py:5374`, `chance = fit.cumulative_unbounded[:, column]`. With `fit.cumulative` in its place every test passes (`test_boundary_node_reach.py`, `test_boundary_node_mass.py`, `test_boundary_node_variance.py`). The state that shows the difference is an iterated-mean fit in which `g_bounds` clips two strata of unlike chance: they then share one cut, and the reach of the thin one is lost. The code is right, but `longitudinal-tmle.md` states the property for both algorithms, and the plan calls it the reason for this order.

**Smallest fix.** In `test_an_iterated_node_is_ordered_at_the_plan_s_arm`, add a case with a bound that clips part of the rows, for example `g_bounds=(0.4, 1.0)`. `_by_hand` already uses the raw chances.

### 3. Minor: the branch for a hazard fit at its follower limit is untested

`src/cleverly/longitudinal/hazard.py:6062-6065` (departure 2). With the branch off, the three boundary-node files and 51 tests of `test_hazard_limit_targets.py` pass (its `t16` and `t8_bounds` cases were not run). The state is a risk at 0 or 1 whose limit `_limit_cells` accounts for with shipped held cells. Only a diagnostic standard error of a withheld interval depends on it. Fix: one hazard fit whose followers have no event and whose cells are all held; compare `node_variance` with `decision_variance`.

### 4. Minor: a waiver in the PR text is false, and the docs check fails

- `pr-body.md`, waiver for `docs/user-guide/longitudinal.md`: "describes data layout and never the width of an interval". The page speaks of the width of intervals at lines 415-418, 448-452 and 469-473. A true reason: the page gives no rule for a visit without an event.
- `python -m tests.docs_impact --base 3e2fe8ff --body-file pr-body.md` ends in FAIL: `docs/development/pull-requests.md` and `docs/development/testing-strategy.md` are routed by `tests/tiers.py` and are neither changed nor waived. Fix: two waivers.

The other five waivers are true.

### 5. Minor: `longitudinal-tmle.md` gives the old widths as current

`docs/technical-reference/longitudinal-tmle.md`, the paragraph "The supplement is a bound, so it costs width": 1.6 to 1.8 times, 3.2 times and 1.07 times, and SE ratios of 1.26 and 1.17, all in the present tense. These are the recorded run's. The shipped supplement reads 1.66 and 1.47 on the same draws. Fix: past tense, and add the two new ratios.

### 6. Minor: a stated limit gives the wrong reason

The same file, under "What it does not claim": "A stratum so thin that the sample holds none of its followers can hide an event that no rule can read off the data." The rule does read such a stratum: $\hat h(0) = 1$ counts its whole mass, and the test case `nobody` pins that. What fails is the sum over strata. In the plan's example (80 rows with a chance of .003 and a hazard of .80 beside 7,920 with .05 and .006) the thin stratum hides .0080, the rest .0059, and the reach is .0100, the larger of the two parts and not their sum. Fix: say that the reach can fall short when a stratum with few or no followers and a second one both hold risk, because it takes the largest cut and does not add the strata.

### 7. Minor: "half its standard error" is no longer the reported one

Where an estimate has both an empty history and a node with no event, the rule compares the shift with half of a smaller standard error than the one printed. `longitudinal-tmle.md` says so. These places do not: `docs/technical-reference/inference.md:1790`, `docs/technical-reference/scope-and-refusals.md:168`, `docs/user-guide/longitudinal-plans.md:204`, `src/cleverly/_inference_status.py:1476`, `:1495` and `:2406`, and `src/cleverly/inference/unseen_history.py:18` and `:202`. A reader who divides the shift by the printed standard error can get less than .5 for a withheld interval. Fix: a clause in the `inference.md` row and in the module docstring; the others link there.

### 8. Minor: readers that loosen with a wider supplement

No status depends on these. They are the other instances of the pattern of check 6.

- `src/cleverly/inference/influence.py:3630` `curve_std_error` says "a longer interval must not loosen a tolerance", and `fluctuation/_score.py:918` `residual_se` relies on it. Without fold covariance it returns the standard error with the whole supplement, so the printed remainder of a declared stopping rule looks smaller. `estimator.py:12083-12090` already takes the curve's part for the bootstrap.
- `src/cleverly/validation/refute.py:5799` and `:5840` (the z of a negative control) and `:5268` (the scatter of subset refits) read the reported standard error, so a failed control is harder to see. An existing test asks for this.

The behaviour is older than this change, which makes it larger. Fix: return `sqrt(node.influence_variance)` in `curve_std_error` when a node record exists, or correct the docstring.

### 9. Minor: the study's `status` gate can pass without a draw that could fail it

`tests/studies/thin_node_supplement.py`, gate `status`. It fails only if a shift lies between half of the binomial standard error and half of the shipped one. The plan's pilots had one such estimate in 1,800, and nothing records how many the run has. Fix: publish the count of such draws beside the gate, so that a zero is visible. The unit tests hold the rule in any case.

### 10. Nit: "no interval narrows" holds for the length

A contrast is built from its two arms, so one end can move inward by a trace (plan section 1), and a wider interval can then in principle lose a sample. No draw of the 1,000 does. The ledger row and the page of `boundary-node-ltmle` can say so.

### 11. Nit: the coverage column of the property summary

`thin_node_supplement_properties.py` writes `covered = 0` for a withheld draw, so the shared `coverage` column counts it as a miss, while the gates and `readings.csv` leave it out. The docstring says so. The evidence page should quote coverage from `readings.csv`.

## Reproduction of finding 1

`/tmp/x353/scratch-review/` keeps `few.py` (7 and 9 clusters), `few2.py`, `few3.py` and `few4.py` (the other counts) and `proj.py` (the last-look projection). Each reads `tests/canonical/few_cluster_longitudinal_designs/properties.csv` of the worktree.
