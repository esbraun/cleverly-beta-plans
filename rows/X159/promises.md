# X159 promise inventory (C1)

Pinned cleverly-tmle `main` 4e57880a. Sources: the user guide
[conditional effects](https://github.com/esbraun/cleverly-tmle/blob/4e57880a/docs/user-guide/conditional-effects.md),
the technical reference
[conditional effects](https://github.com/esbraun/cleverly-tmle/blob/4e57880a/docs/technical-reference/conditional-effects.md)
(sections "Estimands" to "Bootstrap", "Refusals", "Status and evidence"; "External scores" and
"Targeting curves" belong to X160, "The DR-TMLE projection" and the per-arm C-TMLE points to X153,
"Assessing a curve" to X178 and X181), the method-evidence pages `ep-cate`, `ep-crr`,
`conditional-projection`, `projection-evidence`, the docstrings of the 29 symbols and 5 modules
of the `## X159` section of the symbol map, the support rows `T49`, `T50` and `EP_MEASURED`, and
the tutorials `conditional-effects` and `subgroup-effects`.

Probe ids are files in [probes/](probes/); "test" names an existing cleverly-tmle test that already
pins the promise and was not re-derived.

## Targets and estimators (T5, C2)

| id | promise | source | check |
| --- | --- | --- | --- |
| P1 | `model=` declared: the target is the best linear projection of the CATE on the basis; with `Constant()` it is the ATE | TR "Estimands" | p03: Constant projection is within the targeting stopping rule of the ATE (3e-7 well specified, 6e-5 misspecified; exact on the oracle in `test_effect_modification_exact.py`); p01 Linear recovers (1, 0.5) |
| P2 | log-CRR projection with `Constant()` is the marginal log risk ratio | TR | test `test_effect_modification_exact.py` (constant basis against the log RR) |
| P3 | swapping `treatment=`/`reference=` negates every coefficient | TR (contrast definition) | p03: TMLE and EP sums exactly 0, SEs equal |
| P4 | EP debiasing solves its score equations; `diagnostics.score_equations()` reports before/after | TR "The EP learner" step 2 | p03: after 1e-18 |
| P5 | EP with `model=` estimates the same projection as `method="tmle"` | UG; TR claims table | p03: Constant EP = ATE (exact); ep-cate `ep_fixed` diagnostic |
| P6 | EP curve has no interval; `predict(interval=True)` refuses (`inference_gap`) | UG, TR | p01 |
| P7 | the difference-scale EP curve with `model=None` is clipped to $[-(b-a), b-a]$ and records `clipped_share` | TR | p06 (constant outcome case refused earlier); coverage notes |
| P8 | the heterogeneity test is a Wald chi-square on the non-intercept terms; Hotelling F below 40 clusters; refuses with no intercept or no non-constant term | UG, TR | p02 smoke (level, below); p06 refusals |
| P9 | the heterogeneity test's level holds under no heterogeneity | plan T5 | p02: R = 200, n = 2,000, rejection 0.070, 0.015, 0.040, 0.065 at q = 1, 2, 10, 30 (bound 0.096); binary q = 2: 0.070 |
| P10 | the simultaneous band is the multiplier max-t band over a declared grid, labelled simultaneous; pointwise intervals labelled pointwise | TR "Curve, band" | p08: critical value against the Gaussian max-t quantile from the fit's covariance; p09; summary note |
| P11 | the band is wider than the pointwise intervals | UG "Read the result" | p09: X159-F2 (not with correlated grid points) |
| P12 | the band carries its own label, supported only on T49, T50, T49.clustered, T49.repeats with Rademacher 1,000 | TR | p08 (continuous outcome reads experimental "differing on outcome") |

## Bases (C2 exact, C3)

| id | promise | source | check |
| --- | --- | --- | --- |
| P13 | `Cosine` column j is $\sqrt2\cos(j\pi(v-l)/(h-l))$ on the declared domain | docstring | p05 exact |
| P14 | `BSpline` equally spaced knots, sum to one; first dropped under an intercept, full rank | docstring | p05 exact against scipy |
| P15 | `Indicators` first level is the reference | UG | p05 |
| P16 | `Tensor`, `interactions(order=2)` products | docstrings | p05 (Tensor columns match their names; term order differs from the docstring's example, nit) |
| P17 | domain and levels declared, never read from rows; `outside="clip"`; refusal of an undeclared level or out-of-domain value | UG, TR "Refusals" | p05, p06 |
| P18 | `UserBasis` needs `basis_kind="known"`; checks shape and finiteness | UG | p05 |
| P19 | `Sieve(basis, size="cv")` refused as a model; EP `size` int, schedule, cv; a size above the basis refused | UG, TR | p06 |

## Labels (C5)

| id | promise | source | check |
| --- | --- | --- | --- |
| P20 | an EP fit reads supported only in a composition a registered study measured | TR "The EP learner" | p04: X159-F1 (outcome type ignored); p13: X159-F3 (any declared schedule read supported) |
| P21 | EP fixed size with `model=None` reads experimental; a declared schedule reads supported | UG | p03, p13: X159-F3 (`size=lambda n: 5` read supported, `size=5` experimental, for one computation); after #1040 only the measured schedule reads supported |
| P22 | projection labels key outcome type, by-arm, compositions | TR "Status and evidence" | p01, p03 (continuous reads experimental "differs in the outcome type") |

## Refusals (C4)

The reference's refusal table rows for X159's surface, each checked for refusing before any learner
by count (p06): modifier outside the adjustment set, a domain not declared, `Sieve` cv as a model,
log ratio with `q_bounds` not from 0, EP with strata (api_redirection), EP on another estimand,
EP with `n_bootstrap`, `cross_fit=False`, `repeats`, fluctuation settings, heterogeneity test
with no intercept, collinear basis (DataError), a declared level absent from the rows.

## Scale (C6)

Routes in [probes/routes.py](probes/routes.py): projection with `Linear` on 5 and 70 modifiers,
additive cosines on 10 modifiers, a tensor of two cosines; EP at the ep-cate schedule on 5 and 70
modifiers and at the default (cross-validated) size; each with the curve, band and heterogeneity
test in the report stage. Cells and readings in [coverage.md](coverage.md).

## Tutorials

`conditional-effects` and `subgroup-effects` run in the fast tier's tutorial semantics; the EP
curve of `conditional-effects` is relabelled by X159-F1's fix (cleverly-tmle #1027).
