# Fix-8 Part D review: `treatment_adjustment=` (implementation and pre-queue design)

Reviewed 2026-11-13. Code: cleverly-tmle `fix8-part-d` at `adc8a66` (base `776e367`), read from
a snapshot at `/tmp/claude-0/fix8-D-review/src` and run with the main venv and
`PYTHONPATH=<snapshot>/src`. Inputs: plan rev 2.1 sections 2.4, 2.8, 3.5, 4 (row D), 5.0, 5.4
and 6; plan-review.md findings 11 to 13; plan-review-2.md; the last Part D entry of
`progress.md`; `guide/studies.md`, `guide/science.md`, `guide/linear-remainder-audit.md`.

## Verdicts

- **(A) Implementation: pass, with minor findings.** The witness is exact and has teeth. I ran
  two mutations of my own plus the key mutation, and each behaved as it should (below). The
  support-key handling is right for a study that is declared but not registered. The
  tangent-space paragraph is correct and its citation is backed by a first-hand row in
  `references.md`. The testability sentence needs one more clause (m2). Compatibility and
  docstring rules: no finding.
- **(B) Study design: queue after two fixes.** S1 adds the mechanical red-cell gate (a unit
  test only, so the declaration is unchanged). m1 corrects the stacked-variance outcome score,
  which moves the pinned `EXACT_LIMITS` of the slow ladder in the third decimal. That changes
  the declaration, so fix it before the run. No gate moves. Every gated cell passes with
  probability at least 0.99997 at its pilot reading, and every control fails with power 1.0.
  The family-wise chance of a false red is about 4e-5.

## Gated cells

Probabilities come from `repeated_sizing` with the declared R, recomputed in
`/tmp/claude-0/-home-user/f5a27965-e398-57a7-88c5-482835cafd1d/scratchpad/pp.py`.

| cell | role | n | R | rule | pass probability (perfect / pilot) | control power | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration/in_sample__correctly_specified` | positive | 2,000 | 6,800 | SE-ratio 99% CI in [0.93, 1.07] and coverage CP CI in [0.92, 0.98] | 1.0000 / 0.999998 (pilot SE ratio 1.008) | - | 0.9895 even at the 2,000-draw reading of 1.027 |
| `interval_calibration/stacked__correctly_specified` | positive | 2,000 | 6,800 | same | 1.0000 / 0.99997 (pilot 1.013) | - | 0.957 at the 2,000-draw reading of 1.032 |
| `.../{in_sample,stacked}__shrunken_se_control` | derived control | 2,000 | 6,800 | SE CI below 0.93 | - | 1.0 (ratio 0.70) | |
| `.../{in_sample,stacked}__noise_control` | derived control | 2,000 | 6,800 | SE CI below 0.93 | - | 1.0 (ratio about 0.71) | |
| `double_robustness/treatment_correct` | positive | 2,000 | 1,600 | bias equivalent at 0.25, SE in (0.1, 10) | 1.0000 at 0 / 1.0000 at the pilot's 0.021 SD | - | exact limit 0 by double robustness (not computed, n2) |
| `double_robustness/both_wrong` | control | 2,000 | 1,600 | bias beyond 0.25 | - | 1.0 (exact difference-in-means limit about 1.19 SD; pilot 1.17) | |
| `instrument_slow_outcome/n16000` | control | 16,000 | 1,600 | bias beyond 0.25 | - | 1.0 (exact −1.910 SD after m1; pilot −1.905) | **the smallest gated cell by margin**: 1.66 SD beyond the margin, MC SE 0.025 SD |
| primary truth rows (`LDA`, ATE, EY1, EY0) | gated by the registry | 2,000 | 2,400 | coverage floor and bias | about 1.0 (pilot coverage 0.95) | - | |

The family-wise false-red chance is 1 − 0.999998 × 0.99997 × (about 1 for every other cell),
which is about 4e-5 at the pilot readings and about 1e-7 under perfect calibration.

Reported rows (verdict `passed=True` and role `diagnostic`, as `test_method_evidence`
requires): the ladder at n = 1,000 and 4,000, the slope row, the three full-mechanism
references, and `instrument_parametric/n2000`.

## Independent recomputations (B)

Script `/tmp/claude-0/fix8-D-review/indep.py`. It uses its own quadrature (36-node
physicists' Gauss-Hermite, transformed), scipy `quad` for the truths, a BFGS likelihood
projection for `g_inf`, a Brent targeting solve, and an **analytic** stacked Jacobian. None of
it calls `_option_adjustment_laws`.

| quantity | declared | independent | agreement |
| --- | --- | --- | --- |
| truth ATE, `LDA` | 0.118431 | 0.1184306 | yes |
| truth ATE, `LDB` | 0.130511 | 0.1305115 | yes |
| `g_inf` on `W_g` (`LDB`) | - | (0, 0.41659, −0.41659) | - |
| `ldb_slow` raw ATE bias, n = 1,000 / 16,000 | −0.0321223 / −0.0160873 | −0.0321223 / −0.0160873 | 1e-11 |
| `ldb_slow` bias/SD, n = 1,000 / 4,000 / 16,000 | −0.9549 / −1.3524 / −1.9134 | −0.9517 / −1.3488 / −1.9096 | **0.3% off (m1)** |
| `ldb_slow` exact SE ratio | 0.9179 / 0.9167 / 0.9162 | 0.9148 / 0.9143 / 0.9143 | **off (m1)** |
| `ldb_parametric` SE ratio | 0.9161 | 0.91612 | yes |
| `ldb_slow_full` at n = 16,000, bias/SD and SE ratio | −0.0003 / 1.0008 | −0.00028 / 1.00084 | yes |
| parametric fit with the mechanism on the whole `W` (not a cell) | - | SE ratio 0.9998, true variance 1.351 against 1.130 for the declared fit | shows that the off SE comes from the restriction |

When I patch the implementer's `stacked_variance` so that the outcome-GLM score omits the
offset, it reproduces my slow-ladder numbers to 1e-9. The residual is therefore exactly m1.

**Positivity.** Under `LDA` the treatment logit has SD 0.71. Under `LDB` the true logit has SD
1.22, so P(g0 < 0.01) is about 1e-4, and E[1/g0] = 1 + e^0.75 is finite. The `W_g` fit's logit
has SD 0.59. The bounds (0.01, 0.99) never bind on `LDA` (design test) and touch a mass of
about 1e-4 on `LDB`; the limits include the clip. No finding.

## The parametric cell (SE ratio 0.937, coverage 0.9315)

- **Gated?** No. `instrument_parametric` is in `REPORTED_FAMILIES`, with role `diagnostic` and
  `passed=True` (`option_treatment_adjustment_properties.py`). The design test asserts only
  that the pilot reads within 0.06 of the exact ratio.
- **What it is.** This is the linear-remainder case working as designed. It is neither a
  defect nor a finite-sample effect. With the restriction false (Z an instrument) and a correct
  parametric Q, the term P0[(1 − g0/g_inf)(Q* − Q0)] is linear in (beta_n − beta0, eps_n). It
  is therefore an extra O_P(n^-1/2) term that the plug-in curve omits. The exact asymptotic SE
  ratio is 0.9161 (confirmed independently above), and the Wald coverage at that ratio is
  0.9274.
- **The pilot against the limit.** The SE ratio is 0.937 against 0.916, a 1.4 MC SE gap (MC SE
  0.0148 at 2,000 draws). Coverage is 0.9315 against 0.927, a 0.7 MC SE gap. Both are
  consistent with the limit.
- **Why the restriction causes it.** The same fit with the mechanism on the whole `W` has an
  exact SE ratio of 0.9998. Dropping the instrument also lowers the true variance (1.130
  against 1.351). The page reports the SE fact correctly ("converges to 0.916 of its true
  one").
- **Note against the audit.** `linear-remainder-audit.md` says a "correctly specified
  parametric index" gives a conservative interval. That case has a parametric **index**
  (`g`). Here the parametric nuisance is Q, on the consistent side, so the term adds
  covariance of either sign, and on this law it makes the interval anti-conservative. No
  document claims otherwise, so there is no finding. Do not let anyone label this cell
  "conservative".

## Findings

### Blockers

None.

### Should-fix (major)

**S1. The declared red-cell reading is prose only.** This is the same finding as Part A's S1.
`regenerate.py` declares the reading in its docstring, but no test applies it to the committed
tables, and under `reporting` the driver refuses no red row. `tests/studies/mtp_study_tools.py::gating_findings`
is the mechanical form. **Smallest fix:** add one test to
`test_option_treatment_adjustment_design.py` that asserts
`gating_findings(study.STUDY, GATED, truth_implementations=("cleverly",)) == []`. `GATED` is
the two K positives, their four derived controls, `double_robustness/treatment_correct`,
`double_robustness/both_wrong` and `instrument_slow_outcome/n16000`. The test returns `[]`
until artifacts exist and bites at registration. Under it a red derived control reads as a
"defect suspect", and the docstring reads it as "a red of the study ... withheld until
repaired". The two agree in effect (no owner row), so the docstring can stay. **Declaration
unchanged** (unit test only).

### Minor

**m1. `stacked_variance` puts the constructed offset into the outcome-GLM score.**
`_option_adjustment_laws.py`, `pieces()`, builds `q = expit(x @ beta + offset * (z − centre))`,
and `score()` uses `x * (y − q)` as the beta equation. `PerturbedLogistic.fit` fits beta
**without** the offset, and the offset enters only at prediction. So the learner's equation is
E[x(Y − expit(x beta))] = 0, whose root is beta0. With the offset in the score, theta0 is not a
root, E[U(theta0)] ≠ 0, and both M and E[UU'] are evaluated off the estimator's equations.

*Effect:* the slow-ladder `EXACT_LIMITS` and the bias/SD used by the design test are 0.3% off
(see the table above). The fix only moves numbers in the third decimal. No gate moves: the
control limit is −1.910 against −1.913, the power stays 1.0, `CONTROL_FLOOR_SD` and the 2%
`n^(1/4)` check still hold, and the page's 0.95, 1.35 and 1.91 stand. The references and
`instrument_parametric` have no offset in their beta score, or a negligible one, and are
unaffected.

*Why the self-check missed it:* `test_the_stacked_variance_of_a_correct_fit_is_the_bound` runs
at offset 0, where the error vanishes. This is the "exact-law checks are blind to terms that
vanish at the truth" pattern of `CLAUDE.md`.

*Smallest fix:*
- In `pieces()`, keep the offset in `base`/`Q*` and use `q = expit(x @ beta)` for the beta
  score.
- Add a nonzero witness: assert `max |mean_score(theta0)| < 1e-10` at `ldb_slow`, n = 1,000.
  It fails under the current code.
- Re-pin `EXACT_LIMITS` to (−0.9517, 0.9148), (−1.3488, 0.9143) and (−1.9096, 0.9143).
- Update the regenerate docstring if it quotes the decimals; "1.91" stays.

**Changes the declaration** (properties and laws modules), so make the change before the run.

**m2. The testability sentence needs its limit.** In `point-treatment-tmle.md`, the sentence
"A likelihood-ratio test of the columns of Z in a treatment regression on W is one such test"
is true. But a reader can take it as licence to test first and then declare. Add one sentence:
- the logistic-regression test detects only dependence that the regression can represent;
- a non-rejection does not establish the restriction;
- choosing the declaration from the same data is a data-adaptive selection that the interval
  does not account for (`guide/science.md`, "Natural extensions").

Docs only. **Declaration unchanged.**

### Nits

**n1. The study's subset is the prefix of the adjustment set.** `COVARIATES = ("W1", "W2",
"Z")` and `SUBSET = ("W1", "W2")`. A column-selection bug that takes the first k columns
instead of the named ones is invisible to the witness and to every study cell. My mutation A
(`keep = range(len(names))` in `CausalData.mechanism_covariates`) passed all 15 witness tests.
`test_treatment_covariates.py` catches it (9 failures, including
`test_the_accessor_selects_the_declared_columns_in_design_order`), so the code is covered.
Optional fix: in the witness file only, declare the exact law's columns as `("Z", "W1", "W2")`.
**Declaration unchanged.**

**n2. The design test computes no exact limit for the DR positive.** Plan section 4 asks for
the exact-law limit of every positive. The limit of `lda_q_intercept` is 0 by double
robustness. Add one `targeted_limit` call with a constant initial Q equal to E[Y] and
`g_fit = g0` on `W_g`, and assert a bias below 1e-10. **Declaration unchanged.**

**n3 (no finding, informational).** The K cells cannot tell a declared fit from one whose
declaration was silently ignored, because on `LDA` a mechanism on the whole `W` is also
correct. The guard is `instrument_slow_outcome/n16000`: its bias would read about 0 and the
control would fail to fail. The witness's monkeypatch and key tests guard it as well.

## Checks with no finding

**(A) Witness.**
- Exact finite law: 512 rows, every cell a multiple of 1/64, P_n = P0; the GLMs are saturated
  or correct.
- Agreement: the package error equals `targeted_limit` and the row formula at 1e-10, under
  both fluctuations and on each arm.
- Nonzero: the term exceeds 1e-3.
- Initial-Q formula: it fails under the logistic fluctuation (difference > 1e-4). That
  supports replacing the plan's initial-Q formula with Q*, because only under the linear
  fluctuation is the update eps/gbar a function of W_g that the factor annihilates.
- Mutations:
  - the shipped full-set mutation fails the witness;
  - my mutation B fails 5 tests (incl. both exact witnesses and each-arm). It under-solves the
    logistic targeting (step × 0.999, one outer iteration), so the 1e-10 tolerance has teeth;
  - my mutation C drops `treatment_adjustment` from the support key (`_support.py:784`). It
    fails `test_a_declared_fit_is_keyed_off_the_default_row` with `'T01.binary' is not None`;
  - mutation A: see n1.
- Baseline run: witness and design tests, 51 passed in 28 s.

**(A) Support key.**
- Deferring `T54.*` and the deletion of the `_option_support.py:131-143` condition to
  registration follows the Part A precedent and is accepted. `test_support_rows.py` requires a
  registered study per row.
- Until registration a declared fit reads experimental with row `None`, which is accurate.
- The witness test says it flips to `T54` at registration.

**(A) Docs.**
- The tangent-space paragraph is correct. D* is a gradient in the nonparametric model and lies
  in T_W ⊕ T_{Y|A,W}, which is the known-g tangent space and sits inside the restricted one. So
  D* is the canonical gradient of the restricted model.
- The citation (van der Laan & Gruber 2012, section 2.3, p. 12) matches the first-hand row in
  `references.md#known-treatment-mechanisms`.
- The evidence paragraph's numbers are right. The constructed error n^-1/4 Z holds because
  k = 1 and E[Z | W_g] = 0. The other numbers are 0.95, 1.35 and 1.91, below 0.001 with the
  full mechanism, and 0.916.
- The `evidence.md` and roadmap edits say "declared, not yet run".

**(A) Compatibility.** No migration code, aliases or old-artifact tests.

**(A) Docstrings.** numpydoc `name : type`, and frozen dataclasses documented under
`Parameters`.

**(B) Laws, truths and controls.**
- The laws match plan 5.4.
- The restriction matters: on `LDB` the declaration is what produces the bias, and the
  reference with the full mechanism and the same draws stays at 0.
- The instrument-only drop changes efficiency, not bias: `instrument_parametric` has exact
  bias 0, the true variance is 16% lower than with the full mechanism, and its SE is off by
  the term.
- `instrument_slow_outcome` is the required non-H1 cell with an estimated mechanism, where the
  linear-remainder form applies.

**(B) Ladder.**
- The growth cell grows: the exact ratios between rungs are 4^(1/4) to within 2%.
- The slope row's MC SE is about 0.011 against a distance of 0.25 between −1/4 and −1/2.
- Raising k from 0.25 to 1.0 is accepted. At 0.25 the n = 1,000 and 4,000 rungs sit inside
  the 0.25 margin. At 1.0 the bias stays linear in the offset (the 4^(1/4) ratios hold).
- Gating a single "beyond" cell at n = 16,000 matches plan 5.4. The plan never gated growth;
  growth is the reported slope, which by construction measures that the term is linear in the
  error.

**(B) Sizes.**
- K = 6,800 comes from the pooled predictive rule (`test_the_pooled_predictive_rule`, which
  passes).
- Raising the pilot from 2,000 to 8,000 draws matches `repeated_sizing.CALIBRATION_PILOT_DRAWS`.
  It is not a re-roll, provided the 8,000 are draws 0 to 7,999 of the same pilot stream (the
  pilot `run --start` interface and the progress note imply this; please confirm in the
  declaration note).
- The other counts: 1,600 for DR and each ladder rung, 2,400 for the parametric cell and the
  primary.
- Budget: about 0.44 CPU-h of fits by my count (K 646 s, ladder 736 s, the rest about 200 s),
  against the declared 0.5, 1.2 with the harness and the plan's 2.

**(B) Seeds.**
- `SEED` 20267641, `RESAMPLING_SEED` 20267642 and `PILOT_SEED` 20261113 are disjoint from the
  registered seeds (design test).
- Only the declared pairs share draws: the two K positives, and each slow fit with its
  reference. No gated control shares draws with a gated positive.

**(B) Red-cell reading.** The reading matches plan 5.0 and `guide/studies.md`, apart from the
gap S1 closes.

**(B) Clause bindings and modules.** The 8 clauses are bound, and the module is listed in
`UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES`.

## Runner commands

After S1 and m1 land and the branch is pushed with a clean tree and HEAD equal to its upstream:

```bash
cd <cleverly-tmle checkout at the pushed fix commit>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tests/canonical/option_treatment_adjustment/regenerate.py --output /path/outside/repo/ota-run-1 --jobs 16
```

- Outputs: the primary and property artifacts, `manifest.json` and `run.log`, written to
  `--output` and then copied into `tests/canonical/option_treatment_adjustment/`. Commit all of
  them (`declared_run` copies the property artifacts too).
- Resume: rerun the same command with a **new** empty `--output`. Checkpoints are reused and
  `run.log` records what was reused. `--fresh` discards them.
- Before a relaunch, move any untracked files out of `tests/canonical/option_treatment_adjustment/`
  and check that `git status -s` is empty, because the run key hashes the tree.
- No comparator and no container. About 0.5 CPU-h, so the cloud or the local queue will do.
- Smoke (already done by the implementer):
  `regenerate.py --replicates 2 --output <scratch>`. It skips the property phase.
