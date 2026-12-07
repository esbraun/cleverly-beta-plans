# X181 coverage

Pinned cleverly-tmle `4e57880a`. A verdict for every checklist item (plan sections 2 and 3,
T13) over the X181 symbols: `overlap`, `targeting`, `weights`, `balance`, `calibration`,
`learners`, `repeats`, `bootstrap`, `influence`, `PALETTE`, and `plot()` on `BlipProjectionResult`,
`BootstrapResult`, `ContinuousLongitudinalResult`, `ContinuousSurvivalResult`,
`EffectCurveResult`, `LongitudinalResult`, `SimulatedConfoundingResult`, `StudyResult` and
`TMLEResult`, and modules `plotting/_balance_time.py`, `_continuous.py`, `_diagnostics.py`,
`_diagnostics_time.py`, `_overlap.py`, `_overlap_time.py`, `_riesz.py`, `_targeting.py`,
`_weights.py`. Promises and checks: [promises.md](promises.md). "Matrix" is the plot-result
matrix's fit of each result family (about 100), reused by the probes.

| item | verdict | evidence |
| --- | --- | --- |
| C1 promise inventory | done | promises.md; tutorial `docs/examples/plots.ipynb` read cell by cell (its figures rely on pyplot registration, see X180-F3) |
| C2 known truth / exact identities | pass for what a plot can be checked against: drawn numbers against the fit's own (repeats points and reference line exact on every family with repeats, p04; balance table against figure, p02) | plots compute no estimate; the estimates' correctness belongs to their estimator rows |
| C2 path agreement | pass | p05: save/load, same seed, `keep_learners`, `n_jobs=2` give identical figures for every X181 plot and `result.plot()` |
| C2 nonzero witness | pass: the influence check (p06) has families where the note must appear (repeats, CV evaluation, jackknife, supplement) and fires there; its mismatches are X181-F1 | p06 |
| C2 Monte Carlo smoke | not applicable: plots draw a fitted result and estimate nothing | |
| C3 input edge cases | pass: influence on a constant, all-zero, two-unit, one-cluster, two-cluster, singleton-cluster and one-dominant-row curve draws or refuses with a named message (p13); string, boolean and integer arm labels; 3% treated; weights; ATT; categorical, boolean, dotted, constant and duplicated covariates (the last two dropped by the data layer); invalid keyword values refuse with named errors except `bootstrap(level=)`: X181-F3 | p02, p10 |
| C4 errors and refusals | pass: every matrix cell draws or refuses with a documented type (p01, the matrix test); no plot raised a warning on any matrix family (p01 records warnings per cell; `balance(result)` recomputing its table included); the fuzzer's `plot()` column is `result.plot()` only, read through p01 | p01, p10; X181-F3 |
| C5 support-label honesty | pass for the estimate plots (`repeats`, `bootstrap`, `influence`, `result.plot()` say experimental on every experimental family); the nuisance plots draw no estimate and their docstrings over-promise: X181-F2. Influence's variance caveat: X181-F1 | p07, p06 |
| C6 scale | pass for every plot at 100k x 100 except `balance` on a fit over time: X181-F4 (major, to X143). Point balance at p = 300 above thresholds, in X143's scope: evidence | `rows/X143/audit-evidence-X181.md`, p03, p11, p12 |
| C7 API consistency and global state | pass: shared keywords through `_core.labelled`; no rcParams, RNG or figure leaks beyond the returned figure (p01). Returned figure stays registered with pyplot: X180-F3. A raise inside `labelled` after drawing leaves the figure: X180-F2 | p01, p08 |
| T13 draws without a silent refit | pass (0 learner fits during any plot on any family) | p01 |
| T13 pointwise against simultaneous labels | pass: targeting TOC band labelled and noted "jointly at the grid points only", gain interval named as the gap's, difference view "pointwise only" | p09, `_targeting.py` |
| T13 sorted x values | pass: targeting grid refused unless strictly increasing (`targeting_curves.py:1161`); balance rows sorted by the difference before weighting (`_weights.py:675`); weights and overlap over time by node order (matrix) | p09, code read |
| T13 NaN and refused cells | pass: withheld intervals draw hollow points with the reason (targeting), refuse with the reason (influence), or draw no span (repeats) | p06 refusals, matrix |
| T13 palette contrast | pass (`test_plotting_core.py` palette and style checks; `PALETTE` the validated constant) | tests |
| T13 returns a figure, no show, no stray figures | pass, with X180-F3 and X180-F2 | p01, p08 |
| T13 time at the reference size | X181-F4 | p03 |
| `PALETTE` | pass | `test_palette_is_the_validated_constant_in_order` |

## Not run

- Continuous-time survival and longitudinal, effect-curve, blip-projection, simulated-confounding
  and Riesz plots at n = 100k: not measured (the fits are X170's, X171's, X159's, X165's, X175's
  and X155's scale cells). p01 shows no refit on any of them and every one under 5 s at the
  matrix's sizes; their cost at 100k is unmeasured.
- C6 cells are single in-process runs, not the harness's warm medians; F4's margins (5x the time
  line, 3x the memory line, confirmed by the findings review's rerun) do not depend on that.
- Extreme user weights: p02 ran weights from 0.2 to 5; zero and extreme weights are refused or
  handled by the data layer (X151's W3, W5), before any plot.
- R1 (CatBoost) cells: not needed. A plot's cost does not depend on the learner except through
  `learners`, which reads stored risks (p03 `sl`, 5.4 s including the report's first build).

## Findings review

2026-12-07, fresh reviewer on the review model: all four findings confirmed, severities kept, no
duplicates (X180-F2 and X180-F3 cover the open-figure observations; X148-F7 and X149-F2 are
different surfaces). Its coverage gaps (influence edge curves, warning counts, unmeasured
families at scale, single-run C6 cells) are closed or stated above. No blocker or major gap.
