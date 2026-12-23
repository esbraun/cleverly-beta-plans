**Verdict: amend then implement.** One minor amendment to test 14; no further review is needed after it.

# X187 part B plan review 4

Plan rev 4, plans commit `3f0bb234`. Code at cleverly-tmle `0ebd1067c`.
Counts: blocker 0, major 0, minor 1, nit 0. Only what the rev 4 diff touched was reviewed, plus one full read.

## The 4 findings of review 3

| finding | resolved by rev 4 |
| --- | --- |
| 1 `check_model()` on row mass | yes. The five calls and the mass are right, also on repeated and multi-split checks (below) |
| 2 test 14 not writable | yes for the conditions: they can be written, and they find every known defect. The list of reasons is short by one or two (new finding 1) |
| 3 IPTW table against the report | yes. Declared reads the weights, estimated reads one per row, and the order can change |
| 4 repeated fits | yes. The unweighted ATT and ATC, the max-T correlation and the exception in section 1 are all stated |

## New findings

### 1. minor: five hits of test 14 fit none of its three reasons

The prototype scan reports 40 calls: 31 with a bare cluster or `n_clusters`, 4 on an operator, 5 with `**`. The planned fixes
remove 13. Of the 27 left, 22 fit one of the three reasons. These five do not:

| hit | why no reason fits |
| --- | --- |
| `make_estimate(..., **carried)` in `inference/results.py:897`, `:1077`, `:1705` | each already passes `centring=` by name beside the `**` (`:909`, `:1089`, `:1717`). It is not stamped later, refuses no cluster and uses no default mass |
| two `make_estimate` calls in `ratio_estimates` (`inference/influence.py:5904`, `:5917`) | the function is public, takes `cluster=` and has no way to take a mass. Nothing in `src` calls it. Its row mass is wrong for weighted curves, so the third reason would be false |

An implementer must then invent a reason, or enter a false one, which is what the table is meant to stop. No fit is affected.

**Fix.** Report a `**` call only when it names no `centring=`. Python refuses a keyword given twice, so the `**` cannot override
a named one. That leaves the two survival builders (`survival/result.py:1086`, `survival/longitudinal_result.py:1106`), which
have no clusters. Give `ratio_estimates` a `centring=` argument that it passes to both calls, with one test at a weight mass.

## Checks with no finding

- **No clustered reader is missing from the plan.** Every hit outside the 13 planned and the 5 above is stamped later, refuses
  clusters or has none, or has a default that is right on a weighted fit. The two that need an argument are the
  fold-evaluated ones, `inference/cluster.py:377` and `estimators/tmle.py:11927`. They read one per row, but
  `cv_evaluation=True` refuses clusters of unequal total weight, or of unequal arm weight for an ATT or ATC
  (`estimators/tmle.py:1335`), so the shares are equal. That refusal is the reason to enter.
- **The three controls of test 14** are each reported, and an operator call with `centring=` is not. The operator
  condition needs one step of name tracking (`operator = variance_operator(...)`, `sensitivity/marginal.py:1780`). The scan does not
  see a function passed as a value. The only such case is `influence_variance` for the learned-rule mean, where clusters are refused.
- **`check_model`.** 60 unequal clusters, weights uniform on (.3, 2) per cluster, first contrast's SE:

  | check | calls to `influence_covariance` | row mass | the weights |
  | --- | --- | --- | --- |
  | in sample, one split | 3 | .022215 | .022380 |
  | `repeats=3` | 6 | .022910 | .023041 |
  | one-split fit, `n_splits=3` | 6 | .021376 | .021502 |

  On repeated fits the median estimate has no mass today but each split's estimates do, and it is the weights. Passing `data.weights` is thus
  right in all three, and does not depend on the median fix. The terms are linear in the curve at one mass, so
  the cross-split part (`total - own`) stays valid. A withheld status is refused before the covariance.
- **Test 12, one-split check.** A cross-fitted check always has two or more splits, so the test must fit with `n_folds=1`. Such a fit
  supplies inference and the check runs. The test covers `:1186` only; the scan covers the other four calls.
- **IPTW table.** `_record` and `_inference_status` do not read each other (`estimators/iptw.py:1814`, `:1816`), so the swap is safe.
  SE of `ey1` before leverage, weighted and clustered:

  | mechanism | report | table today | row mass | the weights |
  | --- | --- | --- | --- | --- |
  | declared | .0374388 | .0371472 | .0371472 | .0374388 |
  | estimated (withheld) | .0365890 | .0365890 | .0365890 | .0368714 |

  Test 12 as stated therefore fails today for the first, and for the second only if the status is ignored.
- **Repeated fits.** Only the band code (`inference/multiplier.py:824`) and `inference/results.py` read a stored `centring`. `covariance()`
  and `contrast()` of a repeated fit go through the draws, so the `t` band and `rank_exposures` are the two places. No study
  module sets a `t` band or a max-T ranking together with `repeats` and clusters.
- **Structural nested mean row.** `S2C` is the only clustered setup in the study laws, and it has no weights; `S2W` is weighted and has no
  clusters. The row is right.
- **Full read.** No two sentences contradict each other. In section 8, `structural-dynamic-effects.md` stands inside the list of
  `inference.md` parts; it is its own page.

## Commands

`.venv/bin/python <script>`, each under two minutes, one at a time. The scripts were scratch and are deleted. Data law: `rng(5)`, 60 clusters of 4 to
29 rows, a cluster effect in treatment and outcome, GLM nuisances. The fixed code was emulated by patching
`influence_covariance` in `longitudinal/structural.py` to the weights. The numbers of review 3 were not rerun.

## Remediation (plan rev 5)

The one minor finding is adopted: test 14's `**` condition and `ratio_estimates` (sections 5 and 6), and the
`n_folds=1` note in test 12. No blocker or major is left, so the review loop ends here.
