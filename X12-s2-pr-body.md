## What this changes

This PR follows #269. It fixes a test-design defect in the `crossfit_overfitting` pair of the
`longitudinal-mtp` study, and it runs the study again under a fresh declaration. The red-cell rule
in `docs/development/method-benchmarking.md` requires a fix for this kind of defect.

### The defect

In run 2 the pair was red, for two reasons:

- The in-sample control's SE ratio, 0.741, had a 99% interval that reached its 0.75 ceiling.
- The paired coverage gain, 0.116 to 0.136, missed its 0.15 floor at its point estimate.

So no budget could pass the pair. A single fully grown tree returns one training outcome at a
shifted dose. The in-sample influence curve therefore keeps the outcome noise, and the control
cannot reach its margins.

### The design screen

Each design below fitted both arms on fresh draws. `screen.jsonl` in
`tests/diagnostics/longitudinal_mtp_overfit_design/` records every screen run. `checks.jsonl`
records the hazard, ten-fold and `max_features` checks.

| design | control SE ratio | coverage gain | result |
| --- | ---: | ---: | --- |
| one tree, with 1, 5 or 10 noise columns | 0.737 to 0.750 | 0.12 to 0.14 | the control stays at its ceiling |
| one tree at n = 500 or n = 250 | 0.755, 0.806 | 0.118, 0.088 | worse |
| 1-NN outcome learners | 0.72 to 1.11 | 0.09 to 0.98 | without noise columns the gain stays below 0.10. With noise columns the control fails on bias, and its SE ratio rises above 0.75 |
| one tree that also learns the dose hazard | 0.0206 to 0.0211 SE, unchanged | not usable | the cross-fitted standard errors are 1e17 or more, or missing |
| one tree, with the policy step raised from 0.5 to 1.0 | 0.478 | 0.34 | rejected: it changes the estimand |
| an interpolating extra-trees ensemble, in both arms | 0.669 | 0.358 | chosen |

The ensemble uses 50 trees, no bootstrap and leaves of one row
(`longitudinal_mtp_common.OVERFIT_ENSEMBLE`). Every in-sample residual is zero, and the plug-in at
a shifted dose is smooth.

The declaration keeps everything else fixed: the law, the oracle dose hazard, the noise column,
the five folds, the 10,000 replications at n = 1,000, the seeds and the margins (0.85, 0.75, 0.15
and 1.2).

A committed probe fitted 400 fresh draws before the run. The control read 0.681, the gain read
0.335, and every standard error was finite (`tests/unit/test_longitudinal_mtp_design.py`).

The cross-fitted arm read 1.204 in the probe, near the top of its 0.8 to 1.2 band. Its pass
probability at 10,000 replications was about 0.23, or about 0.4 with the screen's draws. More
replications cannot raise it, because the SE ratio is structurally conservative. The declaration
routed a red there to `reporting`. The run read 1.166, inside the band.

### Run 3

| gate | result |
| --- | --- |
| truth | 44 of 44 pass |
| paired | 22 of 22 pass |
| properties | 39 of 40 pass |
| overfitting pair | passes. The control reads 0.675 (99% interval to 0.688), the cross-fitted arm reads 1.166 (to 1.188), and the gain is 0.316 to 0.341 |
| other artifacts | every artifact outside the pair reproduces run 2 byte for byte |

The one red cell is `interval_calibration/categorical_mtp__correctly_specified`. It fails on its
efficiency ratios: 1.120 and 1.098, against a band of 0.9 to 1.1. Its coverage, 0.9435, and its SE
ratio, 0.980, pass. Run 2 read the same values.

A new diagnostic, `tests/diagnostics/longitudinal_mtp_categorical_efficiency/`, refitted the cell
on 300 fresh draws at each size.

| fit | reported efficiency ratio, n = 2,000 | the same, n = 8,000 |
| --- | ---: | ---: |
| in sample, as declared | 1.103 | 1.023 |
| five folds | 1.389 | 1.048 |

A wrong bound or an inefficient influence curve would keep its excess as n grows. Here the
reported ratio's excess falls about four times when n grows four times. A review probe, now
committed as `large_n.py`, reads 1.019 at n = 8,000, 1.005 at n = 32,000 and 1.003 at
n = 128,000. The empirical ratio is too noisy at 300 draws to show this alone. Both outcome
regressions of the cell are misspecified, but the saturated mechanism makes the fit the NPMLE
whatever the outcome learner, so the estimates are those of an efficient estimator. That is the cost of estimating sparse saturated
cell probabilities. So the cell stays under `reporting` with its declared owner,
`mtp-longitudinal-limits`. No band changed.

### Also in this PR

- **Owner.** `mtp-longitudinal-limits` now holds only the categorical cell. The roadmap row, the
  study page, the validation grid and `tests/unit/test_longitudinal_mtp_reading.py` say so.
- **Control bias.** Part of the in-sample control's coverage loss is its plug-in bias, 0.89
  empirical SD. The SE-ratio clause measures the understated standard error directly.
- **Provenance.** The new manifest records LF hashes and every module it imports. So the S2 runner
  line-ending row and the three completion rows leave `tests/canonical/provenance-revisions.md`.

Regenerate with `python -m tests.canonical.longitudinal_mtp.regenerate`. Each sample size caps its
own workers by free memory.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes. The full suite did not run because other studies
  had the machine. The study, evidence, ledger, provenance and prose tests pass at `-n 2`
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
