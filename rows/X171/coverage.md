# X171 coverage

Pinned cleverly-tmle commit `4b50873d` (main, 2026-12-10). Verdicts: pass, a finding id, pending
(with what it waits on), or n/a with the reason. Probes are in `probes/`, outputs in
`probes/out/`; each runs in the cloud venv (`cleverly[dev]`, Python 3.13, 4 cores, about 15 GiB
available) as `python <plans>/rows/X171/probes/pNN_*.py` from the cleverly-tmle clone. Law CT and
the day-recorded law are the registered study's (`tests/studies/continuous_time_longitudinal_law.py`,
`sample_ct`, `sample_ct_day`, `TRUTHS["ct"]`). The smoke alarm rule is the plan's (coverage below
0.90, or |bias| above 4 MCSE and above 0.1 SD). One family: `ContinuousLongitudinalTMLE` and its
data, record and result.

## C1 promise inventory

| item | verdict |
| --- | --- |
| inventory written | pass: [promises.md](promises.md), P1 to P30 |
| tutorials | n/a: the roster assigns no tutorial to this family |
| user-guide example (`docs/user-guide/survival.md`, "Treatments that change at irregular visits") | pass: runs in 11 s and prints its 6 rows (P1) |
| class and result docstring examples | pass: the doctests of `ContinuousLongitudinalTMLE` and `ContinuousLongitudinalResult` run (4 passed) |
| prose of the technical reference against the code | pass except the label-table row: **X171-F4** (says default libraries are a condition; the code reads settings only, per the X129 policy) |

## C2 correctness

| item | verdict |
| --- | --- |
| exact identities (saturated fit equals the g-formula and its Gateaux derivative; node walks; term identities; X70 agreement; node cutoffs) | pass: `pytest tests/unit/test_continuous_longitudinal_exact.py test_continuous_longitudinal_design.py test_continuous_longitudinal_underflow.py`, 87 passed in 187 s |
| T8 one-node reduction to `ContinuousSurvivalTMLE` | pass: `tests/unit/test_continuous_longitudinal.py -k reduce` (T-e5 (i) saturated in sample, T-e5 (ii) at ends 30 and 20), 3 passed at 4b50873d |
| one default fit against the truth, n = 1,000, law CT | pass (p01): 29 estimates with truths, max |psi - truth| / SE = 1.50 |
| known-truth smoke, default cross-fitted fit, n = 500, 200 reps, regimes always and never | pass: no alarm on 18 keys (12 risks, 6 differences); coverage 0.925 to 0.985, largest \|bias\| 2.55 MCSE (0.18 SD), SE/SD 0.92 to 1.12 (`probes/out/p11_smoke500.txt`, reps in `p11_smoke500.jsonl`, seeds 171,000,000 + rep) |
| T9 risks in [0, 1], monotone in time, cause risks sum to at most 1 | pass: over 200 reps x 2 regimes, every risk in [0, 1], monotone over t = 10, 20, 30 for each cause, and cause 1 + cause 2 at most 0.705 (`p11_smoke500.jsonl`) |
| targeting solves the score equations; `validate()` | pass (p01, p13): `ValidationReport(3 rows, passed)`; walk stopping rule covered by the exact unit tests |
| invariances: shuffled rows, string ids, float32, bool and nullable `Int64` treatment, polars, `pyarrow.Table`, decision all True | pass (p08): identical first estimate 0.1686 in every case |
| swapped reference: differences change sign | pass (p15): exactly antisymmetric, max \|a + b\| = 0 |
| arm relabeling (A to 1 - A with the regimes' levels swapped) | fail, **X171-F7** (minor): targeted estimates differ by up to 0.00175 (default) and 0.0050 (unpenalized, tol 1e-12); the window fills the baseline's previous treatment with level 0's code; a first-visit indicator removes it to 5.3e-8 (p15, p16, p17) |
| global state (NumPy and `random` RNG, warning filters, `rcParams`, open figures, thread pools) | pass (p15): unchanged after fits |
| TMLE vs one-step ladder | n/a: X145 builds it for point routes; this engine has no one-step estimator on the same nuisances |
| support-key fuzzer | n/a: no support key reads `ContinuousLongitudinalTMLE` (`src/cleverly/_support_rows.py:8807`) |
| path agreement: repeat with fixed seed, `to_frame()` vs mapping, `save()`/`load()` | pass (p01): all equal (repeat 157.8 s) |
| path agreement: `max_memory_bytes` | pass (p09): bit-equal estimates and variances at n = 500 (80 MB) and n = 2,000 (400 MB, 24 keys, `repr` equality) |
| path agreement: `n_jobs=1` vs 4 | pass (p09): bit-equal at n = 500 and n = 2,000; speedup 1.0x and 1.2x (see X171-F5) |
| initial estimates, `n_folds`, `curve()` | pass (p13): `initial_estimates` covers every level and difference key, `curve()` matches the mapping, a non-target time and the survival view with two causes refuse with `CapabilityError` naming the fix |
| nonzero witness for terms that vanish at the truth | pass: `tests/unit/test_continuous_longitudinal_exact.py` section "mutations" drops each score term and asserts the IC and psi miss (`test_visit_term`, `test_covariate_term`, `test_death_terms`, T-e2a to T-e2c), each with a control law where the term truly vanishes; `test_walk_repairs_wrong_intensities` is their base (all in the 87 passed above); the audit's own witness is the n = 1,000 one-fit check at 1.5 SE and the smoke |

## C3 input edge cases

| item | verdict |
| --- | --- |
| NaN and inf in covariates or times | pass (p08): `DataError` naming the column kind |
| gaps, overlaps, stop before start, zero-length non-final rows, event on a non-final row, unknown event code | pass (p08): `DataError` with the rule |
| first row not at 0 | pass (p12): `DataError` "every unit's first row starts at 0, its baseline visit" |
| text and categorical covariates | pass (p08): `DataError` naming the column and the encoding advice |
| a covariate declared baseline that varies | pass (p08): `DataError` naming it and `time_varying=` |
| `decision=` all False or baseline-only while treatment varies | pass (p08): `DataError` counting the changes at non-decision visits |
| treatment with one level under an always-treat regime | pass (inline): `DataError` "the treatment column holds one level" |
| static regime level outside the treatment's levels | **X171-F1** (raw `ValueError`) |
| tied visit times from rounding to whole days | refused (p08): `DataError` "only a unit's last row may have zero length"; documented rule, but it blocks the cheaper option, see X171-F5 |
| user frame not mutated (in-sample and cross-fitted, non-default index) | pass (p12) |
| no events at all | pass (p15): `DataError` "the event column holds no event" |
| no events of one declared cause | pass (p15): `CapabilityError` (two causes needed) |
| a regime no unit follows at baseline (every first row treated, regime never) | pass (p15): `DataError` "no cause1 event before t=10 among the followers", the documented followers rule |
| three treated units, cross-fitted (a level missing from folds) | pass (p15): the same followers `DataError` fires before any fold is fitted |
| horizon at the end of follow-up (t = 30, 241 censorings at 30) | pass (p15): 8 estimates, labelled `experimental` |
| dotted column names | pass (p15): identical estimates |

## C4 errors and refusals

| item | verdict |
| --- | --- |
| TR refusal table: bare callable, estimated rule, rule returning an out-of-level value or NaN, three levels, horizon past follow-up, one cause, user learner with `cross_fit=False` | pass (p08): documented type and message before any learner |
| `rmst()`, `rmtl()`, `refute()`, `score_equations(tolerance=)`, sensitivity E-value, `overlap()` plot, invalid `ratio()` pair | pass (p08): `CapabilityError` naming the reason; `bootstrap_band` and `restricted_horizons` give `(None, ())` |
| regime and setting mistakes in `__init__` and `_regime_values`; `contrast()` with an unknown name | **X171-F1** (raw `ValueError` and `KeyError`) |
| promised warnings | pass: the past-cap share warning fires above 0.05 (p01, p08, p11 at n = 500: 0.093), once per regime |
| `planned_fits` raises the same refusal | pass for fit counts; it counts learner fits only and states no cost, see X171-F5 |

## C5 support-label honesty

| item | verdict |
| --- | --- |
| labels follow the TR conditions (n, event share, variance, followers, past-cap, bounded share, jump bound, cross-fitted, two causes) | pass in code (p01: 24 supported, 18 experimental at n = 1,000, each experimental row naming its failing condition); TR wording **X171-F4** |
| label rule reads settings, not learners (X129 policy) | pass in code; docs X171-F4 |
| evidence behind `supported` | pending: the registered study `continuous_time_longitudinal` is "rerun pending" (`tests/canonical/reruns-pending.md`, Fix-21 fix 5: the censoring fit counted the end of follow-up at day 30 as censorings); Fix-21 owns the rerun, all its runners started 12-10. Not an X171 finding; the docs say the rerun is pending (P15) |
| ratio and `contrast()` are `experimental` | pass (p01, p13) |

## C6 scale

X145's harness ships only a point-TMLE route (`harness/routes.py`; rows add their own), and this
row measured with its own probe instead of writing a harness route: `probes/p09_scale_cell.py`, a fresh
process per cell, whole-process high-water RSS (`ru_maxrss`), the study engine's default
configuration (cross-fitted, default libraries), regimes always and never, p = 3. The judged
quantity is library overhead (wall minus learner time), which is above 98% of the wall time on
continuous times from n = 2,000, so the learner choice (L0, L1 or default) does not move the
verdict. R0 and R1 were not attempted: the n ladder already decides them.

| law | n | M | wall s | overhead s | peak RSS MB | verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| continuous times | 500 | 981 | 34.0 | 24 | 374 | |
| continuous times | 1,000 | 1,943 | 86.2 | 77 | 751 | |
| continuous times | 2,000 | 3,866 | 326.4 to 367.9 | 350 | 2,154 | |
| continuous times | 4,000 | 7,751 | 1,409.7 | 1,391 | 7,688 | overhead exponent 2.0; unusable at R0 (about 10 days, extrapolated): **X171-F5**; default cache fills about 0.65 of free memory: **X171-F6** |
| day-recorded | 1,000 | 30 | 68.0 | 13 | 263 | |
| day-recorded | 4,000 | 30 | 117.3 | 27 | 306 | |
| day-recorded | 16,000 | 30 | 215.5 | 72 | 465 | pass: about 22 min at 100,000 by a linear bound |

Nuisance phase alone at p = 100 (`probes/p14_nuisance_phase.py`, stops before the continuation
fits and the walk; findings review 1 gap G1):

| law | n | rows | frame MB | fit adds MB | peak RSS MB | verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| continuous times, p = 100 | 10,000 | 23,568 | 19.8 | 300.9 | 563 | |
| continuous times, p = 100 | 30,000 | 70,595 | 59.3 | 658.5 | 972 | |
| continuous times, p = 100 | 100,000 (R0) | 235,290 | 197.6 | 2,070.9 | 2,574 | R0 under 3 GB; about 10 frame copies per marginal row (about 5 largest-design copies); 1M x 100 extrapolates to 18.6 to 20.2 GB: **X171-F8**; nuisance phase alone 4,025 s at R0 |

- The memory guard's whole-walk prediction bounded the measured peak at every cell (P26 holds);
  a budget below the streamed peak is refused with `ContinuousSurvivalMemoryError` before any
  learner (n = 500, 30 MB).
- `planned_fits` counts fits only; `plan()` gives no grid size, time or memory (X171-F5).
- The L0 cells in a plain `dev` venv were not run: overhead does not touch the capped packages.
- The same `RESIDENT_SHARE` default sizes `ContinuousSurvivalTMLE`'s kept blocks; X170 judges that
  route.

## C7 API consistency

| item | verdict |
| --- | --- |
| `CausalResult` protocol (left to X171 by X148-F1) | **X171-F2**: no `provenance`; `covariance`, `influence_curves`, `psi`, `method`, `parameter_keys`, `identified_effect` absent too (p01); F2 resolves X148-F1 for this family |
| `regimes=` here vs `regimens=` on `LTMLE`, `StructuralNestedMean` and `CausalStudy` (`ContinuousSurvivalTMLE` takes no regimen keyword; its other shared keywords match) | **X171-F3** |
| `plot()` and diagnostics (`support`, `score_equations`, `nuisance_models`, `influence`, `learners`), `assess()`, `to_dict()` JSON | pass (p08): each runs from the record without a refit |
| `summary()`, `replayability` | pass (p13) |
| `refit()` | pass (inline): `CapabilityError` naming X105 (p08's own call omitted `data`, a probe mistake) |
