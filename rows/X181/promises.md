# X181 promises (C1)

Pinned cleverly-tmle `4e57880a`. One line per promise, with the check that tests it and its
verdict. Sources: `docs/user-guide/plots.md`, `docs/api/plotting.md` (including "Large data" and
"Fits over time and with external data"), the `cleverly.plotting` module docstring, the
docstrings of `overlap`, `targeting`, `weights`, `balance`, `calibration`, `learners`,
`repeats`, `bootstrap` and `influence`, the `plot()` docstrings of the result classes in the
symbol map, the plots tutorial `docs/examples/plots.ipynb`, and plan T13 and C7. The plot-result
matrix (`tests/unit/test_plotting_result_matrix.py`, about 100 result families) pins which plot
draws or refuses each family; X181 reuses its fits for every sweep below.

## Every plot (T13, C7)

| # | promise | source | check | verdict |
| --- | --- | --- | --- | --- |
| A1 | draws numbers the result holds; no refit | module docstring, plots.md | p01: learner `fit` calls counted while each plot draws, every family | pass (0 fits on every cell) |
| A2 | returns a `Figure`, no `plt.show()` | api/plotting.md | p01 | pass |
| A3 | a refusal is a documented error type, never a crash | matrix docstring | p01 (matrix cells), p02 (edge inputs) | pass |
| A4 | no stray open figures; rcParams and NumPy's RNG untouched | plan T13, C7 | p01: figure delta (draw 1, refusal 0), rcParams, global RNG | pass; the returned figure stays registered with pyplot by design, undocumented: X180-F3. A plot that raises inside the shared `_core.labelled` wrapper after drawing leaves its figure: X180-F2 |
| A5 | the same figure from the same fit by any path | plan C2 path agreement | p05: save/load, refit with the same seed, `keep_learners=True`, `n_jobs=2`, every X181 plot plus `result.plot()`, fingerprint of every drawn number and text | pass (identical) |
| A6 | experimental results are named in `notes(fig)`, not on the figure | api/plotting.md, every docstring's Notes | p07 | pass for the estimate plots; the five nuisance plots' docstrings promise more than they draw: X181-F2 |
| A7 | the shared formatting keywords (`title`, `subtitle`, `xlabel`, `ylabel`, `legend`, `figsize`, `ax`) | api/plotting.md | matrix and `test_plotting_core.py` (`labelled`) | pass (tests); X180 audits `_core.labelled` |
| A8 | finishes in 30 s and 1 GB from a fitted result at the reference size | plan section 4 | p03 at n = 100k, p = 100 (L0 fits) | pass; balance at p = 300 above both, inside X143's scope: `rows/X143/audit-evidence-X181.md` |

## Per plot

| # | promise | source | check | verdict |
| --- | --- | --- | --- | --- |
| O1 | overlap: out-of-fold probabilities before the limits, bars weighted, shares of all units, limits drawn with the share beyond | overlap docstring | p02 (string, boolean, 3% treated, weighted, ATT), `test_plotting_core.py` overlap tests | pass |
| O2 | overlap over time, survival, SNMM, adaptive, continuous-time variants draw or refuse as listed | api/plotting.md "Fits over time" | matrix sweep p01 | pass |
| B1 | balance: rows sorted by the difference before weighting; flagged rows always drawn; `page` reaches every covariate | balance docstring, "Large data" | code read (`_shown_covariates`, `_paged_covariates`), p02 table against figure | pass |
| B2 | balance draws the table's null bands; constant and duplicated covariates handled | balance docstring | p02 (dropped by the data layer before the fit, so not drawn) | pass |
| B3 | balance height at p = 300 | scope extra focus | p03 `balance_flagged` | evidence to X143 (documented behaviour; height grows with flagged rows) |
| W1 | weights: boxes, largest weight, limit line, effective n against followed | weights docstring | matrix, p03 long block | pass |
| C1 | calibration: probability models, curve calibration, censored PIT | calibration docstring | matrix, p05 | pass |
| L1 | learners: Super Learner risks and weights, C-TMLE path, continuous-time selections | learners docstring | matrix, p03 `sl`, p05 | pass |
| R1 | repeats: one point per repeat; the line is the reported estimate, the median (mean for a learned rule) of the repeats | repeats docstring and its key | p04 on every family with repeats, exact | pass |
| BS1 | bootstrap: the fit's own limits and names; a bare result its percentile limits | bootstrap docstring | matrix, p05 | pass |
| I1 | influence: centred squared influence shares; clusters summed; `max_points` thins only | influence docstring, "Large data" | `test_plotting_diagnostics.py` v19 tests; p03 (100k rows, 0.02 s) | pass |
| I2 | influence notes say when the reported variance is not the curve's | influence docstring | p06 against every family's reported variance | X181-F1 |
| T1 | targeting: pointwise intervals and a band at the grid points only; gain view interval is the gap's; difference view no band; unsorted grid refused | targeting docstring and module docstring | p09 (TOC, gain, difference, with and without `compare=`); `targeting_curves.py` refuses an unsorted grid | pass |
| P1 | `result.plot()` on each class in the symbol map calls the documented plot | api/plotting.md | p01 (`result.plot`) | pass |
