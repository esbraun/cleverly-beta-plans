# X43 implementation review (stages 1 and 2)

Reviewer: subagent of session k08mub (Opus). Diff: `git diff origin/main...claude/project-thread-k08mub`
(b06728b7 point layer, e549d684 longitudinal layer and docs). Plan: `X43-plan.md` rev 2.2. The
registered study is out of scope. Scratch: `/tmp/claude-0/x43-impl-review/` (scripts under `scripts/`).

**Verdict: remediate then study.** The K > 2 arithmetic is correct at every site I checked, and the
fast tier is green. Two gates can pass for the wrong reason: the longitudinal binary surface is
not bit-identical although three pages say it is, and the longitudinal mutation controls accept
any exception. Both fixes are small.

| severity | count |
| --- | --- |
| blocker | 2 |
| major | 2 |
| minor | 9 |
| nit | 4 |

## Verified claims

| claim | how verified | result |
| --- | --- | --- |
| changed and new unit tests pass | `.venv/bin/python -m pytest -q -n 2 --dist loadgroup <24 changed/new tests/unit files> -p no:cacheprovider` | `774 passed, 5 warnings in 326.68s` |
| ruff, format, mypy clean | `ruff check .`; `ruff format --check .`; `mypy src` | `All checks passed!`; `1296 files already formatted`; `Success: no issues found in 123 source files` |
| prose ledger, API docs, provenance tests | `pytest -q tests/unit/test_documentation_prose.py tests/unit/test_documentation_api.py tests/unit/test_study_provenance.py` | `272 passed in 18.90s`; `python -m tests.prose` exit 0 |
| numpydoc on the new public surface | `numpydoc.validate.validate` with the `docs/conf.py` checks on `Incremental`, `.factors`, `IPSISet` (+`evaluate`, `at`, `binary_derivative`), `IncrementalSupport`, `check_incremental_support`, `solve_multinomial_mechanism`, `multinomial_mechanism_score`, `Plan.tilt_factors`, `Plan.with_tilts`, `tilt_propensities` | all `ok` |
| point binary surface bit-identical | `scripts/binsurf.py` under `git archive origin/main` and under HEAD; `np.array_equal` on psi, SE and IC | `point` 10/10 and `strat` 40/40 arrays identical, max abs diff 0.0 |
| longitudinal binary surface bit-identical | same script, `dropout_folds_5`, `survival_folds_1`, `ipsi_folds_5` at n = 3000 | **not identical**: 6/10, 10/30, 4/10 arrays differ, max abs diff 6.2e-15 (finding 1) |
| general tilt `_tilt_general`, `IPSISet.observed`, `ipsi_means` general term, softmax covariate centring, `tilted_density_general`, `tilt_factor_general`, `mechanism_term_general`, `IPSINodeRow` inversion ($\delta_A\sum_b q_b/\delta_b = \delta_A/D$) | read against plan 2.1 and 2.3; exact-law tests C1, C1k, C1s, C2, C2s, C10, C12 pass | correct |
| remainder $R=E_0[(\hat m-m_0)(\hat D-D_0)/\hat D]$ | re-derived from $\hat\varphi=(\delta_A/\hat D)(Y-\hat m)+\hat m-\hat\Psi$; C7 passes at 1e-12 | correct; `_IPSI_ID` binary special case $(\delta-1)\delta E[(g_0-\hat g)^2(\bar Q_1-\bar Q_0)/(D_0\hat D^2)]$ also re-derived |
| softmax solver: concave Newton, same `_solve_step`, `_LINE_SEARCH_SLACK`, convergence tests as `_newton_logistic`, rows on simplex | read `fluctuation/mechanism.py:488-617`, `iterative.py:705-782`; C8 passes | correct |
| factor resolution by label (numeric, string, tuple; vector) | read `Incremental.factors`; C13 point and node pass; M10 moves C1 by 9.97e-1 | correct |
| K > 2 compositions without a fast test run sensibly | `scripts/probe_compositions.py` | integer weights equal row duplication to 9.99e-16; 5-fold cross-fit with weights: mechanism relative score 2.15e-10, failure `None`, row-sum error 1.1e-16; `id=` and `n_bootstrap=20` run; every K > 2 label `experimental` |
| R1, R2 pre-fit, exact text, node and point | tests `TestR1AScalarNamesTwoArms`, `TestR2AKeyThatIsNotALevel`, `TestC9RefusalsAtANode` with raising learners | pass; `_resolve_plan` resolves per node after the mixed/continuous refusals |
| RM42b: K > 2 labelled, not refused | `test_a_categorical_fit_is_labelled_experimental_until_a_study_covers_it`, `TestTheSupportLabel`; probe above | pass. `GFORMULA_CATEGORICAL_TILT_REFUSAL` refuses a path with no derivation (not an unstudied implemented path): no finding |
| point mutation controls fail by > 1e-4 (plan 4.2) | `scripts/margins_point.py` (applies each mutation, measures the witness) | M1 5.95e-1, M2 term 5.95e-1, M2 cov 3.18e-4, M3 1.4e-1..8.7e-1, M4 2.25e-1, **M5 4.99e-5**, M6 1.73e-4, M9 5.95e-1, M10 9.97e-1, M11 1.02 |
| longitudinal mutation controls | `scripts/margins_long.py` | M1 2.27, M2 4.86/8.02, M3 2.47/10.4, M4 3.20/1.06, M8 8.76, M9 1.70, M10 11.95, M11 0.31..3.8; **M7 raises `ValueError: node 2 of regimen 'static_then_tilt' is not a tilt node`** |

## Findings

### 1. blocker: the longitudinal binary surface is not bit-identical, and T16 cannot see it

Evidence. Old `_weights` (origin/main) computed `tilt = tilt * (delta*arm + 1 - arm) / (delta*pi + 1 - pi)`,
which evaluates `(tilt*num)/den`. New `ipsi.py:301` computes `tilt * _tilt_factor(...)`, that is
`tilt*(num/den)`. At node 2 onward the two differ by an ULP. `scripts/binsurf.py` (old vs HEAD):

```
dropout_folds_5 arrays 10 not bit-identical 6 max abs diff 6.217248937900877e-15
ipsi_folds_5 arrays 10 not bit-identical 4 max abs diff 5.551115123125783e-15
survival_folds_1 arrays 30 not bit-identical 10 max abs diff 4.440892098500626e-16
point / strat: 0 not bit-identical, 0.0
```

With the binary branch of `_weights` restored to the old expression (copy under `fix/`), all 100
arrays are identical (`dropout_folds_5 [10, 0, 0.0]` ... `survival_folds_1 [30, 0, 0.0]`). The
numeric effect is negligible, but three pages state the invariant as fact:
`docs/architecture-invariants.md` ("A two-level result is bit-identical"),
`docs/technical-reference/longitudinal-tmle.md:1490-1500` ("its results are bit-identical"), and
the `ipsi.py` module docstring. The gate meant to hold it, T16, uses `rel=1e-8` on psi and
`rel=1e-6` on the SE (`tests/unit/test_ipsi_binary_surface.py:44-46`,
`tests/unit/test_incremental_binary_surface.py:52-54`). Plan 4.1 T16 says "max abs diff 0.0
locally, `rtol=1e-12` in CI". The CSVs hold 15 to 17 significant digits, so 1e-12 is reachable.

Remediation. In `_weights`, dispatch on two levels to the old expression
`tilt * (delta*arm + 1 - arm) / (delta*pi1 + 1 - pi1)` (the patch in
`/tmp/claude-0/x43-impl-review/fix/src/cleverly/longitudinal/ipsi.py` reproduces main bit for bit).
Tighten both T16 files to `rel=1e-12` (or justify a looser SE tolerance in the test docstring).
Add a fast bitwise witness: a small binary dropout IPSI fit compared with arrays frozen from main
(or with `tilt_factor_binary` composed in the old order), so a future reorder fails.

### 2. blocker: the longitudinal mutation controls pass on any exception; M7 passes by a crash

Evidence. `tests/unit/test_categorical_ipsi_mutations.py:110-115` uses `pytest.raises(Exception)`.
Under M7 every witness run raises `ValueError: node 2 of regimen 'static_then_tilt' is not a tilt
node` (`scripts/margins_long.py`), so the control never measures a wrong value. The mutant is
detectable: with `static_then_tilt` left out (`scripts/m7.py`), `ey_regimen[per_node]` moves by
4.50e-2 in psi and 2.47 in the curve, and the other plans stay at 1e-15. All other longitudinal
controls fail by assertion with margins above 0.3 (table above), so only M7 is vacuous today, but
the broad catch lets any future control pass by crashing.

Remediation. Catch `AssertionError` only (as the point file does through
`assert_every_witness_fails`). For M7, mutate so that it stays well defined
(`self.node_factors[0] if self.node_factors[0] is not None else self.node_factors[time - 1]`) or run
the witness on the plans whose node 1 is a tilt; assert the per-node mean moves by > 1e-4.

### 3. major: M5 is not the planned mutant and moves its witness by 5e-5 only

Evidence. Plan 4.2 M5 is "one-vs-rest unnormalised mechanism update (armwise) instead of softmax",
and Rev 2 requires it to fail C1t by more than 1e-4. The implemented M5 drops the row
normalisation inside `solve_multinomial_mechanism.tilted`. `scripts/m5.py`:

```
M5 {'simplex': '4.99e-05', 'T_a': '4.20e-11', 'T_b': '8.34e-12', 'mech_relscore': '1.72e-10'}
```

The bias still equals the remainder to 4e-11, because `_tilt_general` renormalises by $D$. Only
the row-sum assertion at `atol=1e-12` catches it, with a deviation of 4.99e-5, below the 1e-4 rule.
The control therefore does not show that the estimate depends on the softmax normalisation, which
was the point of Rev 2 finding 1.

Remediation. Add the planned mutant: route `_solve_tilt_mechanism` for K > 2 through a per-arm
one-versus-rest logistic update (the `solve_armwise_bounded_mechanism` pattern, unnormalised),
and require C1t bias minus remainder > 1e-4. Keep the current mutant as a simplex control and state
its margin. If no mutant of the normalisation moves the estimate, say so in the evidence text.

### 4. major: K > 2 weights, clusters, cross-fitting and bootstrap/retarget have no fast-tier test

Evidence. Rev 2 finding 8 is binding: "`delta=`, weights, clusters: evidence is fast-tier exact laws
and C1t", and plan 1.3 lists cross-fitted nuisances and retarget/bootstrap. `grep -n
"cross_fit\|bootstrap\|retarget\|cluster\|weights" tests/unit/test_categorical_incremental_*.py`
finds only `cross_fit=False`. No K > 2 test passes `weights=`, `id=`, `cross_fit=True`,
`n_bootstrap` or calls `retarget`/`IPSISet.subset`. My probe shows these paths run and the weight
identity holds (weights versus duplicated rows: 5.6e-16, 0.0, 9.99e-16), so the code is likely
right, but nothing in CI holds it.

Remediation. Add to `test_categorical_incremental_exact.py`: (a) integer weights equal row
duplication, estimate to 1e-12; (b) `id=` with singleton clusters equals the iid fit, curve to
1e-12; (c) a weak-learner 5-fold fit solves both equations (relative scores below `SCORE`), rows on
the simplex; (d) `retarget` on the fitted nuisances reproduces the estimates to 1e-12, and
`IPSISet.subset` slices `normaliser`.

### 5. minor: M6 and the M2 covariate control clear 1e-4 narrowly

`scripts/m5.py`: M6 moves T_a by 8.54e-7 and T_b by 1.73e-4; M2 cov moves T_a 1.66e-4, T_b 3.18e-4.
The tests use `BIAS = 1e-6`, so they pass, but the margin over the plan's 1e-4 is under a factor 2.
Remediation: assert the 1e-4 margin in the control (`abs(bias - closed) > 1e-4` for some tilt), or
strengthen the misspecification of `MainTermsTreatment`.

### 6. minor: weakened nonzero floors are not recorded as plan deviations

The longitudinal law uses `MIN_SHARE = 0.05` and `MIN_EVENT_SHARE = 0.02`
(`tests/discrete_law_longitudinal_categorical_incremental.py:726-729`) against plan 4.1's 0.10, and
C3 uses `MEAN_FLOOR = 1e-5` against the plan's 1e-3. Judgement: the floors still witness the term.
C2 compares curves at `atol=1e-8` and every level coefficient is ≥ 0.02, so a dropped or partial term
moves the curve by ≥ 0.3 (margins above). The C3 means (`scripts/c3.py`) are natural -4.03e-4,
per_node -9.76e-4, T_a -3.86e-5, all seven or more orders above the 1e-12 longhand tolerance. The
T_a mean is below its own SE of 5.3e-3, so the floor can flip under a seed or learner change.
Remediation: add a Rev 2.3 note to the plan with these values; in C3 assert the floor on
`per_node` and `natural` only, or pick a seed that gives T_a ≥ 1e-4.

### 7. minor: the stratum absent-level refusal is justified by a claim that is false for K > 2

`_strata.py:162-165` says the softmax equation "has no finite root wherever the coefficient of level
`a` keeps one sign". With one $\epsilon$ per tilt the score runs from
$\sum_i[H(A_i)-\max_b H]$ to $\sum_i[H(A_i)-\min_b H]$, so a root exists unless every observed
level is the arg-max (or arg-min) of $H(\cdot,W_i)$. The test
`test_a_level_that_never_occurs_drives_epsilon_off` builds that special case
(`h[:,1:,0] = -0.5`, equal for both observed levels). The refusal is therefore conservative, not
necessary. Remediation: reword the docstring and the refusal text to "may have no finite root", or
narrow the refusal to K = 2. The page `scope-and-refusals.md:96` should match.

### 8. minor: no test of the softmax failure vocabulary

C8's docstring promises "its failure vocabulary", but no test asserts `failure ==
"line_search_exhausted"`, `"nonfinite_step"` or `"max_iter_reached"` from
`solve_multinomial_mechanism`. Remediation: the separation case with `max_iter=5` asserts
`converged is False` and `failure == "max_iter_reached"`, and a NaN covariate asserts
`"nonfinite_step"`.

### 9. minor: plan section 6 and Rev 2 finding 9 doc items not done

- `docs/roadmap.md:129` (B4 row) and `:629-640` (X43 section) still say `IPSI` "fits ... at binary
  nodes, and its odds tilt names two arms". Plan 6 removes both. If the removal waits for the
  study, change the status text now.
- `scope-and-refusals.md:100` still lists "`intermediate=` and a multi-valued treatment with
  `incremental=`" as the condition. The code refuses any `incremental=` with `intermediate=`
  (`tmle.py:3292`).
- `scope-and-refusals.md:507` gives the binary-only variance `Var(delta (Qbar(1,W)-Qbar(0,W))/D^2 (A-g))`.
  Add $\operatorname{Var}(h(A)\{\bar Q(A)-m\})$ for K levels.
- `references.md:1892` ("does not validate a multi-arm `TMLE(incremental=...)`") reads as if
  multi-arm were unsupported.

### 10. minor: the `g_bounds` refusal still quotes the binary tilt

`tmle.py:1087`: "q_delta = delta*g / (delta*g + 1 - g)". The second half was generalised, the first
was not. Remediation: "q_delta(a) = delta_a g_a / sum_b delta_b g_b".

### 11. minor: binary diagnostics changed although the surface is called unchanged

`IncrementalSupport.min_propensity` is now the minimum over both columns (was $\min g(1\mid W)$), and
`.delta` changed from a float to label pairs (progress decision 9). This is allowed (no
compatibility), but `architecture-invariants.md` says "A two-level result is bit-identical to the
result before the categorical change." Remediation: scope the sentence to estimates, curves and
fluctuations, and name the two diagnostic changes.

### 12. minor: the longitudinal page states no rate condition for K levels

`longitudinal-tmle.md` "The remainder is a product" names the dropout products but gives no rate
condition. The point page and verdict row (ae) give the point form. Remediation: one sentence,
"Kennedy (2019), Theorem 3: $\lVert\hat\pi_t-\pi_t\rVert(\lVert\hat m_s-m_s\rVert+\lVert\hat\pi_s-\pi_s\rVert)=o_P(n^{-1/2})$
for $s\ge t$, norm over levels, plus the Kim et al. Theorem 5.1 products under dropout."

### 13. minor: the clipped log-mechanism in the softmax solver

`solve_multinomial_mechanism` clips $g$ at 1e-12 before the log (`mechanism.py:526`). Where
$\hat g(a\mid W)=0$ exactly, $g^*$ puts mass of about $10^{-12}e^{\epsilon^\top H}$ on that level after
any nonzero $\epsilon$, so $q^*$ charges a level that $\hat g$ excludes. The binary solver has the same
guard, so this is consistent. Remediation: keep exact zeros at zero (mask the level out of the softmax)
or state the behaviour in the docstring.

### nit 14. non-numeric factors raise `TypeError`, not `DataError`

`python -c "Incremental({'a':'2'})"` and `Incremental([('a', 2.0)])` give
`TypeError ufunc 'isfinite' not supported`. A list of pairs is a natural input. Remediation: coerce
with `float()` inside `_check_factor` and raise `DataError`.

### nit 15. `MechanismFluctuation` keeps the loose `propensity:` attribute form

`mechanism.py:173` was edited but kept `propensity:` without a type (pre-existing form).

### nit 16. `Incremental({1: 2.0})` and `Incremental({1.0: 2.0})` differ by name

They resolve to the same factors, but their default names are `odds 1 x2` and `odds 1.0 x2`. The
parameter names then differ. Harmless; document that the name echoes the key as written.

### nit 17. long table cell in the docs

`longitudinal-tmle.md:20` (the reflowed paragraph) exceeds the wrap width of its neighbours. Cosmetic.

## Checks with no finding

- K > 2 arithmetic at `_tilt`, `IPSISet.observed`, `ipsi_means`, the covariate, the 3-D
  `stratify_columns` (stratum-major on the last axis), `solve_with_mechanism`, the missing-outcome
  path (tilt reads all rows, $\pi$ only in the outcome half), the known mechanism (C1k, C12), the
  `tilt_propensities` filler row, `with_tilts`, `_resolve_plan`, the `LTMLE` known-mechanism path,
  `IPSINodeRow`, `CausalStudy` routing (C11) and the `ParametricGFormula` refusal: correct.
- Binary point surface (including `{level0: ...}` mappings through $\delta=f_1/f_0$): bit-identical.
- R1/R2 exact texts, pre-fit, point and node; invalid declarations still raise.
- Docs of EIF, remainder and point rate condition match plan 2.1-2.3; STE spot check of the changed
  paragraphs found no em dash joins and no new unjudged prose findings
  (`tests/unit/test_documentation_prose.py` passes).
