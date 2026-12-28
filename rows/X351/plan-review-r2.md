**Verdict: amend then implement**

Plan rev 2, read at plans commit `177c64f7`; code at cleverly-tmle `581e1a3a`. Reviewed 2026-12-28.
Blockers 1, majors 0, minors 3, nits 2.

Eleven of the 14 earlier fixes hold in full and two hold in part (4 and 11). Finding 9 stays open in one point, which the first review missed:
under the plan a declared rule also ends on the user's `tol`, which the shipped rule does not read. The fix is one sentence in the plan. The blocker needs a `tol` that is not the default.

Only the changed text was reviewed. Scripts marked *own* were throwaway and are deleted. All ran with `OMP_NUM_THREADS=1`.

## Earlier findings

| finding | resolved | what was checked |
| --- | --- | --- |
| 1 fold bound | yes | the per-block bound is Cauchy-Schwarz and is right. The fold bound follows by adding `K` blocks, up to a factor `√((n−1)/(n−K))`. Notation: finding 5 |
| 2 dose builder | yes | both constructors are inside `build_submodel` (`targeting.py:518`, `:535`) |
| 3 shared builder | yes | `solve_pooled` calls `effect_modification_submodel` itself (`_pooled_targeting.py:249`), so it does not get the flag |
| 4 hazard `G` | mostly | right and free of the coding at the observed level. The plan does not name that level: finding 2 |
| 5 `sample_size` | yes | `prototype.py` whitens with `fw·mask`, which is `G`. The implication `|s_j| ≤ √G_jj / n_u` is right |
| 6 `CTMLE` | yes | `ctmle_coding.py` rerun, matches the row |
| 7 labels | yes | see "Labels" below |
| 8 metric tests | yes | the reference can tell the metrics apart. One mutation is missing: finding 2 |
| 9 end of the walk | **no** | `converged` and the rank rule are now defined. "Solved is met" reads the user's `tol`: finding 1 |
| 10 step lengths | yes | the length and the 1.6 at a risk of 0.1% are right (0.05/√0.001 = 1.58) |
| 11 alternation | partly | the warning does not reach fold fits and has no test: finding 3 |
| 12 tolerances | yes | no finding |
| 13, 14 docs | yes | no finding |

## Checks without a finding

- *`converged` and `rule_ratio`.* The smaller of the joint ratio and the default statistic over `tol` is at most 1 exactly when one of the tests holds. So the two agree, given the definition of the default test.
- *The extra test can be reached.* *Own*, solver level, two columns that differ by noise of 1e-3 to 1e-9: 10 of 10 fits converged at each size.
- *Hazard `G`.* *Own*, `MSMTargets` with 4 terms, `aW` coded with `W` and with `50 + 10 W`. `h` is `direction` at each unit vector, read through `at_observed`:

  | fit | `P_n w Σ h·residual` against `_walk_scores` | `G` against `BᵀGB` | `n √(sᵀG⁻¹s)` at the two codings |
  | --- | ---: | ---: | --- |
  | 3 arms and a stochastic regimen | 1.6e-13 | 8.8e-15 | 38.587768, 38.587768 |
  | the same, 2 causes | 6.0e-14 | 8.1e-15 | 80.234474, 80.234474 |
  | the same, 2 causes, log-normal weights | 3.1e-15 | 1.5e-15 | 101.106311, 101.106311 |
  | `ratio_trim`, a static arm and a policy | 6.9e-15 | 2.4e-15 | 8.843150, 8.843150 |
  | treatment at two nodes, five regimens, weighted | 5.0e-15 | 3.4e-16 | 0.329097, 0.329097 |

  Bounded nodes and modified treatment policies are refused with `msm=` (`hazard.py:5200`, `:274`), so their scale and loss weight do not arise.
- *The flag.* I read every `build_submodel(` caller. `sensitivity/positivity.py:1121` and `sensitivity/omitted_variable.py:2015`, `:2363` read the covariate and do not solve. `_oat_stack.py:1035`, `ctmle.py:4831` and
  `_ctmle_derivative.py:287` build the group `mean`. `tmle.py` covers the pooled, fold, stratified and dose routes. The three `DRTMLE` loops are the only ones that solve with reductions: `needs_reduction` sends every
  `DRTMLE` projection there, and the log ratio is refused (`drtmle.py:464`). `_Companion.outcome_carry` (`targeting.py:1718`) builds submodels outside the loops, but only as carried columns, whose flag no step reads.
- *Labels.* *Own*, `step_bound=0.05`, 1,000 rows, two codings. Only the pooled `effect_modification=` fits of `TMLE` match a row (`T49.pooled`, `T50.pooled`). `msm=`, fold targeting, `CTMLE` and `LTMLE(msm=)` read `experimental` at both codings. So the plan's "one group of labels" is right.
- *Evidence.* `rare_rule.py`: `sample_size` 0.096 on the binary law and 0.387, 0.482, 0.400 on the others; `scaled_var` at most 0.154 against 0.161. `ctmle_coding.py`: shipped `one_step` 1.032, 0.372, 1.032; repaired 1.032 at each. `after.py`
  was rerun to its end. I read only its last five settings: all converged, spread at most 2.3e-13. These match the plan.
- *Tests.* The raw norm in the acceptance step does fail. *Own*, 20 draws a law: `n_iter` moved by up to 172 and predictions by up to 9.7e-4 under the default test. It moved nothing under `scaled_var` and nothing on the uneven-weights law,
  so this control needs the default test. The one-block bound does fail on fold fits (0.36 against 0.175).

## New findings

### 1. Blocker: a declared rule can now stop far from the solution, because it reads `tol`

Section 2 says that a rule is also met when the default test is met. The default test uses the user's `tol`. Today a declared rule does not read `tol`
(`one_step.py:221`: "`tol` is not read"; `settings.md:109`: "the tolerance of the default stopping rule"). With a larger `tol` the rule now ends the walk
early and reports `converged`. Section 3.5 also raises the thresholds and lowers `rule_ratio` to agree, so nothing shows it.

*Own*, `TMLE`, `age` law, 5,000 rows, difference scale, `targeting="one_step"`, `stopping="scaled_var"`, shipped against `prototype.install("info")`, whose test is the planned one:

| `tol` | shipped | repaired | joint ratio, repaired | steps, repaired |
| --- | ---: | ---: | ---: | ---: |
| 1e-10 (default) | 1.01461 | 1.01422 | 0.53 | 31 |
| 1e-3 | 1.01461 | 1.00556 | 3.24 | 29 |
| 3e-3 | 1.01461 | **0.93630** | 24.8 | 27 |
| 0.01 | 1.01461 | **0.69373** | 97.4 | 20 |
| 0.05 | 1.01461 | **-0.00012** | 253 | 0 |

The standard error is 0.027. Every fit read `converged=True` without a targeting warning. So "whenever it is met, today's rule is met for every column" is false, and "its residual is then at solver tolerance" is false too.
The default `tol` is not affected.

**Fix.** Under a declared rule, use `min(tol, 1e-10)` in "solved is met", in the raised thresholds and in `rule_ratio`, on all three walks. Say so in section 2.
Test: a declared rule gives the same fit at `tol=1e-10` and `tol=0.05`. Mutation: the raw `tol`.

### 2. Minor: the plan does not say which level's row enters the hazard `G`

`direction` returns `(n, T, L, J)`: one row for each treatment level, or for each path. The score reads only the observed one (`_observed`, `at_observed`, `hazard.py:735`). The text sums over nodes and causes and says that
`direction` "gives `h_m`". A sum over all levels is also free of the coding, so the coding test passes, but the rule is looser. *Own*: the ratio falls from 38.6 to 20.2 with three arms, from 8.8 to 5.8 with a trim, and from 0.33 to 0.10 with two nodes.

**Fix.** Write "read at the unit's observed level through `inputs.at_observed`". Add the sum over levels to the mutations of *The metric itself*, and say that its reference covers the hazard ratio. A cheap check: `P_n w Σ h·residual` equals `_walk_scores`.

### 3. Minor: the new warning of the alternation does not reach fold fits and is not tested

Section 3.7 puts it at `targeting.py:1010`, in `solve_with_projection`. A fold fit calls that function with `warn=False` (`tmle.py`, `_solve_projection`, `one_fold`) and joins the failures of the folds afterwards. A warning that respects `warn` is
never shown there. One that ignores it is shown once per fold. Section 4 has no test of it.

**Fix.** Warn once in `_solve_projection`, from the joined record. Test a pooled and a fold fit whose `beta` cycles.

### 4. Minor: the raw-norm control passes on some settings

See *Tests* above. **Fix.** Pin that control to the default test on the rare-outcome or poor-overlap law.

### 5. Nit: `n_u` has two meanings in the fold bound

It is "the units of the block" and then the units of the whole fit in `√K / log(n_u/K)`. The cap of 10 is also missing there. **Fix.** Write `√K / min(log(n/K), 10)` with `n` the units of the fit.

### 6. Nit: dropping the flag in the dose fitting constructor changes no fit

`solve_one_step` tests `submodel.free_basis` on the outer submodel. So the mutation at `:518` fails only a direct check of the attribute. **Fix.** Say that, or set the flag once on the outer submodel.

## Remediation (plan rev 3)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted: a declared rule reads `min(tol, 1e-10)` in the test, the raised thresholds and `rule_ratio`. Checked with [tol.py](evidence/tol.py): one number at three values of `tol` | 2, 3.5, 4 |
| 2 | adopted, with the mutation and the check against `_walk_scores` | 2, 4 |
| 3 | adopted: one warning in `_solve_projection`, two tests | 3.7, 4 |
| 4 | adopted | 4 |
| 5 | adopted | 2 |
| 6 | adopted: the flag is set on the outer submodel only | 3.1, 4 |

Rev 3 also hands the stopping rule of the log-ratio alternation (D4 of rev 2) to X333, as its rule R6.
