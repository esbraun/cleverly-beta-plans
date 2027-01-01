# X385 pair ruling 3 and AdaptiveIPTW

**Pair ruling 3 and the AdaptiveIPTW extension held.** In each last-visit view, let R be the unassigned
variance, S the disjoint assigned sums and F the full bounds. R + Σ max(S,F)
is at least R + Σ S and at least Σ F, and at most R + Σ S + Σ F. Taking
the largest complete view and adding unchanged earlier standard deviations
before squaring preserves the ordering. This gives no coverage guarantee.

The three inequalities held in both policy orders for 600 weighted TMLE pairs and
400 adaptive pairs. In the two-decision examples, the variance bounds rose from 0 and 8.54e−17 to
0.00551845. Swapping visits gave 0.00860454 in the first example because
earlier payments stay in place. Swapping plans preserved the total. Tests
include censoring, earlier events, crossing shares and overlapping levels.
The eight shared followers with coefficients 3.994 and −1.994 count once.

For AdaptiveIPTW the full weight on an observed outcome is
`w × abs(p₁/G₁ − p₀/G₀)`. The residual load only enters the old credit.
With equal chances on the flat level and different targeted mechanisms,
0.00585715 needed another 0.00051280, giving 0.00636995. On the unchanged
shared-follower test the existing 0.0000231054354 was enough. Three repeats
of three folds, two strata, fixed weights, save/load and two truncation
replays matched separate calculations. With missing outcomes all three
differences stayed withheld. The check still requires distinct policies sharing followers.
The fit still reports affected means without intervals.

## Integration and changes

* The earlier working tree was missing. I preserved the reconstructed
  draft locally and used the fetched event parent
  `c888947119b7d6b3a22701949cff66bc6e9cd7b7` to make local PAIRS
  `6fc5a98954defc7b133821eac231e70d17a2113a`. I resolved three conflicts during recovery.
  `docs/technical-reference/inference.md` kept the hazard exception and
  the full allowance. `scope-and-refusals.md` kept both exceptions and
  `docs/user-guide/inference.md` kept the hazard guidance, ratio limits
  and transform warning. The prior event report was absent, so I could not add its pointer.
* New EVENTS `91b14ccb748e00da267e5aa6a2fcc1d547f8f877` joins that parent
  with `d9fedaf128d6e9d3bdf735bd0915529f1557c293`. Applying the PAIRS
  delta here conflicted only in `src/cleverly/inference/influence.py:5741`.
  In `interval_reference` I retained ordinary, adaptive and ratio records
  as triggers, clearing them on transfer so the allowance enters once.
  The transform fix is in EVENTS. No push.
* Under `src/cleverly`, `estimators/tmle.py:12567` and
  `longitudinal/estimator.py:7295` retain final weights and risk sets.
  `inference/_hidden.py:313,375,627,700,719` prices full levels without
  credit. Equal sets and values count once. Assign each contained payment
  once to the smallest containing level, breaking ties by row order.
* `estimators/iptw.py:2042,2147,2263` retains eligible records by stratum.
  `inference/results.py:1474,2712` checks later subtraction and ratios.
  `inference/influence.py:3091,3229,3323,3394,6559,6847` checks inputs,
  removes 1.3 only for affected pairs and combines adaptive draws after
  payment. A later subtraction keeps its existing curve leverage adjustment.
  Its allowance matches the stored difference even if the limits differ.
* `docs/technical-reference/adaptive-iptw.md:524`, `inference.md:373,419`,
  `policy-ratio-interval.md:104`, `method-evidence/correlated-contrast-interval.md:199`,
  `tests/docs_map.py:360,465`, `plan.md:354` and `release-note.md:5` describe
  scope and evidence. The test tier and CI budget stay unchanged.
  Unaffected fits retain their warnings and thresholds. Two inherited warnings still mention only differences.

## Precision on the screen laws

Mean SE ratios on returned hits are **new / previous** and **new / always add**.
The previous SE uses the old calculation and 1.3 cutoff, even for withheld pairs.
Each route used 100 thin and 12 ordinary draws with fresh seeds starting at
719058624. No ordinary fit had a hit. These diagnostics reproduced on the join.

| Route | Thin hits / shown | Difference | RR | OR |
|---|---:|---:|---:|---:|
| Rule | 17/94 | 1.00009 / .93560 | 1.00010 / .91230 | 1.00013 / .87112 |
| Shared stochastic | 7/98 | 1.00001 / .96429 | 1.00004 / .90889 | 1.00007 / .85094 |
| Three levels | 10/97 | 1.00011 / .92211 | 1.00012 / .89170 | 1.00016 / .86267 |
| Final endpoint | 11/97 | 1.30967 / 1 | 1.31585 / 1 | 1.40014 / .96745 |
| Event risk | 22/98 | 1.58469 / 1 | 1.58501 / .99818 | 1.63935 / .99788 |
| Single visit | 16/96 | 1.00017 / .89557 | 1.00019 / .87562 | 1.00020 / .86347 |

On the first weighted adaptive split, the corresponding ratios were 1 / .84312
overall and 1 / .79293 and 1 / .82929 by stratum.

## December and limitations

`python december.py` matched all 1,953 December digests and coverage bits
to verification. Of 1,953 intervals, 1,945 were shown. Among the 26
`subset_pair` hits, 21 covered.
Seven `empty_side` intervals were withheld. Only `policy_pair/1955` moved
from disabled to December, from [0.02870317, 0.05914591] to withheld.
The saved digests lack endpoints, coefficients and row masks for repricing.
New moves remain unknown. `evidence/ratios-pairs-build/runner.py:47,115,255`
and `runner-brief-ratios.md:1` specify those refits, 772, 17,284 outstanding
ratio keys, 5,651 old hits and eight event cells. I did not run the runner.

**Registered-key error in the earlier draft.** My first selection ran the
existing `test_level_pair_whole_family` with hazard ladder key 772. I stopped
the rerun, used no result from that key and excluded the test throughout this pass.

## Checks and last results

* `python challenge.py` and `python adaptive_check.py` — all three bounds
  held, missing outcomes stayed outside the known-mechanism check.
* `python mutations.py` — 8 caught. `tests/unit/test_level_bound.py:52,72,79,155,163,218,276,292,315,387`
  checks omitted full groups, existing weights, summing for the maximum,
  policy mixing, earlier events, adaptive denominators and a missing
  equal-chance group. `test_constant_level.py:1807` catches restoring 1.3.
* `python precision.py` — single OR 96 shown, 16 hits. `python neighbors.py`
  on EVENTS and the build, then `cmp` — identical digests for 60 TMLE and 24
  adaptive estimates on ordinary fits, including points, curves, limits,
  standard errors, tests, labels, reasons and warnings.
* `pytest -q` on hidden variance refits and adaptive regimes and repeats —
  115 passed. The three specified cases failed before and passed after,
  with both source files unchanged. Another 194 passed on adaptive status,
  refusals, truncation, foldwise fits and API.
* `pytest -q` on constant levels, level bounds and policy ratios with
  `-k 'not whole_family'` — 278 passed, 1 deselected. After using the existing
  support helper, the final level-bound file and the three unchanged tests passed, 19 in all.
* `ruff check .` — all checks passed. `ruff format --check .` — 4,148
  already formatted. `mypy` — no issues found in 418 source files.
* `CLEVERLY_TEST_TIER=static pytest -q tests/unit` — 12,424 passed, 1 skipped,
  2 failed. Both `test_red_cell_ledger.py` cases also failed on EVENTS.
  The lean checkout lacks `continuous_time_longitudinal/longitudinal-rows.csv.gz`.
* `python -m tests.docs_impact --worktree --base "$EVENTS"` — PASS.
* `git diff --check "$EVENTS"` — clean.
