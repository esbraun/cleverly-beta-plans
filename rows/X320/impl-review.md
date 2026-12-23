**Verdict: merge after fixes.** 0 blocker, 3 major, 4 minor, 1 nit.

Reviewed: `161305e2` against `origin/main` (`ac229ecbc`), plan rev 4. `INT` is `src/cleverly/validation/_interpretation.py`.
The three majors are one pattern: a setting that changes the refits and that no axis records. Each was reproduced with a fit; the
borrowed verdict exists on main too, so this is a gap in the row's acceptance and not a regression.

## Verified, no finding

| check | how |
| --- | --- |
| 1. Plan conformance | Sections 3.1 to 3.12, 4 and 7 read against the diff. Every item is built and nothing outside the plan changed. Both departures are right: features always hold the intercept (`blip_features={1: [], 2: []}` reads `intercept blips`), and the repeated LJ1 configuration is the object `refute` resolves |
| 3. Tests | The six changed or new test modules: 375 passed. Four mutations on a scratch copy each turn the matching tests red: weights not recorded, horizon set to the last node, nearest-row key dropped, L1 widened to `hazard` |
| 5. Project rules | ruff check and format, and mypy on the two source files, pass. `tests.docs_impact` passes. `nox -s docs` was not run |
| 7. Shared tests and lists | Each edit is needed. No threshold or floor moved |
| 8. Docs impact | The three waivers are true. The longitudinal tutorials' stored placebos all read `descriptive`, as the PR body says, and no stored output prints an edited row's scope |
| 9b. Verdicts lost wrongly | None found. The seven cells and E4 keep `L2`; so do constant weights, another static pair, explicit empty blip features, `n_bootstrap=`, `restricted_horizons=`, `horizons=` and a non-binding `g_bounds` |
| 9c. Raising | No raise on restricted means, competing causes, eliminated causes, separable plans, a learned regimen, MSM and blip coefficients, repeated outcomes, or a saved and reloaded result (equal configuration) |
| 9d. Expected values | Read from the study's estimator and columns, or literals pinned by a fresh fit. Never from the row |
| 9e. Nearest row | Old and new order compared over a grid of point, longitudinal and continuous-time configurations. Changes move to a row of the same method, outcome or treatment, except the case in finding 8 |
| 9a, closed routes | `ratio_trim` and binding `g_bounds` on `LTMLE` and `SDR` lose the inference status; `hazard_pooling="pooled"` on L1's design and `variance="policy_weighted"` are refused; `g_bounds` does not move `IPSI` or `SequentialGComputation` |

`SurvivalCTMLE` and `SurvivalDRTMLE` record their own method name, which no edited row lists. That was read, not fitted: the fits
did not finish in the time available.

## Major

### 1. A declared truncation bound on `SequentialIPW` still reads B2's verdict

`INT:635` (`_longitudinal_procedure`). On law E (n = 1,000) with B2's settings plus `g_bounds=`:

| `g_bounds` | estimate | placebo | negative control |
| --- | --- | --- | --- |
| `"auto"` (B2; resolves to 0.01) | 1.067 | `L2`, passed | `L2`, passed |
| `(0.1, 1)` | 1.074 | `L2`, passed | `L2`, passed |
| `(0.2, 1)` | 1.173 | `L2`, passed | `L2`, passed |
| `(0.3, 1)` | 1.336 | `L2`, passed | not run |

The class docstring says that "the truncation status of LTMLE and SDR does not apply here" and that a binding bound "changes the
estimator". So the inference axis, which closes this on `LTMLE` and `SDR`, does not close it here. The plan reviews checked the bound on
L1 only.

**Fix.** For `SequentialIPW`, append `declared bounds` when `config.g_bounds_spec != "auto"`. Add the case to `PLACEBO`.

### 2. A fit that eliminates a competing event reads L1's verdict

`INT:656` (`_longitudinal_configuration`). `LTMLE(..., competing_learner=GLM()).fit(frame, eliminate=["death"], ...)` on
`make_longitudinal_competing(2000)`, two decisions, five folds: `ate_regimen[always vs never @ t=2]` prints `L2`, `passed=True`.
The outcome kind becomes `survival`, so every axis equals L1's. The fit has an extra estimated mechanism, for the eliminated event, and
a different estimand (the risk with that event prevented). L1 ran neither. The E-value and the path readings refuse these fits already.

**Fix.** Append `eliminated event` when `result.data.eliminated` is not empty. Add the case to `PLACEBO`.

### 3. `alpha=`, the bound on the predictions, is not recorded, so a different estimator reads E4 and L1

`INT:656`. `LTMLE(alpha=)` clips each predicted probability or hazard into `[1 - alpha, alpha]`; the studies ran the default 0.9995.

| fit | default | `alpha=0.6` |
| --- | --- | --- |
| E4, numerator risk at t = 5 | 0.427 | 0.922 |
| E4, E-value limit | 1.604, `L2` | 1.0, `L2` |
| L1, contrast at t = 2 | -0.127 | -0.053, placebo `L2`, passed |

At `alpha=0.9` the E4 limit is 1.608 and L1's contrast is -0.12695, both still `L2`. The value 0.6 is extreme, but the effect is that of
`node_bounds=`, which the row already treats as a setting. The plan's section 1 excuses `iterate`, `max_iter` and `alpha_sig`, not
`alpha`. `validation-methods.md:3496` says that the row "covers only the algorithm that its cell ran", which this contradicts.

**Fix.** Append `prediction bounds` when `estimator.alpha` differs from the default. The initial hazards do not move (LF1 at
`alpha=0.9`), so keep it out of the path readings, as with `isotonic`. Add a case to `PLACEBO` and to `EVALUE`.

## Minor

### 4. A Markov restriction is not recorded

`INT:690`. With a time-varying covariate at node 1, `data.with_markov_order(0)` drops it from node 2's models. On law S with `W2` declared
at node 1 (n = 2,000), L1's fit moves from -0.1734 to -0.1658 and still reads `L2`. It is a restriction of the statistical model that no cell ran.
With no covariate at node 1, as in the study, the order changes nothing at two nodes.
**Fix.** Append `markov order <k>` when `data.markov_order is not None`, or state the limit on the study page.

### 5. `tol`, `step_bound` and `stopping` are neither recorded nor excused

On E4's fit, `tol=0.1` moves the limit from 1.6045 to 1.5828, and `step_bound=0.001, max_iter=1` moves it to 1.5862. Both read `L2`. The plan
excuses `max_iter` because the estimating equations stay the same, but a loose tolerance stops before they are solved.
**Fix.** Read `L0` when the targeting did not solve its equations, or name these settings in the plan's exclusion with that condition.

### 6. A joint network reads L1's verdict

`LTMLE(joint_learner=TDTransformer())`, with `joint_initial="network"` and with `"stack"`, reads `L2` on L1's design. One network fits every sequential
mean, so the backward regressions that L1 ran are gone. The learner is not an axis by the X129 decision, which may cover this.
**Fix.** Decide it: record `joint network`, or say in the `procedure` docstring that a joint learner counts as a learner.

### 7. Three sentences promise more than the axes check

- `docs/user-guide/refutation.md:625`: `summary(detail="full")` "names every way your fit differs". It names no unrecorded setting.
- `docs/technical-reference/validation-methods.md:5413`: the row names "the settings of the method that change its refits".
- `method-evidence/refuter-calibration-longitudinal.md:200`: the list of settings omits those of findings 1 to 5.

`check_scope_containment` cannot catch this: it compares recorded axes, so it is silent on a setting that no axis holds.
**Fix.** After findings 1 to 3, list the recorded settings in the `procedure` docstring and on the study page, and write "every recorded difference" in the user guide.

## Nit

### 8. The nearest row for a point method can be a longitudinal one

`INT:3287`. The three design axes weigh the same, so a greedy `CTMLE` fit of a survival-type configuration is compared with L1 (11 differences)
and not with T1 (5). The grid held such configurations; no shipped call was found that makes one. No change is needed.

## Pattern search (check 6)

Every constructor option of `LTMLE`, `SDR`, `IPSI`, `SequentialIPW`, `SequentialGComputation`, `ParametricGFormula` and
`StructuralNestedMean`, and every data declaration, was listed and compared with the axes. The likely ones were fitted. Further instances are only those above, plus
`covariate_types` and `n_derivative_draws` on `ParametricGFormula`. The first chooses a covariate's model family, so it belongs with the learners. The
second changes only the derivatives behind the standard error. The LJ1 row shares findings 2 to 5 through the same builder and belongs to X322.

## Remediation, `5ae2afee`

| # | decision |
| --- | --- |
| 1 | Fixed: `declared bounds` on `SequentialIPW`, with a `PLACEBO` case |
| 2 | Fixed: `eliminated event`, with a `PLACEBO` case |
| 3 | Fixed: `prediction bounds`, off the path readings, with a `PLACEBO` and an `EVALUE` case |
| 4 | Fixed: `markov order <k>`, with a `PLACEBO` case |
| 5 | Fixed: `looser targeting` when `tol` is above the default, `max_iter` below it, or `stopping` is not `"relative"`. `step_bound` counts only where the fit did not converge (second review, minor 1), and `iterate` records nothing; a test holds a tighter solver to `L2` |
| 6 | Fixed: `joint network`. One network replaces the backward regressions, so it is an algorithm and not a learner choice. Tested on a stand-in, because it needs `torch` |
| 7 | Fixed: the `procedure` docstring and the study page list the settings, and the two sentences now promise recorded differences only |
| 8 | No change, as the review says |
| pattern search | `n_derivative_draws` of `ParametricGFormula` is recorded when declared away from its default, because the `z` reads the SE. `covariate_types` stays with the learners |

The nine new cases each read `L2` on `main`'s library.

Two defects that the large targeted run found, and this review did not:

- A `mechanism_law="sample"` declaration beside weights read `known_mechanism=True`, though the fit estimates that factor. The axis now
  counts a censoring declaration only where the fit divides by it, and a retention of one declares nothing at a node that
  censors no row at risk (second review, minor 2).
- The summary text printed the targeting scheme of point rows, whose value `pooled` is a banned word. Only longitudinal rows print it.
