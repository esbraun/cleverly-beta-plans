# X147 coverage

Every checklist item of the plan's common checklist (C1 to C7) and of T14 that falls in this
row's surface, with its verdict: pass, a finding id, pending (with what it waits for), or not
applicable with the reason. Pinned cleverly-tmle commit `7fec4e78`. Probes are in
[probes/](probes/); promises are numbered in [promises.md](promises.md). Exact checks hold to
1e-12 unless stated; no asymptotic check is judged in this row yet.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| promises listed with a check each | pass: [promises.md](promises.md), P1 to P35 |
| README quick start | pass: p01 reproduces every printed number; frame unchanged |
| `docs/getting-started/` quickstart | pass for the numbers (p01 shares the code); X147-F11 for the stale "three related estimators" |
| tutorials | not applicable: the roster assigns this row no notebook, only the README and getting-started |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| known truth on shipped datasets | pass: README quick start reproduces ATE 1.513 with truth 1.5 inside the interval (p01). Wider truth checks belong to the estimator rows |
| oracle-nuisance exact identities, TMLE vs one-step ladder | not applicable here: the study API adds no estimator; X145 builds the harness and the estimator rows (X150 onward) run it |
| invariance: row order, column order, adjustment order (in sample, deterministic learners) | pass (p03, exact) |
| invariance: non-default, string, duplicated and MultiIndex index; a slice of a larger frame | pass (p03, exact) |
| invariance: `float32` covariates | pass within 2e-10 (p02; float32 rounding of the inputs, not exact by construction) |
| invariance: integer, boolean, nullable, string, categorical and Arrow treatment codings | pass (p02, exact) |
| invariance: string, dotted and spaced column names | pass (p03, exact); integer labels X147-F5 |
| symmetry: `ATE(reference=1) = -ATE(reference=0)` | pass (p03, exact) |
| symmetry: arm relabeling `1 - A` | pass within 4e-6 (p02; the logistic solver's tolerance on swapped labels, not exact by construction) |
| constant weights equal no weights | pass (p03, exact) |
| path agreement: study vs identify, `summary`, `to_frame`, `result[key]` | pass (p14, exact) |
| path agreement: study API vs the direct `TMLE` engine on the same frame | pass (p24, exact) |
| outcome shift and scale (continuous, in sample) | pass: psi scales by 3.000 (p24) |
| an added noise covariate | pass: 0.4773 vs 0.4730, well inside the SE (p24; asymptotic) |
| a duplicated covariate | pass: dropped with a warning, estimate equal (p05) |
| ratio symmetry: RR and OR with the reference swapped | pass: products 1.0, RR interval inverts (p24, exact) |
| a zero-weight row equals dropping it (in sample) | pass within 8e-8 (p24; the solver's tolerance, not exact by construction) |
| path agreement: `save` then `load` | pass (p14, exact) |
| path agreement: `n_jobs=1` vs 4, `keep_learners` | pass (p14, exact for psi, SE and CI) |
| path agreement: small `max_memory_bytes` | not applicable: point fits refuse the option with a clear message (p14); the longitudinal guard belongs to X163 |
| fixed `random_state` repeats | pass (p03, p14) |
| nonzero witness for terms that vanish at the truth | the F1 law (p10) is the witness for the treatment-adjustment mapping; no other term of this surface vanishes at the truth |
| Monte Carlo smoke | not applicable: no estimator of this row's own |
| treatment_adjustment with dropped duplicates | **X147-F1 (blocker)** |

## C3 Input edge cases (study API)

| item | verdict |
| --- | --- |
| n below the fold count | pass: refuses below 10 rows (p05) |
| a treatment level absent from a fold; 1% treated | pass: refuses with the fold named (p05, 2 of 600); fits at 6 of 600 with a positivity warning |
| near-violation and perfect separation | pass: fits with a `PositivityWarning` (p05). The label stays `supported` with 66% of units outside the truncation bounds; no promise ties the label to positivity, so not a finding here. Handed to X182 (label rules) as a question in the row summary |
| constant, duplicated, collinear covariates | pass for numeric (p05); X147-F7 (constant categorical refused); X147-F1 (duplicate named in `treatment_adjustment`) |
| NaN, `pd.NA`, inf, `None`, polars null in W, A, Y | pass: each refuses naming the column and the declaration to use (p03) |
| NaN, negative, zero, inf, extreme weights; all-zero weights | pass except the extreme single weight: X147-F6 |
| missing cluster id | **X147-F3 (major)** numeric, also `from_arrays` and `LongitudinalTreatment` (p25); string path passes (p19) |
| clusters of size one; a single cluster; two clusters | pass (p19: size-one equals unclustered exactly; single cluster refuses) |
| a category seen only in a held-out fold | pass (p05, one-row level) |
| a 1,000-level categorical | refuses above 50 levels (p05); undocumented: X147-F11; message: X147-F6 |
| object, string, boolean, pandas categorical, nullable `Int64`/`boolean`, polars Utf8/Categorical/Enum, Arrow string | pass (p05, all agree exactly) |
| mixed-type object, datetime, timedelta, complex, numbers stored as text | X147-F6 |
| polars, Arrow-backed pandas, `pyarrow.Table` | pass (p02, exact) |
| string and boolean treatment labels | pass (p02) |
| non-string and dotted column names | dotted pass (p03); non-string X147-F5 |
| generated indicator name collision | X147-F4 |
| bounded outcome at its bounds | pass: a fractional outcome with mass at 0 and 1 fits with `q_bounds=(0, 1)` and reads `supported` (p24); an outcome outside `q_bounds` raises a raw `ValueError`: X147-F6 |
| all-zero or constant outcome | pass: all-zero refuses cross-fitted with a clear message (p05); a constant continuous outcome in sample gives 0 with SE 0 (p22), the exact answer |
| p > n | pass: fits at p = 100, n = 60 with a positivity warning (p05) |
| tied/zero/negative times, no events, panel ids | not applicable here: X168, X170 and X163 own the time-to-event and panel containers |
| duplicated column labels in the frame | X147-F6 (misleading error) |
| a 0-row frame | pass: refuses ("need at least 10 observations") (p24) |
| a polars LazyFrame, a yes/no string outcome | X147-F6 (p24) |
| pandas MultiIndex columns | pass: refuses naming the columns it found (p24) |
| a categorical treatment with an unused category | pass: no phantom arm, estimate equal (p24) |
| unused extra columns holding NaN or objects | pass: ignored, estimate equal (p24) |
| a user column named like the reserved randomized intercept | pass: refused by name (p24) |
| weights with a cluster | pass: fits, `supported` (p24) |
| one study reused across estimands | pass: ATE refit equal after four other estimands (p24) |
| bare string for `adjustment` | X147-F7 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| unsupported compositions refuse before work and name what is missing | pass on every case probed (p08, p13, p16). Full X145 fuzz on cleverly-tmle e211f7cd (2026-12-16, n = 600, L0; `fuzz-2026-12-16/fuzz.md`): 7,200 attempted fits, 950 fit, 6,247 refused, 0 crashes, 3 timeouts; no refusal after learner work and no `planned_fits`/`estimate` disagreement. The 112 refusals under default options of methods `available_methods` lists are configuration refusals before any learner (a cross-fitted continuous outcome needs `q_bounds`, the Riesz default dictionary, case-control corrections, harness learners a method takes none of), which the `available_methods` docstring allows ("a configuration of an available method can still refuse before any learner"). The 4 "no estimates" EP CATE fits return an `EffectCurveResult` whose `to_frame()` is per-row predictions (probe `probes/c45/c4_ep_cate.py`): a harness reading, not a defect. The 3 timeouts are multi-arm C-TMLE with `n_bootstrap=20`: `planned_fits` states 48,300 fits (21 x 2,300) before the fit. `ipw` and `parametric_gformula` never fitted only because the harness passes learners they take none of: `ipw` fits with its own learners, and the g-formula refuses a non-binary time-varying column without `covariate_types=`, naming the fix (`probes/c45/c4_never_fitted.py`) |
| `planned_fits` raises the refusal `estimate` raises | pass on every route probed (p08, p13, p16) |
| listed methods fit at their defaults | X147-F2 (C-TMLE on RR, OR, EY), X147-F8 (IPSI on TimeToEvent; C-TMLE on a conditional contrast without its `only` note) |
| errors are `CleverlyError` | X147-F10 (protocol, utils), X147-F2, X147-F5, X147-F6 |
| unknown options and typos refuse naming the keyword | pass (p14) |
| promised warnings fire once and only when their condition holds | pass for the drop, positivity and weighting warnings seen; X147-F7 for the drop warning's class. A count on the reference workload waits for the scale cells |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| labels of study-API fits match the support rows | pass. X145 cross-check with the fuzz run (`fuzz-2026-12-16/crosscheck.md`): 119 fits read `supported`, each from a classification record naming its row, except the dose curve and interventional mediation, whose labels come from their own measured-study tables with evidence (`probes/c45/c5_labels.py`). The 53 fits matched to a row but read `experimental` each state the reason: in-sample with a learner outside the Donsker classes, or an arm under the effective-row floor (`probes/c45/c5_experimental.py`). Earlier spot checks: README fit `supported` as documented (p01), two-cluster fit drops its interval as documented (p19) |
| a wrong number reading `supported` | X147-F1, X147-F3 |
| `available_methods` agrees with what fits | X147-F2, X147-F8; the rest of the listing previews cleanly (p16) |

## C6 Scale

| item | verdict |
| --- | --- |
| R0 and R1 at 100k x 100 (default point TMLE via the study API) | pass: R0 overhead 5.5 s, R1 learner 124.9 s and overhead 5.3 s ([evidence](../X136/audit-evidence-X147.md)) |
| study-entry ladders (n 100k to 1M; p 100 to 1000) | X147-F12 (minor, time): linear, 26.5 s and 6.1 GB above data at 1M x 100 |
| copies of X at ingestion | reproduces X136's chokepoint (1.04 designs at 100k, 2.14 at 1M); below the plan's thresholds |
| `planned_fits` against counted calls at scale | pass: 20 = 20 exact on every cell (L0, L1, n_jobs 1, 2, 4, thread_limit 1) |
| input backends at scale | pass: pandas, polars, pyarrow and Arrow-backed pandas within 0.3 s at entry and fit |
| `n_jobs`, `thread_limit` | pass: n_jobs 2 and 4 cut R0 overhead to 3.9 and 2.8 s, adding about 1 design in `/dev/shm` (X136's chokepoint); `thread_limit=1` runs and counts the same |
| 1,000-level categorical | refused at ingestion in 1.1 s before any learner work |

## C7 API consistency and global state

| item | verdict |
| --- | --- |
| argument names across the study entry points (`estimate`, `planned_fits`, `identify`) | pass (p14) |
| role declarations take sequences and strings consistently | X147-F7 (`adjustment` and `strata` split a string into characters; `treatment_adjustment` refuses it) |
| table output backend | X147-F9 |
| `repr` and error text name the user's columns | pass except X147-F5, X147-F6 |
| NumPy global RNG, warning filters, thread pools unchanged after fits | pass (p14) |
| matplotlib rcParams and open figures after fit, `assess`, `summary` | pass (p24) |
| names and defaults across the `methods.py` option objects | X147-F7 item 4 (`RieszTargeting.alpha` vs `Targeting.submodel_alpha`); otherwise consistent: the shortcut groups route by one name each, and the differing defaults (`AdaptiveTMLEMethod` 5 folds, g-computation in sample) are stated in their docstrings (p26) |

## T14 items in this surface

| item | verdict |
| --- | --- |
| data validation: every C3 item on the study API, errors name the column | see C3 |
| frame mutation | pass: pandas, nullable pandas, Arrow-backed pandas, polars and `pyarrow.Table`, through `identify`, `available_methods`, `planned_fits`, `estimate`, `assess`, `benchmark`, `support` and `refute` (p24) |
| `save`/`load` round trip of a study fit | pass (p14); `VersionMismatchWarning` belongs to X148 |
| learner contract, Super Learner, inference plumbing | not applicable: X146 and X149 own them |

## planned_fits against counted fits (scope extra focus)

Counted with instrumented scikit-learn classes (`probes/_count.py`) that wrap `fit` on every
class the probes and the default library use, so default-library members are counted too.

| route | verdict |
| --- | --- |
| point TMLE: ATE, ATT, ATC, RR, OR, PAR, EY, incremental, learned rule, missing outcome, multi-arm | pass, exact |
| point C-TMLE (ATE, multi-arm) | pass, exact (175) |
| point adaptive IPTW | pass, within the upper bound and above its minimum (e.g. 195 in [75, 475]) |
| continuous dose: MTP via TMLE and Riesz TMLE, dose-response curve | pass, exact, default-library candidates included (310, 190) |
| longitudinal TMLE, SDR, IPSI, g-computation; cross-fitted and in sample | pass, within the declared bounds (equal to the upper bound in every case run) |
| time-to-event TMLE, SDR, g-computation | pass, within the declared bounds |
| quickstart binary example with the default library (360 promised) | pass: 360 planned, 360 counted (120 each of HGB, RF, LogisticRegressionCV), 94 s on 4 cores against the promised half a minute to two minutes (p21) |
| mediation (interventional, natural), trial with external data (atmle), conditional contrast (TMLE, EP), LongPanel (TMLE, SDR, IPSI, g-computation) | pass, exact or within the declared bounds (p22); C-TMLE on the conditional contrast is listed but refuses at its default: X147-F8 |
