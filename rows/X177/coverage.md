# X177 coverage

Every checklist item (plan sections 2 and 3, T11) with its verdict, at cleverly-tmle `4e57880a`.
Probes are in `probes/`; findings in the plan's
[findings/](../../external-review/library-audit-2026-12-06/findings/README.md) folder. Promises
are numbered in [promises.md](promises.md).

## C1 Promise inventory

Pass: [promises.md](promises.md), every promise with its check. No tutorial is assigned to this
row in the roster; the user-guide examples of `covariate_balance` (point and over time) and the
longitudinal `truncation_curve` were run in p01 and p03.

## C2 Correctness against the promise

| item | kind | verdict |
| --- | --- | --- |
| positivity report against the fit's own propensities: quantiles, clip count, Kish ESS (binary, weighted, three arms) | exact | pass (p01 a, p05) |
| point truncation curve: fitted row reproduces the estimate; every row equals a fresh fit at that pair (L0, same folds) | exact | pass, max difference 0 (p01 b) |
| point `truncated_fraction` follows the unit rule at each pair | exact | pass (p01 b) |
| covariate balance SMD by hand: unweighted, sampling-weighted (reliability variance), three arms (arm vs rest, mean of all arms' variances) | exact | pass to 1e-10 (p01 c, p05) |
| balance band seed replay | exact | pass (p01 d) |
| ATT and ATC SMD by hand (tilted weights), unweighted and weighted | exact | pass to 1e-10 (findings review 1, `probes/review1/att.py`) |
| `ratio_trim`: node weights, `support()` and the curve's replay reflect `ratio_trim=0.8` | exact | pass (findings review 1, `probes/review1/rt.py`); the R type-7 quantile rule is not checked here |
| node weights: `used = 1/cumulative`, `cumulative = clip(unbounded)`, node-1 product `g1 c1` refitted by hand, `share_beyond_bounds`, `to_frame` shape | exact | pass (p03 a) |
| longitudinal truncation curve: every row equals a fresh LTMLE fit at that pair | exact | pass, max difference 0 (p03 b) |
| balance over time: node-1 weighted SMD by hand; summary averages; feedback and censoring rows | exact | pass (p03 c) |
| invariances: row order, column order, non-default index, covariate scale and shift (SMD), arm relabelling flips the ATE and the SMD sign | exact (in-sample L0) | pass, 1e-15 or 2e-9 for scale (p09) |
| path agreement: study API against the class; pickle round trip of `CovariateBalance`, `TruncationCurve`, `PositivityReport`; `n_jobs=1` against 4; repeated call | exact | pass (p09) |
| `keep_learners`, `max_memory_bytes` path agreement | exact | not applicable: none of these diagnostics reads either; the fit-level agreement belongs to X150 |
| nonzero witness for each term that vanishes at the truth | exact | pass: p01 runs at a bound that clips 6.6% of rows (clip witness); p05 uses non-unit weights (weight witness) and three arms; p03 runs a censoring node |
| Monte Carlo smoke | asymptotic | not applicable: the positivity report, curve and node weights are descriptive with no interval or test; the balance bands' size and power are registered by the inverse-weight calibration studies (point and longitudinal), which this row does not re-run |
| `SensitivityFacade.run_all`: one item per operation, gating by cost, items equal direct calls | exact | pass (p02) |

## C3 Input edge cases

Pass, with one finding, over p04 (point) and p06 (families): non-default index, dotted and spaced
names, `float32`, boolean, string, pandas categorical and nullable `Int64` covariates, constant and
duplicated covariates (screened out of the table), string, boolean and integer treatment labels,
sampling weights, clusters (120, 30 below the floor, size one), 1% treated, near separation,
three arms (numeric and string), ATT-only and ATC-only, RR and OR, in-sample, polars, a
`pyarrow.Table` and Arrow-backed pandas; an iterator and an unsorted explicit curve grid (observed by findings review 1, findings-review-1.md item 8; not probed here). NaN covariates and a 1,000-level categorical are refused
at the data layer (owned by X147). Finding: an empty curve grid (X177-F2).

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| curve: bound 0, 0.6, NaN refused with `ValueError`; unknown estimand and `mechanism=True` refused with `CapabilityError` naming the cause | pass (p04) |
| curve: a `(lower, upper)` pair on a point fit | X177-F1 (raw `TypeError`) |
| curve: empty grid | X177-F2 |
| balance: bad `functions=` column, negative threshold refused naming the problem | pass (p04) |
| refusals by family: shift fit (curve and balance), mediation (curve and balance), continuous treatment (`DataError`); multi-regimen `node_weights` without `regimen=` | pass, each names what is missing (p06) |
| each capability row's `available` matches what the call did | pass (p06) |
| `PositivityWarning` fires when its condition holds | X177-F5 (ATT and ATC fits count against the ATE bound) |
| fuzzer output for this surface | not applicable: the X145 fuzzer runs `summary`, `to_frame`, `plot` and the facades' `capabilities`, not these calls; p06 covers the same compositions directly |

## C5 Support-label honesty

Not applicable as a label surface: these diagnostics carry no support label. The balance bands'
"cannot show" notes are a promise on their own (X177-F3). The truncation labels of the fit belong
to X182-F5. The longitudinal at-risk positivity check is X163-F4 and X168-F4 (merged #1009).

## C6 Scale

See [audit-evidence-X177.md](../X143/audit-evidence-X177.md). Verdicts against plan section 4:

| item | verdict |
| --- | --- |
| point positivity report, curve, balance at 100k x 100 (R0) and 100k x 300 (p ladder top) | pass: at most 35 s and +1.8 GB (2.1 designs) |
| point balance redraws at the work cap | X177-F4 (real cost 2x to 16x the counted work; 60.3 s at n = 100k, m = 11; 105 s at n = 300k, m = 6, against a documented 25.9 s) |
| balance over time at 100k, 5 nodes | over the line when cross-fitted (62 s against a 55 s fit): pending X181-F4 (X181's commit 46326dd6, plans PR #1426, unmerged); not refiled. If #1426 does not merge, X177 files it |
| longitudinal curve (refits), node weights, support | pass |
| `sensitivity.run_all()` default | pass (0.3 s) |
| R1 | not run: no diagnostic here calls a learner, so its cost does not depend on the learner (the longitudinal curve's outcome refits belong to X137 and X163) |
| the n ladder and multi-arm redraw cost | findings review 1 corrected this row's first reading ("set by B, not n"): below the cap the redraw cost is linear in n, and at the cap it scales as 1/m, so the worst default cells are small m near the large-call switch and multi-arm calls. The review measured the per-element cost over m = 1 to 20 and 3 and 5 arms, and a default call at n = 300k, m = 6 (105 s): X177-F4 now carries them. The full (n, m, arms) sweep of the default call is the baseline of F4's fix plan |
| plots of these objects at 100k | pass (under 1 s); plot layout at p = 300 is X181's |

## Symbols with no behaviour of their own

| symbol or module | verdict |
| --- | --- |
| `DEFAULT_GAMMA_GRID` | X177-F6 |
| `LINEAR_ESTIMANDS` | nit, not filed: its comment omits the regime, shift and MSM targets the omitted-variable bound also covers; X175 owns that bound |
| `BalanceRow`, `TimeBalanceRow` | pass: every field is a `to_frame()` column and has a docstring entry (`probes/review2/grade_edges.py`; `TimeBalanceRow` columns are `ROW_COLUMNS = tuple(TimeBalanceRow.__dataclass_fields__)`, `balance_time.py:175`) |
| `_positivity_summary.py` grading | pass: at the band edges 0.01 and 0.05 the tier and the summary's result line agree (`at most 1%`, `1% to 5%`, `over 5%`; strict `>` at each edge), `probes/review2/grade_edges.py`; the grade reads the larger of the marginal and the group clipped share (p06 ATT summary) |
| `_summaries.py`, `_objects.py` | not applicable here: their contours, robustness values and tilts belong to X175 and X176; this row reads only the balance and positivity summaries they share |

## C7 API consistency

| item | verdict |
| --- | --- |
| point curve takes scalars only, longitudinal takes pairs | X177-F1 |
| module `truncation_curve` returns a DataFrame, the facade a `TruncationCurve` | pass: documented in the module docstring |
| `random_state` and `draws` on balance; seeds resolved from the fit | pass (p01, p09) |
| no global state change (NumPy global RNG) | pass (p09) |
| open figures after `plot()` | not judged here: X181 owns plots |

## T11 items of this row

| item | verdict |
| --- | --- |
| positivity, truncation curve and covariate balance agree with the fit's own propensities and weights (exact) | pass (C2) |
| tested balance prints the null band and redraw p-value (decisions 2026-12-03) | pass (p01 summary) |
| published worked examples, sensitivity parameter zero, `simulated_confounding`, `benchmark` | not applicable: X175 and X176 own those analyses |
