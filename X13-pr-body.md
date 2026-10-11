Point-treatment survival, time-to-event input, and a hazard-zero reading for event-free nodes (X13)

## What this changes

`LTMLE` now fits one baseline treatment held over every survival node. `treatment="A"` on the
wide layout and the new `TimeToEvent` design both declare it. `TimeToEvent` and
`LongitudinalData.from_time_to_event` read one follow-up time and one event code for each unit
onto a declared grid. Read `docs/technical-reference/longitudinal-tmle.md` first, at
"One baseline treatment held over the nodes" and "Time-to-event input".

| change | where |
| --- | --- |
| held design: identity nodes after node 1, factor one, no learner there; a plan at node 1 is an arm, a known rule, a known stochastic policy (F1) or a modified treatment policy (X12); a plan that changes the treatment after baseline is refused before any learner (R9) | `longitudinal/data.py`, `longitudinal/regimen.py`, `longitudinal/sequential.py` |
| time-to-event converter: event at the node $k$ with $g_{k-1} < T \le g_k$, censoring observed through its grid node, event before censoring at one grid time, a censoring between grid times refused (R11), and the inverse `to_time_to_event()` | `longitudinal/data.py`, `study.py` |
| `continuous_treatment=True` on `TimeToEvent` and `from_time_to_event`, for a continuous baseline dose | `longitudinal/data.py`, `study.py` |
| grid horizons and grid RMST: `horizons=` and the `tau` of `rmst` take grid times, and `curve()` and `to_frame()` report a `time` column | `longitudinal/estimator.py` |
| a censoring node with no censored unit has the factor one and fits no learner. Before this, a standard classifier raised on the constant target | `longitudinal/sequential.py`, `estimators/_nuisance.py` |
| a node regression whose fitted rows all hold 0, or all hold 1, is that value. A grid node with no event among an arm's followers reports risk zero, as `survtmle` does, where the fit used to refuse. `msm=` refuses such a cell | `longitudinal/sequential.py`, `longitudinal/msm.py` |
| the nuisance report records `LONGITUDINAL_NO_CENSORING`, `LONGITUDINAL_NO_CENSORING_IN_FOLD`, `LONGITUDINAL_HELD_DECISION` and `LONGITUDINAL_CONSTANT_TARGET` | `validation/longitudinal.py`, `assessment.py` |
| the test learner `QuasiBinomialGLM` keeps a separated fit with a warning when its deviance has settled, as R's `glm` does. A fit whose deviance has not settled still raises | `tests/studies/fractional_glm.py` |

The acceptance of the roadmap row changes in three places. `survtmle` `method = "mean"` replaces
`tmle3` as the comparator of the ordinary study, and `tmle3` moves to X14(b). "Outside the grid"
reads as R1 (a time at or below zero) and R11 (a censoring between grid times). `lmtp` pairs the
held policy through K copied treatment columns, because `lmtp` with `trt` of length one applies a
policy once at every node, which is a different estimand.

## Evidence

Three registered studies, all at 1,600 replications of n = 2,000, under `reporting`.

| study | truth tests | paired tests | property cells | red cell |
| --- | --- | --- | --- | --- |
| `point-treatment-survival`, against R `survtmle` 1.1.1 | 42/42 | 21/21 | 34/35 | `interval_calibration/weighted_t5__correctly_specified` |
| `point-treatment-survival-crossfit`, no comparator | 17/17 | none claimed | 11/12 | `interval_calibration/three_arm_t3__correctly_specified` |
| `point-treatment-survival-policies`, against R `lmtp` 1.5.4 at `f04a2b4` | 36/36 | 18/18 | 6/6 | none |

Each red cell was diagnosed, and the diagnosis found no defect. Both are owned by
`X13-finite-sample`, with an owner row in `docs/roadmap.md`.

- The weighted cell's SE-ratio interval is 0.981 to 1.076 against the upper bound 1.07, with a
  point of 1.027. Its reported standard error equals the weighted efficiency bound (ratio
  1.0007), and the interval of its empirical efficiency ratio contains one.
- The cross-fitted three-arm cell's empirical efficiency interval is 1.010 to 1.108 against 1.10.
  Its SE ratio is 1.008. A probe on fresh draws measured the reported standard error over the
  bound: 1.0003 in sample and 1.082 at five folds at n = 2,000, and 1.0085 at five folds at
  n = 8,000. The excess is the finite-sample cost of cross-fitting saturated cell means.

The first run of `point-treatment-survival` stopped on a separated `QuasiBinomialGLM` fit in four
`competing` replications and published nothing. The learner fix keeps every converging fit's
iterates: `tests/unit/test_fractional_glm.py` compares it with the old loop bit for bit. A replay
of five replications of the 25 registered studies that use the learner, with the new warning as an
error, took the new branch nowhere. The study then re-ran under a fresh declaration.

No other registered study moves. `sequential.constant_target` reads 0 and 1 only, which the old
code refused or never reached. An instrumented replay of 16 longitudinal studies (primary rows)
and six property studies found the reading never fires, and the rows match to the documented
cross-platform noise of 1.8e-15. A witness test pins that an intercept-only node still fits its
learner bit for bit.

Regenerate with:

- `python -m tests.canonical.point_survival.regenerate`
- `python -m tests.canonical.point_survival_crossfit.regenerate`
- `python -m tests.canonical.point_survival_policies.regenerate`

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
