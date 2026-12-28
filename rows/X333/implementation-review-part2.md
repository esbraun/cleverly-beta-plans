# X333 implementation review, second part (R1, R4)

**Verdict: needs another review after fixes.** 1 blocker, 1 major, 4 minor, 2 nits.
Read `git diff 56342e9b...x333-part2` at `bcfee24b`, plan rev 6, `pr-body-2.md`.

## Findings

### B1 (blocker). A singular fold's fluctuation is solved on the singular covariate, so the reported estimate can move by up to 1.08 standard errors with the coding

`estimators/targeting.py` (`solve_with_projection`) reduces only the projection to independent columns. The
fluctuation of that fold still takes every column, on all four axes (`tmle.py`, `_solve_rows` and `solve_submodel`).
Its Hessian is singular, and `_solve_step` (`fluctuation/iterative.py:1508`) uses the pseudo-inverse only when
`np.linalg.solve` raises. Rounding usually leaves the Hessian just nonsingular. The step is then about 1e13 to 1e14,
and its predictions lose their digits, or the line search fails and the fold is not targeted at all.

With one term `V` alone the predictions survive, which is the only shape the tests use. With a second, continuous
term they do not. Trial: `missing_fold()`'s design (300 rows, fold 0 without the feature, both arms in every other
fold), plus `U ~ N(0,1)` in the model, `LinearRegression`, `DummyClassifier`, `q_bounds=(0, 20)`, 12 seeds. Largest
move of the last coefficient per block from its value at 0/1, in standard errors:

| axis | 1/0 | 5/6 | 20/23.4 | 37.2/41.9 | 60/61 | seeds of 12 past 1e-4, worst coding |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| difference | 3e-14 | 0.032 | 0.019 | **1.08** | 0.003 | 4 |
| log ratio | 3e-11 | **0.76** | 0.089 | **0.76** | 0.062 | 10 |
| `msm=` identity, `a:V` and `a:U` | 4e-13 | 0.077 | 0.015 | 0.058 | 0.109 | 7 |
| `msm=` log, the same terms | 6e-15 | 0.074 | 0.014 | 0.053 | 0.102 | 7 |

Pooled targeting on the same data moves by at most 4e-10. A propensity that varies with `W` gives the same picture
(up to 0.16). At coding 1/2 the fits agree.

- Difference, seed 6: the coefficient of `U`, which has nothing to do with the rare feature, is 0.5763 at 0/1 and
  0.4488 at 37.2/41.9, at a standard error of 0.117. Both read `influence_curve`, so **both ship an interval**.
- In the worst cases a `ConvergenceWarning` says that 1 of 5 folds did not converge. The identity `msm=` case (0.01
  standard errors, `epsilon` 1.1e14) reads `converged=True` and warns of nothing.
- On the log ratio the fold's projection is `converged=False` (shift 1.3e-3 at shift 5), also without a warning.

`msm=` fits of this kind raised at `56342e9b` and now report. Contrast fits at these codings already reported the noise.
It contradicts `msm-projections.md` ("the estimate then does not depend on how the modifier is coded, beyond the
solver's tolerance"), the PR body and plan section 2a.4, whose stated consequence is that reporting is wrong. Here the
cause is numerical and can be repaired: the span argument itself holds.

**Fix.** Solve a singular fold's fluctuation on independent columns (or by a truncated solve in unit-diagonal scale)
and record 0 for the others. I tried the second: in `_solve_step`, scale the Hessian to a unit diagonal and, when its
smallest eigenvalue is below 1e-10 of the largest, invert only the larger ones. On the 12 seeds with
the propensity that varies with `W`, where the moves reached 0.16, the largest falls to 1.8e-10 and no convergence warning
is left. I did not rerun the constant-propensity table with it. In that trial, fits with a nonsingular Hessian keep `np.linalg.solve`. A change limited to singular
folds in the fold path is safer than one in the shared solver, which hazard and pooled fits read.
By R2 and R3 together, a pooled or stratified update that passes is nonsingular, so I expect no sibling there.

**Tests to add.** The four axes with a second continuous term, at 5/6, 37.2/41.9 and 60/61, over several seeds,
comparing every slope with its value at 0/1 at `rel=1e-6`, and asserting that every fold converged.

### M1 (major). No test sees the numerical effect of the independent-columns step

Mutation: keep every column in a singular fold (`kept = kept or independent_columns(...)`). One test of 82 fails, and
only at the assertion that the recorded `beta` is `NaN`; every comparison of estimates still passes. The plan gives the
step one purpose, to stop the alternation from reading an arbitrary `beta`, and nothing holds it. The tests of B1 on the log ratio
should fail under this mutation; confirm it.

### m1 (minor). Repeats where only some draws have such a fold

3 repeats, one singular fold in repeat 1 (`random_state=0`, 14 rare rows, log ratio):

- `cv_targeting.fold_evaluated` and `variance` drop the projection, but `fold_estimates` keeps it, since it describes the first
  draw. `msm-projections.md` says that all three leave it out, and the PR body says `cv_targeting` "no longer holds the
  projection when some fold does not identify it".
- A second warning follows, from `median_estimates`: "... estimated in some cross-fitting repeats but not in all of them (a draw whose
  targeting step failed, or a fold with no units in the conditioning arm), so it is omitted from the median report".
  Neither cause applies, and the headline, which is a median too, is not omitted. Name this cause and
  the fold-evaluated report.

The headline and its status are right, and the first warning names the fold and the repeat correctly.

### m2 (minor). "does not vary" can be false when a fold holds the feature at weight 0

`folds_without_projection` reads rows of positive weight. A fold whose only rare rows have weight 0 is reported as "['V'] does not
vary in validation fold 0", though it does. Say "over the rows of positive weight" on a weighted fit.

### m3 (minor). The weight-0 fold is repaired for projections only

On an ordinary fold-targeted fit with a weight-0 fold, unchanged from the base: `estimands=("ate",)` puts `nan` in
`cv_targeting.fold_evaluated["ate"]` behind a bare `RuntimeWarning`; `("att",)` raises `ZeroDivisionError: Weights sum
to zero`. `_solve_by_fold` now handles such a fold for every group, but the report loop skips it only when
`model is not None`. Skip a weightless fold for every group, with the same warning. The warning's words "the
projection has no unique solution" would need a second form.

### m4 (minor). Docs placement and scope in `msm-projections.md`

- The new subsection was inserted before the last paragraph of "Rows that identify a point-treatment model". "A few rows in
  the cell satisfy the rule, and the interval can still cover below its level there" now closes the fold subsection,
  where "the cell" and "the rule" have no referent. Move the subsection below it.
- After B1, the coding sentence still needs its conditions: learners that do not read the units, no separated cells of a binary outcome, and
  one split. The default ridge `LogisticRegression` moves the slope by 0.0076 standard errors at 37.2/41.9. Under `repeats=` an
  intercept that a shift mixes with a slope can move (plan section 2). Plan section 7 asks
  `conditional-effects.md` for one sentence on repeats; I did not find it.

### Nits

- n1. "['V', 'a:V'] does not vary" and a list of several folds joined with "there": a plural verb and "in those folds".
- n2. When the projection is the only target, `cv_targeting.summary()` prints an empty table and note text
  about "the fold-averaged estimate". One line saying that it was omitted would help.

## Row checks

1. The fold's fitted log ratio is free of which columns are kept, and the test on `phi' beta` over the full design is right. The
   covariate is not free in practice, because the fluctuation that feeds the projection is not (B1). The fold judged singular is the same
   as the one left out: both use `unidentified_terms` on the same Gram matrix. For contrasts there is no unscaled rule in either place. No finding.
2. Zero-weight record, for both scales, the `msm=` links and the ATE: `summary`, `score_check`, the declared rules, `one_step` and the dose arms read it
   without error. The mass-weighted `epsilon` ignores it, and the pooled rule ratio takes 0. Best iterate, step
   bound and plots I read for only, and did not run. Ordinary fits: m3.
3. No fold report can reach `_UnidentifiedProjectionError`: every fold that `MSMSet.subset` would refuse is skipped first, strata with fold
   targeting are refused, and a replicate builds none. No finding.
4. Seven settings (ATE/ATT/ATC, RR/OR, fold-evaluated by fold and pooled, plain pooled, repeats, clusters with weights), 12
   replicates each: estimates, variances, statuses, bootstrap errors, intervals and draws have the same bytes at both commits.
   Two-phase and case-control forward both keywords; C-TMLE and Riesz pass `**kwargs`; IPTW names them. Read, not run, for those five. No finding.
5. m1.
6. Broader than the evidence: B1, m4.
7. True for several folds, and a projection is always dropped whole, so the list is never uneven (other
   estimands beside a projection are refused). Exceptions: m2, n1.

## Verified, no finding

- Plan conformance of R1 and R4 apart from the above. The listed differences from the plan are sound.
- Mutations that fail as they should: `NaN` coefficients removed (1 test), `fold_report` ignored (1), a weight-0 fold solved as
  usual (12), the unscaled rule skipped (1).
- `V` alone in the model, 12 seeds, six codings, five axes, varying propensity: at most 2.3e-10 standard errors. Eight more seeds with
  gaussian and binary outcomes, and the logit link: at most 1.4e-7.
- `tests/unit/test_projection_fold_rank.py` and `test_sweep_coverage.py`: 92 passed. No exemption added.
- `docs_impact --base 56342e9b --worktree --body-file`: PASS; both waivers are true. `ruff check` and `ruff format --check`: pass.
- No learner is added to `src`. Not run here: mypy, `nox -s docs`, the static tier.

PR body: correct "its covariate does not depend on the coding", the coding claim and the `cv_targeting` line after B1 and m1.

## Remediation (cleverly-tmle `3c454333` on `x333-part2`)

| finding | what was done |
| --- | --- |
| B1 | fixed. A submodel whose fitted rows leave the columns dependent carries `singular=True`, set per fold for the projection groups only, and `_solve_step` then solves in unit-diagonal scale without the zero eigenvalues. The review's design at 8 seeds and 6 codings: at most 2.9e-10 standard errors, no fold unconverged. Fits without such a fold keep the same bytes |
| M1 | fixed. The new test beside a continuous modifier fails on the log ratio when every column is kept (up to 0.057 standard errors) |
| m1 | second warning removed; docs and PR body say what `fold_estimates` describes |
| m2 | fixed, with a test |
| m3 | not changed: it is on main, on fits without a working model, and outside this row's plan. To be opened as its own row |
| m4 | subsection moved, conditions added, repeats sentence added in the same place |
| n1 | fixed |
| n2 | not changed: a dropped ATT prints the same empty table |
