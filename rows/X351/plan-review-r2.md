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

## Check of rev 3

**Verdict: amend then implement.** Read at plans commit `61b49bae`, code at `581e1a3a`. Only the changes since rev 2 were read. Blockers 0, majors 0, minors 3.
The blocker is closed. The three minors are text and test fixes, and none needs another review.

**Earlier findings.** 1 is closed: no solver can now call a fit converged on a loose `tol` under a declared rule, and sections 2, 3.5 and 4 give the same cap for the test, the thresholds and `rule_ratio`.
[tol.py](evidence/tol.py) was rerun: 1.01496339 under `scaled_var` and 1.01388085 under `sample_size`, at three values of `tol` and both codings. It covers the one-step walk only. For the other solvers the code was read.
2, 4, 5 and 6 are closed. 3 is closed as to where the warning goes; its condition needs a change (R3-2).

### R3-1. Minor: a declared rule still reads `tol` in two exits, so the *Loose `tol`* test fails as written

Section 2 says that a declared rule does not read `tol` today and that the fixed cap holds "in every solver". Two exits read it, today and in the plan:

- *The stall exit of the iterative solver* (`iterative.py:1264`, and `:917` for Newton): `max|step| <= tol`. With `step_search=False` a loose `tol` ends the walk after its first step. It is also measured on raw columns, so it reads the coding.
  Run on the shipped code, `age` law, 1,000 rows, `scaled_var`, `step_bound=0.05`, fixed step: 0.546452 after 500 steps at `tol` 1e-10 and 1e-3, and 1.698114 after 1 step at 0.05. Both read unconverged and warn, so nothing is hidden.
- *The log-ratio alternation* (`targeting.py:1012`): `shift <= spec.tol`. X333's R6 keeps that `tol`. Run on 1,000 rows, binary modifier, Newton, `scaled_var`: 5 rounds and 0.128594 at 1e-10, 2 rounds and 0.128593 at 1e-3 and 0.05. That is about 6e-5 of a standard error, above the 1e-6 of section 4.

**Fix.** For a free basis under a declared rule, let the stall exit read the whitened length of the step against `min(tol, 1e-10)`. Say in section 2 that the alternation keeps `tol`, and run the log-ratio case of the test at one `tol`. Or cap both.

### R3-2. Minor: the new warning would fire on an alternation that settled

Section 3.7 warns from `projection.failure`. That field is set when the last shift is above 1e-6, whatever `tol` is (`targeting.py:1029`), while `converged` reads `tol`. In the runs above at `tol` 1e-3 and 0.05 the record holds
`converged=True` and `failure="max_iter_reached"` together, after 2 rounds. The text "did not settle" would be wrong there, for every solver and rule.

**Fix.** Warn when `failure` is set and `converged` is false. Add a settled fit at `tol=1e-3` to the test.

### R3-3. Minor: some statements hold only if X333 merges first

The plan lets this row merge first and carry R6. Only the replay test and the overlap table allow for that. Otherwise these are untrue:

- section 1: default log-ratio projections are unchanged "bit for bit";
- section 4: a targeting curve is compared "bit for bit", although R6 also changes `effect_curves.py`;
- section 5: "no study may count";
- section 7: the PR's list of moved fits leaves out default log-ratio fits;
- section 8: the order has no step for R6.

The patch is also not enough "as it stands". Its header says that it was tried on unstratified fits only, and it does not touch `effect_curves.py`. Rule and scope are in X333's plan, sections 1 and 3.3.
In 2a.1, "all converge, the log-ratio alternation included" comes from `after.py`, which applies the R6 shift (without its positive-weight filter). The text there does not say so.

**Fix.** Add one sentence to "With X333": if this row carries R6, sections 1, 4, 5 and 7 take its moves as exceptions, and the implementation covers strata and `effect_curves.py` as X333's section 3.3 says, not the patch alone. Name R6 in 2a.1. Or simply let X333 merge first.

**Other edits.** The log-ratio claims are otherwise marked as resting on R6 (2a, "The log ratio"). The hazard `G`, the fold bound, the dose flag and the controls read correctly. No other error was found.

All three are adopted in the plan (sections 2, 2a.1, 3.4, 3.7, "With X333" and 4).
