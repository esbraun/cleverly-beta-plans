# X106 part K2c design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K2/K2c-plan.md` rev 1. Binding context, not reopened: `rows/X106/K2/comparison-plan.md`
(sections "Penalized path", "K2c exact speedups", "Rev 2.1"), `rows/X106/plan.md` rev 3 sections
2.1, 2.2, 2.4 and 3.11 K2, `external-review/scaling-assessment-2026-11-14/review-procedure.md`, and
the owner's fixed decisions (the library owns the path's scaling; an optional glmnet accelerator
extra is allowed; glmstar, GPL-2.0-only, is the binding; the built-in solver also gets faster).
Evidence read: `evidence/k2c-stage0/` (all six files) and
`evidence/2026-11-18/k2c-libraries/RESULTS.md`, `SURVEY.md` and the glmstar bench scripts. Code:
cleverly-tmle main `1231ef9`. Reviewer: Opus design review, 2026-11-18.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| subpart | verdict | gating findings |
| --- | --- | --- |
| K2c-1, faster built-in solver | REVISE | 1, 3, 4, 5, 6, 7, 8, 9, 10 |
| K2c-2, optional glmstar accelerator | REVISE | 2, 5, 6, 7, 9, 10, 11, 12, 13, 14 |

Counts: **blocker 0, major 14, minor 12, nit 4.**

No finding blocks the design. The plan's direction is sound, and both subparts can reach READY
with corrections to text, thresholds, witnesses and scope. Several of the corrections are factual
(findings 3, 4, 7 and 12), so the implementer should not start from rev 1's text.

## How the checks were made

Code reading at `1231ef9`, plus three short correctness checks in the project venv (Python 3.13,
NumPy 2.5.4), with no timing. glmstar is not installed in this container, so nothing here runs it.

- **Null-gradient shortcut.** On a binary fixture (n = 3,000, p = 4, unit and lognormal weights),
  `penalty_path(x, a, w, default_penalty_grid(x, a, w)[:3])` returns `constant is not None` at the
  first penalty only. The shortcut fires because `grid[0]` and `_Problem.null_gradient()` are two
  bitwise-equal computations of the same number.
- **Layout and that equality.** Over 200 seeds (n = 5,000, p = 20, lognormal weights),
  `_null_gradient(np.asfortranarray(z), w, y)` differed in bits from `_null_gradient(z, w, y)` in
  179 cases.
- **Committed replay inputs.** I read the column lists of the replicate parquet files of
  `ctmle_sequences`, `ctmle_derivative` and `option_patience`, and the heads of
  `property-selection.csv`, `chosen-penalties.csv` and `r-selection.csv`.

## Findings

### 1. Major (K2c-1). The acceptance thresholds contradict the stage-1 gate and the path's share of the fit

The probe law that `lasso_default` fits has four covariates (comparison-plan.md "Stage-0 profile":
"four normal covariates"), so P1 is a p = 4 cell. The path is 42 to 46 s of a 120.5 s fit after
K2a (comparison-plan.md "Penalized path"), a share s of 0.35 to 0.38. A fit ratio of
`1 / (1 - s (1 - 1/r))` at least 1.10 needs a path ratio r of 1.31 (s = 0.38) to 1.35 (s = 0.35).
The gate admits implementation at 1.10x on the p = 4 path (K2c-plan.md:71-72), which projects to a
fit ratio of about 1.04. A prototype that passes the gate therefore cannot pass P1. P2's threshold
(1.25 on the p = 20 path, K2c-plan.md:97) equals the gate value. Plan 2.2 sizes n from the margin
`log(pilot ratio) - log(threshold)`; a candidate that only just clears the gate leaves no margin,
gives no n, and is REVISE. Stage 0 itself measured 0.99x at p = 4 for every bitwise variant
(`proto.log` lines 1 to 4) and found `objective`, `_cd_class` and `_hessian_parts` each about a
quarter of the p = 4 time (`profile_p4.txt`), so active sets and strong rules, which save work only
when p is large, will move p = 4 little. The gate also names no measurement method.

Fix: state the gate as the projected public-fit ratio, `1 / (1 - s (1 - 1/r))` with s measured on
the baseline, and require it to clear each acceptance threshold by the margin plan 2.2 needs at the
pilot SD (about 10% at the K2 pilots' SDs). Name the measurement (for example, the median of five
alternating in-process runs per variant, threads 1). If p = 4 cannot project to 1.10 at fit level,
move the primary claim to a public lasso fit at p = 20 and keep p = 4 as a nonregression cell (see
the answer to question 4).

### 2. Major (K2c-2). G1's threshold of 1.50 is above the ratio the evidence predicts

With the survey's 3.7x on the binary p = 4 path including the polish (SURVEY.md, glmstar row) and
the same share s, the fit ratio is `1 / (1 - 0.38 x 0.73) = 1.38` at best and 1.34 at s = 0.35. The
cap with a path of zero cost is `1 / (1 - 0.38) = 1.61`. Because K2c-2 is built on K2c-1
(K2c-plan.md:167-168), the built-in arm of G1 is the faster K2c-1 solver, which shrinks the share
further; at a K2c-1 path ratio of 1.3, G1's expectation falls to about 1.28. Under plan 2.2 a pilot
ratio at or below the threshold is REVISE, so G1 as written is set to fail.

Fix: derive G1 from the same projection, using the K2c-1 head as baseline, and fix it before any
pilot (1.20 is defensible and matches the practical scale plan 2.2 uses). Keep G2 (path at p = 20,
at least 2.0), which the survey supports.

### 3. Major (K2c-1). "`_mle` is not touched, so the sensitivity refit stays bitwise" is false

`_mle` calls `_hessian_parts` (`_l1_logistic.py:575`), `problem.objective`
(`_l1_logistic.py:572, 586, 597`) and `problem.kkt` (`_l1_logistic.py:591-593, 608`). Candidate
changes 3 (F-ordered designs in `_hessian_parts`) and 4 (fewer objective evaluations) edit exactly
those helpers. Any bit change there moves the penalty-0 fit, which is (a) the sensitivity refit
`L1Logistic(0.0)` (`omitted_variable.py:1152`), (b) the last candidate of every default-grid lasso
fit, which the package often selects (`r-selection.csv` row 1: `package_selected` 21 of a 22-value
grid), and (c) the partner of a derivative pair chosen at the last index
(`nearest_neighbour`, `_l1_logistic.py:799-823`). The `kkt` comparisons inside `_mle` are also
exact acceptance tests (M1).

Fix: either keep `_mle` on bitwise copies of the helpers it calls today (and name them), with a
witness that hashes `_mle`'s output on binary, weighted and three-class fixtures against the
baseline, or drop the bitwise claim and add penalty 0 and the sensitivity refit to the M1 (b)
declaration and the replay.

### 4. Major (K2c-1). The null-gradient shortcut depends on two computations being bitwise equal, and change 3 can break that

`default_penalty_grid` sets `grid[0] = top` from its own standardized `z` (`_l1_logistic.py:317-322`).
`penalty_path` then takes the constant fit when `null_gradient <= penalty`
(`_l1_logistic.py:684`), with `null_gradient` from `_Problem.z` (`_l1_logistic.py:359, 380-383`).
For an in-sample default-grid path the two numbers are equal only because the arithmetic is
identical; my first check confirms the shortcut fires at `grid[0]` on unit and weighted fixtures.
The second check shows an F-ordered `z` changes the null gradient's bits in 179 of 200 cases. If
change 3 reaches `_Problem.z` or `_null_gradient`, about half of in-sample fits would solve at
`grid[0]` instead of taking the shortcut, so `fits[0].constant` becomes `None` and a coefficient
of order 1e-17 can enter, which changes candidate 0's `path` entry in the selection record. The
plan says the shortcut is "unchanged" (K2c-plan.md:76) without saying what keeps it so. The
existing assertion `fits[0].constant is not None` (`tests/unit/test_ctmle_candidate_sequences.py:302`)
runs on one design and would catch this only by chance.

Fix: state that `_Problem.z`, `_standardization`, `_null_gradient` and `default_penalty_grid` stay
bitwise, and confine layout changes to local copies inside `_hessian_parts` and `_cd_class`. Add a
witness that asserts `grid[0] == _Problem(...).null_gradient()` bitwise on binary, weighted and
three-class fixtures, and a mutation control that F-orders `_Problem.z` and must fail it.

### 5. Major (both). The M1 (b) list of comparisons fed by the path is incomplete

K2c-plan.md:78-81 lists the selection `risk == risk.min()`, the indexed path's stop, the
derivative strategy's penalty choice and the KKT acceptance. The code has more exact comparisons on
these floats:

- **Active-set membership.** `L1Fit.active` is `coef != 0.0` (`_l1_logistic.py:116-120`). The lasso
  branch unions it over folds (`ctmle.py:4754`) into the record's `path`
  (`ctmle.py:4663`), which feeds `selected_covariates`, `dropped` and the summary. A coefficient on
  the boundary `|gradient| = lambda` can be exactly zero under one solver and of order 1e-12 under
  the other, both within KKT 1e-10.
- **The indexed path's argmin in every pass**, `choice = int(np.argmin(scores))`, not only the stop
  `scores[choice] > best` (`ctmle.py:5309-5311`).
- **The final step's argmin** (`ctmle.py:4830-4832`).
- **The patience counter** (`_cross_validate_patient`, `ctmle.py:5059-5135`).
- **`cv_penalty`'s first minimum** (`_l1_logistic.py:796`) and the null-gradient shortcut
  (finding 4).
- **The refusal status itself**, raised from the KKT test at `_l1_logistic.py:700-712`.

Fix: list every one, say for each whether it stays bitwise or is under the δ contract, and make the
replay require exact `path` tuples, `selected`, `final`, `stopped_at` and refusal statuses.

### 6. Major (both). The M1 (b) witness cannot fail as written, δ is not derived, and no replay tolerance is declared

"The witness counts ... the decisions within δ = 1e-9 relative of a tie" (K2c-plan.md:80-81) is a
count, not a test. δ is not tied to the size of the perturbation the solver change actually puts
into the risks, so the count can be zero while flips happen at gaps of 1e-8. The plan defers the
estimate and SE tolerance to "testing-strategy.md's float tolerance" (K2c-plan.md:91-92), but that
page states no number. It says "Declare any numerical replay tolerance before fitting"
(`docs/development/testing-strategy.md:108`). Plan 2.1's default for mode E (1e-12 relative) will
not hold for a solver that differs below 1e-10 in the gradient. Finally, the committed artifacts
hold selections but not margins (`property-selection.csv`, `chosen-penalties.csv` and
`r-selection.csv` carry the chosen index only; the replicate parquets carry estimates only), so the
near-tie keys can only come from a baseline pass, which the plan does not budget.

Fix: in stage 1, measure the largest change the candidate causes in each compared quantity (risks,
`cv_penalty` risks, final-step losses, estimates, SEs) on the fixtures, set δ and the float
tolerance to a declared multiple of it (for example 10x), and write both down before the replay.
Make the witness assert that every decision with margin above δ agrees exactly, and add a positive
control (a fixture with a constructed near tie) that proves the counter sees a tie. State how near
ties are found: a baseline pass over every committed key of each study, with its cost, and the
runner-thread rule if it exceeds 90 minutes.

### 7. Major (both). The reader table misstates the derivative reader and omits the `L1Logistic` learner

The table says the derivative strategy calls `penalty_path` "on two penalties per fold" with
positive penalties (K2c-plan.md:27). With `lambdas=None`, `cv_penalty` fits the full default grid,
101 penalties ending at 0, once per inner fold of every outer training set
(`ctmle.py:3517-3528`, `_l1_logistic.py:781-790`). That is the derivative fit's dominant path cost,
and it runs `_mle` at penalty 0 in every inner fold. The pair itself can include 0
(`nearest_neighbour` returns `len - 2` at the last index, `_l1_logistic.py:804`), and
`penalty_path` then solves `(grid[-2], 0)` (`ctmle.py:3530`). A fourth reader is missing:
`L1Logistic(penalty > 0)` as a learner, which calls `penalty_path` on a one-value grid
(`_l1_logistic.py:861-863`) and therefore `_solve`. The registered `binary_learners` scenario builds
its candidates that way (`tests/studies/canonical_ctmle_sequences.py:790, 794`).

Fix: correct the table: derivative reads the full grid through `cv_penalty` (penalty 0 included) and
the pair (penalty 0 possible); `L1Logistic` at any penalty is a reader of K2c-1. State whether
`l1_solver=` reaches `L1Logistic` (the plan implies not; then K2c-2 must not claim it).

### 8. Major (K2c-1). The replay list misses rows that read `_solve`

The list (K2c-plan.md:83-88) has the lasso cells of `canonical_ctmle_sequences.py` and
`ctmle_sequence_properties.py`, `_option_patience_laws.py`, and four derivative modules. Missing:

- the `binary_learners` cells of `canonical_ctmle_sequences.py`, whose `PropensityArrays` come from
  `L1Logistic(penalty=...)` fits (`canonical_ctmle_sequences.py:766-797, 828-835`), part of the
  validation-grid row "C-TMLE candidate sequences"
  (`docs/technical-reference/method-evidence/validation-grid.md:48`);
- the `lc2_learners` stream of option patience, which reuses those arrays
  (`tests/studies/_option_patience_laws.py:388`), part of the "Patience on the cross-validated
  C-TMLE path" row (`validation-grid.md:97`).

`_option_patience_laws.py` is a laws module; the studies are `canonical_option_patience.py` and
`option_patience_properties.py`. `ctmle_sequence_properties.py`'s lasso cells include the
`multi_arm` pair, so the three-class path is in scope.

Fix: add both learners scenarios, name the study modules, and say that K2c-2's replay covers only
the lasso and derivative cells because `l1_solver=` does not reach `L1Logistic`.

### 9. Major (both). Two of the mutation controls cannot fail

- **Weights (K2c-2).** "With the weights left unnormalized, KKT fails before the polish"
  (K2c-plan.md:159). glmnet normalizes the weights internally (SURVEY.md:65: "weights normalized
  internally"), so its solution does not depend on their scale, and this mutation leaves KKT
  unchanged.
- **Confirming sweep (K2c-1).** Each `_cd_class` call would start with a full sweep, `_descend`
  calls it again on every outer step (`_l1_logistic.py:449-454`), and `_solve` repeats
  descent and polish until the full KKT test passes (`_l1_logistic.py:617-622`). Without the
  confirming sweep, a late-entering coordinate is picked up on a later call, so the final KKT test
  passes and the control survives.

The strong-rule control is likely to fail, but not in the way the plan says: with the violator
re-check removed, the same skip set recurs in every round, so `_solve` exhausts `_MAX_ROUNDS` and
raises `L1ConvergenceError`. It does not "return a wrong active set".

Fix: for the mapping, use mutations glmnet does not absorb: unit weights on a weighted fixture, a
row permutation of the weights, flipped class labels, the raw instead of standardized columns, a
penalty scaled by n, and the multinomial coefficient axes swapped on a fixture with p different
from K. Each must fail the pre-polish KKT. For the confirming sweep, test `_cd_class` directly:
on exit, the quadratic subproblem's own optimality residual must be below its threshold on a
fixture built so that a coordinate enters only after the active set settles. For the strong rule,
assert both that the fixture's rule discards at least one coordinate that is active at the solution
(positive control) and that the mutated solver raises.

### 10. Major (both). The witnesses skip the hard cases the procedure names, and refusal equality is not guaranteed under the option

The procedure's solver row asks for "near-collinear designs, separation, weighted objectives,
rare/constant outcomes, KKT and convergence boundaries, selection ties and nonzero scores"
(review-procedure.md, "Review semantics" table). The witnesses (K2c-plan.md:101-107, 154-160) use
binary, weighted, three-class and a grid ending at 0. None is near-collinear, quasi-separated, rare
in one arm, has a constant column on a fold, zero weights, a class absent from a fold, or p > n
(where the grid ratio becomes 1e-2, `_l1_logistic.py:320`, and glmnet's `pmax` can stop a path).
These are where a reordered descent (change 4 accepts unit steps without an objective test) or a
polish started from glmstar's point can fail where the built-in warm start succeeds, which changes
a refusal, a discrete output the M1 contract requires to be exact. K2c-2 says the refusal "and its
text are unchanged" (K2c-plan.md:137) but not that it fires on the same inputs.

Fix: add those fixtures to both subparts' witnesses, each comparing refusal status and decisions
with the baseline. For K2c-2, state that a penalty whose polish from glmstar's point does not reach
1e-10 reruns that path with the built-in warm start before any refusal, so `L1ConvergenceError`
fires exactly when the built-in solver would raise it.

### 11. Major (K2c-2). The fallback catches too much, and the adapter contract leaves out settings the survey needed

"A glmstar failure (an exception, non-finite output, or a path shorter than the grid) falls back to
the built-in solver" (K2c-plan.md:138-139). glmstar released 11 versions between 2026-10-08 and
2026-10-28 and "its API is moving" (SURVEY.md, glmstar section). Treating every exception as a
numerical failure turns an API break (a renamed `FastNetControl` field, a changed `coefs_` layout,
an `AttributeError`) into a permanent, recorded but quiet loss of the speedup, and the single CI job
on the locked version cannot see a new release. The contract also omits what the survey passed:
`FastNetControl(thresh=1e-14, maxit=10**8, fdev=0.0, devmax=1.0)` (SURVEY.md:110;
`bench_glmstar.py:12`). glmnet's defaults stop the path early on `fdev` and `devmax`, which would
make "path shorter than the grid" routine. `MultiClassNet` returns `coefs_` as
`(n_lambda, p, K)` although its docstring says `(n_lambda, K, p)` (SURVEY.md:111-112), so a shape
check is needed.

Fix: fall back only on a declared list of numerical outcomes (glmnet's non-convergence code, a
truncated path, non-finite output, polish failure as in finding 10). Let import errors, identity
mismatch, `TypeError`, `AttributeError` and shape mismatches raise with the glmstar version and the
install command. Pin the control settings and the `maxit` in the contract, with a reason for
`maxit`. Assert every returned array's shape and class order. Emit a warning on a fallback as well as
recording it. Run the CI job at both the locked and the latest resolution, as the 3.13 test row does
for other libraries (`.github/workflows/ci.yml:100-109`).

### 12. Major (K2c-2). The refusal mechanism the plan names does not work, and the public surface is not inventoried

K2c-plan.md:114-115 says the other strategies refuse `l1_solver="glmnet"` "as a selector-only
setting, as they refuse other selector settings". `_selector_only_overrides` runs only for
non-selector strategies (`ctmle.py:2560`), that is `"oat"` and `"derivative"`; `"greedy"`,
`"ordered"`, `"discrete"` and `"learners"` are selector strategies (`ctmle.py:446-448`) and would
not be refused, while `"derivative"`, which reads the option, would be. The precedent that fits is
the `lambdas=` check (`ctmle.py:2476-2479`). The derivative strategy with `treatment_candidates=`
runs no path (`ctmle.py:3536-3567`) and must refuse the option too. The plan also names only `CTMLE`.
`CollaborativeTMLEMethod` restates every C-TMLE keyword (`methods.py:1651-1664`) and translates
them in both branches of `estimator_kwargs` (`methods.py:1680-1748`), and it is the entry point the
user guide documents for the lasso strategy (`docs/user-guide/methods-learners.md:194`).
`SurvivalCTMLE` names every point C-TMLE keyword it refuses (`longitudinal/collaborative.py:1871-1880`,
with its test table at `tests/unit/test_survival_ctmle.py:1002-1027`). The derivative strategy's
record is `CTMLEDerivativeFit` (`ctmle.py:1696`), not `CTMLESelection`, so "the C-TMLE selection
record gains `l1_solver`" (K2c-plan.md:140) misses it.

Fix: add a dedicated constructor check modelled on `lambdas=` (lasso and derivative with the lasso
source only), the facade field and its two translations, a `SurvivalCTMLE` refusal and its table
row, and the record fields on both `CTMLESelection` and `CTMLEDerivativeFit`. Write the option's
M11 row (plan.md:218-222) with the error class and the sweep test that pins it.

### 13. Major (K2c-2). The plan does not say what support label a `l1_solver="glmnet"` fit carries

The support key records "the options that change the estimator's arithmetic" (`_support.py:345-363`),
and `_option_support.py:7-17` says a declared option either lands on the row of the study that
measured it or reads experimental. The plan says the option changes no default row and that "the
option's own evidence is the replay" (K2c-plan.md:171), but not whether `l1_solver` enters the key.
If it does, every glmstar fit reads experimental, which the docs must say. If it does not, the glmstar
fit inherits the lasso and derivative rows on the strength of the decision-equivalence replay, which
is a support decision the plan should state, with the replay as its evidence.

Fix: declare one of the two before implementation. I recommend leaving it out of the key, because the
option solves the same objective to the same KKT tolerance, and stating that the inheritance rests on
the replay of finding 8's lasso and derivative cells under the option, with any near-tie flip
reported in the option's evidence.

### 14. Major (K2c-2). N1 will fail on resident memory, which the plan does not bound

The import is lazy, at fit time (K2c-plan.md:119), and pulls in pandas, statsmodels and matplotlib
(SURVEY.md:106). That lands in the fit stage, whose incremental RSS plan 2.2 bounds at 1.05 with a
20 MiB floor at 10k. K2c-2's N1 states only the time bound (K2c-plan.md:151-152). statsmodels and
matplotlib alone add tens of MiB, so the default RSS rule will fail, or will be silently dropped.

Fix: before runs, either measure the RSS bound with the import moved to a separate stage marker
(and report the import's RSS beside it), or declare a larger opt-in RSS allowance with its reason.
Say also that with `n_jobs > 1` every worker process pays the import.

### 15. Minor (K2c-1). The F-ordered speedup has no evidence file

"Faster (1.19 to 1.42x at p = 20)" (K2c-plan.md:49-50) is not in `proto.log` or any stage-0 file;
`proto.py`'s variants all keep C order or a contiguous transpose. Fix: commit the script and log that
measured it, or mark the number as unrecorded.

### 16. Minor (K2c-1). The strong rule is underspecified at the edges

The sequential rule needs `lambda_{k-1}` and the gradient there. That is undefined for the first
penalty below the null gradient when the grid is fixed on the analysis sample and fitted on a fold
(`ctmle.py:4325-4334`), for the derivative pair solved cold, and for `L1Logistic`'s one-value grid.
Fix: use the basic strong rule with `lambda_max` (the fold's own null gradient) in those cases, say so,
and state the per-(j, k) form for the ungrouped multinomial.

### 17. Minor (K2c-1). The 1e-8 coefficient tolerance is not well defined for every fixture

The module states that under K > 2 classes "only predictions are compared"
(`_l1_logistic.py:19-21`), because a common shift across classes is not pinned down by the loss and,
for an even number of classes, not by the L1 penalty either. On near-collinear fixtures the KKT
residual bounds the coefficient distance only through the smallest curvature, so 1e-8 can fail with
no defect. See the answer to question 2.

### 18. Minor (K2c-2). The plan's polish rate is the binary one; the multinomial case polishes every penalty

The survey polished 11 to 12 of 99 penalties on binary data, but all 99 on three-class data, with a
median KKT of 6.1e-9 and 1.9x overall (SURVEY.md:56). The weighted case's max KKT was 1.0e-9 with no
polish run (SURVEY.md:55). Fix: state both rates, and give the three-arm lasso cell a nonregression
bound (upper bound at most 1.10) instead of descriptive status, since a polish-dominated path can
lose to the warm-started built-in on another law.

### 19. Minor (both). Record, summary and serialization details are open

Each branch fits several paths (outer folds, or nested inner folds plus the full-training fit,
`ctmle.py:4706-4730`), so "per branch, the number of penalties the polish re-solved" needs a stated
sum. The fallback needs its own field with a reason, not only a changed `l1_solver` value. Say that
under `repeats=` the fields describe the first draw, as K2b's do (`ctmle.py:1308-1309`). Decide
whether the summary prints anything: rule 3 of "Write a summary" leaves library bookkeeping out
(`docs/development/contributing.md:178-180`), but a fallback that cost the user the speedup is
arguably a note. Confirm that assessment cache keys read the new keyword. Results pickle the
constructor settings, so a result fitted with the option and loaded where glmstar is missing must
refuse only when a refit is attempted. Check availability at fit, not at construction.

### 20. Minor (K2c-2). Documentation and the prose procedure are not planned

The plan says only that "the option's documentation" states agreement to tolerance
(K2c-plan.md:146-147). Fix: name the pages (`docs/getting-started/installation.md:17` and
`README.md:46` for the extra and its license, `docs/user-guide/methods-learners.md` near line 167 for
the data-scientist reader, `docs/technical-reference/collaborative-tmle.md` for the contract),
the numpydoc entry of the new keyword on `CTMLE` and `CollaborativeTMLEMethod`, `python -m
tests.prose` with the ledger, and `nox -s docs`.

### 21. Minor (K2c-2). The extra's effect on the lock and the tooling is not checked

uv resolves all extras into one `uv.lock`, so glmstar's own bounds (it depends on statsmodels, coxdev,
scatter-smooth, modelmatrix and narwhals among others, SURVEY.md:103-105) can hold back the versions
every locked CI row installs, although `glmnet` is not in `all`. glmstar ships no type stubs, so mypy
on the `dev` extra will report the lazy import. Fix: inspect glmstar's requirement bounds before
adding the extra, declare a uv `conflicts` entry if they bind, and add a targeted mypy ignore.

### 22. Minor (K2c-2). Reuse the R glmnet witness the fast suite already has

`tests/unit/test_ctmle_sequence_witness.py:130-170` compares the package's path with committed R
glmnet coefficients and predictions on binary, weighted and multinomial inputs. Fix: run the same
three tests on the glmstar arm in the glmstar test module. It is an independent comparator on R's
own glmnet, and those tests must also stay green under K2c-1.

### 23. Minor (K2c-2). The replay arms' environments are not stated

Plan 2.2 requires both arms to use the same locked dependencies. The glmstar arm needs the extra.
Fix: run both arms of the K2c-2 replay and timing in one venv with the extra installed, and state
that the installed extra does not change the built-in arm (findings 12 and 13 make that true by
construction).

### 24. Minor (K2c-2). Reproducibility and threads of glmstar are not checked

The procedure asks for "thread control and reproducibility" of a library replacement. Stage 0 checked
determinism for the built-in solver only (`determinism.py`). If glmstar's output varies in the last
bits between runs, the set of polished penalties, the polish counts and decisions near δ vary too.
Fix: add a determinism check of the glmstar arm (three runs, bitwise), and record whether its
C++ core starts threads and which variable controls them.

### 25. Minor (K2c-2). The platform claim can be tested cheaply

The plan relies on PyPI's wheel list for Windows amd64 and macOS arm64 (K2c-plan.md:161-163). Fix:
add `windows-latest` and `macos-latest` rows to the extra's CI job that install the extra and run the
KKT witnesses. Keep the timing claim to Linux.

### 26. Minor (K2c-2). Error class and option row

M11 asks each option's row to give its behaviour elsewhere with a refusal and reason code. A setting
that does not apply is not a gap, so it names no roadmap id. Fix: say the inapplicable-strategy
refusal is a `ValueError` like `lambdas=`, and that the missing or wrong-distribution case raises
`CapabilityError` with a `RefusalReason` and the install command, registered in
`tests/unit/test_refusal_codes.py`.

### 27. Nit. The value name `"glmnet"` is ambiguous

The built-in solver also states "the objective of R `glmnet`" (`_l1_logistic.py:1-6`), and
python-glmnet installs the same module name. `l1_solver="glmstar"` names what runs.

### 28. Nit. The KKT witness is enforced by the code already

`penalty_path` raises unless every penalty meets 1e-10 (`_l1_logistic.py:704-712`), so "KKT at most
1e-10 on every penalty" can fail only as a refusal. Phrase it as "no new `L1ConvergenceError` on the
fixtures".

### 29. Nit. Name K2c-2's mode

"So not mode A" (K2c-plan.md:142) leaves the mode implicit. Say "E, opt-in, not bitwise, under
M1 (b)".

### 30. Nit. K2c-2's baseline if K2c-1 is withdrawn

The gate allows K2c-1 to be withdrawn (K2c-plan.md:72-74). Say that K2c-2 then builds on main, and
that G1 and N1 compare against main's solver.

## Answers to the plan's questions

**1. Explicit or automatic activation?** Explicit is right. An automatic switch would make results
depend on what is installed, which breaks reproducibility between machines and makes the support
label of a fit (finding 13) a property of the environment. It also makes a fast-moving GPL package
part of the default path for anyone who happens to have it, possibly installed by another tool under
the same module name. The replay evidence covers the opt-in arm, not every environment. Keep the
default `"builtin"`, and let the docs recommend the option for large lasso and derivative fits.

**2. Coefficient tolerance or objective gap?** Neither alone. The optimal objective value is unique,
so the gap is the invariant quantity, but at KKT 1e-10 it is of order 1e-19 to 1e-16 on a value near
0.6, which is at the rounding floor; it cannot tell a correct solution from a slightly wrong one.
Coefficient distance is not identified for an even number of classes and is ill-conditioned near
collinearity (finding 17). Every reader consumes predicted propensities, and the module already says
predictions are what is compared. Declare as the primary measure the largest absolute difference in
predicted probabilities on the fixtures, with its tolerance set in stage 1 from the measured
difference times a stated factor. Keep KKT as the contract, report the objective gap in ulps, and keep
the 1e-8 coefficient check only on binary, well-conditioned fixtures, as a measured tolerance.

**3. Does the replay list cover every grid row that reads the path?** No (finding 8). It misses the
`binary_learners` cells of "C-TMLE candidate sequences" and the `lc2_learners` stream of "Patience on
the cross-validated C-TMLE path", which reach `_solve` through `L1Logistic`. It names a laws module
instead of the two option-patience studies. If K2c-1 changes `_mle`'s helpers (finding 3), the
penalty-0 candidate and the sensitivity refit are in scope as well, though no registered study runs
the omitted-variable bound on a lasso C-TMLE fit (`omitted_variable_bound_plugin.py` fits no
`CTMLE`). For K2c-2 the list is the lasso and derivative cells only.

**4. Should K2c-1 proceed if the prototype clears the gate only at p = 20?** Yes, within the owner's
decision, but with its claim moved to where it pays. The built-in solver stays the default for every
user who does not install a 390 MB GPL extra, and K2c-2's polish and fallback run on it, so a gain at
wider designs is worth having. If p = 4 cannot project to the 1.10 fit-level threshold (finding 1),
make the primary cell a public lasso fit at p = 20 with a threshold fixed before the pilot, demote
p = 4 to a nonregression cell (upper bound at most 1.05), and drop any change that is slower at p = 4.
If no change clears the fit-level projection at any p, withdraw the non-bitwise changes rather than
pay for the replay, and record that in the packet, as the plan already allows.
