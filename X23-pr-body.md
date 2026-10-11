## What this changes

This change ships the composite-indicator construction for missing data. `DRTMLE` and `TMLE` now
fit an observational missing outcome, a declared missing treatment, or both. Each arm uses the
indicator $C_a = \Delta_A \Delta 1\{A = a\}$, and its mechanism is the product
$g_c = P(\Delta_A = 1 \mid W) \cdot P(A = a \mid \Delta_A = 1, W) \cdot P(\Delta = 1 \mid A = a, \Delta_A = 1, W)$.
The source is Benkeser, Carone, van der Laan and Gilbert (2017), Theorem 1, applied to the
indicator. R `drtmle` 1.1.2 uses the same indicator. The change closes X18 parts (a) and (b).

Read `src/cleverly/estimators/composite.py` first. The contract is in
`docs/technical-reference/dr-tmle/theorem.md#observational-missing-data-the-composite-indicator`.

| item | statement |
| --- | --- |
| declaration | a missing treatment is declared with `treatment_delta=` (`treatment_missingness=` on `PointTreatment`, `DeltaA=` on `tmle()`). The plan asked for a missing treatment coded as a missing value. A declaration is used instead, so an undeclared missing value still raises `DataError` and names the keyword |
| admitted targets | arm means and their contrasts (`ey`, `ate`, `rr`, `or`) on `TMLE` and `DRTMLE` at every `guard`; regime means and arm-indexed `msm=` coefficients on `TMLE` |
| refused targets | `att`, `atc`, `ey_obs`, `par`, `paf`, `incremental=` and `shifts=` read $P(A = a \mid W)$, which the data do not identify. `learned_rule=` (F27) and `intermediate=` have no composite derivation. Cross-fitting stays refused (F21), and C-TMLE stays refused (F5) |
| roadmap | the X23 row and section are deleted. F5 and F21 state what stays refused. The natural-extension verdicts mark parts (a) and (b) shipped |

## Evidence

The exact laws of `tests/unit/test_composite_missing_data.py` give the truth and the EIF to
`1e-12` at the oracle, at two and three arms. Nonzero witnesses and mutation controls cover each
factor, the carrier rule, the view mask and the regime and MSM routes.

The registered study `composite-missing-drtmle` was regenerated once, by a declared run at
`c6dc7a93` (800 replications x n = 2,000 on three laws, 16 jobs). An earlier run stopped before
any verdict, at the `fit-exits.csv` hook. The fix changed one column projection and no estimate.

| result | value |
| --- | --- |
| truth tests | 40/42 pass |
| paired tests against R `drtmle` 1.1.2 | 21/21 pass |
| property cells | 39/39 pass |
| worst standardized bias, lowest coverage | 0.0565, 0.9225 |
| primary DR-TMLE exits | 2,343 tolerance, 48 cap, 9 stall of 2,400 |

These items were declared before the run:

| declaration | value |
| --- | --- |
| outcome drift | the constant regression $\bar Q = 0.5$ |
| mechanism drift | a wrong $P(A \mid \Delta_A = 1, W)$ and a wrong $P(\Delta_A = 1 \mid W)$ |
| both-wrong floors | half the large-sample bias, from same-frame differences at n = 100,000 at two seeds: 0.035, 0.025 and 0.040 |
| three-arm `low` control | a drift of its own (outcome arms rolled, uniform treatment factor, wrong recording), floor 0.013. A pre-verdict smoke gave +0.010 at n = 2,000, and the floor was not lowered. The cell passed with a bias interval of 0.0166 to 0.0255 |
| power | the cell runs at n = 1,000, where the planned power is 0.957. At n = 500 it is 0.738 |
| cap policy | `max_outer=100`. A capped fit counts as it is when its scores pass |

The red pair is `ey[high]` of the three-arm law, in the package and in R `drtmle`. Coverage is
0.9225 and 0.9237, and the 99% intervals end at 0.8949 and 0.8963 against a floor of 0.90. The
new owner `composite-high-arm` records the reading. The two implementations agree to 4e-6. The
mean standard error, 0.0342, is on the efficiency bound, 0.0344. The capped fits cover at 0.957.
`tests/unit/test_composite_high_arm_reading.py` rebuilds each number from the committed rows. The
policy is `reporting`, so both rows stay red.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes: 14,605 passed, 201 skipped, at `8f563f6d`.
  The post-run review edits were checked with the evidence, ledger, link and prose tests
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass.
  Not run locally. No packaging file changed
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

Regeneration command:
`python -m tests.canonical.drtmle_composite.regenerate --output <scratch> --jobs 16`, with every
thread variable set to 1. Only `tests/canonical/drtmle_composite/` is new. No other study's
artifacts moved.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
