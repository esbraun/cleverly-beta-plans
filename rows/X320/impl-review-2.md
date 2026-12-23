**Verdict: merge.** 0 blocker, 0 major, 2 minor, 3 nit.

Reviewed: `5ae2afee` against `origin/main` (`ac229ecbc`), and the remediation `161305e2..5ae2afee`. `INT` is
`src/cleverly/validation/_interpretation.py`. The minors are wrong statements in the remediation that let an unusual fit keep a verdict.
Neither needs a third review if fixed as written.

## Minor

### 1. `step_bound=` can leave the equations unsolved, and the fit still reads `L2`

`INT:691` (`_targeting_settings`). The comment says that `step_bound` is "another path to the same solution" and "changes no equation", and
the remediation table gives the same reason. A small bound runs out of the default 20 iterations first. L1's fit, law S, n = 1,000:

| `step_bound` | `result.converged` | contrast at t = 2 | placebo |
| --- | --- | --- | --- |
| unset | True | -0.127277 | `L2` |
| 0.002, 0.003, 0.01 | True | -0.127277 | `L2`, by its configuration |
| 0.001 | **False** | -0.127407 | `L2`, `passed=True` |
| 0.0001 | **False** | -0.127019 | `L2`, by its configuration |

The move is the size of the one that `alpha=0.9` makes (-0.12695), which the row records. It contradicts "targeting no looser than the
default" on the two study pages. It is minor because only a very small bound does it.
On E4 every bound tried (0.1, 0.01, 0.001) keeps the limit at 1.6045.

**Fix.** Also append `looser targeting` when `step_bound` is set and `result.converged` is false, and correct the comment. Add
`step_bound=1e-3` to `PLACEBO`. This withdraws nothing measured: 20 fresh L1 fits and 10 fresh E4 fits all converged, and so does the fit of
`test_a_tighter_or_steadier_solver_keeps_the_verdict`.

### 2. A declared retention of one is exempt even at a node that censors people

`INT:709` (`_declared_censoring`). The docstring says that "such a node censors no one". The fit does not check that.
L1's law with `censoring_probabilities` of 1.0 at both nodes, where 111 and 66 rows are censored:

| fit | estimate | SE | placebo |
| --- | --- | --- | --- |
| estimated censoring (L1) | -0.1273 | 0.0416 | `L2` |
| declared 1.0 | -0.1263 | 0.0346 | `L2`, `passed=True` |

The fit divides by the declaration (`mechanism.known_censoring_nodes == (1, 2)`), so the SE moves 17%. `161305e2` recorded this fit as
declared, by reading, so the remediation reopened it. It is minor because the declaration contradicts the data.

**Fix.** Exempt a node of ones only where no row at risk is censored there (read `data.uncensored`), and correct the docstring and the
second bullet under the remediation table. Add this fit to `PLACEBO`, with `known mechanism True`.

## Nit

3. `INT:655`. `SequentialIPW(g_bounds=(0.05, 1))` binds nowhere on B2's law and gives the estimate and SE of `"auto"` exactly (1.067404,
   0.096599), but loses the verdict. That is the safe side, and the study page says so. No change is needed.
4. `INT:668`. `with_markov_order(0)` on law S, which has no covariate at node 1, gives the same estimate and SE as L1 and loses the verdict.
   The first review said that the order changes nothing there. The page says that the restriction prints no verdict. No change is needed.
5. `test_a_joint_network_is_another_procedure` reads a stand-in, so no test holds a real `joint_learner=` fit to `L0`. The setting is
   one attribute, set in `LTMLE.__init__` alone, so the risk is small.

## Verified, no finding

| check | how |
| --- | --- |
| Remediation 1 to 7 | Each setting is read as the table says. `g_bounds=(0.3, 1)` moves `SequentialIPW` to 1.336 and is recorded. The same bound withholds the interval on `LTMLE` and `SDR`, and leaves `ParametricGFormula` unchanged to six digits, so recording it for IPW alone is right |
| Raising | `fit_configuration` on every reported estimand of fitted `LTMLE` (survival; competing risks, iterated mean and one-step hazard; node bounds by cause; restricted means), `SDR`, `IPSI`, `SequentialIPW`, `SequentialGComputation`, `ParametricGFormula`, `SurvivalCTMLE`, `SurvivalDRTMLE` and the continuous dose panel: no raise. A saved and reloaded result gives equal configurations on all of them. MSM, repeated outcomes and blips: read in the new tests |
| Missing attributes | `alpha`, `tol`, `max_iter` and `stopping` compared across every class signature. `SDR`, `IPSI` and the baselines have none and record nothing. Every subclass of `LTMLE` declares its own defaults in its signature |
| `StructuralNestedMean` | It refuses censoring, declared mechanisms, `markov_order`, replicates and held treatments, and `positivity_margin` only warns, so its shorter procedure misses nothing |
| Other settings that could borrow | `q_bounds` (no change on `SDR`, or on `SequentialGComputation`, where unset was tried too), `iterate`, `step_size`, `n_bootstrap`, `horizons`, a non-binding `g_bounds` on `LTMLE` and `SDR`: estimate and SE identical. Clusters, and replicate weights with either `replicate_variance`, read `L0`. Frequency weights are refused |
| Harmless variants that keep `L2` | Constant weights, explicit `n_derivative_draws=10`, `max_iter=20` on E4, and E4 on a coarser time grid (the horizon is the node index, not the time) |
| New tests fail without the code | 12 one-line mutations of a scratch copy. 11 turn the matching case of the new module red: declared bounds, derivative draws, joint network, Markov order, eliminated event, `alpha`, `tol` dropped, `tol` compared by inequality, `max_iter`, `stopping`, declared censoring. The twelfth, no exemption for ones, is caught by `test_known_mechanism_weights_longitudinal.py` |
| The 35 borrowed verdicts | All 27 placebos and 8 E-value limits rerun against `origin/main`'s library: every one reads `L2` there |
| Independent expectations | `_design` reads the study's estimator, columns and regimens; `E4_DESIGN` is literal; both are pinned by a fresh study fit. No expectation is read from a row |
| `check_scope_containment` | Every row with a numeric node count joins the seven axes, except the band study, and `test_only_the_band_rows_escape_the_design_axes` pins the exemption. E4 has no power cell, so its own equality check with both mutations is needed and is there |
| Nearest-row order | The new first key counts method, outcome and treatment. Ties keep registry order, and a missing configuration has a constant key. Explanation only: eligibility is decided before it |
| Path readings | They share `_longitudinal_axes`, drop targeting and repeats, and never see `isotonic`, bounds or solver settings. A Markov order, which changes the initial hazards, is recorded |
| Docs and `pr-body.md` | The counts (35 fits, 13 rows, four `LTMLE` path rows, five axes) and settings lists match the code, apart from finding 1. `CHECKS` in the body is still a placeholder |
| Shared tests | Each listed edit is needed. No threshold or floor moved |

## Remediation

| # | decision |
| --- | --- |
| 1 | Fixed as written, with a `PLACEBO` case |
| 2 | Fixed as written: the exemption now asks that the node censors no row at risk, with a `PLACEBO` case |
| 3 to 5 | No change, as the review says |
