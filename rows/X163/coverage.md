# X163 coverage

Pinned cleverly-tmle commit `7fec4e78`. Verdicts: pass, a finding id, pending (with what it waits
on), or n/a with the reason. Probes are in `probes/`; each runs in the cloud venv
(`cleverly[dev]` plus CatBoost, Python 3.13) as `python probes/pNN_*.py` from the cleverly-tmle
clone. k = 3 SE for asymptotic checks unless stated.

Findings review 1 ([findings-review-1.md](findings-review-1.md)) confirmed F1 to F3, added F4 and
F5, and checked: 3-arm string treatments with 3 regimens and a non-first reference, rules returning
labels, followed counts against a hand count, dates and durations as panel times, the `repeats`
median rule at 3 and 4 repeats (exact), and `from_long_panel` at 100k units x 5 times x 100
columns (22 s, 2.46 GB peak). Its `q*.py` probes that back a verdict are copied as `r*.py`.

## C1 promise inventory

| item | verdict |
| --- | --- |
| inventory written | pass: [promises.md](promises.md), P1 to P28 |
| row tutorials `weekly-outcomes`, `sequential-offers` (slow tier) | pass: `pytest tests/unit/test_documentation_runtime.py -k "weekly or sequential" -m slow`, 3 passed in 19 min: every cell reruns, each printed output equals its stored text, and each notebook's semantic callback holds. The markdown prose is not compared by that test; reading each prose claim against the outputs is pending |

## C2 correctness

| item | verdict |
| --- | --- |
| known truth, `make_longitudinal`, static and the known L2 rule, 200 reps n = 2,000, in sample and 5-fold | pass (p03): every |bias| under 1 MCSE, SE ratio 0.94 to 1.03, coverage 0.920 to 0.955; no alarm |
| targeted fit solves P_n D = 0 | pass (p11): mean IC / SE at most 2e-11 |
| exact identities with oracle nuisances; TMLE against one-step ladder | pending: X145 harness (oracle learners, ladder) |
| one-node LTMLE against point TMLE (extra focus) | pass (p04): |diff| at most 0.06 SE over 3 seeds, in sample and cross-fitted; SEs agree to 0.3% |
| invariances: row order, index, column order, float32, dotted and spaced names, reference swap | pass (p01, p10): exact to 1e-16 (float32 2.7e-10) |
| invariances: integer and nullable dtypes, string and boolean treatment labels, polars, Arrow-backed pandas, `pyarrow.Table` | pass (p05): identical estimates |
| invariances: string, categorical and non-string-named covariates | X163-F1 (major; integer-category `Categorical` silently read as codes, r12), X163-F2 (minor) |
| path agreement: study against direct class, `to_frame`, attributes, `save`/`load`, `n_jobs` 1 against 4, `keep_learners`, fixed seed | pass (p01): exact |
| path agreement: forced chunked `max_memory_bytes` against unconstrained | n/a: the longitudinal budget only admits or refuses (TR "Memory": "changes no value"); no chunked path exists |
| long panel: wide/long agreement and `to_long_panel` round trip | pass (p02): every column of every row round-trips; study and direct paths agree exactly |
| nonzero witnesses (censoring, rule node, contrast sign) | pass by design of p03 (censoring on, a rule node, contrasts in both directions agree with truth); mutation controls pending X145 |
| MSM: doc example, projection of true means | pass (p07): doc numbers reproduce; 200-rep smoke in sample and 10-fold, coverage 0.92 to 0.96, bias under 1 MCSE |
| derived: `contrast`, `ratio` (rr, or, inverse) | pass (p10): exact against hand computation; log-scale intervals contain the point and invert exactly |
| known mechanisms: declared chances never replaced by a learner | pass (p13): passing other treatment and censoring learners leaves every number identical; doc numbers reproduce (0.438, 0.375 to 0.495) |

## C3 edge cases (p05, p12)

| item | verdict |
| --- | --- |
| NaN or inf in covariates, treatment, outcome | pass: `DataError` naming the column |
| constant and duplicated covariates | pass: fit, one `UserWarning` |
| 1% treated at a node | pass: positivity and sparse-influence warnings fire |
| perfect separation | X163-F4 (major): the fitted g reaches 1.9e-16 on non-followers, which no check reads; `supported`, no warning (r06, r07) |
| a treatment level absent from a training fold | pass: refused before fitting, naming node and fold |
| all-zero outcome, n = 15 | pass: interval withheld with the documented reason |
| n below the fold count | pass (r15): n = 200 with `n_folds=250` warns and reduces to 200; n = 12 with `n_folds=20` refuses because a fold has no follower; n below 10 refuses |
| weights zero, negative | pass |
| one extreme weight (1e6 among 4,000) | X163-F5 (minor): SE 0.0008 to 0.0015 at Kish near 1, `supported`, warnings fire (r08). The point crash at the same weights is sent to X151 |
| clusters of size one, one giant cluster, 3 to 100 clusters | pass (p12): folds keep clusters; t reference J-2; floors as documented |
| p > n (2,100 noise columns) | pass: fits, warns |
| p = 0 baseline | pass: refused with `implementation_gap` as documented |
| long-panel input edge cases | pass (p02): 12 of the 14 refusal rows exercised, each a `DataError` naming the first unit |
| continuous outcome cross-fitted without `q_bounds` | pass: refused as documented |
| no censoring declared, censoring columns all 1 | pass: identical estimates, label experimental (no registered row) |

## C4 errors and refusals

| item | verdict |
| --- | --- |
| rule reading a later node; inline callable; `rule_kind` None or estimated | pass (p02) |
| `one_step` without hazard; isotonic at end of study; `q_bounds` on binary; `policy_weighted` cross-fitted; `ratio_trim` interval withheld | pass (p09): each refuses with the reason |
| MSM design without `design_kind`; collinear MSM design | pass (p07) |
| `markov_order` that restricts nothing at 2 nodes | pass (p12); at 4 nodes with an empty first block it is accepted as a no-op (nit, not filed) |
| composition fuzzer over the longitudinal surface | pending: X145 fuzzer |
| `planned_fits` raises the same refusal | pass for the memory refusal (TR claim, `test_planned_fits_longitudinal.py`); fuzzer pending |
| warnings fire once, on their condition | pass on the probes; reference-workload warning count pending scale cells |

## C5 labels

| item | verdict |
| --- | --- |
| G01, G02 at two binary nodes with censoring | pass (p01, p05) |
| three or more nodes with learned mechanisms read experimental (G46 rows need known mechanisms) | pass (p02) |
| non-default `node_bounds`, jackknife clusters, in-sample clusters read experimental | pass (p09, p12, p13) |
| `g_bounds` raised to 0.2 still reads supported | reported to X182: `g_bounds` is not part of the support key; a raised bound is a user choice that biases the estimand. Not filed: the point family keys it the same way |
| automated cross-check | pending: X145, X182 |

## C6 scale

| item | verdict |
| --- | --- |
| memory guard against measured peak at 5 nodes (extra focus) | pass on GLM learners (p08): predicted 73 / 194 / 1,020 MiB, measured fit increment 57 / 151 / 769 MiB at n = 20k (p0 20, 50) and n = 100k, p0 = 100, 10 time-varying per node, R = 2, F = 2; conservative 1.25x to 1.33x |
| R0 and the n and p ladders (L0) | pass: R0 overhead 42 s, peak 1.2 GB (5.8 designs above the data), n exponent 1.09 at the largest rung, p exponent 0.88, fits = planned (200) in every cell ([evidence](../X137/audit-evidence-X163.md)) |
| R1, R2, threads, default (CatBoost), usability class | R1 usable (22 min, overhead 60 s; R2 45 min, 84 s); `thread_limit(4)` and `n_jobs=4` no gain, no oversubscription. Memory: R1 8.3, R2 8.2 designs, `n_jobs=4` 21.8 designs and 3.4 GB: [X163-F9](../../external-review/library-audit-2026-12-06/findings/X163-F9.md). Default learners unusable (timed out at 5 h): [X163-F10](../../external-review/library-audit-2026-12-06/findings/X163-F10.md) ([evidence](../X137/audit-evidence-X163.md)) |

## C7 API consistency

| item | verdict |
| --- | --- |
| global state (NumPy RNG, warning filters, rcParams) | pass (p13) |
| `contrast(names=)` takes a bare string | X163-F3 (nit; root cause in shared `inference/results.py`, owner X149) |
| `plot()` leaves its returned figure registered with pyplot | reported to X180 (plots own the open-figure rule) |
| argument names against siblings | pending: compare with X164 SDR and X150 once those rows file |

## T8

| item | verdict |
| --- | --- |
| node ordering, censoring, Markov order, wide and long ingestion, round trip | pass (p02, p12, p13) |
| one node against point | pass (p04) |
| static, dynamic regimes, contrasts, MSMs | pass (p03, p07, p10) |
| memory guard at the reference panel | pass at GLM (p08); CatBoost cell pending X145 |
| Deep LTMLE | n/a: X167 |
