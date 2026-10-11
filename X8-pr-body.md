## What this changes

This change delivers roadmap row X8, stratified incremental and MSM targeting, which closes X18 part (i). Read `src/cleverly/estimators/_strata.py` and the "Weights, strata, and clusters" section of `docs/technical-reference/point-treatment-tmle.md` first.

- `strata=` now fits every point-treatment target group. Each equation of the targeting gets one score block $I(S=s) H_s / P_n(S=s)$ per stratum, and each stratum curve is $I(S=s) D_s / P_n(S=s)$.
  - Incremental interventions alternate outcome blocks and treatment-mechanism blocks.
  - Logit and log MSMs take their stratum coefficients from a nested fluctuation at each stratum's own coefficients, recorded on `Fluctuation.stratified`. This equals the expanded-design MSM.
  - Continuous-dose MSMs use the same constructions, without arm shares.
  - The natural-course mean fits strata in sample and in the stacked cross-fitted fit, which includes PAR and PAF in sample.
  - `DRTMLE` fits strata at every `guard` and on every route: complete data, randomized missing outcome, and the composite indicator. Every reduced regression is fitted inside each stratum.
- The refusals that stay are listed below.

| refusal | reason |
| --- | --- |
| `targeting_scheme="fold"` | no published result covers a fold-local stratum update |
| `cv_evaluation=True` | new roadmap row X28 |
| an incremental stratum that lacks an arm | the mechanism equation has no finite root |
| an MSM design singular inside a stratum | the stratum projection is not one coefficient vector |
| a `DRTMLE` stratum with no trainable rows | its reduced regressions cannot be fitted |
| stacked PAR, PAF and arm-indexed targets | F21 holds them |

- X8 leaves `docs/roadmap.md`. Verdict part (i) is marked shipped, and X28 is added.
- The three new studies use the declared run form of `tests/canonical/declared_run.py`.

## Evidence

- Golden fits of every shipped path are bit-identical: the maximum absolute difference is 0.0.
- Exact-law tests check each construction against subset fits, the expanded-design MSM, complex-step Gateaux derivatives and Kennedy's curve. Mutation controls cover the blocks, the shares, the embedding, the companion strata codes and the weighted shares.
- Three registered studies ran with 16 jobs. All three publish under `reporting`.

| study | truth | paired | properties | red owners |
| --- | --- | --- | --- | --- |
| `canonical-stratified-incremental-msm`, R `npcausal` `ipsi` | 40/40 | 20/20 | 129/131 | `X8-logit-small-stratum` |
| `canonical-stratified-msm-identity`, R `tmle3` `Param_MSM` | 18/18 | 8/9 | 35/36 | `X8-identity-small-stratum` |
| `canonical-stratified-drtmle`, R `drtmle` 1.1.2 | 16/18 | 9/9 | 23/28 | `X8-drtmle-one-sided-bias`, `X8-drtmle-small-stratum` |

- Each red was diagnosed before it was routed. No defect of the stratified construction was found.
  - The two MSM studies: the reds are in stratum 2, which holds about 400 rows. The shipped unstratified logit MSM at that size under-reports alike (0.896), and both fits are calibrated at four times the size (`tests/diagnostics/x8_logit_small_stratum`). The identity-MSM paired row fails only its calibration leg, because R `tmle3` reports a standard error 2.2% above its own spread.
  - `treatment_correct` in the DR-TMLE study: the shipped unstratified fit and R `drtmle`, given the same arrays, carry the same bias inside each stratum. This is RM18's one-sided bias at stratum size. The marginal mixture inherits it, and its bias contracts faster than its spread (`tests/diagnostics/x8_drtmle_treatment_correct`).
- The two MSM studies were declared `gated`. Each moved to `reporting` before a re-run at the same seeds, and each re-run reproduced its rows byte for byte.
- Two study defects were found and fixed before the final runs:
  - The DR-TMLE study read its calibration cells and its `both_correct` robustness cells off one stream. Those robustness cells now have their own stream.
  - The incremental study published efficiency columns that it had declared it would not publish.
- Reading tests in `tests/unit/test_band_shortfall_reading.py` rebuild every reading from the committed rows.
- pytest: 15,353 passed, 215 skipped. `ruff`, `mypy`, `nox -s docs` and the prose report pass.
- `test_method_evidence` no longer reads the "efficien" inside "coefficient" as efficiency language. The point and longitudinal MSM grid rows now name the exact-EIF efficiency comparison that their properties carry.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

Each study regenerates with its declared run, for example
`python -m tests.canonical.npcausal_stratified_incremental.regenerate --output <scratch> --jobs 16`, and likewise
`tmle3_stratified_msm` and `drtmle_stratified`. No other registered study moved: the first five replications of seven touched studies refit within the machine's 2.5e-16.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
